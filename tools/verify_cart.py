"""Independent checks of a loaded and empty priority vehicle."""
import unittest

import cart_report as pilot
import package_t1 as pkg
import reference_cart as ref

road = ref.road


class CartChecks(unittest.TestCase):
    def test_clearance(self):
        outward,back,far = road.coverage()
        self.assertEqual((outward,back),(15,17))
        self.assertAlmostEqual(far,1741.4074767267998)
        self.assertEqual(road.PARK.bit_count(),len(road.grid.PARK)-8)
        self.assertEqual(len(road.area(road.DOCK)),4)
        self.assertEqual(road.route(road.DOCK,road.OUT,0,{1:[(18,6)]}),None)
        self.assertEqual(road.route(road.OUT,road.DOCK,0,{1:[(16,7)]}),None)
        self.assertEqual(len(road.route(road.DOCK,road.OUT,0,{})),15)
        self.assertEqual(len(road.route(road.OUT,road.DOCK,0,{})),17)
        self.assertNotIn((17,8),road.NEXT[17,9])
        self.assertNotIn((16,9),road.NEXT[16,8])

    def test_clock(self):
        self.assertEqual(ref.fixture(),ref.approved())
        example = ref.controls()[0]["reference"]
        self.assertEqual([int(e.split("|")[1]) for e in example["events"]],
                         [0,10,20,30,30,50,70,100,130,164,190,1200,1260,1800])
        self.assertFalse(example["jobs"])
        self.assertEqual(example["report"]["expressCart"]["scanS"],6)
        self.assertEqual(example["report"]["expressCart"]["cycles"],["70|O01-P01|0"])

    def test_sweep_and_priority(self):
        x = road.Carrier({}, {}, {}, {})
        x.track = [(10,(17,2)),(12,(17,3))]
        observed = [v.bit_count() for v in x.blocks(8,7)]
        self.assertEqual(observed,[4,4,6,6,6,6,4,4])
        self.assertEqual(x.blocks(11,2),x.blocks(8,7)[3:6])
        x.left = 14
        x.mode = "route"
        self.assertFalse(x.force(133))
        self.assertTrue(x.force(134))
        x.escalated = True
        self.assertFalse(x.force(135))

    def test_collection(self):
        rows = [r["reference"] for r in ref.controls()]
        report = [d["report"]["expressCart"] for d in rows]
        self.assertEqual(report[1]["cycles"],["130|O01-P01|1","264|O01-P02|0"])
        self.assertEqual(report[1]["collected"],8)
        self.assertEqual(report[2]["collected"],2)
        self.assertEqual(report[3]["collected"],3)
        self.assertEqual(report[4]["claims"],[])
        self.assertEqual(report[5]["claims"],["0|O02"])
        self.assertEqual(report[6]["cycles"],[])
        self.assertEqual(report[8]["forced"],1)
        self.assertEqual(report[8]["retries"],132)
        self.assertEqual(report[9]["claims"],["0|O01","164|O02"])
        self.assertEqual(rows[10]["requests"][0]["endedS"],268)
        self.assertEqual(rows[11]["requests"][0]["endedS"],117)
        self.assertEqual(rows[13]["report"]["orders"][0]["withHuman"],0)
        self.assertEqual(rows[13]["report"]["orders"][0]["shipped"],2)
        self.assertEqual(rows[13]["report"]["problems"]["mismatch"],1)
        self.assertEqual(report[13]["collected"],2)

    def test_pilot(self):
        source = {i:((255,155,125,3),)*40 for i in range(1,6)}
        data,plan = pilot.schedule(source,1)
        ranges = [(min(b[4] for b in o["boxes"]),max(b[4] for b in o["boxes"])) for o in data["orders"]]
        self.assertEqual(ranges,[(5,200),(205,400),(900,1290),(405,600),(605,800)])
        self.assertEqual(plan["seed"],20270810)
        def summary(shipment):
            return dict(orders=[dict(dueS=1800,shippedS=k*1800,state="Shipped",held=0) for k in shipment])
        d = pilot.delays(summary([1,1,2,3,5]),summary([2,1,1,3,4]))
        self.assertEqual(d["delayS"],[1800,0,-1800,0,-1800])
        self.assertEqual((d["othersLater"],d["othersEarlier"],d["urgentSavedS"]),(1,1,1800))

    def test_evidence_scope(self):
        self.assertTrue({"tools/cart_report.py","tools/reference_cart.py","tools/express_route.py",
                         "tools/verify_cart.py","docs/express_cart.md","docs/review_v67.md",
                         "tests/expressCartTest.m","tests/fixtures/express_cart.json"}<=set(pkg.FILES))
        self.assertTrue({"tools/check_cart.m","tools/compare_cart.m"}<=set(pkg.MODEL_TOOLS))
        control = pkg.read_member("tools/check_cart.m").decode()
        self.assertIn("rap.tuningOrders(50)",control)
        self.assertNotIn("gateOrders",control)
        for part in ("auditCart","auditCartTraffic"):
            code = pkg.read_member("src/+rap/"+part+".m").decode()
            self.assertNotRegex(code,r"rap\.(?:cart|planRoute|islandDispatch|applyWarehouse|decideWarehouse)")
            self.assertNotIn("W.",code)
