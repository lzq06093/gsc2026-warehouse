"""Independent negative controls for the intake ledger."""
from copy import deepcopy
import json
import unittest

import reference_cart_scan as ref


class CartScanChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls = [x["reference"] for x in json.loads(ref.FIXTURE.read_bytes())["cases"]]

    def test_fixture(self):
        self.assertEqual(ref.fixture(), ref.FIXTURE.read_bytes())
        self.assertEqual(len(self.controls), 25)
        for case in self.controls:
            ref.audit(case)

    def test_sequence(self):
        d = self.controls[0]
        events = [line.split("|") for line in d["events"]]
        self.assertEqual([int(e[1]) for e in events],
                         [0,10,12,14,16,20,30,36,47,56,76,83,106,136,170,196,1200,1260,1800])
        self.assertEqual(ref.audit(d), {ref.FIRST: 16})
        self.assertEqual(d["jobs"], ["Return|7|O01-001|17|1|2|14|36|47|83|B2|RET"])
        self.assertEqual(d["report"]["orders"][0]["shipped"], 2)
        self.assertEqual(d["report"]["expressCart"]["scanS"], 12)
        self.assertEqual(d["report"]["problems"]["pallets"], 0)
        self.assertEqual(self.controls[1]["report"]["expressCart"]["cycles"], [])
        self.assertEqual(self.controls[5]["report"]["expressCart"]["claims"], ["0|O01","48|O02"])
        self.assertEqual(self.controls[10]["report"]["expressCart"]["cycles"],
                         ["130|O01-P01|1","250|O01-P02|0"])

    def test_clock_boundaries(self):
        for index, ticks in ((3,[12,14]), (4,[12,32,34]), (15,[12,14,16]),
                             (16,[43,66,68]), (17,[12,25,27]), (18,[12])):
            d = self.controls[index-1]
            self.assertEqual([int(line.split("|")[1]) for line in d["events"] if "|Scan|U2|" in line], ticks)
        self.assertEqual(self.controls[2]["requests"][0]["endedS"], 81)
        for case, end in ((7,83), (8,100)):
            d = self.controls[case-1]
            self.assertEqual(d["requests"][0]["stage"], "problem")
            self.assertEqual(d["requests"][0]["endedS"], end)
            self.assertEqual(d["jobs"], self.controls[0]["jobs"])
        self.assertEqual([r["stage"] for r in self.controls[19]["requests"]], ["inbound","problem","inbound"])
        logs = self.controls[6]["events"]
        receipt = {ref.FIRST:("RET",83)}
        self.assertEqual(ref.flow.problem_end(logs,ref.FIRST,16,receipt),83)
        self.assertEqual(ref.flow.problem_end(logs,ref.FIRST,100,receipt),100)
        with self.assertRaisesRegex(ValueError, "problem destination"):
            ref.flow.problem_end(logs,ref.FIRST,100,{ref.FIRST:("Q1-P01",83)})
        with self.assertRaisesRegex(ValueError, "express scan count"):
            ref.flow.problem_end([e for e in logs if not e.endswith("again")],ref.FIRST,100,receipt)

    def test_alarms(self):
        self.assertEqual(ref.audit(self.controls[20]), {ref.FIRST:617})
        self.assertEqual(ref.audit(self.controls[21]), {})
        self.assertEqual(ref.audit(self.controls[22]), {ref.FIRST:16})
        self.assertEqual(self.controls[22]["jobs"][0].split("|")[-2:], ["B1","RET"])
        self.assertEqual(self.controls[23]["jobs"][0].split("|")[7:10], ["76","87","123"])
        self.assertEqual(self.controls[24]["jobs"][0].split("|")[9], "103")

    def test_damaged_events(self):
        wanted = [("Collect|E1|O01-002", "Collect|E1|O01-001", "bad label collected"),
                  ("IN-2|again", "IN-2|unreadable", "express scan count"),
                  ("IN-2|unreadable", "IN-2|mismatch", "express scan reason"),
                  ("|RET|", "|HOLD|", "express problem return"),
                  ("|14|Scan", "|13|Scan", "express arm overlap")]
        for old, new, rule in wanted:
            d = deepcopy(self.controls[0])
            at = next(k for k,v in enumerate(d["events"]) if old in v)
            d["events"][at] = d["events"][at].replace(old,new)
            with self.assertRaisesRegex(ValueError, rule):
                ref.audit(d)

    def test_damaged_ledger(self):
        d = deepcopy(self.controls[0])
        d["report"]["orders"][0].update(problems=0, returned=1)
        with self.assertRaisesRegex(ValueError, "express problem recorded as recall"):
            ref.audit(d)
        d = deepcopy(self.controls[6])
        d["requests"][0]["stage"] = "inbound"
        with self.assertRaisesRegex(ValueError, "express problem recorded as recall"):
            ref.audit(d)
        d = deepcopy(self.controls[3])
        d["report"]["expressCart"]["scanS"] -= 2
        with self.assertRaisesRegex(ValueError, "express scan time"):
            ref.audit(d)

    def test_first_feasible_only(self):
        a = self.controls[10]
        first_trip = next(int(e.split("|")[1]) for e in a["events"] if "|CartBack|" in e)
        bad = [int(e.split("|")[1]) for e in a["events"] if "|Scan|U2|" in e]
        self.assertEqual(bad, [246,248,250])
        self.assertGreater(min(bad), first_trip)
        self.assertFalse(any("|Scan|U2|" in e for e in self.controls[12]["events"]))
        self.assertEqual(self.controls[12]["report"]["problems"]["pallets"], 1)
        self.assertEqual(self.controls[8]["report"]["changes"]["kept"], [ref.FIRST])
        self.assertEqual(self.controls[9]["report"]["changes"]["records"], ["17|O01|drop|O01-001|already"])

    def test_reject_program_corruption(self):
        # A bad label cannot evade the independent outbound assertion.
        from unittest.mock import patch
        def wrong_choose(old):
            def choose(vehicle,*args):
                return old(vehicle,*args[:-1],{})
            return choose
        cls = ref.cart.road.Carrier
        with patch.object(cls,"choose",wrong_choose(cls.choose)):
            with self.assertRaisesRegex(ValueError, "Unverified cargo"):
                ref.run(1, [ref.cart.order(1,"urgent",[10])], [[ref.FIRST,"unreadable"]])
