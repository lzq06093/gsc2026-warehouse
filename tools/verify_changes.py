"""Change controls including events on opposite sides of the load boundary."""
import json
import unittest

import package_t1 as pkg
import reference_changes as edits


class ChangeChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [x["reference"] for x in json.loads(edits.FIXTURE.read_bytes())["cases"]]

    def test_histories(self):
        self.assertEqual(edits.fixture(),edits.FIXTURE.read_bytes())
        first = [r["report"]["changes"]["records"][0].split("|")[-1] for r in self.rows[:16]]
        self.assertEqual(first,["kept"]*6+["returned"]*7+["tooLate","already","kept"])
        self.assertEqual(self.rows[12]["report"]["orders"][0]["shipped"],2)
        self.assertEqual(self.rows[13]["report"]["orders"][0]["shipped"],3)
        self.assertEqual(self.rows[14]["report"]["recalls"]["completed"],1)
        self.assertFalse(self.rows[11]["requests"])

    def test_stock_and_returns(self):
        self.assertTrue(any(x.endswith("|redirected") for x in self.rows[4]["events"]))
        self.assertEqual(self.rows[15]["requests"][0]["stage"],"stored")
        self.assertEqual(self.rows[15]["requests"][0]["endedS"],479)
        self.assertEqual(self.rows[15]["report"]["changes"]["keptCount"],0)
        self.assertEqual(self.rows[16]["report"]["changes"]["keptCount"],3)
        self.assertEqual(self.rows[16]["report"]["orders"][0]["state"],"Cancelled")
        self.assertTrue(any("|CartStay|" in e for e in self.rows[17]["events"]))
        self.assertEqual(self.rows[24]["report"]["changes"]["kept"],["O01-001"])
        self.assertEqual(self.rows[26]["report"]["changes"]["dropped"],["O01-001"])
        self.assertTrue(any(e.endswith("|RET|dropped") for e in self.rows[26]["events"]))

    def test_metadata(self):
        self.assertEqual(self.rows[18]["report"]["priority"]["promotions"],["50|O01|160|-600"])
        self.assertEqual(self.rows[18]["report"]["changes"]["records"][-2:],
                         ["1200|O01|due|10000|tooLate","1800|O01|class|normal|tooLate"])
        self.assertEqual(self.rows[20]["report"]["expressCart"]["collected"],1)
        self.assertNotIn("changes",self.rows[21]["report"])
        self.assertEqual(self.rows[25]["report"]["changes"]["records"][-1],"5|O01|due|800|already")
        self.assertEqual(self.rows[27]["report"]["priority"]["levels"],[2])

    def test_invalid(self):
        spec = {"O01":{"knownS":1,"dueS":1200}}
        ids = {"O01":["O01-001"]}
        for row in (edits.change(0,"cancel",[]),edits.change(2,"class","unknown"),
                    edits.change(2,"due",3.1),edits.change(2,"drop",[2]),edits.change(2,"drop",[]),
                    edits.change(2,"cancel",["x"]),edits.change(2,"due",100,2)):
            with self.assertRaises(ValueError):
                edits.Changes([row],spec,ids)

    def test_scope(self):
        self.assertTrue({"tools/reference_changes.py","tools/verify_changes.py","docs/order_change.md",
                         "docs/review_v71.md","src/+rap/auditChange.m","tests/orderChangeTest.m",
                         "tests/fixtures/order_change.json"}<=set(pkg.FILES))
        self.assertIn("tools/compare_changes.m",pkg.MODEL_TOOLS)
        source = pkg.read_member("src/+rap/auditChange.m").decode()
        self.assertNotRegex(source,r"rap\.(?:apply|decide|open|run|returnContext)")
        self.assertNotIn("W.",source)
