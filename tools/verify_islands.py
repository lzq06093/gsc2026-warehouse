"""Check directed routes and synthetic material handling independently of MATLAB."""
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest

import package_t1 as pkg
import reference_islands as ref
import release_sources
import verify_traffic


class IslandChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples = [json.loads(p.read_bytes()) for p in ref.FIXTURES]
        cls.cases = [case for d in cls.samples for case in d["cases"]]

    def test_full_records(self):
        for path, data, counts in zip(ref.FIXTURES, self.samples, ((10, 1392, 235), (10, 1320, 217)), strict=True):
            source = [{k: case[k] for k in ref.INPUTS} for case in data["cases"]]
            result = ref.process({"cases": source})
            self.assertEqual(result, data)
            self.assertEqual(ref.fixture_bytes(result), path.read_bytes())
            self.assertLessEqual(path.stat().st_size, 131072)
            cases = result["cases"]
            self.assertEqual((len(cases), sum(len(c["events"]) for c in cases),
                              sum(len(c["jobs"]) for c in cases)), counts)
        self.assertEqual({c["robots"] for c in self.cases}, {1, 2, 3, 4, 5, 6, 7})

    def test_external_mode(self):
        folder = pkg.ROOT/"out"
        folder.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as d:
            a, b = Path(d)/"a.json", Path(d)/"b.json"
            sample = {"cases": [{key: c[key] for key in ref.INPUTS} for c in self.cases[::4]]}
            a.write_bytes(ref.json_bytes(sample))
            ref.main(["--input", str(a), "--output", str(b)])
            self.assertEqual(json.loads(b.read_bytes()), {"schema": "islands/1", "cases": self.cases[::4]})

    def test_aisles(self):
        self.assertEqual((len(ref.CELLS), len(ref.SLOTS), len(ref.PARK)), (176, 440, 24))
        self.assertEqual(len(ref.HOMES), 7)
        for cell in ref.CELLS:
            x, y = cell
            self.assertEqual(len(ref.distances(cell)), len(ref.CELLS))
            for dx, dy in ref.DIRECTIONS:
                nxt = (x+dx, y+dy)
                if nxt not in ref.CELLS or not (dx or dy):
                    continue
                forbidden = (x in (5, 16) and dy == 1 and 3 <= y <= 11 or
                             x in (7, 18) and dy == -1 and 4 <= y <= 12)
                self.assertEqual(ref.distances(cell)[nxt], 3 if forbidden else 1)
                self.assertEqual(cell in ref.NEAR[nxt], not forbidden)

    def test_trajectories(self):
        for c in self.cases:
            paths = {j: verify_traffic.decode(ref.HOMES[j], steps) for j, steps in enumerate(c["tracks"], 1)}
            total = 0
            for j, path in paths.items():
                self.assertEqual(len(path), c["report"]["endS"]+1)
                self.assertTrue(set(path) <= ref.CELLS-(set(ref.HOMES.values())-{ref.HOMES[j]}))
                self.assertTrue(all(a in ref.NEAR[b] for a, b in zip(path, path[1:])))
                for earlier in range(1, j):
                    other = paths[earlier]
                    self.assertTrue(all(x != u and x != v and y != u and y != v
                                        for x, y, u, v in zip(path, path[1:], other, other[1:])))
            for _, r, _, start, end, at, _, done, origin, target in c["jobs"]:
                self.assertEqual((tuple(start), tuple(end)), (ref.STOPS[origin], ref.STOPS[target]))
                total += (done-at-ref.distances(paths[r][at])[tuple(start)]
                          -ref.distances(tuple(start))[tuple(end)]-ref.SERVICE*2)
            self.assertEqual(total, c["report"]["extraS"])

    def test_mass_and_dimensions(self):
        case = next(c for c in self.cases if c["name"] == "every-limit-and-recalled-before-arrival")
        rows = case["orders"][0]["boxes"]
        self.assertEqual([ref.intake(s) for s in rows[:10]],
                         ["", "size", "", "size", "size", "invalid", "invalid", "size", "weight", "armLoad"])
        self.assertEqual([ref.heavy(s) for s in rows[10:]], [False, True, True]+[False, True]*5)
        for c in self.cases:
            items = {f"{o['orderId']}-{j:03}": s for o in c["orders"] for j, s in enumerate(o["boxes"], 1)}
            for job in c["jobs"]:
                self.assertFalse(ref.intake(items[job[2]]))
                self.assertNotEqual(job[0], "Reject")
                if job[0] == "Store" and ref.heavy(items[job[2]]):
                    self.assertEqual(job[-1], "K8-IN")
        self.assertTrue(ref.heavy([400, 20, 200, 1]))
        self.assertTrue(ref.heavy([400, 300, 99, 1]))
        for setting in ({"robots": 8}, {"slotCount": 0}, {"slotCount": 16}):
            with self.assertRaisesRegex(ValueError, "WarehouseInput"):
                ref.simulate(dict(case, **setting))

    def test_handling_totals(self):
        self.assertEqual((ref.HANDLE, ref.RACK), (18, 42))
        for c in self.cases:
            r = c["report"]
            self.assertEqual((len(r["arms"]), len(r["doorArms"]), len(r["rackArms"])), (3, 2, 8))
            for arm in r["doorArms"]:
                self.assertEqual(arm["busyS"], arm["unloaded"]*ref.HANDLE)
            for arm in r["rackArms"]:
                self.assertEqual(arm["busyS"], sum(arm[k] for k in ("shelved", "passed", "retrieved"))*ref.RACK)
                self.assertEqual(arm["shelved"], arm["retrieved"])
            for order in r["orders"]:
                self.assertEqual(order["boxes"], sum(order[k] for k in
                                 ("held", "returned", "problems", "withHuman", "shipped")))

    def test_handler_intervals(self):
        def replay(events):
            end = {}
            for event in events:
                _, t, kind, actor, *_ = event.split("|")
                if kind in ("Unload", "Shelve", "Retrieve"):
                    interval = ref.HANDLE if kind == "Unload" else ref.RACK
                    if int(t)-interval < end.get(actor, 0):
                        raise ValueError("handler interval")
                    end[actor] = int(t)

        for case in self.cases:
            replay(case["events"])
        sample = next(c for c in self.cases if c["name"].startswith("every-limit"))
        rows = sample["events"].copy()
        first, second = [i for i, row in enumerate(rows) if "|Shelve|K8|" in row][:2]
        fields = rows[second].split("|")
        fields[1] = str(int(rows[first].split("|")[1])+18)
        rows[second] = "|".join(fields)
        with self.assertRaisesRegex(ValueError, "handler interval"):
            replay(sorted(rows, key=lambda row: int(row.split("|")[1])))

    def test_release(self):
        m = pkg.load_manifest()
        self.assertEqual(m["framework"]["version"], "fb74aeca1d133477c")
        files = {"src/+rap/"+n+".m" for n in ("auditIslands", "islandBatch", "islandCheck", "islandDispatch",
                 "islandHandling", "islandMap", "openIslands", "warehouseMap", "planRoute", "auditTraffic",
                 "decideWarehouse", "applyWarehouse", "inspectBox", "decideArms", "openWarehouse",
                 "validateWarehouse", "warehouseReport", "warehouseScene", "assignRobots")}
        files |= {"tests/islandTest.m", "tests/fixtures/islands_expected.json", "tests/fixtures/islands_more.json"}
        tool = "tools/compare_islands.m"
        self.assertIn(tool, pkg.MODEL_TOOLS)
        self.assertTrue(files <= set(m["stages"]["S1"]["files"]))
        for name, entry in m["stages"].items():
            self.assertNotIn(tool, entry["files"])
            if name not in ("S1", "S9", "S10", "S14", "S15", "S16", "S17", "S18"):
                self.assertTrue(files.isdisjoint(entry["files"]))
        self.assertTrue(files | {tool, "docs/rack_islands.md", "docs/review_v68.md",
                                 "tools/verify_islands.py", "tools/reference_islands.py"} <= set(pkg.FILES))
        for path in files | {tool, "tools/reference_islands.py"}:
            self.assertNotRegex(pkg.read_member(path).decode(),
                                r"(?i)data[/\\]raw|loadBedBpp|Simulink|\b(?:rand\w*|rng|sim)\s*\(")
        replay = pkg.read_member("src/+rap/auditIslands.m").decode()
        self.assertEqual(set(re.findall(r"\bW\.(\w+)", replay)), {"log", "jobs", "deckLog", "armCalls", "problems", "admitLog", "priorityTrace", "promotions", "cartTrace", "changeTrace", "changeLog", "faultLog"})
        self.assertNotRegex(replay, r"applyWarehouse|decideWarehouse|auditTwoArms|islandDispatch|islandHandling|"
                            r"openIslands|islandBatch|islandCheck|inspectBox|splitPallet|decideArms|rackLoad")

    def test_row_map_and_legacy(self):
        source = pkg.read_member("src/+rap/warehouseMap.m").decode()
        row = source.replace("warehouseMap(layout)", "warehouseMap()")
        row = row[:row.index("if nargin==0")]+row[row.index("map.width = 22;"):]
        row = row[:row.index('if layout=="islands"')]+row[row.index("columns = "):]
        self.assertEqual(hashlib.sha256(row.encode()).hexdigest(), "be65a28358df1cd9ccf31334a3a55c7c264592222fb0e881fe97342164a58a76")
        for path, digest in (
                ("src/+rap/auditTwoArms.m", "d4d8ca4e815f258d264c54905b3a3c1d9e7afbe5efded82929d9d409177d09f5"),
                ("tests/sceneTest.m", "6c52470d26cc99704780000bda8413a1d2910e11a16ab7a00e5ab74441c16522"),
                ("tests/twoArmTest.m", "b99e3091cb2fc4228da55574142ac2bbfdc01b4fd9d0ca3d5a5800cd7af0ebac"),
                ("src/+rap/loadMargin.m", "9d2654c377f165f6e5096775acb11dc0487467484287bc37666d6d6dd9a523ab"),
        ):
            raw = pkg.read_member(path)
            if path == "src/+rap/auditTwoArms.m":
                raw = release_sources.previous(path, raw)
            self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
