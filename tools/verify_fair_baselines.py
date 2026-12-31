"""Synthetic checks for the amended contrasts. No order source is opened."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import ample_report as report
import ci_inputs
import ci_workflows
import package_t1 as pkg
import reference_ample as ample
import reference_figures as figs
import reference_statistics as stats


class FairBaselineChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.control = json.loads(ample.FIXTURE.read_bytes())["examples"]

    def test_archive_boundary(self):
        stamp = pkg.load_manifest()["stages"]["S13"]["computeVersion"]
        self.assertEqual(stamp,report.earlier.FREE_STAMP)
        self.assertEqual(report.earlier.pilot_identity("S13",True,False),("v62","cf54d53ee36e4a3eb"))
        self.assertNotEqual(stamp,report.earlier.AMPLE_STAMP)
        self.assertNotEqual(stamp,report.earlier.STAMPS["S13"])
        plan = ci_workflows.benchmarks()["stages"]["s13"]
        self.assertEqual((plan["source"],plan["calculation"]),("v46",report.earlier.STAMPS["S13"]))
        self.assertEqual(plan["frozen"]["members"],323)
        self.assertIn("s13",ci_inputs.FROZEN)
        self.assertEqual(ci_inputs.configuration("s13",0)["codeVersion"],"v46")
        self.assertTrue({"tools/compare_ample.m","tools/ample_report.py","tools/reference_ample.py",
                         "tools/verify_fair_baselines.py","tests/fixtures/ample_storage.json",
                         "tests/fairBaselineTest.m"}<=set(pkg.FILES))
        self.assertIn("tools/compare_ample.m",pkg.MODEL_TOOLS)
        self.assertEqual(pkg.dependency_errors("S13",pkg.load_manifest()["stages"]["S13"]),[])

    def test_previous_plan_preserved(self):
        cfg = stats.plan()
        self.assertEqual(cfg["amendment"]["timing"],"after-pilot-before-final")
        self.assertEqual(cfg["amendment"]["pilotWarehouses"],10)
        original = deepcopy(cfg)
        self.assertEqual(original["interval"],"bca")
        # Restore only the old decision slot before reversing each amendment.
        original["interval"]="undecided"
        self.assertEqual(sha256((json.dumps(original,indent=2)+"\n").encode("ascii")).hexdigest(),stats.SHA)
        v64 = original.pop("allRulesAmendment")["priorSha256"]
        original["schema"] = "rap-analysis/4"
        self.assertEqual(v64,"ba9dc2016294f21a2f31731569c160bf487fa4ba83ef6baf8bafa37b10cf272c")
        self.assertEqual(sha256((json.dumps(original,indent=2)+"\n").encode("ascii")).hexdigest(),v64)
        v63 = original.pop("rebuildAmendment")["priorSha256"]
        original["schema"] = "rap-analysis/3"
        original["primary"]["E4"] = original["reference"].pop("E4Ample")
        original["primary"].pop("E4Moves")
        self.assertEqual(v63,"f92cf13078f7e92fc7a799e5d75a36bbb05477812a023109ae054cef7b36db1b")
        self.assertEqual(sha256((json.dumps(original,indent=2)+"\n").encode("ascii")).hexdigest(),v63)
        v62 = original.pop("poolAmendment")["priorSha256"]
        original["schema"] = "rap-analysis/2"
        original["primary"].pop("E2Pool")
        original["primary"]["E2"].pop("confidence")
        original.pop("descriptive")
        self.assertEqual(v62,"634e1f28095677142233a1b5b278f58978dd34b9cee9c21942a36f405c19467f")
        self.assertEqual(sha256((json.dumps(original,indent=2)+"\n").encode("ascii")).hexdigest(),v62)
        previous = original.pop("amendment")["priorSha256"]
        original["schema"] = "rap-analysis/1"
        original["primary"]["E4"] = original.pop("reference")["E4TwoTables"]
        original["primary"].pop("E3Feed3")
        original["primary"]["E3"].pop("confidence")
        original.pop("secondary")
        self.assertEqual(previous,"03ff8b0567d76c586887a0e7e602e3989bcf1fb4abbb98096993f767939c91f3")
        self.assertEqual(sha256((json.dumps(original,indent=2)+"\n").encode("ascii")).hexdigest(),previous)

    def test_methods(self):
        plan = stats.plan()
        for name,n,slots in (("E3",5,6),("E3Feed3",10,3)):
            cfg = plan["primary"][name]
            self.assertEqual([cfg[k] for k in ("design","feedLimit","robots","maxS","mode","first","second")],
                             [n,slots,7,4,"through","twoway","fixed"])
            self.assertEqual(cfg["confidence"],.975)
            sec = dict(cfg,second="oneway")
            del sec["confidence"]
            self.assertEqual(plan["secondary"][name+"Oneway"],sec)
        self.assertEqual(plan["reference"]["E4Ample"]["second"],"rebuildAmple")
        self.assertEqual(plan["primary"]["E4"]["second"],"rebuildFree")
        self.assertEqual(plan["reference"]["E4TwoTables"]["second"],"rebuild")
        self.assertEqual(stats.plan()["interval"],"bca")

    def test_wider_limits(self):
        a,b = [7,1,8,23,4,10,19,0],[2,4,7,10,11,12,13,15]
        x = stats.paired(a,b,20276202,.975)
        stats.audit(a,b,x)
        self.assertEqual(x["percentile"],[-6.75,5.875])
        self.assertEqual(x["bca"],[-6.875,5.75])
        self.assertAlmostEqual(x["studentized"][0],-9.215328344575214,places=9)
        self.assertAlmostEqual(x["studentized"][1],7.79957902649603,places=9)
        self.assertEqual(stats.paired(a,b,20276202)["percentile"],[-5.875,5.25])
        for level in (True,0,.5,.99,float("nan")):
            with self.assertRaisesRegex(ValueError,"Interval level"):
                stats.paired(a,b,20276202,level)

    def test_ample_motion(self):
        self.assertEqual(ample.fixture(),ample.FIXTURE.read_bytes())
        policies = [x["expected"]["rebuildAmple"] for x in self.control]
        self.assertEqual([p["moves"] for p in policies[:6]],[5,3,1,0,2,8])
        self.assertEqual(policies[3]["manual"],1)
        a = policies[0]["trace"]
        self.assertEqual([row[:2] for row in a[:5]],[[1,3],[1,2],[4,1],[5,2],[5,3]])
        self.assertEqual(a[0][3:7],a[1][3:7])
        self.assertAlmostEqual(policies[0]["seconds"],64.07849838691175)
        for x in self.control:
            r = x["expected"]["rebuildAmple"]
            self.assertFalse(any(k[0] in (2,3) for k in r["trace"]))
            if not r["manual"]:
                self.assertEqual(r["moves"],2*len(x["rows"])-len(x["ids"]))

    def test_square_turns_survive_extraction(self):
        # Seeded case 155 has equal side lengths and an explicit 90 degree pose.
        q = ample.example(155)
        self.assertEqual((q["ids"],q["rows"][-1]),([5],[200,0,724,262,262,181,5,90]))
        for policy in q["expected"].values():
            step = policy["trace"][0]
            self.assertEqual(step[:7],[4,5,1,1369,-581,0,90])
        damaged = deepcopy(q["expected"]["rebuildAmple"]["trace"])
        damaged[0][6] = 0
        with self.assertRaisesRegex(ValueError,"Extraction angle"):
            ample.repair.check_trace(q["rows"],q["ids"],damaged,"rebuildAmple",0)

    def test_storage_uses_current_turn_and_retains_original(self):
        q = ample.repair.episode.Recall([[0,0,0,262,262,181,5,90]],[1])
        initial = q.deck[1]
        table = (*ample.repair.episode.TABLES[0],262,262,181)
        q.preview(("Buffer",1,table,0))
        self.assertEqual(q.original[1],(initial,90))
        with patch.object(q,"attempt",side_effect=lambda a:(a,"")):
            self.assertEqual(q.extract(1)[-1],0)
            q.preview(("Shift",1,table,90))
            self.assertEqual(q.extract(1)[-1],90)
            q.preview(("PlaceBack",1,initial,0))
            self.assertEqual(q.extract(1)[-1],0)
        self.assertEqual(q.original[1],(initial,90))

    def test_no_invisible_obstacles(self):
        # A port is physically empty before the next deposit. The exact
        # previous pose must be presented when the carton is fetched.
        example = self.control[5]
        records = {}
        original = ample.repair.episode.Recall.attempt
        owner = self
        def inspect(state, action):
            kind,i,pose,_ = action
            if kind=="PlaceBack":
                owner.assertEqual(state.store,{i:records.pop(i)})
            else:
                owner.assertEqual(state.store,{})
                if kind=="Buffer":
                    records[i] = pose
            return original(state,action)
        with patch.object(ample.repair.episode.Recall,"attempt",inspect):
            ample.ample(example["rows"],list(range(1,6)),example["ids"])
        self.assertFalse(records)

    def test_trace_damage(self):
        case = self.control[0]
        original = case["expected"]["rebuildAmple"]["trace"]
        for j,k,val,reason in ((0,0,3,"Access move"),(1,1,3,"Ample unload order"),(2,0,1,"Ample unload order"),
                               (2,3,100,"Unrequested return"),(3,5,77,"Unstable deposit"),
                               (3,2,2,"Ample deck order"),(0,3,-25000,"Unknown side table")):
            trial = deepcopy(original)
            trial[j][k] = val
            with self.assertRaisesRegex(ValueError,reason):
                ample.repair.check_trace(case["rows"],case["ids"],trial,"rebuildAmple",0)

    def test_original_and_failed_population(self):
        item = self.control[0]
        first = dict(code=1,deck=1,ids=[1],plans=deepcopy(item["expected"]))
        full = [dict(column=3,cases=[first])]
        old = deepcopy(full)
        del old[0]["cases"][0]["plans"]["rebuildAmple"]
        report.compare_original(old,full)
        first["plans"]["local"]["seconds"] += .1
        with self.assertRaisesRegex(ValueError,"Original E4"):
            report.compare_original(old,full)
        first["plans"]["rebuildAmple"]["moves"] += 1
        c,more = report.comparisons(full)
        self.assertEqual((c["both"],len(more)),(1,1))
        self.assertEqual(more[0],dict(rank=1,code=1,deck=1,rebuild=5,rebuildAmple=6))
        first["plans"]["rebuild"]["manual"] = 1
        c,more = report.comparisons(full)
        self.assertEqual((c["both"],c["rebuildManual"],more),(0,1,[]))

    def test_force_receipts_preserve_last_bits(self):
        a = [dict(cases=[],survey=[[1,1,1,0,1,1,0.]])]
        b = deepcopy(a)
        b[0]["survey"][0][-1] = 2.**-54
        self.assertNotEqual(report.balance_bytes(a),report.balance_bytes(b))
        self.assertEqual(report.balance_bytes(b),b"1,1,1,1,0,1,1,3c90000000000000\n")
        with self.assertRaisesRegex(ValueError,"both force replays"):
            report.compare_original(a,b)
        records = [dict(decks=[[(1,[0,0,0,250,200,150],0)]])]
        items = {1:[[250,200,150,5]]}
        root = pkg.ROOT/"out"
        self.assertEqual(root,root.resolve())
        root.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=root) as d:
            folder = Path(d)
            replay = folder,items,records
            original,updated = folder/"v46.csv",folder/"v62.csv"
            original.write_bytes(report.balance_bytes(a))
            with self.assertRaisesRegex(ValueError,"Force replay differs from v62"):
                report.compare_original(a,b,replay=replay)
            updated.write_bytes(original.read_bytes())
            with self.assertRaisesRegex(ValueError,"Force replay differs from v62"):
                report.compare_original(a,b,replay=replay)
            updated.write_bytes(report.balance_bytes(b))
            self.assertEqual(report.compare_original(a,b,replay=replay),(1,2.**-54))
            a[0]["survey"][0][4] = 0
            with self.assertRaisesRegex(ValueError,"Original removal verdict"):
                report.compare_original(a,b,replay=replay)
            b[0]["survey"][0][4] = 0
            original.write_bytes(report.balance_bytes(a))
            updated.write_bytes(report.balance_bytes(b))
            with self.assertRaisesRegex(ValueError,"Independent removal verdict"):
                report.compare_original(a,b,replay=replay)

    def test_force_residual_cannot_reverse_verdict(self):
        bad = [dict(cases=[],survey=[[1,1,1,0,1,1,1.0000001e-7]])]
        with self.assertRaisesRegex(ValueError,"Balance residual"):
            report.balance_bytes(bad)
        bad[0]["survey"][0][6] = 1e-7
        self.assertTrue(report.balance_bytes(bad))
        bad[0]["survey"][0][6] = float("nan")
        with self.assertRaisesRegex(ValueError,"Balance residual"):
            report.balance_bytes(bad)

    def test_distinct_completion_sets(self):
        base,more = [],[]
        for mask in ("", "rebuild", "rebuild", "rebuildAmple", "local", "restore", None):
            row = {}
            for layer in figs.TIERS:
                row[layer+"_request"] = "unavailable" if mask is None else "1/1"
                for j,role in enumerate(figs.ALL_REPAIRS):
                    row[layer+"_"+role] = ("unavailable" if mask is None else
                                           f"3/{10+j*4}/0/{int(mask==role)}/100/0")
            base.append({k:v for k,v in row.items() if not k.endswith("Ample")})
            more.append(row)
        with patch.object(figs,"tagged",side_effect=lambda _,name,mode:more if name=="e4_ample" else base):
            rows,data = figs.experiments4(None,"pilot",expanded=True)
            self.assertEqual((len(rows),len(data["E4"][0]),len(data["E4TwoTables"][0])),(12,4,3))
            self.assertEqual(rows[1][2:6],[7,6,1,1])
            self.assertEqual(rows[1][10:],[4,1,8])
            self.assertEqual(rows[0][10:],[3,1,12])
            more[0]["lower_local"]="3/0/0/0/100/0"
            with self.assertRaisesRegex(ValueError,"historical E4"):
                figs.experiments4(None,"pilot",expanded=True)

    def test_cluster_and_design_identity(self):
        dataset = []
        for key in range(1,13):
            for j in range(30):
                w,d = j//3+1,j%3+1
                dataset.append(dict(design=key,warehouse=w,arrivalDraw=d,seed=2027470100+100*j,
                    robots=min(key+2,7),maxS={6:0,7:8,8:16}.get(key,4),feedLimit=key-7 if key in (9,10,11) else 6,
                    mode="stock" if key==12 else "through",fixed_status="ok",oneway_status="ok",
                    twoway_status="ok",fixed_sealS=400,oneway_sealS=390,twoway_sealS=400+d*w-key))
        dataset.reverse()
        with patch.object(figs,"tagged",return_value=dataset):
            _,pairs = figs.experiments3(None,"pilot",expanded=True)
            self.assertEqual(pairs["E3"],([395+2*w for w in range(1,11)],[400]*10))
            self.assertEqual(pairs["E3Feed3"],([390+2*w for w in range(1,11)],[400]*10))
            self.assertEqual(pairs["E3Feed3Oneway"],(pairs["E3Feed3"][0],[390]*10))
            self.assertEqual(pairs["E3Oneway"],(pairs["E3"][0],[390]*10))
            next(q for q in dataset if q["design"]==10)["feedLimit"]=6
            with self.assertRaisesRegex(ValueError,"Design labels"):
                figs.experiments3(None,"pilot",expanded=True)
