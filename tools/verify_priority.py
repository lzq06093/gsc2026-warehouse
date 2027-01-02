"""Control fixtures and hand calculations for service levels."""
import json
import unittest

import package_t1 as pkg
import reference_priority as p
import priority_report as report


def demo(t, items=1):
    q = ["T"]
    policy = p.Ranking({"T":{"class":"timed","dueS":1800}})
    policy.evaluate(t, q, str, {"T":[0]*items}, [], {})
    return policy


class PriorityChecks(unittest.TestCase):
    def test_fixture(self):
        self.assertEqual(p.fixture(),p.FIXTURE.read_bytes())
        rows = json.loads(p.FIXTURE.read_bytes())["cases"]
        first = rows[0]["reference"]["report"]["priority"]
        self.assertEqual(first["levels"],[4,4,1,1,3])
        self.assertEqual(first["promotions"],["3600|O04|3730|3000"])
        self.assertEqual(first["admissions"][:3],["3600|1|O04-P01","3600|2|O03-P01","3600|3|O05-P01"])
        self.assertNotIn("priority",rows[-1]["reference"]["report"])
        self.assertIsNone(p.policies([{},{"class":"normal"}]))
        with self.assertRaises(ValueError):
            p.Ranking({"bad":{"class":"unknown","dueS":18}})

    def test_ordering(self):
        r = p.Ranking({name:{"class":kind,"dueS":due} for name,kind,due in
                       [("A","normal",1800),("B","official",3600),("C","urgent",5400)]})
        q = ["A2","B","C","A1"]
        r.evaluate(0,q,lambda k:k[0],{},[],{})
        self.assertEqual(q,["C","B","A2","A1"])
        self.assertEqual(r.report()["levels"],[4,3,1])
        self.assertEqual(sorted(["C","B","A"],key=p.Ranking(
            {k:{"dueS":1800} for k in "CBA"}).order),["A","B","C"])

    def test_seconds(self):
        r = demo(1103)
        self.assertEqual(r.level["T"],2)
        self.assertEqual(r.promotions,[])
        r.evaluate(1103,["T"],str,{"T":[0,1]},[],{})
        self.assertEqual(r.level["T"],2)
        r.evaluate(1104,["T"],str,{"T":[0]},[],{})
        self.assertEqual(r.promotions,["1104|T|1201|1200"])
        r.evaluate(1200,["T"],str,{"T":[0]},[],{})
        self.assertEqual(r.level["T"],1)
        self.assertEqual(len(r.promotions),1)
        self.assertEqual(p.forecast(0,4,3),117)
        self.assertEqual(p.forecast(0,6,2),130)

    def test_backlog(self):
        r = p.Ranking({"T":{"class":"timed","dueS":1900},"U":{"class":"urgent","dueS":3600}})
        q = ["T1","U","T2"]
        r.evaluate(1090, q, lambda k:k[0], {"U":[1],"T1":[2],"T2":[3],"X":[4,5]}, ["X"], {"X":1})
        self.assertEqual(r.promotions,["1090|T|1207|1200"])
        self.assertEqual(q,["T1","T2","U"])
        v = p.Ranking({"T":{"class":"timed","dueS":1800},"U":{"class":"urgent","dueS":5400}})
        with self.assertRaisesRegex(ValueError,"reservation"):
            v.check_reservations(["T","U"])
        q = ["T","U1","U2","U3"]
        v.evaluate(1060,q,lambda k:k[0],{k:[1] for k in q},[],{})
        self.assertEqual(v.promotions,["1060|T|1207|1200"])

    def test_pair(self):
        source = {i: [(230,180,100,3)]*3 for i in range(46,51)}
        (a,p1),(b,p2) = [report.plan_for(source,10,k) for k in (1,2)]
        self.assertEqual(p1["ranks"],[46,47,48,49,50])
        self.assertEqual([p1["knownS"],p2["knownS"]],[3600,0])
        self.assertEqual([o["class"] for o in a["orders"]],list(p.PILOT))
        self.assertEqual([o["boxes"] for o in a["orders"]],[o["boxes"] for o in b["orders"]])
        off = dict(dueS=1800,held=0,shippedS=1800,state="Shipped")
        on = dict(off,shippedS=5400)
        self.assertEqual(report.difference(off,on),dict(savedS=-3600,earlierTrucks=-2))
        self.assertEqual(report.difference(on,off),dict(savedS=3600,earlierTrucks=2))
        row = dict(mode="stock",delta=[report.difference(off,on)]*2+[report.difference(on,off)]*3)
        self.assertEqual(report.totals([row],"stock","other")["later"],2)

    def test_scope(self):
        self.assertTrue({"docs/priority.md","tests/fixtures/priority.json","tests/priorityTest.m",
                         "tools/priority_report.py","tools/verify_priority.py","tools/reference_priority.py",
                         "docs/review_v71.md"}<=set(pkg.FILES))
        self.assertTrue({"tools/compare_priority.m","tools/check_priority.m"}<=set(pkg.MODEL_TOOLS))
        check = pkg.read_member("tools/check_priority.m").decode()
        self.assertIn("rap.tuningOrders(50)",check)
        self.assertNotIn("gateOrders",check)
        replay = pkg.read_member("src/+rap/auditIslands.m").decode()
        self.assertNotRegex(replay,r"rap\.(?:priority|decide|islandDispatch|runWarehouse)")
