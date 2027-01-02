"""Synthetic warehouse regressions and scope checks for P3."""
from copy import deepcopy
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

import package_t1 as pkg
import reference_warehouse as ref


class WarehouseChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads(ref.FIXTURE.read_bytes())["cases"]

    def test_warehouse_grid(self):
        self.assertEqual((len(ref.AISLES), len(ref.RACKS)), (228, 320))
        self.assertEqual(len(ref.distances((11, 14))), 228)
        self.assertEqual(ref.BLOCKS, [3, 2, 4, 1, 5])
        self.assertEqual(ref.SLOTS[:5], ["S11-11-2", "S11-11-3", "S11-11-4", "S11-11-1", "S08-11-2"])
        self.assertEqual(ref.distances((6, 1))[10, 11], 14)
        self.assertEqual(ref.distances((2, 8))[5, 8], 11)
        self.assertFalse(any((c, r) in ref.AISLES for c in ref.COLUMNS for r in range(4, 12)))
        self.assertTrue(set(ref.STOPS.values()) <= ref.AISLES)

    def test_warehouse_examples(self):
        self.assertEqual(ref.FIXTURE.read_bytes(), ref.expected_bytes())
        expected = [("small", 34, 8, 1800), ("rejected", 68, 17, 1800),
                    ("shelves", 204, 56, 3600), ("busy", 733, 234, 3600)]
        self.assertEqual([(c["name"], len(c["events"]), len(c["jobs"]), c["report"]["endS"])
                          for c in self.cases], expected)
        self.assertEqual(self.cases[0]["jobs"][0],
                         ["Store", 1, "K1A-001", [6, 1], [10, 11], 10, 30, 52, "IN-1", "S11-11-2"])
        self.assertIsNone(self.cases[1]["report"]["orders"][2]["lateS"])
        self.assertEqual(self.cases[2]["report"]["directSupply"], 24)
        for case in self.cases:
            ref.check_log(case)

    def test_log_edits(self):
        for i, value in ((1, 29), (3, "R2"), (4, "K1A-002"), (7, "R2"), (8, "closed")):
            broken = deepcopy(self.cases[0])
            pick = next(row for row in broken["events"] if row[0] == 9)
            self.assertNotEqual(pick[i], value)
            pick[i] = value
            with self.subTest(field=i), self.assertRaisesRegex(ValueError, "log differs"):
                ref.check_log(broken)

    def test_prescribed_sequence(self):
        case = deepcopy(self.cases[0])
        seq = case["pallets"][0]["boxes"]
        seq.reverse()
        case.pop("events")
        with patch.object(ref.packing, "place_order", side_effect=AssertionError("unexpected packing")):
            fresh = ref.process(case)
            ref.check_log(fresh)
            self.assertEqual([row[4] for row in fresh["events"] if row[2] == "Place"],
                             [f"K1A-{i:03}" for i in seq])
            seq.pop()
            with self.assertRaisesRegex(ValueError, "cover"):
                ref.process(case)

    def test_warehouse_exchange(self):
        with tempfile.TemporaryDirectory(dir=pkg.ROOT) as tmp:
            a, b = Path(tmp)/"input.json", Path(tmp)/"output.json"
            items = list(ref.inputs())
            for data, target in ((items[0], self.cases[0]), (items, self.cases),
                                 ({"cases": self.cases}, {"schema": "warehouse-cases/1", "cases": self.cases})):
                a.write_text(json.dumps(data), encoding="utf-8")
                ref.main(["--input", str(a), "--output", str(b)])
                self.assertEqual(json.loads(b.read_text(encoding="utf-8")), target)

    def test_warehouse_truck_capacity(self):
        def decks(n):
            return dict(name="capacity", robots=5, slotCount=0,
                        orders=[dict(orderId="A", knownS=0, dueS=0, boxes=[[600, 400, 200, 6, 0]]*n)],
                        pallets=[dict(palletId=f"A-P{i:02}", boxes=[i]) for i in range(1, n+1)])
        rows = ref.simulate(decks(10))["events"]
        self.assertEqual([row[1:3] for row in rows[-2:]], [[1800, "Load"], [1800, "Depart"]])
        with self.assertRaisesRegex(ValueError, "TruckCapacity"):
            ref.simulate(decks(11))

    def test_warehouse_boundaries(self):
        self.assertEqual(ref.reason([800, 580, 1300, 1]), "")
        self.assertEqual(ref.reason([580, 800, 1300, 1]), "")
        self.assertEqual([ref.reason([x, 580, z, kg]) for x, z, kg in
                          [(801, 0, 251), (801, 1300, 251), (800, 1300, 251), (800, 1300, 250)]],
                         list(ref.REASONS))
        for field, value in (("robots", 0), ("slotCount", 321)):
            with self.assertRaisesRegex(ValueError, "WarehouseInput"):
                ref.simulate(dict(self.cases[0], **{field: value}))

    def test_warehouse_scope(self):
        m = pkg.load_manifest()
        stable = dict(S2="c9c8fe0401de9e053", S4="c5e9d1b5c89c3b5f4", S5="ce242df384a857d65",
                      S6="c16c8e1c655ad2e38", S7="c1709230b687edfeb", S8="c2308e3ed440ffaa8")
        self.assertEqual(m["framework"]["version"], "fb74aeca1d133477c")
        self.assertEqual(list(m["stages"]), ["S1", *stable, "S9", "S10", "S11", "S12", "S13", "S14", "S15", "S16", "S17", "S18", "S19"])
        names = ("warehouseMap", "inboundSchedule", "warehousePlan", "warehouseEvent", "inspectBox",
                 "openWarehouse", "chooseSlot", "applyWarehouse", "decideWarehouse", "runWarehouse",
                 "warehouseReport", "validateWarehouse", "auditWarehouse")
        matlab = {"src/+rap/"+n+".m" for n in names} | {"tests/warehouseTest.m"}
        bound = matlab | {"tests/fixtures/warehouse_expected.json"}
        self.assertTrue(bound <= set(m["stages"]["S1"]["files"]))
        for key, version in stable.items():
            self.assertEqual(m["stages"][key]["computeVersion"], version)
            self.assertTrue(bound.isdisjoint(m["stages"][key]["files"]))
        self.assertTrue(bound | {"docs/warehouse_flow.md", "docs/review_v71.md", "tools/verify_warehouse.py",
                                 "tools/reference_warehouse.py"} <= set(pkg.FILES))
        for name in matlab | {"tools/reference_warehouse.py"}:
            code = pkg.read_member(name).decode()
            self.assertNotRegex(code, r"(?i)data[/\\]raw|bed-bpp|loadBedBpp|Simulink|\b(?:rand\w*|rng|sim)\s*\(")
        replay = pkg.read_member("src/+rap/auditWarehouse.m").decode()
        self.assertEqual(set(re.findall(r"\bW\.(\w+)", replay)), {"plans", "log"})
        self.assertNotRegex(replay, r"applyWarehouse|decideWarehouse|chooseSlot")
        from verify_recall import boundary_code
        with self.assertRaises(AssertionError):
            boundary_code("src/+rap/applyWarehouse.m", 'system("invalid")')
