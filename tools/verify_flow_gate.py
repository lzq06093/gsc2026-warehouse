"""Independent controls for the frozen flow selection and its evidence."""
import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import package_t1 as pkg
import reference_flow_gate as ref
import flow_report as report
import run_local as local


def plain(control):
    """A four-state synthetic ledger for the ordinary and early-request controls."""
    d = copy.deepcopy(control)
    dropped = {e.split("|")[4]: e.split("|")[5] for e in d["events"] if "|Place|" in e}
    boxes = d["ids"]
    requested = {x["boxId"] for x in d["requests"]}
    d.update(states=["Returned" if b in requested else "Shipped" for b in boxes],
             where=["RET" if b in requested else dropped[b] for b in boxes], problemIds=[],
             rejected=[""]*len(boxes), orderStates=["Shipped"]*len(d["report"]["orders"]),
             checks=dict(queueEmpty=True, events=len(d["events"]), ticks=len({x.split("|")[1] for x in d["events"]}),
                         lost=0, duplicate=0, issues=[], firstBadS=[], traffic=[], island=[], collisions=0, unstable=0,
                         mismatches=0, poses=0, replayed=0), seconds=0, conditions=[True]*6)
    return d


class FlowGateChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads(ref.FIXTURE.read_bytes())["cases"]

    def test_scope(self):
        m = pkg.load_manifest()
        spec = m["stages"]["S9"]
        self.assertEqual(pkg.dependency_errors("S9", spec), [])
        self.assertEqual(set(spec["files"]), {pkg.FROZEN} | {
            err.split(": ")[-1] for err in pkg.dependency_errors("S9", {"files": [pkg.FROZEN]})})
        self.assertTrue(set(spec["files"]) <= set(m["stages"]["S1"]["files"]))
        self.assertTrue({"tools/compare_flow.m", "tools/film_gate3.m", "tools/rehearse_gate3.m"} <= set(pkg.MODEL_TOOLS))
        self.assertTrue({"docs/flow_gate.md", "docs/review_v35.md", "tools/flow_report.py",
                         "tools/reference_flow_gate.py", "tools/verify_flow_gate.py"} <= set(pkg.FILES))
        self.assertEqual(m["framework"]["version"], report.FRAMEWORK)
        if pkg.RELEASE == ref.FLOW_RELEASE:
            self.assertEqual(spec["computeVersion"], report.COMPUTE)
        for name in ("tests/fixtures/flow_gate.json", "tests/flowGateTest.m"):
            self.assertIn(name, m["stages"]["S1"]["files"])
            self.assertNotIn(name, spec["files"])
        self.assertEqual(local.file_digest(ref.FIXTURE), "94bf3f63db09b7d808c2839da5481002c16bdf28d6c7fc7f1083461423410fae")
        self.assertNotIn("gateOrders", pkg.read_member("tools/rehearse_gate3.m").decode())
        self.assertNotIn("decideWarehouse", pkg.read_member("src/+rap/flowDwell.m").decode())
        self.assertEqual(report.NAMES, [f"f{i:02d}" for i in range(1, 21)]+["gate"])

    def test_input_control(self):
        self.assertEqual(ref.fixture(), ref.FIXTURE.read_bytes())
        self.assertEqual(ref.rank_list(20, "gate"), [58, 59, 60, 1, 2])
        self.assertEqual(ref.rank_list(20, "repeat"), [118, 119, 120, 61, 62])
        self.assertEqual(ref.rank_list(17, "rehearsal"), [31, 32, 33, 34, 35])
        with self.assertRaises(ValueError):
            ref.rank_list(21, "gate")
        source = {k: ((300, 200, 150, 3),)*100 for k in range(1, 61)}
        data, plan = ref.inputs(source, 1, "gate")
        self.assertEqual((plan["ranks"], plan["removed"], plan["knownS"]), ([1, 2, 3, 4], [5], 7200))
        self.assertEqual([o["dueS"] for o in data["orders"]], [12600, 14400, 16200, 18000])
        self.assertEqual(ref.inputs(source, 17, "gate")[0]["stops"][1][1:], [1200, 180])
        sample = {i: ((300, 200, 150, 3),)*2 for i in range(1, 61)}
        sample[58] = ((300, 200, 150, 100),)*2
        self.assertEqual(ref.inputs(sample, 20, "gate")[0]["labels"],
                         [["O03-001", "unreadable"], ["O05-002", "mismatch"],
                          ["O05-001", "unreadable"], ["O04-001", "mismatch"]])
        self.assertEqual(self.cases[1]["choices"], [[1, 1, 9, 0, 90, 45, 10, 9]])
        self.assertEqual(self.cases[2]["choices"], [[6, 6, 9, 3817, 3837, 3827, 5, 5]])
        with self.assertRaisesRegex(ValueError, "workers"):
            ref.export({}, "gate", Path("."), 13)

    def test_intervals_and_choice(self):
        events = [(10, "BoxArrival", "IN-1"), (28, "Unload", "B1"), (38, "Pick", "R1"),
                  (50, "Drop", "K1-IN"), (92, "Shelve", "K1-01-1"), (141, "Retrieve", "K1-OUT"),
                  (150, "Pick", "R1"), (162, "Drop", "F1-1"), (170+ref.sim.SCAN, "Scan", "F1-1"),
                  (190, "Place", "O01-P01"), (300, "Load", "TRUCK")]
        records = [ref.pipe([k, t, event, "", "O01-001", "O01-P01", "", place, "accepted" if k == 0 else ""])
                   for k, (t, event, place) in enumerate(events)]
        run = dict(orders=[dict(orderId="O01", boxes=[[]])], report=dict(endS=302),
                   decks=[(210, "O01-P01", "closed", 1, [[1]])], events=records)
        self.assertEqual(ref.windows(run, 0), [[1, 1, 0, 10], [1, 2, 10, 38], [1, 4, 38, 50], [1, 3, 92, 141],
                                               [1, 4, 150, 162], [1, 5, 162, 170], [1, 6, 190, 210], [1, 7, 210, 300]])
        self.assertEqual(ref.windows(run, 206), [[1, 6, 206, 210], [1, 7, 210, 300]])
        self.assertEqual(ref.windows(run, 297), [])
        spans = [[1, 3, 0, 4], [2, 3, 5, 12], [3, 3, 8, 21], [4, 3, 0, 3]]
        self.assertEqual(ref.choose(spans, [1, 1, 2, 3], "sealed", [[3, 3, 1, 0, 4, 2, 1, 1]], 123),
                         [7, 3, 3, 8, 21, 14, 1, 1])
        self.assertEqual(ref.choose([[1, 5, 9, 50], [2, 5, 1, 9]], [1, 1], "feed",
                                    [[5, 5, 1, 0, 6, 3, 1, 1]], 123), [5, 5, 2, 1, 9, 5, 1, 1])
        with self.assertRaises(ValueError):
            ref.choose(spans, [1, 1, 2, 3], "feed", [[1, 1, 2, 0, 28, 14, 1, 1]], 123)

    def test_six_corruptions(self):
        a, b = [plain(v) for v in self.cases[:2]]
        for d in (a, b):
            ref.replay(d)
            self.assertEqual(ref.conditions(d, True), [True]*6)
        for i in range(6):
            d = copy.deepcopy(b if i == 3 else a)
            if i == 0:
                d["checks"]["queueEmpty"] = False
            if i == 1:
                d["checks"]["duplicate"] = 1
            if i == 2:
                d["checks"]["unstable"] = 1
            if i == 3:
                d["requests"][0]["state"] = "HandedToHuman"
            if i == 4:
                d["states"][0], d["where"][0] = "Returned", "RET"
            if i == 5:
                d["events"][0] += "changed"
            self.assertEqual(ref.conditions(d, not ref.difference(d, b if i == 3 else a)),
                             [n != i and not (i == 3 and n == 5) for n in range(6)])
        b["plan"]["seed"] = float(b["plan"]["seed"])
        ref.check_requests(b)
        changed = copy.deepcopy(b)
        changed["plan"]["seed"] += 0.25
        with self.assertRaisesRegex(ValueError, "selection seed"):
            ref.check_requests(changed)
        for field, value, why in ((1, 0, "fallback category"), (3, 88, "choice timing"), (7, 11, "choice ordinal")):
            damaged = copy.deepcopy(b)
            damaged["choices"][0][field] = value
            with self.assertRaisesRegex(ValueError, why):
                ref.check_requests(damaged)
        b["requests"][0]["endedS"] += 1
        with self.assertRaisesRegex(ValueError, "return timing"):
            ref.replay(b)

    def test_pose_and_trace_evidence(self):
        c = self.cases[2]["calls"][0]
        altered = dict(copy.deepcopy(c), audit={}, issues=[], same=True, outcome="ready")
        ref.step_match(altered, c, "synthetic")
        altered["finalDeg"][0] += 0.0000005
        ref.step_match(altered, c, "synthetic")
        altered["steps"][0]["legs"][0]["qDeg"][0][0] += 0.000002
        with self.assertRaisesRegex(ValueError, "leg"):
            ref.step_match(altered, c, "synthetic")
        altered["steps"] = copy.deepcopy(c["steps"])
        altered["steps"][0]["fromMm"][0] += 1e-9
        with self.assertRaisesRegex(ValueError, "fromMm"):
            ref.step_match(altered, c, "synthetic")
        for k in ("events", "tracks", "jobs", "decks", "choices"):
            bad = copy.deepcopy(self.cases[2])
            bad[k].pop()
            self.assertEqual(ref.difference(bad, self.cases[2]), k)
        self.assertNotEqual(report.digest(["ab", "c"]), report.digest(["a", "bc"]))

    def test_checkpoint_defense(self):
        with self.assertRaisesRegex(ValueError, "incompatible S9"):
            report.validate({}, ref.FLOW_RELEASE, report.COMPUTE)
        fake = dict(status="CONTINUE", remaining=20, reused=0,
                    probes=[dict(status="passed", name="f01", details={})]+[None]*20)
        with patch.object(local, "collect_result", return_value=(None, fake, [])), \
                patch.object(local, "run_batch") as start:
            local.continue_station("S9", [], Path("x"), {}, None, 0, report.COMPUTE, 0, False, 0)
            start.assert_not_called()
        self.assertFalse(local.judge_s9({}, ref.FLOW_RELEASE, None)["local_dev_check"])
