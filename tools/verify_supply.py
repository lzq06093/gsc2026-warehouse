"""Independent deadlines, ordering costs and regression history contracts."""
import copy
import json
import unittest

import package_t1 as pkg
import reference_supply as ref
import reference_supply_small as small
import supply_model as model


class SupplyChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(ref.FIXTURE.read_bytes())["cases"]

    def test_controls(self):
        self.assertEqual(ref.fixture(),ref.FIXTURE.read_bytes())
        self.assertEqual(len(self.rows),20)
        for i in range(0,12,3):
            a,b,c = self.rows[i:i+3]
            self.assertEqual([r["supply"] for r in (a,b,c)],list(model.METHODS))
            self.assertNotIn("bargains",a["reference"])
            self.assertTrue(all(r["reference"]["decks"][0]==a["reference"]["decks"][0] for r in (b,c)))
        for a in self.rows:
            for r in a["reference"].get("bargains",[]):
                fields = r.split("|")
                self.assertLessEqual(int(fields[7]),int(fields[6]))
                self.assertLessEqual(int(fields[4]),3)
                self.assertEqual(int(fields[5]),len(fields[9:]))
                if a["supply"]=="twoway":
                    questions = [x.split(",")[1] for x in fields[9:]]
                    self.assertIn("".join(map(str,range(1,len(fields[8])+1))),questions)
                    self.assertEqual(len(set(questions)),len(questions))

    def test_deadlines(self):
        legal = model.orders(((0,0,0,300,200,150),(0,200,0,300,200,150),(300,0,0,300,200,150)))
        a = [model.charge(800,p,[870,881,870],47) for p in legal]
        self.assertEqual(a,[9347,9347,9457,9457,9347,9347])
        table = self.rows[2]["reference"]["bargains"][0].split("|")
        self.assertEqual([int(q.split(",")[2]) for q in table[9:]],[9437,9643,9653,9461,9627,9631])
        report = self.rows[5]["reference"]["bargains"][0].split("|")
        self.assertEqual(report[4:9],["2","13","9881","9871","1243"])
        self.assertEqual(report[17].split(",")[1],"1234")
        self.assertEqual(report[18].split(",")[:3],["2","1243","9871"])
        self.assertEqual(self.rows[19]["reference"]["bargains"][4].split("|")[6:9],["3236","3226","21"])
        self.assertEqual(self.rows[8]["reference"]["bargains"][0].split("|")[4],"3")

    def test_physics(self):
        bottom = (0,0,0,300,300,120)
        upper = (0,0,120,300,300,120)
        third = (320,0,0,300,300,120)
        self.assertEqual(model.orders((bottom,upper,third)),((0,1,2),(0,2,1),(2,0,1)))
        self.assertTrue(model.stable((third,bottom,upper)))
        with self.assertRaises(ValueError):
            model.stable((upper,third,bottom))
        with self.assertRaises(ValueError):
            model.stable((bottom,(110,0,120,300,300,120)))
        with self.assertRaises(ValueError):
            model.Supply("bad")

    def test_queue(self):
        grid = model.grid
        fleet = tuple((100,grid.HOMES[i]) for i in (1,2,3))
        occupied = {i:(grid.STOPS["K1-OUT"],grid.STOPS["F1-1"],0,int(i==2),1,-1,-1)
                    for i in range(3)}
        data = (0,fleet,tuple(dict.fromkeys(grid.ISLANDS,0).items()),(0,1),(0,1,2),occupied,0)
        saved = copy.deepcopy(data)
        self.assertEqual(model.predict(data,(2,1,0)),([136,153,196],63))
        self.assertEqual(data,saved)
        self.assertEqual(model.estimate(0,(0,1,2),[(28,12,1)]*3),([70,112,154],36))

    def test_small(self):
        self.assertEqual(small.fixture(),small.FIXTURE.read_bytes())
        rows = json.loads(small.FIXTURE.read_bytes())["cases"]
        self.assertEqual([len(r["finish"]) for r in rows],[6,24,60,180])
        self.assertEqual(small.summary(rows)["gaps"][0]["mean"],6.25)

    def test_scope(self):
        self.assertTrue({"tools/supply_model.py","tools/reference_supply.py","tools/reference_supply_small.py",
                         "tools/supply_report.py","tools/verify_supply.py","docs/supply_order.md",
                         "docs/review_v70.md","src/+rap/predictArrivals.m","src/+rap/auditSupply.m",
                         "tests/supplyTest.m","tests/fixtures/supply.json","tests/fixtures/supply_small.json"}
                        <=set(pkg.FILES))
        self.assertTrue({"tools/check_supply.m","tools/compare_supply.m","tools/compare_supply_small.m"}
                        <=set(pkg.MODEL_TOOLS))
        verify = pkg.read_member("src/+rap/auditSupply.m").decode()
        self.assertNotRegex(verify,r"rap\.(?:supplyChoice|supplyRound|supplySnapshot|predictArrivals|decide|apply)")
        self.assertNotIn("W.",verify)
        sample = pkg.read_member("tools/check_supply.m").decode()
        self.assertEqual(sample.count("rap.tuningOrders(50)"),1)
        self.assertNotRegex(sample,r"(?i)gateOrders|loadBedBpp|data[/\\]raw")
