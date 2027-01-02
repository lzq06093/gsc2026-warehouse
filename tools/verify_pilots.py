"""Pilot-only contract tests, with deliberate permission and record damage."""
import copy
import json
import math
import unittest
from unittest.mock import patch

import fixture_check
import audit_pilots as audit
import package_t1 as package
import pallet_report as report
import reference_pallet as pallet
import reference_repair as repair
import run_local as local


class PilotChecks(unittest.TestCase):
    def test_pilot_scope(self):
        manifest = package.load_manifest()
        self.assertEqual(list(manifest["stages"])[9:12],["S11","S12","S13"])
        for stage in report.EXPERIMENTS:
            spec = manifest["stages"][stage]
            self.assertEqual(package.dependency_errors(stage,spec),[])
            if package.RELEASE==report.RELEASE:
                self.assertEqual(spec["computeVersion"],report.STAMPS[stage])
            self.assertIn(package.FROZEN,spec["files"])
            self.assertIn("src/+rap/pilotOrder.m",spec["files"])
            for name in ("gateOrders","tuningOrders","finalOrders","loadBedBpp","splitOrders"):
                self.assertNotIn("src/+rap/"+name+".m",spec["files"])
            self.assertEqual(local.JUDGES[stage],local.judge_pilot)
        self.assertTrue({"tests/repairTest.m","tests/finalLockTest.m","tests/ercExperimentTest.m",
                         "tools/pallet_report.py","tools/audit_pilots.py","tools/reference_pallet.py",
                         "tools/reference_repair.py","docs/experiments_cell.md","docs/review_v71.md"}<=set(package.FILES))
        self.assertNotIn("config/final_run.json",package.FILES)
        self.assertIn("tools/compare_pallet_pilots.m",package.MODEL_TOOLS)

    def test_lock_damage(self):
        target = "src/+rap/finalOrders.m"
        code = package.read_member(target).decode()
        self.assertLess(code.index("rap.assertFinalPermit"),code.index("rap.loadBedBpp"))
        self.assertLess(code.index("~isfile(file)"),code.index("rap.loadBedBpp"))
        for name,key in ((target,"rap.assertFinalPermit(approval,count,permit,revision(root),string(today));"),
                         (target,"~isfile(file)"),("src/+rap/assertFinalPermit.m","strcmp(doc.commit,head)"),
                         ("src/+rap/assertFinalPermit.m","strcmp(doc.experiment,experiment)"),
                         ("src/+rap/assertFinalPermit.m","stamp<=day"),("src/+rap/assertFinalPermit.m","groupSizes(3)")):
            src = package.read_member(name).decode()
            self.assertIn(key,src)
            self.assertTrue(package.approval_errors(name,src.replace(key,"true")))
            self.assertFalse(package.approval_errors(name,src))
        with patch.object(pallet,"frozen",return_value={"resultBundleSha256":"invalid"}), \
                patch.object(pallet.local,"file_digest",return_value="incorrect"),patch.object(pallet,"ZipFile") as opener:
            with self.assertRaisesRegex(ValueError,"Tuning archive"):
                pallet.tuning()
            opener.assert_not_called()

    def test_risk_stream(self):
        self.assertEqual(pallet.fixture(),pallet.FIXTURE.read_bytes())
        fixture_check.check(repair.FIXTURE.name, repair.FIXTURE.read_bytes(), repair.fixture())
        for n,seed in ((1,1),(7,202746),(120,4294944442)):
            oracle = pallet.orders.seeded_order(n,seed)
            pool = list(range(1,n+1))
            for i,u in zip(range(n,1,-1),pallet.uniform(n-1,seed),strict=True):
                j = int(u*i)
                pool[i-1],pool[j] = pool[j],pool[i-1]
            self.assertEqual(oracle,pool)
        for bad in (0,4294944443,-1):
            with self.assertRaisesRegex(ValueError,"Uniform"):
                list(pallet.uniform(1,bad))

    def test_exact_samples(self):
        graph = [[False,True],[False,False]]
        self.assertAlmostEqual(pallet.exact(graph,[.1,.2]),.08,places=14)
        self.assertAlmostEqual(pallet.expected(graph,[.1,.2]),.08,places=14)
        two = [[.05,.2,.1,.08],[.4,.2,.5,.09]]
        self.assertEqual(pallet.trial_moments(graph,two,[.1,.2]),(1,1))
        self.assertEqual(pallet.trial_moments(graph,[two[0],two[0]],[.1,.1]),(0,0))
        result = pallet.e1(pallet.synthetic(2),2)
        audit.erc(result,2)
        for field,j,k in [("observed",0,4),("observed",1,7),("observed",2,10),("observed",3,12),
                          ("observed",0,18),("observed",0,22),("synthetic",2,4)]:
            bad = copy.deepcopy(result)
            bad[field][j][k] += 1
            with self.assertRaises(ValueError):
                audit.erc(bad,2)

    def test_pallet_damage(self):
        one = pallet.control(1)["budget"]
        self.assertEqual(one["selection"][10][-2:],[1,1])
        audit.budget(one,1)
        for key,i,j in [("raw",0,2),("fill",0,3),("selection",3,3),("selection",11,9),("selection",2,6),
                        ("selection",0,7),("selection",8,8),("front",0,3)]:
            bad = copy.deepcopy(one)
            bad[key][i][j] += 1
            with self.assertRaises(ValueError):
                audit.budget(bad,1)
        with self.assertRaisesRegex(ValueError,"Fill class"):
            audit.budget(dict(one,stratum=3),1)

    def test_replay(self):
        a = repair.example(2)
        b = a["expected"]["rebuild"]
        self.assertEqual((b["moves"],b["manual"],b["added"]),(3,0,0))
        self.assertEqual(a["expected"]["restore"]["restoreFailed"],1)
        self.assertAlmostEqual(b["minMarginMm"],100.)
        for i,j,v in ((0,1,1),(1,3,-1),(2,3,-1),(0,1,0),(1,7,0),(3,0,9)):
            damaged = copy.deepcopy(b["trace"])
            damaged[i][j] = v
            with self.assertRaises(ValueError):
                repair.check_trace(a["rows"],a["ids"],damaged,"rebuild",0)
        with self.assertRaisesRegex(ValueError,"Grip"):
            audit.timing(b["trace"],[])
        with self.assertRaisesRegex(ValueError,"Motion time"):
            audit.timing([[1,1,1,0,0,0,0,1]],[[1,1,100,1],[1,1,120,2]])

    def test_sampler_and_stability(self):
        rows = [(0,0,0,300,200,150,5),(0,0,150,300,200,150,5)]
        self.assertTrue(repair.checks.stable(rows))
        self.assertTrue(repair.checks.stable([]))
        self.assertTrue(repair.checks.balanced(()))
        self.assertEqual(audit.survey(dict(survey=[[1,1,1,0,1,1,0]],disagree=0)),[[1,1,1,0,1,1,0]])
        audit.synthetic_removals(rows[:1],[1,1,1,0,1,1,0])
        audit.synthetic_removals([list(t) for t in rows],[[1,1,1,1,0,0,1],[1,2,2,0,1,1,0]])
        for changed in ([1,1,1,1,1,1,0],[1,1,1,0,0,1,0],[1,1,1,0,1,0,1],[1,1,1,0,1,1,1e-8]):
            with self.assertRaisesRegex(ValueError,"Synthetic single removal"):
                audit.synthetic_removals(rows[:1],changed)
        self.assertFalse(repair.checks.stable(rows[1:]))
        self.assertFalse(repair.checks.balanced(tuple(rows[1:])))
        x = [(i+1,b[:6],0) for i,b in enumerate(rows)]
        trials,skipped = repair.requests([(300,200,150,5,1)]*2,[x],1)
        self.assertEqual([z["code"] for z in trials],[1,3,4,6])
        self.assertEqual(skipped,0)
        self.assertEqual(trials[-1]["ids"],[1,2])
        with self.assertRaisesRegex(ValueError,"Unreported"):
            audit.survey(dict(survey=[[1,1,1,0,1,0,1]],disagree=0))
        with self.assertRaisesRegex(ValueError,"Stability result"):
            audit.survey(dict(survey=[[1,1,1,0,1,0,0]],disagree=1))

    def test_input_identity(self):
        a = dict(stage="S13")
        with self.assertRaisesRegex(ValueError,"tuning pilot"):
            report.validate(a,"S13","bad",[],report.RELEASE)
        with patch.object(local,"stage_versions",return_value={"S13":"bad"}):
            self.assertFalse(local.judge_pilot(a,package.RELEASE,[])["local_dev_check"])
        self.assertNotIn("gateOrders",package.read_member("src/+rap/pilotOrder.m").decode())
        for name in ("auditRepair","auditBudget"):
            source = package.read_member("src/+rap/"+name+".m").decode()
            self.assertNotRegex(source,r"rap\.(runRecall|stepRecall|planMove|pickPlan|runConfig|repairPlans)\(")
