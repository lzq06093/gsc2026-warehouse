"""Offline P2 recall checks for the release inventory and independent oracle."""
from fractions import Fraction
import json
import re
import unittest

import package_t1 as package
import reference_recall as oracle

FUNCTIONS = ("applyEvent", "makeLedger", "recallCounts", "recallTargets",
             "recallTasks", "sortEvents", "validateLedger")
MATLAB = {"src/+rap/"+name+".m" for name in FUNCTIONS} | {"tests/recallTest.m"}


def boundary_code(member, text):
    """Distinguish the P2 actor literal from the MATLAB command of the same name."""
    if member in MATLAB or member in {"src/+rap/safetyGate.m", "tests/safetyTest.m",
                                        "src/+rap/stepRecall.m", "tests/runTest.m", "tests/newPalletTest.m",
                                        "src/+rap/applyWarehouse.m", "src/+rap/removalSurvey.m"}:
        if re.search(r"\b(?:eval|evalc|evalin|feval|str2func|builtin|system)\s*\(", text):
            raise AssertionError(f"Dynamic or shell call in {member}")
        return text.replace('"system"', '"automatic actor"')
    return text


class RecallChecks(unittest.TestCase):
    def test_p2_scope(self):
        spec = package.load_manifest()
        self.assertEqual(spec["framework"]["version"], "fb74aeca1d133477c")
        self.assertEqual([v["computeVersion"] for k, v in spec["stages"].items() if k != "S1"],
                         ["c9c8fe0401de9e053", "c5e9d1b5c89c3b5f4", "ce242df384a857d65", "c16c8e1c655ad2e38",
                          "c1709230b687edfeb", package.stage_versions()["S8"], package.stage_versions()["S9"], package.stage_versions()["S10"], package.stage_versions()["S11"], package.stage_versions()["S12"], package.stage_versions()["S13"], package.stage_versions()["S14"], package.stage_versions()["S15"], package.stage_versions()["S16"], package.stage_versions()["S17"], package.stage_versions()["S18"], package.stage_versions()["S19"]])
        added = MATLAB | {"tests/fixtures/recall_expected.json"}
        self.assertTrue(added <= set(spec["stages"]["S1"]["files"]))
        self.assertTrue(added | {"tools/reference_recall.py", "tools/verify_recall.py",
                                 "docs/recall_model.md", "docs/review_v71.md"} <= set(package.FILES))
        for path in MATLAB:
            text = package.read_member(path).decode("utf-8")
            self.assertNotRegex(text, r"(?i)\b(?:loadBedBpp|gateOrders|tuningOrders|rand|randi|rng|sim)\b")
            self.assertNotRegex(boundary_code(path, text), r"\bsystem\b")
        path = "src/+rap/applyEvent.m"
        self.assertNotIn("system", boundary_code(path, 'actor = "system";'))
        for bad in ('system("example")', 'feval("system",arg)', 'str2func("system")'):
            with self.assertRaises(AssertionError):
                boundary_code(path, bad)
        self.assertEqual(boundary_code("src/+rap/other.m", '"system"'), '"system"')
        for name in ["tests/dataTest.m", "docs/data_model.md"]:
            self.assertIn(b"90000001", package.read_member(name))
        self.assertNotIn("rap.validateLedger(", package.read_member(path).decode())

    def test_reference_and_terminal_reachability(self):
        data = package.read_member("tests/fixtures/recall_expected.json")
        self.assertLessEqual(len(data), 128*1024)
        self.assertEqual(data, oracle.expected_bytes())
        answer = json.loads(data)
        self.assertEqual(answer["graphs"], [[125, 438, 2856, 125], [1272, 6255, 38951, 1272],
                                           [3334, 17921, 127381, 3334]])
        self.assertEqual([len(x) for x in answer["examples"]], [8, 4, 9, 9, 15])
        self.assertEqual(answer["handoff"][-1].split("|")[-1], "2,0,1,1,0,2,2,1")

    def test_fractional_erc(self):
        ref = json.loads(package.read_member("tests/fixtures/recall_expected.json"))
        self.assertEqual(len(ref["counts"]), 16)
        self.assertEqual(Fraction(str(ref["cost"])), Fraction(411044, 1000000))
        self.assertGreaterEqual(len(ref["stacks"]), 40)
        for n, cases, cost in ref["stacks"]:
            self.assertTrue(3 <= n <= 7)
            self.assertEqual(cases, 1 << n)
            self.assertTrue(0 <= Fraction(cost) <= n)
        self.assertEqual({row[0] for row in ref["stacks"]}, set(range(3, 8)))

    def test_order_and_traces(self):
        ref = json.loads(package.read_member("tests/fixtures/recall_expected.json"))
        examples = [[entry.split("|")[0] for entry in seq] for seq in ref["examples"]]
        self.assertEqual(examples[0], "Q1 B4 B3 E1 R1 P3 P4 C1".split())
        self.assertEqual(examples[1], "Q4 E4 R4 C1".split())
        self.assertEqual(examples[2], "Q1 Q4 E4 R4 B3 E1 R1 P3 C1".split())
        self.assertEqual(examples[3], "Q1 Q3 B4 E3 R3 E1 R1 P4 C1".split())
        self.assertEqual(examples[4], "Q5 Q1 Q6 E6 R6 E5 R5 C2".split()+examples[0][1:])
        self.assertEqual([x.split("|")[1] for x in ref["examples"][4][:3]], ["s", "w", "s"])
        self.assertGreaterEqual(len(ref["trials"]), 40)
        for item in ref["trials"]:
            self.assertTrue(5 <= len(item["layout"]) <= 12)
            self.assertIn(len({code//10 for code in item["layout"]}), (2, 3))
            self.assertGreaterEqual(len(item["steps"]), 20)
        self.assertEqual(oracle.coverage(ref["trials"]),
                         ["BLORST", "CLOS", "CHINQ", "buffered", "busy", "loaded", "release"])
