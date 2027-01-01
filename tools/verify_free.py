"""Offline E4 audits including handoffs and counterexamples. Synthetic records only."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import fixture_check
import audit_free as audit
import figure_report
import free_report as report
import package_t1 as pkg
import reference_figures as figures
import reference_free as free
import reference_statistics as stats
import repair_stops as stops


def panel():
    roles = (*figures.FREE_ROLES,"rebuildAmple")
    rows = []
    for k in range(6):
        inactive = {"restore","local"} if k==0 else {"rebuild","rebuildAmple","rebuildFree"} if k==1 else set()
        row = dict(available="6",pallets="1",localFreePairs="0" if k<=1 else "6")
        for tier,r in zip(figures.E4_CLASSES,(1,1,1,2,3,2)):
            prefix = tier+"_"
            floor = 10-r
            row[prefix+"request"] = "/".join(map(str,(1,*range(1,r+1))))
            local = 4 if k else 1+floor
            for col,value in zip(report.COUNT_FIELDS,(5,r,floor,local,local-floor),strict=True):
                row[prefix+col] = str(value)
            for index,role in enumerate(roles):
                field = prefix+role
                handoff = int(role in inactive)
                moves = 1 if handoff else 4 if role in ("restore","local") else floor
                row[field] = f"{moves}/{10*(index+1)+k+1}/0/{handoff}/80/0"
                row[field+"_stage"] = "refill" if handoff else "none"
                row[field+"_reason"] = "place" if handoff else "none"
                row[role+"Handoffs"] = str(6*handoff if k<2 else 0)
        rows.append(row)
    return rows


class FreeChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads(free.FIXTURE.read_bytes())["examples"]

    def test_manifest(self):
        stages = pkg.load_manifest()["stages"]
        self.assertEqual(stages["S13"]["computeVersion"],report.archive.FREE_STAMP)
        self.assertEqual(pkg.dependency_errors("S13",stages["S13"]),[])
        self.assertIn("tools/compare_free.m",pkg.MODEL_TOOLS)
        self.assertTrue({"tools/reference_free.py","tools/free_report.py","tools/audit_free.py",
                         "tools/repair_stops.py","tools/verify_free.py","tests/freeRebuildTest.m",
                         "tests/fixtures/rebuild_free.json"}<=set(pkg.FILES))
        for name in ("rebuildFree","repairBound","auditFree","repairPanel"):
            path = f"src/+rap/{name}.m"
            self.assertEqual({k for k in stages if path in stages[k]["files"]},
                             {"S1"} if name=="repairPanel" else {"S1","S13"})
        self.assertEqual(report.archive.pilot_identity("S13",False,False,True),("v64",report.archive.FREE_STAMP))
        for name,ample,pool in (("S12",False,False),("S13",True,False),("S13",False,True)):
            with self.assertRaisesRegex(ValueError,"Unexpected flexible"):
                report.archive.pilot_identity(name,ample,pool,True)
        self.assertNotRegex(pkg.read_member("src/+rap/auditFree.m").decode(),
                            r"rap\.(?:rebuildFree|repairPlans|planMove|runConfig|pickPlan)\(")
        self.assertNotRegex(pkg.read_member("tools/audit_free.py").decode(),r"\.rebuild_free\(|\.restack\(|\.attempt\(")

    def test_amendment(self):
        p = stats.plan()
        self.assertEqual(p["rebuildAmendment"]["number"],3)
        self.assertEqual(p["rebuildAmendment"]["timing"],"after-ample-pilot-before-final")
        self.assertEqual(p["rebuildAmendment"]["finalOrdersExamined"],0)
        self.assertEqual(list(p["primary"])[-2:],["E4","E4Moves"])
        a,b = (p["primary"][x] for x in ("E4","E4Moves"))
        self.assertEqual((a["second"],b["second"]),("rebuildFree","fullRebuildBound"))
        self.assertEqual((a["metric"],b["metric"]),("seconds","moves"))
        self.assertEqual((a["confidence"],b["confidence"]),(.975,.975))
        self.assertEqual([p["reference"][k]["second"] for k in ("E4Ample","E4TwoTables")],["rebuildAmple","rebuild"])
        with self.assertRaisesRegex(ValueError,"Choose the primary"):
            stats.plan("formal",stats.FIXTURE.with_name("analysis_undecided.json"))
        with self.assertRaisesRegex(ValueError,"Formal results remain locked"):
            stats.plan("formal")

    def test_complete_references(self):
        self.assertEqual(len(self.bank),10)
        fixture_check.check(free.FIXTURE.name, free.FIXTURE.read_bytes(), free.fixture())
        for row in self.bank:
            audit.replay(row["rows"],row["ids"],row["free"])
            v = row["local"]
            audit.comparison(row["comparison"],len(row["rows"]),len(row["ids"]),v["moves"],v["manual"])

    def test_two_hand_examples(self):
        stack,short = self.bank[:2]
        self.assertEqual((stack["free"]["moves"],stack["local"]["moves"],stack["comparison"]["bound"]),(5,5,5))
        self.assertEqual(short["free"]["trials"][:2],[[1,1,1,2,1,1,2],[1,1,1,1,1,8,0]])
        self.assertEqual([r[:2] for r in short["free"]["trace"][:3]],[[1,1],[4,2],[5,1]])
        self.assertAlmostEqual(short["free"]["seconds"],40.88917031087911,places=7)
        old = dict(manual=1,segments=[],trace=[[9,0,1,0,0,0,0,0]])
        self.assertEqual(stops.diagnose(short["rows"],[1,2],[2],old,remote=True),("unload","pick"))

    def test_dependency_geometry(self):
        pending = {1:(0,0,0,200,200,50),2:(200,0,0,200,200,50),3:(199,10,120,90,90,10)}
        self.assertEqual(free.exposed(pending),[1,2])
        del pending[1]
        self.assertEqual(free.exposed(pending),[2])
        del pending[2]
        self.assertEqual(free.exposed(pending),[3])
        self.assertEqual(self.bank[6]["free"]["trials"][-3:],
                         [[4,2,1,1,1,1,3],[4,2,1,2,1,1,0],[5,2,1,1,1,1,0]])

    def test_charge_including_sunk_work(self):
        q = self.bank[8]
        self.assertEqual(q["local"]["moves"],1)
        self.assertEqual(q["local"]["manual"],1)
        self.assertEqual(q["comparison"],dict(n=3,r=2,bound=4,charged=5,difference=1))
        for n in range(1,19):
            for r in range(1,n+1):
                for flag in (0,1):
                    v = free.movement(n,r,n+1,flag)
                    self.assertEqual(v["bound"],sum(1 if j<r else 2 for j in range(n)))
                    self.assertEqual(v["difference"],n+1 if flag else 1+r-n)
                    audit.comparison(v,n,r,n+1,flag)

    def test_bound_damage(self):
        q = self.bank[8]["comparison"]
        for field,v,why in [("bound",6,"lower bound"),("difference",-3,"handoff charge"),
                            ("charged",1,"handoff charge"),("r",0,"population"),("charged",None,"Missing")]:
            with self.assertRaisesRegex(ValueError,why):
                audit.comparison(dict(q,**{field:v}),3,2,1,1)
        for data in [(1,2,1,0),(3,0,0,0),(1,1,1,False),(2,1,-1,1)]:
            with self.assertRaisesRegex(ValueError,"movement"):
                free.movement(*data)

    def test_bad_lifts_and_missing_support(self):
        for i,index,box,why in [(0,0,1,"Covered unload"),(9,-1,4,"Missing lower target"),
                                  (5,4,4,"Missing lower target")]:
            q = deepcopy(self.bank[i])
            q["free"]["trials"][index][3] = box
            with self.assertRaisesRegex(ValueError,why):
                audit.replay(q["rows"],q["ids"],q["free"])

        exhausted = deepcopy(self.bank[9])
        exhausted["free"]["trials"].append([8,2,1,4,1,1,6])
        with self.assertRaisesRegex(ValueError,"Missing lower target"):
            audit.replay(exhausted["rows"],exhausted["ids"],exhausted["free"])

    def test_refusal_log(self):
        for i,k,v,why in [(1,5,2,"fixed destination"),(0,5,9,"Port width"),(1,6,0,"Extra attempts"),
                          (1,4,2,"Port order"),(0,1,2,"Missing phase")]:
            q = deepcopy(self.bank[i])
            q["free"]["trials"][0][k] = v
            with self.assertRaisesRegex(ValueError,why):
                audit.replay(q["rows"],q["ids"],q["free"])
        for code in (1,2,3):
            with self.assertRaisesRegex(ValueError,"Retry after"):
                audit.check_trials([[1,1,1,1,1,8,code],[1,1,1,1,2,8,0]],[1],1,1,[])
        self.assertEqual(audit.check_trials([[1,1,1,1,1,2,6],[1,1,1,1,2,2,0]],[1],1,1,[]),(1,"none"))

    def test_refill_stop(self):
        item = self.bank[9]
        p = item["free"]
        self.assertEqual((p["stage"],p["reason"]),("refill","place"))
        for field,why in (("stage","Stop phase"),("reason","Stop phase"),("targets","Target inventory")):
            q = dict(p,**{field:"none" if field!="targets" else []})
            with self.assertRaisesRegex(ValueError,why):
                audit.replay(item["rows"],item["ids"],q)
        q = deepcopy(p)
        q["targets"][0][2] += 1
        with self.assertRaisesRegex(ValueError,"B0 target"):
            audit.replay(item["rows"],item["ids"],q)

    def test_no_losses_and_exact_history(self):
        a = dict(deck=1,code=1,ids=1,plans={k:dict(manual=0,moves=1) for k in report.repair.EXPANDED})
        q = deepcopy(a)
        q["plans"]["rebuildFree"] = dict(manual=0,moves=1)
        report.compatible(a,q)
        for method in ("local","rebuild","restore"):
            changed = deepcopy(q)
            changed["plans"][method]["moves"] += 1
            with self.assertRaisesRegex(ValueError,"changed from v62"):
                report.compatible(a,changed)
        q["plans"]["rebuildFree"]["manual"] = 1
        with self.assertRaisesRegex(ValueError,"Lost completed rebuild"):
            report.compatible(a,q)
        a["plans"]["rebuild"]["manual"] = q["plans"]["rebuild"]["manual"] = 1
        with self.assertRaisesRegex(ValueError,"Lost completed rebuildAmple"):
            report.compatible(a,q)
        with self.assertRaisesRegex(ValueError,"removal survey"):
            report.older(dict(cases=[],survey=[1e-16]),dict(cases=[],survey=[1.01e-16]))

    def test_unconditional_population(self):
        with patch.object(figures,"tagged",return_value=panel()):
            bars,pairs,records = figures.free_repairs(None,"pilot")
        self.assertEqual((len(bars),len(records),len(pairs)),(12,28,4))
        self.assertEqual(records[0][4:10],[6,4,1,1,"refill/place=1","refill/place=1"])
        self.assertEqual(records[1][4:10],[6,6,1,0,"refill/place=1","none"])
        self.assertEqual(records[1][10:],[-4.,-5.,5,0,1])
        self.assertEqual(records[25][4:8],[36,36,6,0])
        text = figure_report.movement_claim(records[25])
        self.assertIn("36 available requests",text)
        self.assertIn("in 30 cases, equal in 0 and above in 6",text)
        self.assertIn("moves per request",text)
        incomplete = records[25].copy()
        incomplete[5] -= 1
        with self.assertRaisesRegex(ValueError,"Incomplete E4 movement population"):
            figure_report.movement_claim(incomplete)
        self.assertEqual(pairs["E4Moves"][0],[10,4,4,4,4,4])
        self.assertEqual(pairs["E4Moves"][1],[9]*6)
        self.assertEqual(figure_report.repair_label(82.55),"82.6")
        self.assertEqual(figure_report.repair_label(82.55000000000001),"82.6")
        self.assertEqual(figure_report.repair_label(82.54999999),"82.5")

    def test_chart_corruption(self):
        for key,value,why in (("lower_bound","10","lower bound"),("lower_difference","-7","handoff charge"),
                              ("lower_local_reason","none","Handoff marker"),("lower_request","unavailable","marker"),
                              ("localFreePairs","1","order totals"),("lower_rebuildFree","8/4/0/0/80/0","move count")):
            sample = panel()
            sample[0][key] = value
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,why):
                figures.repair_entries(sample)
