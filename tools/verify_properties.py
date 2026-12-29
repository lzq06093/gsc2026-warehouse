"""Adversarial controls for the five paired warehouse comparisons."""
from copy import deepcopy
from hashlib import sha256
import unittest
from unittest.mock import patch

import reference_properties as ref


def captured(pair):
    rec = dict(index=pair["index"], digest=sha256(ref.wire(pair)).hexdigest(),
               facts=pair["facts"][:], checked=True, reserved=False)
    for name in ("original", "variant"):
        r = pair[name]
        rec[name] = dict(events=r["events"][:], jobs=ref.job_lines(r), tracks=r["tracks"][:])
    return rec


class PropertyChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = ref.read(ref.FIX.read_bytes())

    def test_control_binding(self):
        self.assertEqual(ref.FIX.read_bytes(), ref.wire(ref.controls())+b"\n")
        self.assertEqual([r["kind"] for r in self.data["panel"]], list(ref.KINDS))
        for bad in (False, -1, 0, 0.5, 1001):
            with self.assertRaisesRegex(ValueError, "Case index"):
                ref.incident(bad)

    def test_seed_groups(self):
        expected = ref.read(ref.FIX.with_name("property_totals.json").read_bytes())
        self.assertEqual(list(expected), list(ref.KINDS))
        self.assertEqual([r["cases"] for r in expected.values()], [200]*5)
        self.assertEqual([r["literal"] for r in expected.values()], [200, 0, 200, 200, 200])
        self.assertEqual([r["predicted"] for r in expected.values()], [200]*5)
        self.assertEqual(expected["clock"]["newEvents"]-expected["clock"]["oldEvents"], 2*(67+2*67+3*66))
        self.assertEqual([ref.incident(i)[2]["slotCount"] for i in (3, 8)], [8, 439])
        self.assertEqual([ref.incident(i)[1] for i in (2, 7, 12)], [1800, 3600, 5400])
        with self.assertRaisesRegex(ValueError, "Panel index"):
            ref.table([ref.pair(1), ref.pair(1)])
        with self.assertRaisesRegex(ValueError, "Panel coverage"):
            ref.table([ref.pair(1)])

    def test_name_cycle(self):
        r = self.data["panel"][0]
        a, b = r["original"], r["variant"]
        mapping = ref.names(a)
        self.assertEqual(set(mapping), set(mapping.values()))
        self.assertTrue(all(x != y for x, y in mapping.items()))
        self.assertEqual(b["recalls"][0][0], mapping[a["recalls"][0][0]])
        for field in ("pallets", "orders", "recalls"):
            wrong = deepcopy(b)
            wrong[field] = a[field]
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "Input change"):
                ref.summarize("rename", 1, a, wrong)
        wrong = deepcopy(b)
        wrong["jobs"][0][2] = a["jobs"][0][2]
        with self.assertRaisesRegex(ValueError, "rename mismatch in jobs"):
            ref.summarize("rename", 1, a, wrong)

    def test_truck_and_serials(self):
        d = self.data["examples"][0]
        a, b = d["original"], d["variant"]
        self.assertEqual(b["events"][0:3],
                         ["3|1200|TruckReady||||||", "4|1800|Depart||||||", "1|1801|OrderArrival||||C1||"])
        self.assertEqual(b["events"][-3], "5|3000|TruckReady||||||")
        self.assertEqual(b["tracks"][0].split(".")[0], "1828")
        self.assertNotEqual(ref.shift(a, 1800, anchored=False), ref.evidence(b))
        self.assertEqual(ref.shift(a, 1800, anchored=True), ref.evidence(b))
        with self.assertRaisesRegex(ValueError, "Shift period"):
            ref.changed("clock", 1799, a)
        for token in ("5|1200|TruckReady||||||", "3|1201|TruckReady||||||"):
            wrong = deepcopy(b)
            wrong["events"][0] = token
            with self.assertRaisesRegex(ValueError, "clock mismatch in events"):
                ref.summarize("clock", 1800, a, wrong)

    def test_delayed_release(self):
        d = self.data["lateShift"]
        self.assertEqual(d["original"]["report"]["endS"], 3600)
        self.assertEqual(d["variant"]["report"]["endS"], 9000)
        self.assertEqual(d["facts"][8:10], [2000, 2000])
        altered = deepcopy(d["variant"])
        del altered["events"][2:4]
        with self.assertRaisesRegex(ValueError, "clock mismatch in events"):
            ref.summarize("clock", d["value"], d["original"], altered)

    def test_extra_address(self):
        twin = self.data["examples"][3]["original"]
        with self.assertRaisesRegex(ValueError, "Extra slot used"):
            ref.summarize("spare", 1, twin, self.data["active"])
        a = self.data["examples"][2]
        x = deepcopy(a["variant"])
        x["slotCount"] += 1
        with self.assertRaisesRegex(ValueError, "Input change"):
            ref.summarize("spare", 1, a["original"], x)

    def test_due_and_labels(self):
        direct = self.data["examples"][1]
        x = deepcopy(direct["variant"])
        x["report"]["orders"][0]["lateS"] = -150
        with self.assertRaisesRegex(ValueError, "due mismatch in report"):
            ref.summarize("due", 350, direct["original"], x)
        labels = self.data["panel"][-1]
        x = deepcopy(labels["variant"])
        x["labels"][0][1] = "mismatch"
        with self.assertRaisesRegex(ValueError, "Input change"):
            ref.summarize("labels", 1, labels["original"], x)
        x = deepcopy(labels["variant"])
        x["problems"][0][2] += 1
        with self.assertRaisesRegex(ValueError, "labels mismatch in problems"):
            ref.summarize("labels", 1, labels["original"], x)

    def test_no_scheduler_in_replay(self):
        with patch.object(ref.model, "simulate", side_effect=AssertionError("unexpected simulation")):
            for r in self.data["panel"]:
                self.assertGreater(ref.check_result(captured(r), r), 1)
        d = self.data["panel"][1]
        for name in ("original", "variant"):
            for field in ("events", "jobs", "tracks"):
                value = captured(d)
                value[name][field][0] += "x"
                with self.subTest(side=name, key=field), self.assertRaisesRegex(ValueError, "Actual "+field):
                    ref.check_result(value, d)

    def test_missing_receipt_or_reservation(self):
        d = self.data["panel"][2]
        for name, bad, pattern in (("index", 9, "Run identity"), ("digest", "00", "Run identity"),
                                   ("facts", [], "MATLAB comparison"), ("checked", False, "Missing audit"),
                                   ("reserved", True, "New slot reservation")):
            r = captured(d)
            r[name] = bad
            with self.subTest(key=name), self.assertRaisesRegex(ValueError, pattern):
                ref.check_result(r, d)
        x = captured(d)
        del x["reserved"]
        with self.assertRaisesRegex(ValueError, "Receipt fields"):
            ref.check_result(x, d)

    def test_clock_fields_and_stop_length(self):
        for i, field, col in ((12, "requests", 4), (22, "problems", 2), (22, "decks", 0),
                              (12, "jobs", 6), (17, "tracks", None)):
            d = ref.pair(i)
            x = deepcopy(d["variant"])
            if col is None:
                x[field][0] = d["original"][field][0]
            else:
                x[field][0][col] -= 1
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "clock mismatch in "+field):
                ref.summarize("clock", d["value"], d["original"], x)
        r = self.data["panel"][1]
        t, u = (r[key]["stops"][0] for key in ("original", "variant"))
        self.assertEqual(u, [t[0], t[1]+r["value"], t[2]])
