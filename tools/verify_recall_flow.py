"""Offline regression checks for the synthetic warehouse recall fixture."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

import cell_report
import package_t1 as pkg
import reference_recall_flow as ref
import release_sources
import verify_traffic


def check_flow(case):
    """Recompute solely from scheduled inputs, original plans and arm replies."""
    expected = ref.simulate({key: case[key] for key in ref.INPUTS})
    for key in ("events", "jobs", "tracks", "decks", "requests", "report"):
        if case[key] != expected[key]:
            raise ValueError(f"Invalid {key} for {case['name']}")


class RecallFlowChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(ref.FIXTURE.read_bytes())
        cls.cases = {c["name"]: c for c in cls.data["cases"]}

    def test_recall_flow_examples(self):
        self.assertEqual(ref.expected_bytes(), ref.FIXTURE.read_bytes())
        self.assertEqual((len(self.cases), len(self.data["refits"]), len(self.data["arms"])), (21, 10, 3))
        self.assertEqual(sum(len(c["events"]) for c in self.cases.values()), 1433)
        self.assertEqual(sum(len(c["jobs"]) for c in self.cases.values()), 327)
        for case in self.cases.values():
            with self.subTest(name=case["name"]):
                check_flow(case)
                paths = [verify_traffic.decode((18+i, 1), steps) for i, steps in enumerate(case["tracks"])]
                verify_traffic.check_grid(paths)
                self.assertTrue(all(len(p) == case["report"]["endS"]+1 for p in paths))
                if case["recalls"]:
                    for o in case["report"]["orders"]:
                        self.assertEqual(o["boxes"], o["held"]+o["returned"]+o["withHuman"]+o["shipped"])
                else:
                    self.assertNotIn("recalls", case["report"])

    def test_recall_flow_edits(self):
        for col, bad in ((0, "1"), (1, "571"), (2, "Load"), (4, "X01-001"), (7, "RET"), (8, "duplicate")):
            case = deepcopy(self.cases["small-206"])
            k = next(i for i, e in enumerate(case["events"]) if "|RecallRequest|" in e)
            row = case["events"][k].split("|")
            self.assertNotEqual(row[col], bad)
            row[col] = bad
            case["events"][k] = "|".join(row)
            with self.subTest(column=col), self.assertRaisesRegex(ValueError, "Invalid events"):
                check_flow(case)
        for key in ("requests", "decks", "jobs", "tracks"):
            case = deepcopy(self.cases["small-206"])
            case[key].pop()
            with self.assertRaisesRegex(ValueError, "Invalid "+key):
                check_flow(case)
        case = deepcopy(self.cases["small-3615"])
        k = next(i for i, e in enumerate(case["events"]) if "|Fetch|" in e)
        case["events"].insert(k, "40|1260|Load|||X01-P01||TRUCK|")
        with self.assertRaisesRegex(ValueError, "Invalid events"):
            check_flow(case)

    def test_recall_flow_arm_key(self):
        for key, value in (("timeS", 830), ("palletId", "X01-P02"), ("want", ["X01-002"])):
            c = deepcopy(self.cases["small-206"])
            c["arm"][0][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "No reply"):
                ref.simulate(c)
        case = deepcopy(self.cases["dense-5066"])
        case["arm"].reverse()
        check_flow(case)

    def test_recall_flow_refit(self):
        cases = {r["name"]: r for r in self.data["refits"]}
        for name, c in cases.items():
            with self.subTest(case=name):
                self.assertEqual(ref.refit(c["boxes"], c["placed"], c["rest"]), c["result"])
        self.assertNotEqual(cases["overhang"]["result"], cases["overhang"]["rest"])
        self.assertIsNone(cases["heavy"]["result"])
        self.assertIsNone(cases["full"]["result"])

    def test_recall_flow_exchange(self):
        with tempfile.TemporaryDirectory(dir=pkg.ROOT) as tmp:
            a, b = Path(tmp)/"input.json", Path(tmp)/"output.json"
            source = ref.inputs()
            for data, expected in ((source, self.data), (source["cases"][0], self.data["cases"][0]),
                                   (source["refits"], self.data["refits"])):
                a.write_text(json.dumps(data), encoding="utf-8")
                ref.main(["--input", str(a), "--output", str(b)])
                self.assertEqual(json.loads(b.read_bytes()), expected)

    def test_recall_flow_scope(self):
        manifest = pkg.load_manifest()
        self.assertEqual(manifest["framework"]["version"], "fb74aeca1d133477c")
        self.assertEqual(list(manifest["stages"]), ["S1", "S2", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "S11", "S12", "S13", "S14", "S15", "S16", "S17", "S18", "S19"])
        bound = {"tests/recallFlowTest.m", "tests/fixtures/recall_flow_expected.json"}
        source = {"src/+rap/"+n+".m" for n in ("refitPallet", "warehouseArm", "auditRecallFlow",
                  "flowState", "flowDeck", "flowRecord", "flowCancel", "flowSeal", "flowPending", "flowRemaining")}
        bound.update(source)
        self.assertTrue(bound <= set(manifest["stages"]["S1"]["files"]))
        for key, stage in manifest["stages"].items():
            if key not in ("S1", "S9", "S10", "S14", "S15", "S16", "S17", "S18"):
                self.assertTrue(bound.isdisjoint(stage["files"]))
            if key in ("S1", "S7", "S8", "S9", "S10", "S13", "S14", "S15", "S16", "S17", "S18"):
                self.assertIn("src/+rap/validateLedger.m", stage["files"])
        self.assertTrue(bound | {"tools/reference_recall_flow.py", "tools/verify_recall_flow.py",
                                 "docs/warehouse_recall.md", "docs/review_v71.md"} <= set(pkg.FILES))
        for path in source | {"tests/recallFlowTest.m", "tools/reference_recall_flow.py"}:
            self.assertNotRegex(pkg.read_member(path).decode(),
                                r"(?i)data[/\\]raw|loadBedBpp|Simulink|\b(?:rand\w*|rng|sim)\s*\(")
        replay = pkg.read_member("src/+rap/auditRecallFlow.m").decode()
        self.assertEqual(set(re.findall(r"\bW\.(\w+)", replay)), {"log", "jobs", "armCalls", "deckLog"})
        self.assertNotRegex(replay, r"applyWarehouse|decideWarehouse|refitPallet")
        self.assertIn("rap.runRecall(", pkg.read_member("src/+rap/warehouseArm.m").decode())
        for name, digest in (
                ("tests/trafficTest.m", "75b55598149fba7b693d146fbdc3ec1e13b3fde6ab06b3d75928870f2fc65ef6"),
                ("tests/fixtures/traffic_expected.json",
                 "e8f7037297b26551117c0d4c67021f83c87ec8a92038959874c4629184563bf6"),
                ("src/+rap/auditWarehouse.m", "693f5a852ec3f1ace5b05062f475b934c86bc166f625994ff1ad1686ad7003f5"),
                ("src/+rap/auditTraffic.m", "c454be63cd6a2d3e301830097f6c85227eaed84e1c07e2c65dc8779e77584f22")):
            raw = pkg.read_member(name)
            if name == "src/+rap/auditWarehouse.m":
                raw = release_sources.previous(name, raw)
            if name == "src/+rap/auditTraffic.m":
                # Reconstruct the preceding traffic path before checking older hashes.
                for overlay, prior in (
                        (b"    stops = W.stops;\n    retire = Inf(size(W.paths));\n    if isfield(map,'outages')\n        retire = W.faultLog.retiredAt(1:numel(W.paths));\n        for incident = map.outages\n            if startsWith(incident.unit,\"R\")\n                r = str2double(extractAfter(incident.unit,1));\n                len = min(incident.lengthS,W.timeS-incident.startS);\n                if len>0\n                    stops(end+1,:) = [r incident.startS len];\n                end\n            end\n        end\n    end\n    check(map,W.paths,W.jobs,stops,W.timeS,retire);", b"    check(map,W.paths,W.jobs,W.stops,W.timeS);"),
                        (b"        if isfield(map,'outages')\n            map.endCart = W.faultLog.retiredAt(map.faultUnits==\"E1\");\n            map.endRobot = retire;\n        end\n        rap.auditCartTraffic(map,W.cartTrace,W.paths,W.timeS);", b"        rap.auditCartTraffic(map,W.cartTrace,W.paths,W.timeS);"),
                        (b"function check(map,tracks,jobs,stops,last,retire)", b"function check(map,tracks,jobs,stops,last)"),
                        (b"    if isfield(map,'outages')\n        for block = map.closures\n            rows = block.startS+1:min([last retire(r) block.startS+block.lengthS]);\n            moving = rows(step(rows)>0);\n            require(~any(ismember(p(moving+1,:),block.cells,'rows')),'entry into closure');\n        end\n        if isfinite(retire(r))\n            require(~any(step(retire(r)+1:end)),'retired robot moved');\n        end\n    end\n    for other = 1:r-1\n        until = min([last retire(r) retire(other)]);\n        require(~any(cells(1:until+1,r)==cells(1:until+1,other)) && ...\n            ~any(cells(1:until,r)==cells(2:until+1,other)) && ...\n            ~any(cells(2:until+1,r)==cells(1:until,other)),'shared step endpoint');\n    end", b"    for other = 1:r-1\n        require(~any(cells(:,r)==cells(:,other)) && ...\n            ~any(cells(1:end-1,r)==cells(2:end,other)) && ...\n            ~any(cells(2:end,r)==cells(1:end-1,other)),'shared step endpoint');\n    end"),
                        (b"    require(a.assignedS<retire(r) && ~disabled(a.assignedS+1,r),'assignment during outage');\n    dwell(tracks{r},disabled(:,r),a.fromCell", b"    dwell(tracks{r},disabled(:,r),a.fromCell"),
                ):
                    self.assertEqual(raw.count(overlay),1)
                    raw = raw.replace(overlay,prior)
                # Strip exactly the express evidence extension, retaining the old hash.
                overlay = b"""    require(~isfield(map,'express') || isfield(W,'cartTrace'),'missing express trace');
    if isfield(W,'cartTrace')
        if ~isfield(map,'express')
            map = rap.expressMap(rap.heavyMap(map));
        end
        rap.auditCartTraffic(map,W.cartTrace,W.paths,W.timeS);
    end
