"""Independent checks for synthetic, end-to-end recall episodes."""
import json
from math import inf
import re
import unittest

import fixture_check
import package_t1 as pkg
import reference_run as oracle

FIXTURE = "tests/fixtures/run_expected.json"
OUTCOMES = ["done", "done", "done", "done", "done", "heavy", "done", "done", "access", "done"]
SEQUENCES = [
    "E5 T C",
    "B5:0,-1700,0 E1 P5:0,0,0 T C",
    "B6:0,-1700,0 E4 B5:0,-1300,0 E1 P5:0,0,0 P6:600,400,0 T C",
    "M7:0,-1700,0 M6:0,-1300,0 M5:400,-1700,0 E2 P5:0,0,0 P6:400,400,0 P7:800,0,0 T C",
    "B4:0,-1700,0 B3:-1300,-850,0 B2:0,-1700,250 S2:-1300,-850,250 E4 E1 P2:0,0,0 P3:0,0,250 T C",
    "H",
    "B3:0,-1700,0 E1 M2:-1300,-850,0R P3:0,0,0 P2:0,0,200R T C",
    "B3:0,-1700,0 E1 T N P3:0,0,0 T C",
    "M1:0,-1700,0 T N P1:0,0,0 T C H",
    "B9:0,-1700,0 B5:0,-1300,0 E1 P5:0,0,0 P9:0,0,200 T C",
]
ANGLES = {
    1: [131.081246, -160.415735, -132.551172, 22.966907, 90, -48.918754],
    3: [73.661962, -158.896110, -129.271837, 18.167946, 90, -106.338038],
    4: [121.972660, -167.878584, -126.637063, 24.515647, 90, -238.027340],
    6: [119.939242, -166.345613, -123.485031, 19.830644, 90, -60.060758],
}


def token(t):
    name = t["kind"][0]
    if not t["box"]:
        return "T" if t["kind"] == "Home" else name
    name += str(t["box"])
    if t["kind"] == "Extract":
        b = t["dest"]
        assert b[3:] == t["source"][3:]
        assert [b[0]+b[3]/2, b[1]+b[4]/2, b[2]] == [1500, -450, 0]
        return name
    return name+":"+",".join(map(str, t["dest"][:3]))+("R" if t["rotation"] else "")


class RunChecks(unittest.TestCase):
    def test_run_scope(self):
        names = ("graspCheck", "openSpots", "openCell", "arrangeBack", "stepRecall", "runRecall", "cellBoxes")
        members = {"src/+rap/"+key+".m" for key in names}
        added = members | {"tests/runTest.m", FIXTURE}
        manifest = pkg.load_manifest()["stages"]
        self.assertTrue(added <= set(manifest["S1"]["files"]))
        self.assertTrue(added | {"docs/recall_run.md", "docs/review_v71.md",
                                "tools/reference_run.py", "tools/verify_run.py"} <= set(pkg.FILES))
        for k in ("S2", "S4", "S5", "S6"):
            self.assertFalse(added & set(manifest[k]["files"]))
        for path in members:
            self.assertNotRegex(pkg.read_member(path).decode(), re.compile(
                r"\b(?:global|persistent|rand|randn|randi|randperm|rng|RandStream|loadBedBpp|"
                r"tuningOrders|gateOrders|loadrobot|armTree|sim|profile)\b", re.I))
        code = pkg.read_member("src/+rap/stepRecall.m")
        for entry in (b"rap.applyEvent(", b"rap.safetyGate(", b"rap.planMove(", b"rap.recallTasks("):
            self.assertIn(entry, code)
        self.assertIn(b"rap:RecallLimit", pkg.read_member("src/+rap/runRecall.m"))

    def test_run_reproduction(self):
        data = pkg.read_member(FIXTURE)
        self.assertLessEqual(len(data), 128*1024)
        fixture_check.check(oracle.FILE.name, data, oracle.expected_bytes())
        ref = json.loads(data)
        self.assertEqual(ref["seed"], 20270108)
        self.assertEqual(ref["graph"], [125, 442, 3352, 125])
        self.assertEqual(ref["graph"][0], ref["graph"][-1])
        self.assertEqual(oracle.TABLES, [(0, -1700, 0), (-1300, -850, 0)])
        self.assertEqual(len(oracle.motion.FIXED), 6)

    def test_run_fixed(self):
        cases = json.loads(pkg.read_member(FIXTURE))["fixed"]
        self.assertEqual([c["status"] for c in cases], OUTCOMES)
        self.assertEqual([c["requests"] for c in cases], [[5], [1], [1, 4], [2], [1], [1], [1], [1], [2], [1]])
        self.assertEqual((cases[4]["after"], cases[4]["late"]), (3, 4))
        for i, a in enumerate(cases):
            with self.subTest(case=chr(65+i)):
                self.assertEqual(" ".join(map(token, a["steps"])), SEQUENCES[i])
                gap = min((m["link"] for m in a["steps"] if m["box"]), default=inf)
                expected = {5: inf, 8: 68.713272}.get(i, 111.3)
                self.assertAlmostEqual(gap, expected, delta=1e-6)
                if i in ANGLES:
                    for x, y in zip(a["steps"][-2]["previous"], ANGLES[i], strict=True):
                        self.assertAlmostEqual(x, y, delta=1e-5)

    def test_run_random(self):
        cases = json.loads(pkg.read_member(FIXTURE))["samples"]
        self.assertGreaterEqual(len(cases), 12)
        self.assertGreaterEqual(sum(a["status"] == "done" for a in cases), 8)
        self.assertGreaterEqual(sum(any(t["kind"] == "MakeRoom" for t in a["steps"]) for a in cases), 2)
        for a in cases:
            self.assertTrue(8 <= len(a["rows"]) <= 16)
            self.assertIn(len(a["requests"]), (1, 2))
            self.assertEqual(a["steps"][-1]["kind"], "Close" if a["status"] == "done" else "Handover")
            self.assertTrue(1 <= len(a["steps"]) <= 500)

    def test_run_audit_damage(self):
        rows, requests = next(oracle.cases())
        original = oracle.Recall(rows, requests)
        ids = set(original.deck)
        for field, value in ((0, 100), (1, -5), (2, 1400), (2, 201), (0, 180)):
            scene = oracle.deepcopy(original)
            i = 1 if value == 100 else 5
            b = list(scene.deck[i])
            b[field] = value
            scene.deck[i] = tuple(b)
            if value == 180:
                scene.deck.pop(2)
                scene.store[2] = (0, -1700, 0, 600, 400, 200)
            with self.assertRaises(AssertionError):
                oracle.audit(scene, ids, set(requests), set())
        original.store[1] = (0, -1700, 0, 600, 400, 200)
        with self.assertRaises(AssertionError):
            oracle.audit(original, ids, set(requests), set())
        original.store.clear()
        original.finish = "done"
        with self.assertRaises(AssertionError):
            oracle.audit(original, ids, set(requests), set())
