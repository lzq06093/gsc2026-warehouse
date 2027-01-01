"""Offline checks of synthetic routes, traffic evidence and release boundaries."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

import package_t1 as pkg
import reference_traffic as ref
import reference_warehouse as wh


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def decode(first, steps):
    moves = {"E": (1, 0), "W": (-1, 0), "N": (0, 1), "S": (0, -1), ".": (0, 0)}
    require(re.fullmatch(r"(?:[1-9]\d*[EWNS.])*", steps), "encoding")
    path = [tuple(first)]
    for n, direction in re.findall(r"(\d+)(.)", steps):
        dx, dy = moves[direction]
        for _ in range(int(n)):
            x, y = path[-1]
            path.append((x+dx, y+dy))
    return path


def check_grid(tracks):
    """Inspect coordinates only. Finished jam routes stay at their endpoints."""
    extent = max(map(len, tracks))
    for j, path in enumerate(tracks):
        other = set(wh.AISLES)-{(x, 1) for x in range(18, 23) if x != 18+j}
        require(all(p in other for p in path), "unavailable cell")
        require(all(abs(x-a)+abs(y-b) <= 1 for (x, y), (a, b) in zip(path, path[1:])), "jump")
    for t in range(max(1, extent-1)):
        taken = set()
        for p in tracks:
            footprint = {p[min(t, len(p)-1)], p[min(t+1, len(p)-1)]}
            require(taken.isdisjoint(footprint), "overlap")
            taken.update(footprint)


def check_case(case):
    end = case["report"]["endS"]
    tracks = [decode((18+i, 1), s) for i, s in enumerate(case["tracks"])]
    require(len(tracks) == case["robots"] and all(len(p) == end+1 for p in tracks), "extent")
    check_grid(tracks)
    disabled = [set() for _ in tracks]
    for r, start, span in case["stops"]:
        disabled[r-1].update(range(start, start+span))
        require(len(set(tracks[r-1][start:start+span+1])) == 1, "motion during stop")
    extra = 0
    for _, r, _, source, dest, assigned, pick, drop, _, _ in case["jobs"]:
        path = tracks[r-1]
        require(0 <= assigned <= pick-8 and pick <= drop-8 and drop <= end, "job timing")
        for at, cell in ((pick, source), (drop, dest)):
            require(path[at-8:at+1] == [tuple(cell)]*9, "dwell")
            require(disabled[r-1].isdisjoint(range(at-8, at)), "service during stop")
        dist = wh.distances(tuple(source))
        extra += drop-assigned-dist[path[assigned]]-dist[tuple(dest)]-16
    require(extra == case["report"]["extraS"], "extra time")
    moves = [sum(a != b for a, b in zip(p, p[1:])) for p in tracks]
    require(moves == case["report"]["moves"], "moves")
    changes = {t for _, t, kind, *_ in case["events"] if kind in ("RobotFailure", "RobotRecovery")}
    require(len(changes) == case["report"]["reroutes"], "invalidation count")


class TrafficChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = ref.FIXTURE.read_bytes()
        cls.records = json.loads(raw)
        cls.cases = cls.records["cases"]
        cls.jams = cls.records["jams"]

    def test_reference_traffic(self):
        self.assertEqual(ref.expected_bytes(), ref.FIXTURE.read_bytes())
        self.assertEqual(len(self.jams), 20)
        self.assertEqual([(len(c["events"]), len(c["jobs"]), c["report"]["extraS"], c["report"]["reroutes"])
                          for c in self.cases],
                         [(34, 8, 0, 0), (66, 16, 25, 0), (204, 56, 180, 0),
                          (729, 232, 882, 0), (237, 66, 701, 10)])

    def test_traffic_tracks(self):
        for c in self.cases:
            with self.subTest(case=c["name"]):
                check_case(c)
        for j in self.jams:
            paths = [decode(a, b) for a, b in zip(j["start"], j["tracks"], strict=True)]
            check_grid(paths)
            for path, done, goal in zip(paths, j["doneS"], j["goal"], strict=True):
                self.assertEqual(path[done-8:done+1], [tuple(goal)]*9)

    def test_traffic_damage(self):
        for why, tracks in [
                ("jump", [[(18, 1), (16, 1)]]),
                ("unavailable", [[(3, 3), (3, 4)]]),
                ("unavailable", [[(19, 2), (19, 1)]]),
                ("overlap", [[(5, 2), (6, 2)], [(7, 2), (6, 2)]]),
                ("overlap", [[(5, 2), (6, 2)], [(6, 2), (5, 2)]]),
                ("overlap", [[(5, 2), (6, 2)], [(6, 2), (7, 2)]])]:
            with self.subTest(reason=why), self.assertRaisesRegex(ValueError, why):
                check_grid(tracks)
        for stop, message in (([1, 11, 1], "motion"), ([1, 23, 1], "service")):
            copy = deepcopy(self.cases[0])
            copy["stops"] = [stop]
            with self.assertRaisesRegex(ValueError, message):
                check_case(copy)
        copy = deepcopy(self.cases[0])
        copy["jobs"][0][7] -= 1
        with self.assertRaisesRegex(ValueError, "dwell"):
            check_case(copy)
        copy = deepcopy(self.cases[0])
        copy["tracks"][0] += "1."
        with self.assertRaisesRegex(ValueError, "extent"):
            check_case(copy)

    def test_traffic_cli(self):
        case = self.cases[-1]
        supplied = {k: case[k] for k in ("name", "robots", "slotCount", "orders", "pallets", "stops")}
        jam = next(ref.jams())
        with tempfile.TemporaryDirectory(dir=pkg.ROOT) as d, patch.object(wh.packing, "place_order",
                                                                        side_effect=AssertionError("packing")):
            a, b = Path(d)/"A.json", Path(d)/"B.json"
            for data, answer in ((supplied, case), (jam, self.jams[0]),
                                 (dict(cases=[supplied], jams=[jam]),
                                  dict(schema="traffic-cases/1", cases=[case], jams=[self.jams[0]]))):
                a.write_text(json.dumps(data), encoding="utf-8")
                ref.main(["--input", str(a), "--output", str(b)])
                self.assertEqual(json.loads(b.read_bytes()), answer)

    def test_stop_rules(self):
        for bad in ([[1, 10, 1], [1, 5, 5]], [[1, 5, 0]], [[3, 0, 1]], [[1, -1, 1]], [[1, 1.5, 1]], [[1, 0]]):
            with self.subTest(stops=bad), self.assertRaisesRegex(ValueError, "WarehouseInput"):
                ref.Fleet(2, bad).schedule(lambda *args: None)
        for stops, times in (([[1, 15, 5]], [28, 50]), ([[1, 36, 5]], [20, 49]),
                             ([[3, 15, 5], [2, 15, 5]], [20, 42])):
            c = ref.simulate(dict(name="synthetic", robots=3, stops=stops, slotCount=0,
                                  orders=[dict(orderId="A", knownS=0, dueS=900, boxes=[[600, 400, 200, 6, 0]])]))
            self.assertEqual(c["jobs"][0][6:8], times)
            self.assertEqual(c["report"]["reroutes"], 2)
            check_case(c)

    def test_route_priorities(self):
        blocked = {1: [(6, 3)], 2: [(18, 2)], 3: [(17, 1)], 4: [(6, 5), (6, 4), (6, 3)]}
        self.assertEqual(ref.plan(1, blocked, 0, [])[0], [(6, 3), (6, 2)])
        self.assertEqual(ref.plan(1, {1: [(6, 3)]}, 0, [])[0][-1], (18, 1))
        trapped = {1: [(6, 3)], 2: [(5, 3)], 3: [(7, 3)], 4: [(6, 4)], 5: [(6, 2)]}
        self.assertIsNone(ref.plan(1, trapped, 0, [(6, 1)]))
        late = [(6, 1)]*590+[(5, 1)]
        self.assertEqual(ref.plan(1, {1: [(6, 2)], 2: late}, 0, [(6, 1)])[1], [599])
        self.assertIsNone(ref.plan(1, {1: [(6, 2)], 2: [(6, 1)]+late}, 0, [(6, 1)]))

    def test_traffic_boundaries(self):
        manifest = pkg.load_manifest()
        source = {"src/+rap/"+f+".m" for f in ("assignRobots", "auditTraffic", "planRoute",
                                                "robotTracks", "settleRoutes")}
        bound = source | {"tests/trafficTest.m", "tests/fixtures/traffic_expected.json"}
        self.assertTrue(bound <= set(manifest["stages"]["S1"]["files"]))
        self.assertTrue(bound | {"docs/review_v68.md", "docs/robot_traffic.md", "tools/reference_traffic.py",
                                 "tools/verify_traffic.py"} <= set(pkg.FILES))
        for key, entry in manifest["stages"].items():
            if key not in ("S1", "S9", "S10", "S14", "S15", "S16", "S17", "S18"):
                self.assertTrue(bound.isdisjoint(entry["files"]))
        for name in source | {"tools/reference_traffic.py", "tests/trafficTest.m"}:
            s = pkg.read_member(name).decode()
            self.assertNotRegex(s, r"(?i)data[/\\]raw|loadBedBpp|Simulink|\b(?:rand\w*|rng|sim)\s*\(")
            if name in source:
                self.assertNotIn("matchpairs", s)
        audit = pkg.read_member("src/+rap/auditTraffic.m").decode()
        self.assertEqual(set(re.findall(r"\bW\.(\w+)", audit)), {"jobs", "stops", "timeS", "paths", "cartTrace", "faultLog"})
        self.assertNotRegex(audit, r"planRoute|settleRoutes|assignRobots")
        for name, digest in (
                ("tests/warehouseTest.m", "5a568ae21262644fba49777b6044d7d2b669709a2c039a5da91040a0dc6733ac"),
                ("tests/fixtures/warehouse_expected.json",
                 "b5e1dc64661f4da4197116cb5ef30d75054d4a83a9c1cc3c2044f4171fc0bbf4")):
            self.assertEqual(hashlib.sha256(pkg.read_member(name)).hexdigest(), digest)
