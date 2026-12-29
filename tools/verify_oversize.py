"""Synthetic checks for the separate vehicle, redirections and terminal inventory."""
import unittest

import package_t1 as pkg
import reference_oversize as aisle
import oversize_report as report


class OversizeChecks(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(aisle.fixture(), aisle.FIXTURE.read_bytes())
        a = aisle.simulate([aisle.item(1),aisle.item(2)])
        self.assertEqual(a["items"], [[11,0,0,1260,1800,0],[11,0,0,1320,1800,0]])
        self.assertEqual(a["busyS"],196)
        self.assertEqual([r[0] for r in a["log"] if r[1] == aisle.DROP],[79,177])
        self.assertEqual([aisle.seconds(t) for t in (0,2000,15500)], [0,6,19])
        self.assertTrue(aisle.movable(aisle.item(1)))
        for key in ("lengthMm","widthMm","heightMm","weightKg"):
            x = aisle.item(1)
            x[key] += 1
            self.assertFalse(aisle.movable(x))
        with self.assertRaises(ValueError):
            aisle.simulate([aisle.item(1),aisle.item(1)])

    def test_boundaries(self):
        for t in (0,30,31,36,48,49,79,1200,1259):
            r = aisle.simulate([aisle.item(1,recall=t)])
            self.assertEqual(r["items"][0][0],aisle.RETURNS)
            self.assertFalse(any(row[1] == aisle.LOAD for row in r["log"]))
            self.assertEqual(any(row[1] == aisle.BRAKE for row in r["log"]),30<t<49)
        for t in (1260,1261,1800,1900):
            r = aisle.simulate([aisle.item(1,recall=t)])
            self.assertEqual(r["items"], [[11,0,0,1260,1800,1]])
        self.assertEqual(aisle.simulate([aisle.item(1,recall=36)])["items"][0][4],82)
        self.assertEqual(aisle.simulate([aisle.item(1,recall=49)])["items"][0][4],144)

    def test_integration(self):
        specs = [[300,200,150,3],[900,400,200,5],[300,200,150,251],[300,200,150,32]]
        regular = dict(orders=[dict(orderId="Mix",knownS=0,dueS=5400,boxes=specs)],
                       events=[f"{i}|{i*10}|BoxArrival||Mix-{i:03d}||Mix|HOLD|{why}"
                               for i,why in enumerate(("accepted","size","weight","bigArm"),1)]
                              +["5|50|RecallRequest||Mix-002||||"])
        r = aisle.collect(regular,[])
        self.assertEqual(r["sentAsItem"], ["Mix-002","Mix-003","Mix-004"])
        self.assertEqual(r["items"], [[8,20,0,-1,98,0],[11,30,0,1260,1800,0],[11,50,10,1320,1800,0]])
        self.assertEqual(r["busyS"],292)
        with self.assertRaisesRegex(ValueError, "Duplicate ordinary"):
            aisle.collect(regular,[aisle.item(1,itemId="Mix-002")])

    def test_capacity_and_priority(self):
        run = aisle.simulate([aisle.item(i,0,5000,7000-i) for i in range(1,13)])
        self.assertEqual(run["items"][2][2],30)
        self.assertGreater(max(x[2] for x in run["items"]),5000)
        self.assertEqual(next(row[2] for row in run["log"] if row[1] == aisle.BOOK),9)
        self.assertEqual(sum(x[0]==aisle.SENT for x in run["items"]),12)
        self.assertEqual(len(aisle.generated(1)),0)
        self.assertEqual(len(aisle.generated(21)),20)
        groups = []
        for i in range(1,11):
            g = aisle.generated(i,True)
            self.assertEqual(len(g),30)
            groups.append((g,aisle.simulate(g)))
        self.assertEqual(report.report(groups).count(b"| IT"),300)

    def test_isolation(self):
        m = pkg.load_manifest()["stages"]
        files = {"src/+rap/"+name+".m" for name in ("oversizeMap","oversizeInput","oversizeTravel",
                 "oversizeScene","oversizeSeconds","oversizeCollect","oversizeCase","auditOversize",
                 "drawOversize","runOversize")}
        self.assertTrue(files <= set(m["S1"]["files"]))
        for name in ("S2","S4","S5","S6","S7","S8"):
            self.assertTrue(files.isdisjoint(m[name]["files"]))
        self.assertTrue({"docs/oversize_zone.md","docs/review_v57.md","tools/reference_oversize.py",
                         "tools/oversize_report.py","tools/verify_oversize.py","tests/oversizeTest.m",
                         "tests/fixtures/oversize.json"} <= set(pkg.FILES))
        self.assertIn("tools/compare_oversize.m",pkg.MODEL_TOOLS)
        self.assertNotRegex(pkg.read_member("src/+rap/auditOversize.m").decode(),
                            r"runOversize|oversizeCollect|oversizeTravel|oversizeSeconds|decideWarehouse")
