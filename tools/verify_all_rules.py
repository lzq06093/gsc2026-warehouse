"""Synthetic coverage of frozen all-rule selections, their audit and their public tables."""
from copy import deepcopy
import csv
import io
import json
import unittest
from unittest.mock import patch

import all_rules_report as report
import audit_all_rules as audit
import figure_report as graphics
import package_t1 as pkg
import pallet_report as archive
import reference_all_rules as ref
import reference_figures as figures
import reference_statistics as stats
import verify_pools


def check(t):
    audit.panel(t["counts"],t["costs"],t["free"],t["choices"],t["additional"])


def observations(rank):
    previous,oracle,n = verify_pools.event(rank)
    current = deepcopy(previous)
    oracle["additional"] = ref.study(previous["raw"],n)
    for i,p in enumerate(current["pools"]):
        p["additional"] = deepcopy(oracle["additional"][i])
        p["runs"],p["timing"] = [],[]
        cols = {5:[1,14,15,16,17],6:[*range(1,6),14,15,16,17],8:[*range(1,10),14,15,16,17]}
        order = ((5,6,8),(6,8,5),(8,5,6))[(rank+i-1)%3]
        for index,role in enumerate(order,1):
            p["timing"].append([index,role,len(cols[role]),.01*role])
            p["runs"].extend([role,*current["raw"][17*i+j-1][1:]] for j in cols[role])
    return previous,current,n,oracle


def synthetic_tables():
    def rows(x):
        return list(csv.DictReader(io.StringIO(x.decode("ascii")),strict=True))
    before,after,_,_ = zip(*(observations(i%6+1) for i in range(50)),strict=True)
    prior = report.historical.files(before,[1.]*50,True)
    data = report.files(prior,[2.]*50,after)
    return rows(prior["p5_e2_pool_01_pilot.csv"]),rows(data["p5_e2_all_01_pilot.csv"])