"""
                self.assertEqual(raw.count(overlay),1)
                raw = raw.replace(overlay,b"")
                added = b"""    if map.layout=="islands"
        from = p(1:end-1,:);
        dy = diff(p(:,2));
        blocked = (ismember(from(:,1),[5 16]) & from(:,2)>=3 & from(:,2)<=11 & dy==1) | ...
            (ismember(from(:,1),[7 18]) & from(:,2)>=4 & from(:,2)<=12 & dy==-1);
        require(~any(blocked),'wrong-way travel');
    end
"""
                self.assertEqual(raw.count(added), 1)
                raw = raw.replace(added, b"")
            self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)

    def test_recall_regression_route_digest(self):
        a = dict(probes=[dict(details=dict(recallSeconds=1, auditSeconds=2, steps=[1, 2]))])
        digest = cell_report.route_details(a)
        a["probes"][0]["details"]["auditSeconds"] += 1
        self.assertEqual(cell_report.route_details(a), digest)
        a["probes"][0]["details"]["steps"][0] = 3
        self.assertNotEqual(cell_report.route_details(a), digest)
        with tempfile.TemporaryDirectory(dir=pkg.ROOT) as tmp, patch.object(cell_report, "ROOT", Path(tmp)):
            root = Path(tmp)
            (root/"dist").mkdir()
            (root/"results").mkdir()
            path = root/"dist"/(cell_report.ROUTES+".sha256")
            with self.assertRaisesRegex(ValueError, "Missing pre-publication"):
                cell_report.route_digest()
            path.write_text(digest, encoding="ascii")
            self.assertEqual(cell_report.route_digest(), digest)
            source = dict(codeVersion="v29", computeVersion=cell_report.ROUTE_VERSION, resultBundleSha256=digest)
            (root/"results"/"p2_recall.json").write_text(json.dumps(dict(source=source)), encoding="utf-8")
            path.write_text("a"*64, encoding="ascii")
            with self.assertRaisesRegex(ValueError, "registration differs"):
                cell_report.route_digest()
