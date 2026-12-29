"""Recovery contract, directed cuts, hand checks and packaged evidence."""
import json
import math
from types import SimpleNamespace
import unittest

import package_t1 as pkg
import reference_faults as f


class FaultChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [r["reference"] for r in json.loads(f.FIXTURE.read_bytes())["cases"]]
        cls.stats = [r["report"].get("faults") for r in cls.rows]

    def test_histories(self):
        self.assertEqual(f.fixture(),f.FIXTURE.read_bytes())
        self.assertEqual(len(self.rows),29)
        self.assertIsNone(self.stats[14])
        self.assertEqual(self.stats[25]["reassignments"],["29|R1|O01-001|Supply|F1-1"])
        self.assertEqual(self.rows[25]["jobs"],["Supply|2|O01-001|6|1|3|14|29|42|66|B1|F1-1"])
        self.assertEqual(self.stats[0]["reassignments"],["29|R1|O01-001|Store|K1-IN"])
        self.assertEqual(self.stats[4]["handling"],["725|K1|O01-001|K1-OUT"])
        self.assertEqual(self.stats[9]["calls"]["intake"],0)
        self.assertEqual(self.stats[2]["calls"]["intake"],0)
        self.assertEqual(self.stats[3]["handling"],["615|U1|O01-001|IN-2"])
        self.assertEqual(self.stats[6]["calls"]["outbound"],0)
        self.assertEqual(self.stats[5]["calls"]["outbound"],1)
        self.assertEqual(self.rows[26]["jobs"][-1],"Supply|1|O01-002|4|14|9|14|745|770|783|F1-2|F2-1")
        self.assertEqual(self.rows[26]["report"]["heavyZone"]["admissions"],["38|1|O01-P01","745|2|O01-P02"])
        self.assertEqual(self.stats[26]["restart"],["145|A1|O01-002|600"])

    def test_staff(self):
        self.assertEqual(self.stats[1]["handling"],["641|R1|O01-001|HOLD"])
        self.assertEqual(self.stats[13]["retired"],["R1"])
        self.assertEqual(self.stats[8]["retired"],["E1"])
        self.assertEqual(self.stats[8]["manualMoves"],3)
        self.assertEqual(self.stats[15]["held"],["O01-001"])
        self.assertEqual(self.stats[16]["manualMoves"],3)
        self.assertEqual(self.rows[17]["requests"][0]["state"],"HandedToHuman")
        self.assertEqual(self.rows[18]["requests"][0]["state"],"Completed")
        self.assertEqual(self.stats[20]["restart"],["41|R1|O01-001|405"])
        self.assertEqual(self.stats[24]["held"],["O02-002"])
        self.assertEqual(self.stats[27]["calls"]["rack"],1)
        self.assertEqual(self.stats[27]["manualMoves"],0)
        self.assertEqual(self.rows[28]["report"]["orders"][1]["shipped"],1)
        self.assertEqual(self.stats[28]["retired"],["E1"])

    def test_inputs(self):
        def check(*rows,stops=(),zone=None):
            return f.faults.Failures(dict(robots=7,stops=stops,outages=rows),zone,False)
        for name in ("R0","E1","U3","K9","A4"):
            with self.assertRaises(ValueError):
                check(f.fail(name,0,1))
        for at,d in ((-1,10),(10,0),(0,-1),(1,0.5),(0,True)):
            with self.assertRaises(ValueError):
                check(f.fail("R1",at,d))
        with self.assertRaises(ValueError):
            check(f.fail("R1",0,1),stops=[[1,8,20]])
        with self.assertRaises(ValueError):
            check(f.fail("R1",9,21),f.fail("R1",29,30))
        check(f.fail("R1",9,21),f.fail("R1",30,30))
        for line,n in (("R",7),("U",2),("A",3)):
            with self.assertRaisesRegex(ValueError,"Whole group"):
                check(*(f.fail(line+str(k),1,math.inf) for k in range(1,n+1)))
        with self.assertRaisesRegex(ValueError,"Whole group"):
            check(*(f.fail(f"R{k}",10,601) for k in range(1,8)))
        for name in ("U2","K8","A3"):
            with self.assertRaisesRegex(ValueError,"Heavy"):
                check(f.fail(name,2,math.inf),zone=SimpleNamespace(orders=[1]))

    def test_connectivity(self):
        for p in (*f.faults.sim.HOMES.values(),*f.faults.sim.STOPS.values()):
            with self.assertRaisesRegex(ValueError,"Protected"):
                f.faults.validate({p},False)
        f.faults.validate({(16,7)},False)
        with self.assertRaisesRegex(ValueError,"carrier"):
            f.faults.validate({(16,7)},True)
        args = dict(robots=7,stops=[],closures=[f.close(5,10,(5,4)),f.close(15,10,(6,5))])
        f.faults.Failures(args,None,False)
        args["closures"][1]["startS"] -= 1
        with self.assertRaisesRegex(ValueError,"Disconnected"):
            f.faults.Failures(args,None,False)

    def test_approach(self):
        grid = f.faults.sim
        self.assertEqual(len(grid.CELLS),176)
        for place in grid.CELLS:
            machine,path = f.faults.approach(place)
            self.assertEqual(path[0],grid.HOMES[machine])
            self.assertEqual(path[-1],place)
            self.assertTrue(all(a in grid.NEAR[b] for a,b in zip(path,path[1:])))
            self.assertFalse(set(path[1:]) & set(grid.HOMES.values()))

    def test_scope(self):
        self.assertTrue({"tools/reference_faults.py","tools/verify_faults.py","tools/fault_model.py",
                         "docs/faults.md","docs/review_v51.md","src/+rap/auditFaults.m",
                         "tests/faultTest.m","tests/fixtures/faults.json"}<=set(pkg.FILES))
        self.assertIn("tools/compare_faults.m",pkg.MODEL_TOOLS)
        for name in ("auditFaults","auditFaultTime","auditDeckGeometry"):
            raw = pkg.read_member("src/+rap/"+name+".m").decode()
            self.assertNotRegex(raw,r"rap\.(?:apply|decide|open|run|faultEvent|planRoute|offline)")
            self.assertNotIn("W.",raw)
