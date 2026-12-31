"""Offline synthetic checks for S14, S15 and S16."""
import copy
import unittest
from unittest.mock import patch

import flow_pilot_audit as audit
import flow_pilot_report as report
import reference_jitter as jitter
import reference_flow_experiments as ref
from service_delays import ServiceDelays
import package_t1 as pkg
import run_local as local


class FlowPilotChecks(unittest.TestCase):
    def test_inventories(self):
        self.assertEqual(local.FLOW_PILOTS,ref.COUNT)
        stages = pkg.load_manifest()["stages"]
        self.assertEqual(list(stages)[12:15],list(ref.COUNT))
        for s in ref.COUNT:
            self.assertEqual(local.JUDGES[s],local.judge_pilot)
            self.assertFalse(local.judge_pilot({"stage":s},pkg.RELEASE,[5]*50)["local_dev_check"])
            self.assertFalse(set(stages[s]["files"]) & {"src/+rap/"+n+".m" for n in
                ("finalOrders","loadBedBpp","splitOrders","tuningOrders","gateOrders")})
            self.assertTrue({pkg.FROZEN,"src/+rap/pilotOrder.m","src/+rap/warehousePlan.m",
                "src/+rap/runWarehouse.m","src/+rap/auditJitter.m"}<=set(stages[s]["files"]))
            self.assertEqual(pkg.dependency_errors(s,stages[s]),[])
            if report.RELEASE==pkg.RELEASE:
                self.assertEqual(report.STAMPS[s],stages[s]["computeVersion"])
        self.assertNotIn("config/final_run.json",pkg.FILES)
        self.assertTrue({"tests/jitterTest.m","tests/flowExperimentTest.m","tools/reference_jitter.py",
            "tools/reference_flow_experiments.py","tools/flow_pilot_audit.py","tools/flow_pilot_report.py",
            "docs/experiments_flow.md","docs/review_v66.md"}<=set(pkg.FILES))
        self.assertIn("tools/compare_flow_pilots.m",pkg.MODEL_TOOLS)
        self.assertNotRegex(pkg.read_member("src/+rap/auditJitter.m").decode(),
                            r"rap\.(?:jitterStep|runWarehouse|applyWarehouse|decideWarehouse|planRoute|supplySnapshot)")
        self.assertNotRegex(pkg.read_member("tools/flow_pilot_audit.py").decode(),
                            r"\b(?:simulate|planRoute|decide|predict|choose_decks|biased_decks)\(")

    def test_source_snapshot(self):
        real = pkg.read_member
        compute = pkg.computed_versions
        swapped = False
        def change_after_digest(*args,**kw):
            nonlocal swapped
            result = compute(*args,**kw)
            swapped = True
            return result
        def read(name):
            content = real(name)
            return content+b"\n" if swapped and name=="src/+rap/jitterStep.m" else content
        with patch.object(pkg,"computed_versions",change_after_digest),patch.object(pkg,"read_member",read):
            with self.assertRaisesRegex(ValueError,"Source changed during verification: src/"):
                pkg.stage_versions()
        self.assertEqual(pkg._flag_hits("z = x.fragile"),())
        self.assertEqual(pkg._flag_hits("z = [x.fragile]"),((1,"fragile"),))

    def test_roster(self):
        self.assertEqual(ref.fixture(),ref.FIXTURE.read_bytes())
        self.assertEqual(jitter.fixture(),jitter.FIXTURE.read_bytes())
        self.assertEqual([sum(len(ref.sample(s,j)) for j in range(1,n+1)) for s,n in ref.COUNT.items()],[1080,94,80])
        self.assertEqual(len({tuple(ref.recipe("S14",n)) for n in range(1,361)}),360)
        base = ref.recipe("S14",5)[3:7]
        self.assertEqual(base,[7,4,6,0])
        for n in range(1,13):
            self.assertEqual(sum(x!=y for x,y in zip(base,ref.recipe("S14",n)[3:7])),int(n!=5))
        for stage,k in (("S14",0),("S16",11),("other",1),("S15",True)):
            with self.assertRaises(ValueError):
                ref.recipe(stage,k)

    def test_action_keys(self):
        fn = dict(seed=2027473013,maxS=11)
        plan = ServiceDelays(fn,["a","b"])
        self.assertEqual(plan.schedule["a","Supply","Pick"],(1,2,1,5,3))
        self.assertEqual(len({r[-1] for r in plan.schedule.values()}),16)
        class Fleet:
            changed = False
        job = ["Supply",1,"a",None,None,28,38,70]
        notices = []
        fleet = Fleet()
        self.assertTrue(plan.overrun(fleet,job,"Pick",38,lambda *args:notices.append(args)))
        self.assertTrue(fleet.changed)
        self.assertEqual((job[6:8],notices),([43,None],[(43,"Pick","a")]))
        self.assertFalse(plan.overrun(fleet,job,"Pick",43,None))
        self.assertFalse(plan.waiting)
        self.assertEqual(ref.grid.feed_prefix(list(range(1,9)),1,2),[2,3])
        self.assertEqual(ref.grid.feed_prefix(list(range(1,9)),6,5),[7,8])
        for spec in (dict(fn,maxS=-1),dict(fn,seed=0),dict(fn,extra=1),dict(fn,maxS=.1),
                     dict(fn,maxS=True),dict(fn,seed=4294944443)):
            with self.assertRaises(ValueError):
                ServiceDelays(spec,["a"])
        source,control,method = jitter.controls(3)
        data,_,_,_ = ref.build_input(source,control,method)
        for width in (0,1,2.5,7,True):
            with self.assertRaises(ValueError):
                ref.grid.simulate(dict(data,feedLimit=width))

    def test_receipt_mutations(self):
        sample = jitter.example(3)
        design = sample["control"]
        d = sample["baseline"]
        events = [line.split("|") for line in d["events"]]
        audit.clocked(d,design,events)
        for k,reason in [(6,"draw"),(7,"draw"),(1,"owner"),(4,"Repeated")]:
            damaged = copy.deepcopy(d)
            damaged["delay"][0][k]+=1
            with self.assertRaisesRegex(ValueError,reason):
                audit.clocked(damaged,design,events)
        bad = copy.deepcopy(d)
        bad["delay"].pop()
        with self.assertRaisesRegex(ValueError,"Service count"):
            audit.clocked(bad,design,events)
        bad = copy.deepcopy(d)
        bad["report"]["reroutes"]-=1
        with self.assertRaisesRegex(ValueError,"invalidation"):
            audit.clocked(bad,design,events)
        bad = copy.deepcopy(d)
        bad["jobs"][0]=bad["jobs"][0].replace("F1-1","F1-3")
        with self.assertRaisesRegex(ValueError,"Feed prefix"):
            audit.clocked(bad,design,events)
        with self.assertRaisesRegex(ValueError,"Wait observation"):
            audit.clocked(d,design,[e for e in events if e[2]!="ServiceWait"])

    def test_cancelled_transport(self):
        control = ref.recipe("S15",8)
        r = "R"+str(ref.draw(control[3],control[-1]+11)[0])
        stop = ref.clock.window
        end = stop+audit.RESCUE
        box = "O01-001"
        events = [s.split("|") for s in (
            f"1|10|Unload|U1|{box}|||B1|",f"2|{stop-1}|Pick|{r}|{box}|||{r}|",
            f"3|{stop}|RobotFailure|{r}|||||",f"4|{end}|Rescue|{r}|||||robot")]
        tr = dict(retired=r,handling=f"{end}|{r}|{box}|HOLD",held=box,manualMoves=1,
                  restart=f"{stop}|{r}|{box}|-1",reassignments=[])
        d = dict(ids=[box],states=["Received"],locations=["HOLD"],rejected=[""],jobs=[],delay=[],
                 report=dict(orders=[dict(withHuman=1)],faults=tr))
        audit.clocked(d,control,events)
        audit.clocked(d,control,events[:1]+events[2:])
        for field,value,message in (("handling","bad","transfer witness"),("retired","K2","rescue clock"),
                                    ("manualMoves",0,"quantity"),("held","wrong","transfer witness"),
                                    ("restart",[],"transfer witness"),("reassignments",["wrong"],"transfer witness")):
            wrong = copy.deepcopy(d)
            wrong["report"]["faults"][field] = value
            with self.assertRaisesRegex(ValueError,message):
                audit.clocked(wrong,control,events)
        for i,j,t,message in [(1,1,str(stop+1),"retirement"),(1,4,"c","after pickup"),(1,7,"X","custody"),
                              (2,3,"unauthorized","clock"),(3,1,str(end+1),"clock")]:
            wrong = copy.deepcopy(events)
            wrong[i][j] = t
            with self.assertRaisesRegex(ValueError,message):
                audit.clocked(d,control,wrong)
        with self.assertRaisesRegex(ValueError,"pickup custody"):
            audit.clocked(d,control,[*events[:2],*events[1:]])
        with self.assertRaisesRegex(ValueError,"Staff custody"):
            audit.clocked(dict(d,locations=["RET"]),control,events)
        with self.assertRaisesRegex(ValueError,"Job completion clock"):
            audit.clocked(d,ref.recipe("S15",7),events)

    def test_input_rates_and_clocks(self):
        data = {j:tuple((590,390,140+i,4) for i in range(10)) for j in range(1,6)}
        for index in range(1,29):
            v = ref.recipe("S15",index)
            params,plan,swaps,requests = ref.build_input(data,v)
            c,l = v[7:9]
            if c==1:
                self.assertEqual(len(swaps),[0,0,5,10][l])
                self.assertEqual(len({x for row in swaps for x in row}),2*len(swaps))
            if c in (2,3):
                self.assertEqual(len(params["outages"]),[0,1,2,1][l])
                self.assertTrue(all(x["unit"]!="K8" for x in params["outages"]))
            if c==4:
                self.assertEqual(sum(o["class"]=="urgent" for o in params["orders"]),l)
            if c==5:
                self.assertEqual(len(params["closures"]),[0,1,1,2][l])
            if c==6:
                self.assertEqual(params["battery"]["start"],[ref.gate.CAPACITY*[100,60,40,20][l]//100]*7)
            if c==7:
                self.assertEqual(len(requests),[0,1,3,5][l])
                self.assertTrue(all(1200<=t<1260 for _,t in requests))
        self.assertEqual(ref.changed_risk(2,1,50,2027470100,1)[2],[[1,2]])
        self.assertEqual(ref.changed_risk(17,1,50,2027470100,1)[2],[[7,17],[11,14]])
        original = ref.pallet.methods.loading
        shares = set()
        def check(items,k):
            self.assertIs(type(k),int)
            shares.add(k)
            return original(items,k)
        ref.biased_decks.cache_clear()
        with patch.object(ref.pallet.methods,"loading",side_effect=check):
            ref.biased_decks(data[1],1,tuple(range(1,11)),100,2027470100,1)
        self.assertEqual(shares,{0,3,4,7,8})

    def test_pairs(self):
        rows = [dict(method=k,status="ok",inputSha="same",metrics=dict(initial=2,trueErc=.5,layoutSha="A",sealS=t))
                for k,t in zip(ref.METHODS,(100,92,95))]
        self.assertEqual(audit.e3(rows),dict(name="twowayMinusFixedSealS",available=True,differenceS=-5,versusOnewayS=3))
        with self.assertRaisesRegex(ValueError,"roster"):
            audit.e3(rows[::-1])
        with self.assertRaisesRegex(ValueError,"paired input"):
            audit.e3([*rows[:2],dict(rows[2],inputSha="changed")])
        for k,value,why in (("trueErc",0.0,"ERC"),("initial",1,"count"),("layoutSha","B","poses")):
            bad = copy.deepcopy(rows)
            bad[2]["metrics"][k]=value
            with self.assertRaisesRegex(ValueError,why):
                audit.e3(bad)
        rows[0]["status"]="stalled"
        self.assertEqual(audit.e3(rows)["differenceS"],[])
        self.assertIsNone(report.complete_mean([7,None,3]))
        self.assertEqual(report.complete_mean([-7,1]),-3)

    def test_location_damage(self):
        reused = jitter.example(785)["targets"]
        self.assertEqual([t[6:] for t in reused[::7]],[[3,2],[1,1],[1,1]])
        self.assertTrue(all(1<=t[7]<=t[6] for t in reused))
        w = jitter.example(781)
        k = w["position"]
        d = w["scenario"]
        target = w["targets"][k-1]
        audit.observe_target(d,target)
        for field,value in ((1,4),(2,0),(5,100000)):
            t = target.copy()
            t[field] = value
            with self.assertRaises(ValueError):
                audit.observe_target(d,t)
        p = copy.deepcopy(d)
        p["requests"][0]["stage"]="loaded"
        with self.assertRaisesRegex(ValueError,"location"):
            audit.observe_target(p,target)
        same = {"status":"ok","metrics":dict(moves=10,endedS=75,lateness=[2,1],pallets=2)}
        later = {"status":"ok","metrics":dict(moves=13,endedS=80,lateness=[8,4],pallets=1)}
        self.assertEqual(audit.pair(same,later,[1,1,1,59,61,60],["O01-001"]),[20,3,3,-1])

    def test_no_optimistic_alias(self):
        x = {"status":"stalled"}
        original = {"status":"ok"}
        with self.assertRaisesRegex(ValueError,"Reference failure"):
            audit.independent(original,x)
        with self.assertRaisesRegex(ValueError,"receipt"):
            report.load_receipt(report.ROOT,"../a")
        with self.assertRaisesRegex(ValueError,"Expected complete"):
            report.validate({},"S14","v",[1]*50,report.RELEASE)
