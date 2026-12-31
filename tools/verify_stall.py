"""Boundary checks, failed premises, and intentionally corrupted exchanges."""
from copy import deepcopy
import json
import unittest

import audit_stall as audit
import package_t1 as pkg
import reference_stall as ref
import stall_cases as c
import stall_hunt
import stall_panel
import stall_search as search


def gap(n,extra=(),moving=False,charge=46800,unfinished=False):
    start = "1|0|BoxArrival||O01-001||O01|B1|accepted"
    home = ref.grid.HOMES[1]
    trace = [(home[0],home[1]+int(moving and j%2)) for j in range(n+1)]
    return ref.profile([start,*extra],[trace],[],{"start":[charge]},n,unfinished)


class StallChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples = json.loads(ref.FIXTURE.read_bytes())["cases"]

    def test_reduced(self):
        self.assertEqual(ref.fixture(),ref.FIXTURE.read_bytes())
        self.assertEqual(ref.reductions(),50)
        s = self.examples[0]["progress"]
        self.assertEqual([s[k] for k in ("quietS","startS","endS","movingS")],[60,1407,1467,26])
        self.assertEqual(self.examples[0]["reference"]["opposing"]["times"],[11,10])
        self.assertEqual(ref.reachable(),1190)

    def test_quiet_and_unfinished(self):
        self.assertEqual(gap(3599)["flags"],[False]*4)
        self.assertEqual(gap(3600,unfinished=True)["flags"],[True,False,True,False])
        self.assertEqual(gap(3600)["belts"][0],"B1|O01-001")
        self.assertEqual(gap(3600)["robots"],["R1|8|1|idle||"])
        a = gap(3600,["2|100|RobotFailure|A1|||||","3|1100|RobotRecovery|A1|||||"])
        self.assertEqual((a["startS"],a["quietS"]),(1100,2500))
        self.assertEqual(gap(3600,charge=46768)["quietS"],3598)
        self.assertFalse(gap(c.GRID.CLOCK.limit)["flags"][1])
        self.assertTrue(gap(c.GRID.CLOCK.limit+1)["flags"][1])
        self.assertEqual(gap(3620,["2|1800|ManualStore|K1|O01-001|||HOLD|"])["quietS"],1740)

    def test_drive(self):
        self.assertEqual(gap(3599,moving=True)["flags"],[False]*4)
        self.assertEqual(gap(3600,moving=True)["flags"],[False,False,True,True])
        a = gap(3600,["2|1800|Pick|R1|O01-001|||R1|"],True)
        self.assertFalse(any(a["flags"]))
        self.assertEqual(a["movingS"],1800)

    def test_generators(self):
        self.assertEqual(sum(c.BUDGET.values()),20200)
        self.assertEqual(sum(stall_panel.COUNTS.values()),2000)
        self.assertEqual(stall_panel.HIGHEST,200)
        self.assertEqual(c.DIRECTIONS,200)
        for i in (1,2,92):
            a = search.make("tight",i)
            group = a["orders"][0]["boxes"]
            self.assertEqual(len(group),a["slotCount"])
            self.assertEqual(len(set(x[-1] for x in group)),1)
            self.assertEqual(sum(map(c.GRID.heavy,group)),len(group)//len(c.GRID.ISLANDS))
        for i in range(1,10):
            r = search.make("recall",i)
            n = len(r["orders"][0]["boxes"])
            self.assertEqual(len(r["asks"]),n if i%2==0 else n//2+1)
            self.assertEqual(len(set(q[2] for q in r["asks"])),1)
        for i,pool in enumerate((c.CROSSINGS,c.SERVICE,c.DOORWAYS),3):
            row = search.make("blocked",i)
            self.assertIn(tuple(row["approach"]),pool)
            self.assertEqual(row["outages"][0]["startS"],row["closures"][0]["startS"])

    def test_direction(self):
        frame = search.make("opposed",3)
        saved = deepcopy(frame)
        wait = ref.run(c.mutate(frame,2))
        self.assertEqual(frame,saved)
        self.assertEqual(c.mutate(frame,1)["stops"],[[7,832,73]])
        self.assertEqual(c.mutate(frame,2)["asks"],[[1,2,822]])
        self.assertEqual(c.mutate(frame,3)["orders"][0]["boxes"][1][-1],6)
        self.assertEqual(wait["blocked"],{"episodes":2,"maximumS":49})
        self.assertEqual(wait["violated"],{"feed":5})
        self.assertEqual(wait["problem"],"")
        history = stall_hunt.climb((search.run(frame),6))
        for k in range(1,7):
            trial = search.run(stall_hunt.restore(history,k))
            self.assertEqual(trial["score"],history["scores"][k-1])
        self.assertEqual(history["accepted"],[i for i,n in enumerate(history["scores"],1)
                         if n>max([history["initial"]]+history["scores"][:i-1])])

    def test_late_problem_request(self):
        record = self.examples[-1]["reference"]
        b = record["requests"][1]["boxId"]
        self.assertEqual(record["requests"][1]["endedS"],265)
        events = record["events"]
        back = {b:("Q1-P01",218)}
        self.assertEqual(ref.flow.problem_end(events,b,208,back),218)
        self.assertEqual(ref.flow.problem_end(events,b,265,back),265)
        with self.assertRaisesRegex(ValueError,"missing label evidence"):
            ref.flow.problem_end([x for x in events if "|Scan|" not in x],b,265,back)
        with self.assertRaisesRegex(ValueError,"problem destination"):
            ref.flow.problem_end(events,b,265,{b:("RET",218)})

    def test_receipts(self):
        original = self.examples[0]["reference"]
        self.assertEqual(audit.exchange(original),1)
        self.assertEqual(audit.exchange(self.examples[1]["reference"]),0)
        for case,message in enumerate(["Half an exchange","Unpaired re-admission","Foreign window",
                                       "Wrong arm class","Exchange during outage","Exchange on a started deck",
                                       "Exchange during transfer","Conflicting lane histories"]):
            x = deepcopy(original)
            a = x["report"]["priority"]["admissions"]
            if case==0:
                a.pop()
            elif case==1:
                a[-1] = a[-1].replace("O02","O01")
            elif case==2:
                x["events"] = [e for e in x["events"] if "|F1-6|" not in e or "|Drop|" not in e]
            elif case==3:
                x["report"]["heavyZone"]["heavyOrders"][0] = True
            elif case==4:
                x["events"] = [e for e in x["events"] if "RobotRecovery|A2" not in e]
            elif case==5:
                x["decks"][2] = x["decks"][2].replace("|0|","|1|")
            elif case==6:
                x["jobs"][-1] = x["jobs"][-1].replace("|818|","|1300|")
            else:
                a.pop()
            if case!=7:
                x["report"]["heavyZone"]["admissions"] = a
            with self.assertRaisesRegex(ValueError,message):
                audit.exchange(x)

    def test_first_cart_lift(self):
        for i,expected in [(9297,"43|E1|O01-001|600"),(7153,"37|E1|O01-001|599")]:
            row = search.make("mixed",i)
            data = ref.run(row)["reference"]
            self.assertEqual(data["report"]["faults"]["restart"],[expected])
            onset = row["outages"][0]["startS"]
            self.assertFalse(any(line.split("|")[2]=="Collect" and int(line.split("|")[1])<=onset
                                 for line in data["events"]))

    def test_premises(self):
        g = ref.grid
        check = ref.Observer()
        queues = {name:[] for name in ref.BELTS}
        queues[g.RACK_IN[1]] = ["x"]
        queues[g.RACK_OUT[2]] = ["y"]
        book = {slot:"other" for slot in g.FEEDS[1]}
        check(10,{"p":["a"]},{"p":0},{"p":1},queues,lambda p,a:a,book,{},None,{},set(),{},
              {1:("Stand",),2:("Recall",)},None,None,None)
        self.assertEqual(check.broken,dict(input=1,output=1,feed=1,exclusive=1))

    def test_scope(self):
        self.assertTrue({"tools/stall_search.py","tools/stall_hunt.py","tools/stall_panel.py",
                         "tools/reference_stall.py","tools/audit_stall.py","tools/reduce_stall.py",
                         "tools/stall_cases.py","tools/stall_report.py","tools/verify_stall.py",
                         "docs/progress_argument.md","docs/review_v66.md","src/+rap/progressReport.m",
                         "tests/stallTest.m","tests/fixtures/stall.json","tests/fixtures/stall_reduced.json"}
                        <=set(pkg.FILES))
        self.assertIn("tools/compare_stall.m",pkg.MODEL_TOOLS)
        reader = pkg.read_member("tools/compare_stall.m").decode()
        self.assertEqual(reader.count("rap.tuningOrders(50)"),1)
        self.assertNotRegex(reader,r"(?i)gateOrders|loadBedBpp|data[/\\]raw")
        for path in ["src/+rap/progressReport.m","src/+rap/progressChecks.m"]:
            self.assertNotRegex(pkg.read_member(path).decode(),r"rap\.(?:decide|exchangeFullFeeds|runWarehouse|apply)")
