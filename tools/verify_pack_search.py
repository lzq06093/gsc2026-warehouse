"""Fast synthetic checks for the local search, the unopened ranges and the separate plan audit."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import audit_pack_search as audit
import ci_workflows
import package_t1 as pkg
import reference_ci
import reference_pack_search as ref
import search_report as report
import run_local
from verify_ci import summary


def emit_plan(boxes,choice):
    """Serialize a reference layout as section 6.5 records to exercise the independent audit."""
    item=deepcopy(choice)
    deck=[]
    placements=[]
    for i,k,t,x,y,z,angle in item.pop("layout"):
        pid=f"example-P{k:02d}"
        if len(deck)<k:
            deck.append(dict(palletId=pid,orderId="example",state="Closed",boxIds=[],totalWeightKg=0,topMm=0))
        pallet=deck[-1]
        code=f"example-{i:03d}"
        placements.append(dict(palletId=pid,boxId=code,sequence=t,xyzMm=[x,y,z],rotationDeg=angle))
        pallet["boxIds"].append(code)
        pallet["totalWeightKg"]+=boxes[i-1][3]
        pallet["topMm"]=max(pallet["topMm"],z+boxes[i-1][2])
    item["plan"]=dict(placements=placements,pallets=deck if len(deck)>1 else deck[0])
    return item


def logged(boxes,prediction):
    entry=deepcopy(prediction)
    entry["fallback"]=emit_plan(boxes,entry["fallback"])
    for n,a in enumerate(entry["answers"],1):
        a["selected"]=emit_plan(boxes,a["selected"])
        a["seconds"]=n/100
    if len(entry["answers"])==1:
        entry["answers"]=entry["answers"][0]
    return entry


def hand(boxes,poses):
    layout=[[i,1,i,*p] for i,p in enumerate(poses,1)]
    return emit_plan(boxes,dict(sequence=list(range(1,len(boxes)+1)),lambdaMm=0,muMm=0,pallets=1,
                                erc=0,found=0,column=1,layout=layout))


class SearchChecks(TestCase):
    def test_local_only_and_stage_consumers(self):
        stages=pkg.load_manifest()["stages"]
        self.assertIs(run_local.JUDGES["S19"],run_local.judge_search)
        self.assertNotIn("S19",run_local.PILOTS)
        self.assertNotIn("s19",ci_workflows.benchmarks()["stages"])
        with self.assertRaisesRegex(ValueError,"Unregistered"):
            reference_ci.names("S19")
        self.assertNotIn("reference_pack_search.py",ci_workflows.references())
        self.assertIn("tools/compare_pack_search.m",pkg.MODEL_TOOLS)
        self.assertTrue({"tools/reference_pack_search.py","tools/search_report.py","tools/audit_pack_search.py",
                         "tools/verify_pack_search.py","docs/review_v71.md"}<=set(pkg.FILES))
        self.assertEqual(pkg.dependency_errors("S19",stages["S19"]),[])
        paths={"src/+rap/"+k+".m" for k in ("searchMove","packSearch","searchExperiment","probeS19","stageS19")}
        checks={"tests/packSearchTest.m","tests/fixtures/pack_search.json","src/+rap/searchGroups.m"}
        self.assertTrue((paths|checks)<=set(stages["S1"]["files"]))
        selected=set(stages["S19"]["files"])
        self.assertTrue(paths|{pkg.FROZEN,"src/+rap/pilotOrder.m","src/+rap/packOrder.m"}<=selected)
        self.assertFalse(selected.intersection(checks))
        for k,s in stages.items():
            if k not in ("S1","S19"):
                self.assertFalse((paths|checks).intersection(s["files"]))
        for path in paths|checks:
            self.assertNotRegex(pkg.read_member(path).decode(),r"loadBedBpp|splitOrders|finalOrders|tuningOrders|gateOrders")
        for path in paths|{pkg.FROZEN}:
            partial={"files":sorted(selected-{path})}
            self.assertTrue(pkg.dependency_errors("S19",partial),path)

    def test_identifiers_only(self):
        keys=[f"{i:08d}" for i in range(1,2468)]
        x=ref.fingerprints(keys)
        self.assertEqual(set(x),{"tuning2","check2"})
        self.assertEqual(x["tuning2"],dict(count=100,first=751,last=850,
            orderIdsSha256="54a0df1ce26c2e0cee3c266de77ff94f4991cc172747d301c7b611117de14611"))
        self.assertEqual(x["check2"],dict(count=200,first=851,last=1050,
            orderIdsSha256="78d286f33605fbbd5912c1bd7a4c85761d63b174cfb8855236aeadaa562fa27d"))
        for bad in (keys[:-1],keys[::-1],keys[:-1]+keys[:1],keys[:-1]+["bad"]):
            with self.assertRaisesRegex(ValueError,"identifiers"):
                ref.fingerprints(bad)
        with patch.object(ref.pallet.orders,"seeded_order",return_value=list(range(1,751))*2), \
                self.assertRaisesRegex(ValueError,"collision"):
            ref.fingerprints(keys)
        for key in ("final","tuning2","check2","ids"):
            with self.assertRaisesRegex(ValueError,"locked"):
                ref.fingerprints(keys,key)
            with self.assertRaisesRegex(ValueError,"locked"):
                report.tuning(key)

    def test_projection_only(self):
        folder=pkg.ROOT/"out"
        folder.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=folder) as temp:
            p=Path(temp).resolve()/"pilot_tuning.json"
            p.write_bytes(b"0"*52471)
            with patch.object(report,"INPUT",p),self.assertRaisesRegex(ValueError,"changed"):
                report.tuning()
        self.assertEqual(report.TUNING_SHA,"0db69266a5478cefa91c632895a8700d3cbc92e8f69671f8ae22e1560f2a99f9")

    def test_archived_moves_and_cases(self):
        ref.check_fixture()
        self.assertEqual(ref.vectors(),[
            [1,500,1,4,3,2,5,6,7,8,9,10],[2,500,1,2,3,4,5,9,10,6,7,8],
            [3,500,1,2,3,4,5,6,7,8,9,10],[4,500,8,2,3,4,5,6,7,1,9,10],
            [5,500,1,2,3,4,5,6,8,9,10,7],[9,500,1,2,3,4,6,5,7,8,9,10],
            [20,0,1,2,7,3,4,5,6,8,9,10]])

    def test_move_boundaries(self):
        current=[7,8,3,1,2,4,5,6,9,10]
        self.assertEqual(ref.propose(current,{3,7},0,"M1RS",[.1,.1,.99,0,.4])[0],tuple(current[1:]+[7]))
        self.assertEqual(ref.propose(range(1,8),{1},0,"M1RS",[.8,0,.6,.6,.25]),((5,6,1,2,3,4,7),2000))
        self.assertEqual(ref.propose([1,2,3],{1},500,"M1RS",[.9,0,.8,.99,.3]),((1,2,3),500))
        self.assertEqual(ref.propose([1,2],{1},0,"B1B2S",[.5,0,.9,0,.25]),((2,1),0))
        for v in (0,1,2,3,4,5):
            self.assertEqual(ref.propose([1],{1},500,"M1RS",[0,0,0,0,v/20])[1],ref.LAMBDAS[v])

    def test_hand_costs(self):
        for boxes,rank,decks,cost in (([[600,450,240,12,1]],1,1,0),
                ([[1000,610,180,4,1]]*2,3,1,(1/350)*(33/35)),([[850,650,780,4,1]]*2,2,2,0)):
            for r in ref.predict(boxes,rank,5):
                win=r["answers"][0]["selected"]
                self.assertEqual(win["pallets"],decks)
                self.assertAlmostEqual(win["erc"],cost,delta=1e-12)

    def test_b2_beats_both_searches(self):
        x=ref.synthetic(630)
        runs=ref.predict(x["boxes"],x["rank"],30)
        for run in runs[:2]:
            ans=run["answers"][0]
            self.assertEqual(ans["selected"],run["fallback"])
            self.assertEqual(ans["selected"]["column"],8)
            self.assertGreater(ans["searchBest"]-ans["selected"]["erc"],.09)

    def test_preserve_b2_when_search_ties(self):
        q=ref.synthetic(146)
        run=ref.predict(q["boxes"],q["rank"],20)[0]
        answer=run["answers"][0]
        self.assertEqual((run["startColumn"],answer["searchFound"]),(2,2))
        self.assertAlmostEqual(answer["searchBest"],run["fallback"]["erc"],delta=1e-12)
        self.assertEqual(answer["selected"],run["fallback"])
        self.assertEqual(answer["selected"]["column"],6)

    def test_acceptance_and_best_tolerances(self):
        # An equal-cost move changes the walk. Two tiny steps cannot replace the winner.
        seed=dict(sequence=[1,2],pallets=1,erc=1.,lambdaMm=0,muMm=0,column=1,found=0,layout=[])
        entries={i:dict(seed,column=i+1) for i in range(9)}
        draws=[[.6,0,.9,0,.4]]*5
        costs=iter([1.,1+5e-10,1-5e-10,1-2e-9,1-1e-8])
        decks=[[(1,(0,0,0),0)]]
        def propose(seq,lam):
            price=next(costs)
            return (decks*2 if price==1-1e-8 else decks),price
        run=ref.walk(entries,1,"B1B2S",draws,{1},propose)
        self.assertEqual([r[0] for r in run["trace"]],[1,1,1,1,0])
        self.assertEqual([r[4] for r in run["trace"]],[2,1,2,1,2])
        self.assertEqual(run["answers"][0]["selected"]["found"],4)
        self.assertEqual(run["answers"][0]["overLimit"],1)

    def test_stacked_pair_gap(self):
        boxes=[[1000,610,180,4,1]]*2
        move=list(ref.pallet.uniform(5,ref.SEED+5))
        seq,weight=ref.propose((1,2),{2},0,"B1B2S",move)
        self.assertEqual(seq,(2,1))
        for gap in (5e-10,2e-9,-5e-10,-2e-9):
            probs=[.03-gap/2,.03+gap/2]
            old=ref.pallet.gate.pack(boxes,probs,[1,2],weight)[1]
            new=ref.pallet.gate.pack(boxes,probs,seq,weight)[1]
            self.assertAlmostEqual(new-old,gap,delta=1e-14)

    def test_tolerance_window_at_readout(self):
        entries={k:dict(sequence=[1,2],pallets=1,erc=1.,lambdaMm=0,muMm=0,column=k+1,found=0,layout=[])
                 for k in range(9)}
        costs=iter([1+2e-9,1+5e-10,1-5e-10])
        def pack(seq,lam):
            return [[(1,(0,0,0),0)]],next(costs)
        run=ref.walk(entries,0,"B1B2S",[[.6,0,.9,0,.4]]*3,{1},pack)
        self.assertEqual([r[0] for r in run["trace"]],[0,1,1])
        self.assertEqual(run["answers"][0]["searchFound"],0)
        self.assertEqual(run["answers"][0]["selected"]["column"],1)

    def test_pilot_does_not_need_real_input_for_synthetic_controls(self):
        for i in (4,5,6,97,630):
            q=ref.synthetic(i)
            runs=ref.predict(q["boxes"],q["rank"],20)
            raw=[logged(q["boxes"],r) for r in runs]
            values=audit.inspect(q["boxes"],q["rank"],raw,20)
            self.assertLessEqual(max(report.compare_walk(x,y) for x,y in zip(values,runs,strict=True)),1e-9)
            self.assertEqual([r["method"] for r in raw],list(ref.trial_order(i))*2)

    def test_independent_audit(self):
        flat=[[600,400,200,20,1]]*2
        v=hand(flat,[[0,0,0,0],[600,0,0,0]])
        with patch.object(ref,"predict",side_effect=AssertionError), \
             patch.object(ref.pallet.gate,"pack",side_effect=AssertionError):
            self.assertEqual(audit.placement(flat,[.03,.03],v,1)["erc"],0)
        for name,box,pose in (("Overlap",flat,[599,0,0,0]),("support",flat,[600,0,200,0]),
                ("height",flat,[0,0,1301,0]),("footprint",flat,[601,0,0,0]),
                ("weight",[[600,400,200,505,1]]*2,[600,0,0,0]),("ERC",flat,[0,0,200,0])):
            changed=hand(box,[[0,0,0,0],pose])
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,name):
                audit.placement(box,[.03,.03],changed,1)
        with self.assertRaisesRegex(ValueError,"limit"):
            audit.placement(flat,[.03,.03],v,0)
        w=deepcopy(v)
        for what in (w["plan"]["pallets"]["boxIds"],w["plan"]["placements"]):
            what[1]=what[0]
        w["plan"]["placements"][1]=dict(w["plan"]["placements"][0],sequence=2)
        with self.assertRaisesRegex(ValueError,"duplicate"):
            audit.placement(flat,[.03,.03],w,1)

    def test_damaged_logs(self):
        q=ref.synthetic(5)
        expected=ref.predict(q["boxes"],q["rank"],20)
        raw=[logged(q["boxes"],r) for r in expected]
        def check(sample):
            return audit.inspect(q["boxes"],q["rank"],sample,20)
        for field,value in (("accepted",0),("overLimit",0),("searchFound",0),("seconds",0)):
            trial=deepcopy(raw)
            trial[0]["answers"][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):
                check(trial)
        for index,value in ((0,2),(1,0),(2,-1),(3,20),(4,0)):
            trial=deepcopy(raw)
            trial[0]["trace"][1][index]=value
            with self.assertRaises(ValueError):
                check(trial)
        with self.assertRaisesRegex(ValueError,"order"):
            check(raw[::-1])
        normalized=check(raw)[0]
        for field,value in ((0,2),(1,3),(2,100.),(3,77),(4,99)):
            changed=deepcopy(normalized)
            changed["trace"][-1][field]=value
            with self.assertRaisesRegex(ValueError,"Trial 20"):
                report.compare_walk(changed,expected[0])

    def test_s19_receipt_and_permutations(self):
        boxes=[[200,200,200,1,1],[200,200,200,1,1]]
        s=summary("S19",report.JOBS)
        stamp=pkg.load_manifest()["stages"]["S19"]["computeVersion"]
        for row in [s,*s["probes"]]:
            row.update(codeVersion=pkg.RELEASE,computeVersion=stamp)
        # These two cartons always fit side by side. Keep the rank-specific draw streams.
        for rank,p in enumerate(s["probes"],1):
            runs=[logged(boxes,r) for r in ref.predict(boxes,rank,100)]
            p["details"]=dict(label="pilot",group="tuning",rank=rank,recallRate=.03,runs=runs)
        with patch.object(pkg,"stage_versions",return_value={"S19":stamp}):
            report.validate(s,pkg.RELEASE,[boxes]*50)
            for field,w in (("group","check2"),("rank",51),("label","evaluation"),("recallRate",.1)):
                d=s["probes"][4]["details"]
                with patch.dict(d,{field:w}),self.assertRaisesRegex(ValueError,"checkpoint"):
                    report.validate(s,pkg.RELEASE,[boxes]*50)
            s["probes"].pop()
            self.assertFalse(run_local.judge_search(s,pkg.RELEASE,[boxes]*50)["s19_complete"])
