"""Reconstruct the synthetic scan controls without trusting any output column."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest

import package_t1 as pkg
import reference_two_arms as ref
import verify_traffic


def compare(case):
    expected = ref.simulate({k: case[k] for k in ref.INPUTS})
    for key in ("events", "jobs", "tracks", "decks", "requests", "arm", "problems", "report"):
        if expected[key] != case[key]:
            raise ValueError(f"Invalid {key} in {case['name']}")


class TwoArmChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = [json.loads(p.read_bytes()) for p in ref.FIXTURES]
        cls.cases = {c["name"]: c for group in cls.saved[:2] for c in group["cases"]}

    def test_two_arm_fixtures(self):
        for file, source in zip(ref.FIXTURES, ref.inputs(), strict=True):
            raw = ref.encode(ref.process(source))
            self.assertLessEqual(len(raw), 128*1024)
            self.assertEqual(hashlib.sha256(raw).digest(), hashlib.sha256(file.read_bytes()).digest())
        self.assertEqual(len(self.cases), 27)
        self.assertEqual(len(self.saved[0]["splits"]), 7)
        self.assertEqual(sum(len(c["events"]) for c in self.cases.values()), 1638)
        self.assertEqual(sum(len(c["jobs"]) for c in self.cases.values()), 266)
        self.assertEqual(len(self.saved[2]["cases"]), 5)
        self.assertEqual(sum(len(c["events"]) for c in self.saved[2]["cases"]), 1140)

    def test_grid_and_inventory(self):
        for case in self.cases.values():
            with self.subTest(name=case["name"]):
                paths = [verify_traffic.decode(ref.traffic.HOMES[j], moves)
                         for j, moves in enumerate(case["tracks"], 1)]
                verify_traffic.check_grid(paths)
                report = case["report"]
                self.assertTrue(all(len(p)==report["endS"]+1 for p in paths))
                self.assertEqual(len(report["arms"]), ref.ARM_COUNT)
                self.assertEqual(sum(a["setAside"] for a in report["arms"]), len(case["problems"]))
                self.assertEqual(report["recalls"]["earlyRuns"], 0)
                self.assertFalse(any(q[-1] for q in case["requests"]))
                for o in report["orders"]:
                    self.assertEqual(o["boxes"], o["held"]+o["returned"]+o["problems"]+o["withHuman"]+o["shipped"])

    def test_scan_and_load_boundaries(self):
        self.assertEqual(self.cases["same-truck-just-missed"]["report"]["recalls"]["boarded"], 0)
        self.assertEqual(self.cases["same-truck-caught"]["report"]["recalls"]["boarded"], 1)
        self.assertEqual(self.cases["two-new-pallets"]["report"]["recalls"]["splitPallets"], 2)
        data = deepcopy(self.cases["single-box-unreadable"])
        req = data["problems"][0][0]
        # A request at scan completion cannot preempt that completion.
        last = max(int(s.split("|")[1]) for s in data["events"] if "|Scan|" in s and req in s)
        data["recalls"] = [[req, last]]
        answer = ref.simulate(data)
        self.assertEqual(answer["requests"][0][2:4], ["problem", "Completed"])
        self.assertEqual(answer["problems"][0][1], "unreadable")
        data["recalls"] = [[req, last-1]]
        self.assertEqual(ref.simulate(data)["problems"][0][1], "recall")

    def test_reject_wrong_evidence(self):
        for key in ("events", "jobs", "tracks", "decks", "requests", "arm", "problems", "report"):
            case = deepcopy(self.cases["problem-pallet-full-while-taking-out"])
            if key == "arm":
                case[key][0]["station"] = 0
            elif key == "report":
                case[key]["arms"][0]["busyS"] += 1
            else:
                case[key].pop()
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                compare(case)

    def test_reject_wrong_input(self):
        for key, value in (("timeS", -1), ("want", []), ("palletId", "unknown")):
            data = deepcopy(self.cases["single-box-asked-at-the-dock"])
            data["arm"][0][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "No reply"):
                ref.simulate(data)
        data = deepcopy(self.cases["single-box-unreadable"])
        label = data["labels"][0]
        for labels in ([label, label], [["unknown", "unreadable"]], [[label[0], "other"]]):
            data["labels"] = labels
            with self.assertRaisesRegex(ValueError, "WarehouseInput"):
                ref.simulate(data)

    def test_external_input(self):
        data = ref.inputs()[0]
        answer = self.saved[0]
        with tempfile.TemporaryDirectory(dir=pkg.ROOT/"out") as d:
            a, b = Path(d)/"a.json", Path(d)/"b.json"
            for sample, expected in ((data, answer), (data["cases"][0], answer["cases"][0]),
                                     (data["cases"][:3], answer["cases"][:3])):
                a.write_bytes(ref.encode(sample))
                ref.main(["--input", str(a), "--output", str(b)])
                self.assertEqual(json.loads(b.read_bytes()), expected)

    def test_two_arm_scope(self):
        m = pkg.load_manifest()
        self.assertEqual(m["framework"]["version"], "fb74aeca1d133477c")
        code = {"src/+rap/"+s+".m" for s in ("auditTwoArms", "beginTake", "bookArm", "decideArms",
                "removePlanned", "reserveProblem", "splitPallet")} | {"tests/twoArmTest.m"}
        bound = code | {"tests/fixtures/"+p.name for p in ref.FIXTURES}
        self.assertTrue(bound <= set(m["stages"]["S1"]["files"]))
        for name, stage in m["stages"].items():
            if name not in ("S1", "S9", "S10", "S14", "S15", "S16", "S17", "S18"):
                self.assertTrue(bound.isdisjoint(stage["files"]))
        self.assertTrue(bound | {"docs/two_arms.md", "docs/review_v53.md", "tools/reference_two_arms.py",
                                 "tools/verify_two_arms.py"} <= set(pkg.FILES))
        for path in code | {"tools/reference_two_arms.py"}:
            self.assertNotRegex(pkg.read_member(path).decode(),
                                r"(?i)data[/\\]raw|loadBedBpp|Simulink|\b(?:rand\w*|rng|sim)\s*\(")
        replay = pkg.read_member("src/+rap/auditTwoArms.m").decode()
        self.assertEqual(set(re.findall(r"\bW\.(\w+)", replay)), {"log", "jobs", "deckLog", "armCalls", "problems"})
        self.assertNotRegex(replay, "applyWarehouse|decideWarehouse|refitPallet|splitPallet|removePlanned")
