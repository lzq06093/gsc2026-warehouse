"""S17 checks on artificial orders and damaged logs. No gate access is needed."""
import copy
import inspect
import math
from unittest.mock import patch
import unittest

import package_t1 as pkg
import run_local as local
import reference_execution as e
import warehouse_model_report as report


class ExecutionChecks(unittest.TestCase):
    def test_roster_and_scope(self):
        self.assertEqual(local.JUDGES["S17"],local.judge_s17)
        spec = pkg.load_manifest()["stages"]["S17"]
        self.assertFalse(pkg.dependency_errors("S17",spec))
        self.assertTrue({"src/+rap/"+f+".m" for f in ("warehouseInput","executionOrder","executionProgram",
                         "warehouseLoop","warehousePermit","vehicleTiming","vehicleStep","stationStep",
                         "buildWarehouseModel","simWarehouse","vehicleClearance","auditExecutionOrder",
                         "auditWarehouseRun")}<=set(spec["files"]))
        self.assertTrue(set(spec["files"]).isdisjoint({"src/+rap/"+f+".m" for f in (
            "loadBedBpp","splitOrders","gateOrders","tuningOrders","pilotOrder","finalOrders","stageS9")}))
        self.assertTrue({"tests/warehouseSmokeTest.m","tests/executionOrderTest.m","docs/warehouse_flow.svg",
            "docs/warehouse_model.md","tools/reference_execution.py","tools/warehouse_model_report.py",
            "tools/film_execution.m","tools/compare_execution.m","tests/fixtures/warehouse_timing.json"}<=set(pkg.FILES))
        self.assertIn("tools/film_execution.m",pkg.MODEL_TOOLS)
        self.assertIn("tools/compare_execution.m",pkg.MODEL_TOOLS)
        self.assertEqual(e.GATES,(2,5,17))
        if report.RELEASE==pkg.RELEASE:
            self.assertEqual(report.STAMP,spec["computeVersion"])
        self.assertNotIn("simWarehouse",pkg.read_member("tests/executionOrderTest.m").decode())
        for file in ("auditExecutionOrder","auditWarehouseRun","vehicleClearance"):
            self.assertNotRegex(pkg.read_member("src/+rap/"+file+".m").decode(),
                                r"rap\.(?:runWarehouse|warehouseLoop|vehicleStep|warehousePermit|executionOrder|decideWarehouse)\(")
        with patch.object(e,"saved") as read:
            self.assertFalse(local.judge_s17({},pkg.RELEASE,{})["local_dev_check"])
            read.assert_not_called()

    def test_source_tree_and_flat_receipts(self):
        import io
        from zipfile import ZipFile
        def sample(name):
            raw = io.BytesIO()
            with ZipFile(raw,"w") as z:
                z.writestr(name,"synthetic")
            return ZipFile(raw)
        path = "src/+rap/buildWarehouseModel.m"
        with sample(path) as z:
            self.assertEqual(report.source_names(z),[path])
            with self.assertRaisesRegex(ValueError,"member"):
                report.members(z)
        for unsafe in ("../a","/a","a/./b","a/../b","C:/tmp/a","a//b","x\\y"):
            # ZipFile.writestr normalizes separators on Windows. Inject the raw name at the reader.
            with sample("legal") as z,patch.object(z,"namelist",return_value=[unsafe]):
                with self.assertRaisesRegex(ValueError,"code member"):
                    report.source_names(z)

    def test_synthetic(self):
        self.assertEqual(e.fixture(),e.FIXTURE.read_bytes())
        self.assertEqual([len(e.synthetic(i)["ids"]) for i in range(1,5)],[1,5,12,24])
        self.assertEqual(len(e.ARMS),13)
        self.assertIn("rap.warehousePermit",pkg.read_member("src/+rap/buildWarehouseModel.m").decode())
        self.assertIn("FixedStepDiscrete",pkg.read_member("src/+rap/buildWarehouseModel.m").decode())
        self.assertNotIn("read_result",inspect.getsource(e.synthetic))
        with self.assertRaisesRegex(ValueError,"Synthetic"):
            e.synthetic(5)

    def test_dag(self):
        d = e.synthetic(2)
        q,links = e.graph(d)
        all_rules = set(t for _,_,t in links)
        self.assertEqual(all_rules,set(range(1,8)))
        src,dst,_ = links[0]
        with self.assertRaisesRegex(ValueError,"cycle"):
            e.check_dag(q,[*links,(dst,src,1)])
        for rule in all_rules:
            missing = next(v for v in links if v[-1]==rule)
            self.assertNotEqual(e.digest(links),e.digest([k for k in links if k!=missing]))
        unplanned = copy.deepcopy(d)
        unplanned["where"][0]="HOLD"
        with self.assertRaisesRegex(ValueError,"destinations"):
            e.terminal(unplanned)
        unplanned = copy.deepcopy(d)
        unplanned["decks"][0]=unplanned["decks"][0].rsplit("|",1)[0]
        with self.assertRaisesRegex(ValueError,"membership"):
            e.terminal(unplanned)

    def test_ungranted_cell(self):
        # The second drive must wait for actor two to leave the target.
        rows = [[1,1,0,1,8,2,1,0],[1,1,1,2,9,2,0,0],[2,3,0,20,9,1,0,0]]
        good = e.execute(rows,[(1,2,1),(3,2,2)],False)
        bad = e.execute(rows,[(1,2,1)],False)
        self.assertEqual(good[1][2],good[2][3])
        self.assertLess(bad[1][2],bad[2][3])
        joint = e.execute([[1,1,0,1,8,2,1,0],[1,1,1,2,8,3,1,0]],[(1,2,1)],False)
        self.assertEqual(joint,[(1,2,0,84)]*2)
        straight = [[1,1,0,1,8,2,1,0],[1,1,1,2,8,3,1,0],[2,3,0,20,8,3,0,0]]
        split = e.execute(straight,[(1,2,1),(3,2,2)],False)
        self.assertEqual(split[:2],[(1,1,0,65),(2,2,400,465)])

    def test_speed_and_turn(self):
        self.assertEqual(len(e.profile(1,0)),65)
        self.assertEqual(len(e.profile(2,0)),84)
        self.assertEqual(e.profile(2,0)[19],.1953125)
        self.assertGreater(len(e.profile(4,1200)),len(e.profile(4,0)))
        self.assertEqual(e.offsets(20274801.),e.offsets(20274801))
        self.assertLessEqual(max(math.hypot(x,y) for x,y in e.offsets(20274801)),.01)
        with self.assertRaisesRegex(ValueError,"Integral"):
            e.offsets(20274801.5)
        seq = [[1,2,0,0,8,1,1,0],[2,2,0,0,9,1,1,0]]
        self.assertEqual(e.execute(seq,[],False),[(1,1,0,40),(2,2,40,80)])
        self.assertEqual(e.execute([[8,7,10,28,0,0,0,1]],[],True)[0][-1],668)

    def test_rotating_rectangles(self):
        self.assertAlmostEqual(e.gap(0,0,0,1,0,0),.2)
        self.assertAlmostEqual(e.gap(0,0,0,.78,0,math.pi/2),.09)
        self.assertAlmostEqual(e.gap(0,0,0,1,1,0),math.hypot(.2,.42))
        self.assertEqual(e.gap(0,0,.3,.1,0,-.1),0)
        self.assertAlmostEqual(e.gap(0,0,0,1,0,math.pi/4),.6-.69/math.sqrt(2))
        self.assertAlmostEqual(e.polygon_gap(e.corners(0,0,0),e.corners(1,0,0)),.2)
        self.assertEqual(e.polygon_gap(e.corners(0,0,0),e.corners(.79,0,0)),0)