class AllRulesChecks(unittest.TestCase):
    def test_stage_and_archive_identity(self):
        stages = pkg.load_manifest()["stages"]
        self.assertEqual(archive.pilot_identity("S12",False,False,False,True),
                         ("v65",stages["S12"]["computeVersion"]))
        self.assertEqual(archive.pilot_identity("S12",False,True),("v63","c2d4430e25a0e26f3"))
        self.assertEqual(archive.pilot_identity("S12",False,False),("v46",archive.STAMPS["S12"]))
        for opt in (("S13",False,False),("S12",True,False),("S12",False,True),("S12",False,False,True)):
            with self.assertRaisesRegex(ValueError,"Unexpected all-rule stage"):
                archive.pilot_identity(*opt,extended=True)
        for path in ("src/+rap/allRules.m","src/+rap/auditAllRules.m"):
            self.assertEqual({k for k,v in stages.items() if path in v["files"]},{"S1","S12"})
        self.assertIn("tools/compare_all_rules.m",pkg.MODEL_TOOLS)
        self.assertTrue({"tools/all_rules_report.py","tools/audit_all_rules.py","tools/verify_all_rules.py",
                         "tools/reference_all_rules.py","tests/allRulesTest.m","tests/fixtures/all_rules.json"}
                        <=set(pkg.FILES))

    def test_two_primaries_only(self):
        plan = stats.plan()
        details = plan["allRulesAmendment"]
        self.assertEqual([x for x in plan["primary"] if x.startswith("E2")],["E2","E2Pool"])
        self.assertEqual([plan["primary"][x]["confidence"] for x in ("E2","E2Pool")],[.975,.975])
        self.assertEqual([details[k] for k in ("seenGateOrders","seenTuningOrders","finalOrdersExamined")],[200,50,0])
        self.assertEqual(details["M1"],"earlier-project-method")
        self.assertEqual(details["columns"],dict(M1RB2=[*range(1,10),14,15,16,17],B1B2M1=list(range(1,14))))
        more = list(details["contrasts"].values())
        self.assertEqual([m["second"] for m in more],["B1B2","M1RB","B1","B1B2M1"])
        self.assertEqual([m["scope"] for m in more],["descriptive"]*3+["exploratory"])
        self.assertEqual([m["confidence"] for m in more],[.95]*4)
        fake = deepcopy(plan)
        fake["primary"]["third"] = more[0]
        with patch.object(type(stats.PLAN),"read_bytes",return_value=json.dumps(fake,indent=2).encode("ascii")):
            with self.assertRaisesRegex(ValueError,"Unapproved analysis plan"):
                stats.plan()

    def test_fixture_and_priority(self):
        self.assertEqual(ref.FIXTURE.read_bytes(),ref.fixture())
        for i in range(1,11):
            check(ref.example(i))
        self.assertEqual(ref.example(1)["additional"]["picks"][2][2:5],[6,2,.25])
        self.assertEqual(ref.example(2)["additional"]["picks"][2][2],2)
        self.assertEqual([r[2] for r in ref.example(6)["additional"]["picks"][2:4]],[14,10])
        self.assertEqual(ref.example(10)["additional"]["picks"][2][2:6],[1,2,0.,1])

    def test_two_hand_stacks_and_one_box(self):
        stacks = [([275,225,175,3,1],1,1,1,0.),
                  ([850,650,780,4,1],2,2,1,0.),
                  ([1000,610,180,4,1],2,1,2,(1/350)*(33/35))]
        for rank,(box,size,decks,column,expected) in enumerate(stacks,1):
            q = ref.prediction((rank,[box]*size))
            for row in q["additional"][1]["picks"][2:4]:
                self.assertEqual(row[2:4],[column,decks])
                self.assertAlmostEqual(row[4],expected,places=14)
        self.assertAlmostEqual(q["baseline"]["raw"][17][3],(2/35)*(349/350),places=14)

    def test_requested_and_effective(self):
        rows = ref.example(3)["additional"]["picks"]
        self.assertEqual([q[7] for q in rows],[1]*6+[5,5])
        self.assertEqual([q[2] for q in rows],[2]*6+[14,10])
        self.assertEqual(rows[2][6:],[3,1,0,0])
        self.assertEqual(ref.example(8)["additional"]["picks"][4][5:],[1,0,1,1,0])

    def test_absolute_tie(self):
        self.assertEqual(ref.example(4)["additional"]["picks"][2][2],6)
        q = ref.example(7)
        self.assertEqual(q["additional"]["picks"][2][2],2)
        q["costs"][1] += 1e-15
        self.assertEqual(ref.select(q["counts"],q["costs"],q["free"])["picks"][2][2],6)
        self.assertEqual(ref.example(9)["additional"]["picks"][2][2],2)

    def test_small_union_property(self):
        for i in range(1,151):
            t = ref.synthetic(i)["table"]
            check(t)
            for k in range(0,8,2):
                x,y = t["choices"]["picks"][k:k+2]
                u,v = t["additional"]["picks"][k:k+2]
                self.assertEqual([u[7],v[7],x[7]],[y[7]]*3)
                self.assertLessEqual(abs(u[4]-min(x[4],y[4])),1e-9)
                for row,ids in ((u,[*range(1,10),14,15,16,17]),(v,list(range(1,14)))):
                    self.assertIn(row[2],ids)
                    self.assertEqual(row[4],min(t["costs"][j-1] for j in ids if t["counts"][j-1]<=y[7]))

    def test_missing_b2(self):
        t = ref.example(1)
        t["additional"]["columns"][0][5:9] = [10,11,12,13]
        with self.assertRaisesRegex(ValueError,"Candidate membership"):
            check(t)

    def test_b2_before_b1_on_tie(self):
        t = ref.example(2)
        c = t["additional"]["columns"][0]
        c[1:9] = c[5:9]+c[1:5]
        with self.assertRaisesRegex(ValueError,"Candidate order"):
            check(t)
        t = ref.example(2)
        t["additional"]["picks"][2][2] = 6
        with self.assertRaisesRegex(ValueError,"Wrong pallet or candidate tie"):
            check(t)

    def test_requested_instead_of_b1(self):
        t = ref.example(3)
        t["additional"]["picks"][2][7] = t["counts"][0]+1
        with self.assertRaisesRegex(ValueError,"Effective B1 limit"):
            check(t)

    def test_damage_and_common_limit(self):
        t = ref.example(1)
        rows = t["choices"]["picks"][:2]+t["additional"]["picks"][:2]
        rows[2][4] += .01
        with self.assertRaisesRegex(ValueError,"Union minimum"):
            audit.union(rows)
        with self.assertRaisesRegex(ValueError,"Candidate evidence"):
            check(t)
        rows[3][7] += 1
        with self.assertRaisesRegex(ValueError,"Common capacity"):
            audit.union(rows)
        t = ref.example(8)
        t["additional"]["picks"][4][8] = 0
        with self.assertRaisesRegex(ValueError,"Candidate evidence"):
            check(t)

    def test_validation(self):
        for n,x,m in (([1]*16,[0.]*17,2),([1]*17,[0.]*16,2),([1]*17,[0.]*17,True),
                      ([2]*17,[0.]*17,1),([True]*17,[0.]*17,2),([1]*17,[0.]*16+[float("nan")],2),
                      ([1]*17,[0.]*16+[-1.],2),([1]*17,[float("inf")]*17,2)):
            with self.assertRaisesRegex(ValueError,"All-rule inputs"):
                ref.select(n,x,m)
        with self.assertRaisesRegex(ValueError,"All-rule candidate count"):
            ref.study([],1)

    def test_old_trajectory_and_clock_inputs(self):
        for rank in (1,2,3):
            prior,current,n,witness = observations(rank)
            audit.measured(current,rank,n,witness)
            report.compatible(prior,current)
        for field in ("raw","front","selection","fill"):
            changed = deepcopy(current)
            changed[field][0][-1] += 1e-10
            with self.assertRaisesRegex(ValueError,"Earlier E2 records"):
                report.compatible(prior,changed)
        changed = deepcopy(current)
        changed["pools"][1]["choices"]["picks"][2][2] = 0
        with self.assertRaisesRegex(ValueError,"Earlier nine-plan selection"):
            report.compatible(prior,changed)
        next(q for q in current["pools"][0]["runs"] if q[0]==6)[2] = 0
        with self.assertRaisesRegex(ValueError,"Earlier timed plan"):
            report.compatible(prior,current)

    def test_third_timer(self):
        _,current,n,_ = observations(1)
        for invalid in (0,-1,float("nan"),True,float("inf")):
            changed = deepcopy(current)
            changed["pools"][0]["timing"][2][3] = invalid
            with self.assertRaisesRegex(ValueError,"Timing order or duration"):
                audit.measured(changed,1,n)
        for field in ("timing","runs"):
            changed = deepcopy(current)
            changed["pools"][1][field].pop()
            with self.assertRaisesRegex(ValueError,"Missing clock or plan"):
                audit.measured(changed,1,n)
        changed = deepcopy(current)
        changed["pools"][2]["timing"].reverse()
        with self.assertRaisesRegex(ValueError,"Timing order or duration"):
            audit.measured(changed,1,n)
        current["pools"][0]["runs"][-1][1] = 13
        with self.assertRaisesRegex(ValueError,"Timed candidate record"):
            audit.measured(current,1,n)

    def test_e2_headings_and_note_are_distinct(self):
        tree = graphics.ET.Element(graphics.NS+"svg")
        rows = [(34,114,"M1R minus B1"),(375,114,"M1RB minus B1B2"),
                (31,426,"Tight cap / M1RB minus B1B2 +0.500000 (exploratory) M1RB2 minus B1B2 -0.250000 (descriptive)")]
        for x,y,label in rows:
            graphics.ET.SubElement(tree,graphics.NS+"text",x=str(x),y=str(y)).text = label
        graphics.e2_headings(tree,.5,-.25)
        for key in ("missing","swapped","wrong role","buried"):
            altered = deepcopy(tree)
            if key=="missing":
                altered.remove(altered[1])
            elif key=="swapped":
                altered[0].text,altered[1].text = altered[1].text,altered[0].text
            elif key=="wrong role":
                altered[2].text = altered[2].text.replace("descriptive","primary")
            else:
                altered[2].set("y","110")
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,"Displayed receipt 5"):
                graphics.e2_headings(altered,.5,-.25)

    def test_figure_source_guard(self):
        before,full = synthetic_tables()
        with patch.object(figures,"pool_data",return_value=before),patch.object(figures,"tagged",return_value=full):
            self.assertEqual(len(figures.all_data(None,1,"pilot")),50)
            row = full[0]
            key = "M1RB2_base"
            record = row[key].split("/")
            for field,value,reason in (("thirdTimed","M1R","Three-clock rotation"),("M1RB2Seconds","0","positive clocks"),
                                       ("B1B2_base","wrong","Earlier seven"),(key,"/".join(["10",*record[1:]]),"candidate"),
                                       (key,"/".join([*record[:5],"0",*record[6:]]),"effective limit"),
                                       (key,"/".join([*record[:2],"99999",*record[3:]]),"union cost")):
                with patch.dict(row,{field:value}),self.assertRaisesRegex(ValueError,reason):
                    figures.all_data(None,1,"pilot")
