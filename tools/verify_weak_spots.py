"""E6 checks with hand witnesses, budget-preserving corruption and v44 reductions."""
from collections import Counter
from copy import deepcopy
from itertools import combinations
import unittest

import package_t1 as pkg
import run_local as local
import reference_weak_spots as w
import reference_scenarios as sc
import weak_spot_report as rep
import weak_reductions as red
from reduce_stall import candidates


def tiny():
    q = {"lost":0,"duplicate":0,"collisions":0,"issues":[],"traffic":[],"island":[],
         "unstable":0,"mismatches":0,"replayed":0,"events":2}
    return dict(checks=q,progress=dict(flags=[False]*4,quietS=0,startS=9,belts=["B1|","B2|"]),
                report=dict(endS=100,orders=[dict(boxes=1)],events=2,jobs=0),choices=[],calls=[],jobs=[],
                requests=[],ids=["a"],states=["Shipped"],where=["P"],problemIds=[],rejected=[""],labels=[],
                events=["1|0|BoxArrival||a||o||accepted","2|90|Depart||||||"])


def fake_roster():
    out = []
    for name in sc.JOBS:
        n = int(name[-2:])
        key = "one" if n in (2,3,8) else "two" if n==11 else ""
        out.append(dict(name=name,source=name[:-2],attempt=n,valid=n!=1,rejection="unit" if n==1 else "",
                        outcome={} if n==1 else dict(grade=dict(key=key,level=int(bool(key)),triple=False))))
    return out


class WeakSpotChecks(unittest.TestCase):
    def test_registration(self):
        self.assertIs(local.JUDGES["S18"],local.judge_s18)
        spec = pkg.load_manifest()["stages"]["S18"]
        self.assertFalse(pkg.dependency_errors("S18",spec))
        if pkg.RELEASE==rep.RELEASE:
            self.assertEqual(spec["computeVersion"],rep.STAMP)
        for name in ("scenario_schema","random_scenarios","rule_scenarios","ai_scenarios"):
            key = "docs/genai/"+name+".json"
            self.assertIn(key,spec["files"])
            self.assertIn("S18: dependency omitted: "+key,pkg.dependency_errors("S18",
                          {"files":[p for p in spec["files"] if p!=key]}))
        self.assertTrue({"src/+rap/"+n+".m" for n in ("weakInput","weakGrade","weakCase","weakMetrics",
                        "weakRun","readScenario","validateScenario","scenarioPanel","scenarioControl","flowRun",
                        "progressReport","progressChecks","oversizeCollect","weakRoster")}<=set(spec["files"]))
        for name in ("weakMetrics","weakFamilies","weakGrade"):
            self.assertNotRegex(pkg.read_member("src/+rap/"+name+".m").decode(),
                                r"rap\.(?:decideWarehouse|openWarehouse|runWarehouse|flowRun|planRoute|weakCase)\(")
        self.assertFalse(set(spec["files"]) & {"src/+rap/"+k+".m" for k in
            ("tuningOrders","gateOrders","loadBedBpp","splitOrders","pilotOrder","finalOrders")})
        self.assertTrue({"tools/compare_weak.m","tools/reduce_weak.m"}<=set(pkg.MODEL_TOOLS))
        self.assertTrue({"docs/genai/weak_spots.md","docs/weak_spots.md","tests/weakSpotTest.m",
                         "tools/weak_spot_report.py","tools/reference_weak_spots.py","tools/reference_scenarios.py",
                         "tests/fixtures/weak_spots.json"}<=set(pkg.FILES))
        self.assertFalse(local.judge_s18({},pkg.RELEASE,{})["local_dev_check"])

    def test_three_panels(self):
        roster = sc.panels()
        self.assertEqual([len(roster[k]) for k in sc.SOURCES],[60]*3)
        self.assertEqual(sc.JOBS[:3],["random01","rule01","ai01"])
        self.assertEqual(sc.JOBS[-3:],["random60","rule60","ai60"])
        errors = {}
        for name in sc.JOBS:
            s = roster[name[:-2]][int(name[-2:])-1]
            try:
                self.assertEqual(sc.decode(sc.compact(s)),s)
            except ValueError as ex:
                errors[name]=str(ex)
        want = {f"random{i:02d}":"overlap" for i in [5,12,16,19,21,37,52,57]}
        self.assertEqual(errors,dict(want,random46="fleet"))
        pairs = list(combinations(sc.FAMILIES,2))
        self.assertEqual([w.family(s,60) for s in roster["rule"]],["+".join(a) for a in pairs+pairs[:5]])
        self.assertEqual(sc.interval(0,1,2),[1,1])
        self.assertEqual(sc.interval(0.5,1,2),[1,2])
        self.assertEqual(sc.interval(0.99,1,2),[2,2])

    def test_damage(self):
        s = sc.decode(w.fixture())
        for k,v,why in (("unknown",0,"format"),("seed",True,"format"),("gapS",0,"format"),("why"," ","format"),
                        ("source","runtime","format"),("mode","stock","notice"),("urgent",[3],"target"),
                        ("sizeMm",[260,250,200,210,180,190],"interval"),("recalls",[[1,1,5],[1,1,6]],"target"),
                        ("stops",[[1,0,1],[1,1,1]],"overlap"),("stops",[[3,1,1]],"unit"),
                        ("chargePct",9,"format"),("changes",[dict(order=1,kind="drop",value=2,timeS=0)],"change"),
                        ("failures",[dict(unit="A3",startS=0,lengthS=-1)],"heavy")):
            with self.subTest(key=k),self.assertRaisesRegex(ValueError,why):
                sc.decode(sc.compact(dict(s,**{k:v})))
        with self.assertRaisesRegex(ValueError,"format"):
            sc.decode(w.fixture().replace(b'"seed":',b'"seed":2,"seed":'))
        for t in (599,600,601,-1):
            f = dict(s,fleet=1,failures=[dict(unit="R1",startS=1,lengthS=t)])
            if t in (599,600):
                self.assertEqual(sc.validate(f),f)
            else:
                with self.assertRaisesRegex(ValueError,"fleet"):
                    sc.validate(f)

    def test_frozen_physics_and_reduction(self):
        self.assertEqual(w.FIXTURE.read_bytes(),w.fixture())
        s = sc.decode(w.fixture())
        r = w.translate(s,1)
        self.assertEqual(r["orders"][0]["boxes"],[[311,192,137,3,12]])
        self.assertEqual(r["orders"][1]["boxes"],[[316,202,169,3,6],[268,200,160,20,18]])
        self.assertEqual(r["battery"]["start"],[23400]*2)
        self.assertEqual(w.nominal(r)["orders"],r["orders"])
        self.assertEqual(w.nominal(r)["battery"]["start"],[46800]*2)
        self.assertEqual(w.nominal(r)["asks"],[])
        self.assertEqual(w.translate(dict(s,why="Another title",source="ai"),1),r)
        reduced = r
        for i in [1,1,1,1]:
            reduced = list(candidates(reduced))[i-1]
        self.assertEqual(reduced["orders"][0]["boxes"],[[268,200,160,20,18]])
        self.assertEqual(reduced["ranks"],[2])
        self.assertEqual(list(candidates(reduced)),[])
        for i in [2,4]:
            r = list(candidates(r))[i-1]
        self.assertEqual(len(list(candidates(r))),3)
        self.assertTrue(all(not a["asks"] or len(a["orders"])<2 for a in candidates(r)))

    def test_severity(self):
        d = tiny()
        for field,test in (("lost","loss"),("duplicate","duplicate"),("collisions","collision"),
                           ("traffic","trafficAudit"),("island","islandAudit"),("issues","inventoryAudit"),
                           ("mismatches","armAudit"),("events","eventCount")):
            x = deepcopy(d)
            x["checks"][field] = 1
            x["progress"]["flags"][1]=True
            self.assertEqual(w.measure(x)["test"],test)
            self.assertEqual(w.measure(x)["rank"],4)
        for j,name in enumerate(("pending","horizon","quiet3600","moving3600")):
            x = deepcopy(d)
            x["progress"]["flags"][j]=True
            self.assertEqual(w.measure(x)["test"],name)
            self.assertEqual(w.measure(x)["rank"],3)
        self.assertEqual(w.measure(dict(d,requests=[{"boxId":"a"}]))["test"],"recalledShipment")
        self.assertEqual(w.measure(dict(d,choices=[1]*8))["test"],"requestCount")
        self.assertEqual(w.measure(dict(d,states=["Stored"]))["test"],"terminalCustody")
        self.assertEqual(w.measure(dict(d,report=dict(d["report"],changes=dict(dropped=["a"]))))["test"],
                         "withdrawnShipment")
        self.assertEqual(w.measure({},"rap:WarehouseStalled")["rank"],3)
        self.assertEqual(w.measure({},"other")["rank"],4)

    def test_justification(self):
        d = dict(tiny(),states=["OnPallet"],where=["HOLD"])
        self.assertEqual(w.measure(d)["test"],"excessHandoff")
        d["events"][-1] = "2|90|Rescue|R1|||||"
        d["report"]["faults"] = dict(handling=["90|R1|a|HOLD"],held=["a"])
        self.assertEqual(w.measure(d)["rank"],0)
        d["events"][-1] = "2|90|Rescue|R2|||||"
        self.assertEqual(w.measure(d)["rank"],2)
        d["events"] = ["1|25|Collect|E1|a|P|||","2|30|Convey|E1||P|||handedToHuman"]
        self.assertEqual(w.measure(d)["rank"],2)
        d["labels"] = [dict(boxId="a")]
        self.assertEqual(w.measure(d)["rank"],0)
        d["events"][-1] = "2|30|Recall|A1||P|||handedToHuman"
        self.assertEqual(w.measure(d)["rank"],2)
        d["calls"] = [dict(palletId="P",outcome="handedToHuman",members=["a"],issues=[],same=True)]
        d["checks"]["replayed"] = 1
        self.assertEqual(w.measure(d)["rank"],0)

    def test_thresholds(self):
        s = sc.decode(w.fixture())
        self.assertEqual([w.family(s,k) for k in (10,11,20)],
                         ["battery+heavy","recall+battery+heavy","recall+battery+heavy+oversize"])
        b = w.measure(tiny())
        for t,q,l,triple in [(199,1799,0,False),(200,0,1,False),(299,0,1,False),(300,0,1,True),(199,1800,1,False)]:
            g = w.grade(dict(b,finishS=t,quietS=q),b,s)
            self.assertEqual((g["level"],g["triple"]),(l,triple))
        self.assertEqual(w.grade(dict(b,finishS=200,quietS=1800),b,s)["test"],"quiet1800")
        err = w.measure({},"failed")
        self.assertEqual(w.grade(b,err,s)["key"],"runtime-failed|warehouse|reference")
        self.assertEqual(w.grade(err,err,s)["side"],"challenge")

    def test_curve_and_rejection(self):
        rows = fake_roster()
        result = rep.summarize(rows)
        self.assertEqual(len(result["causes"]),2)
        for src in sc.SOURCES:
            d = result["sources"][src]
            self.assertEqual(d["curve"],[0]+[1]*9+[2]*50)
            self.assertEqual((d["valid"],d["invalid"],d["first"],d["distinct"]),(59,1,2,2))
            self.assertEqual(d["levels"],[55,4,0,0,0])
            self.assertEqual(d["unique"],[0,2,0,0,0])
            self.assertEqual(sum(d["unique"]),d["curve"][-1])
        rows[4],rows[3] = rows[3],rows[4]
        with self.assertRaisesRegex(ValueError,"reordered"):
            rep.summarize(rows)
        with self.assertRaisesRegex(ValueError,"Missing"):
            rep.summarize(rows[:-1])

    def test_unchanged_timing_alerts(self):
        cases = red.read_json(red.FIXTURE.read_bytes())["cases"]
        self.assertEqual(red.FIXTURE.read_bytes(),red.encoded(cases))
        self.assertEqual(len(cases),46)
        self.assertEqual(len(set(t["key"] for t in cases)),46)
        self.assertEqual((sum(sum(t["boxes"]) for t in cases),sum(t["attempts"] for t in cases),
                          sum(len(t["path"]) for t in cases),sum(t["last"] for t in cases)),(126,2251,352,271))
        self.assertEqual([t["name"] for t in cases if not t["path"]],["random13","ai15"])
        inputs = sc.panels()
        for case in cases:
            job = case["name"]
            s = inputs[job[:-2]][int(job[-2:])-1]
            f = red.reduced_row(s,int(job[-2:]),case["path"])
            self.assertEqual(case["boxes"],[len(x["boxes"]) for x in f["orders"]])
            self.assertEqual(f["ranks"],case["ranks"])
            self.assertEqual(case["last"],len(list(candidates(f))))
            self.assertEqual(case["attempts"],case["last"]+sum(case["path"]))
            self.assertEqual(case["level"],1)
            self.assertGreaterEqual(case["finishS"],2*case["baseS"])
            active = red.exposure(f,s)
            self.assertEqual(case["key"],"double|warehouse|"+w.family(active,case["finishS"]))
        with self.assertRaisesRegex(ValueError,"Reduction index"):
            red.reduced_row(sc.decode(w.fixture()),1,[0])
        s = sc.decode(w.fixture())
        x = dict(name="rule01",path=[2,4],last=3,attempts=9,boxes=[1,1],ranks=[1,2],
                 physical=[[311,192,137,3,12],[268,200,160,20,18]])
        red.reduced_evidence(s,x)
        for bad in (dict(x,last=2),dict(x,attempts=10),dict(x,ranks=[2,1]),dict(x,physical=x["physical"][::-1])):
            with self.assertRaisesRegex(ValueError,"Deletion|fixed point"):
                red.reduced_evidence(s,bad)

    def test_last_shipment_is_supplemental(self):
        def history(t):
            return dict(seconds=3,data=dict(report=dict(orders=[dict(shipped=int(bool(t)),shippedS=t)]),
                                        events=[f"1|{t or 1}|Depart||||||","2|500|RobotRecovery|R1|||||"]))
        a,b = history(60),history(90)
        x = dict(valid=True,outcome=dict(challenge=a,baseline=b,grade=dict(level=1,key="same")))
        self.assertEqual(rep.shipment(x),[60,90,"earlier","RobotRecovery"])
        keep = rep.repeat_signature(x)
        x["outcome"]["baseline"]["seconds"] = 7
        self.assertEqual(rep.repeat_signature(x),keep)
        for t,label in ((None,"absent"),(90,"same"),(190,"later")):
            x["outcome"]["challenge"] = history(t)
            self.assertEqual(rep.shipment(x),[t,90,label,"RobotRecovery"])
            self.assertEqual(rep.observation(x),(1,"same"))
            self.assertNotEqual(rep.repeat_signature(x),keep)
        x["outcome"]["challenge"]["data"]["events"].pop(0)
        with self.assertRaisesRegex(ValueError,"Unwitnessed shipment"):
            rep.shipment(x)

    def test_earlier_physical_return(self):
        # A public request acknowledges a prior physical withdrawal. Never fabricate a second move.
        b = "O01-001"
        d = tiny()
        d.update(ids=[b],states=["Returned"],where=["Q1-P01"],rejected=[""],problemIds=[b],
                 orderStates=["Cancelled"],requests=[dict(boxId=b,state="Completed",stage="returning",
                                                          timeS=100,endedS=100,deferred=False)],
                 choices=[[2,2,1,100,101,100,1,1]],plan=dict(desired=["inbound"],ranks=[1],removed=[]),decks=[],
                 events=["1|0|BoxArrival||O01-001||O01|IN-1|accepted","2|5|OrderChange||||O01||returned",
                         "3|60|Return|A1|O01-001|O01-P01||Q1-P01|dropped",
                         "4|100|RecallRequest||O01-001|||Q1-P01|accepted"])
        d["report"].update(events=4,orders=[dict(orderId="O01",state="Cancelled",boxes=1)],
                           recalls=dict(earlyRuns=0,finalRuns=0),
                           changes=dict(kept=[],dropped=[b],records=["5|O01|cancel|O01-001|returned"]))
        d["checks"].update(events=4,ticks=4,poses=0)
        frozen = deepcopy(d)
        with self.assertRaisesRegex(ValueError,"return timing"):
            w.flow.replay(d,fixed=True)
        w.receipt(d)
        self.assertEqual(d,frozen)
        for change in ("cause","id","clock","status","request","place","timing","membership","reassign"):
            bad = deepcopy(d)
            if change=="cause":
                bad["events"][2] = bad["events"][2].replace("dropped","")
            elif change=="id":
                bad["report"]["changes"]["records"] = ["5|O01|drop|O01-002|returned"]
            elif change=="clock":
                bad["report"]["changes"]["records"] = ["70|O01|drop|O01-001|returned"]
            elif change=="status":
                bad["events"][1] = bad["events"][1].replace("returned","kept")
            elif change=="request":
                bad["events"][-1] = bad["events"][-1].replace("accepted","duplicate")
            elif change=="place":
                bad["events"][-1] = bad["events"][-1].replace("Q1-P01","Q2-P01")
            elif change=="timing":
                bad["requests"][0]["endedS"] = 60
            elif change=="membership":
                bad["report"]["changes"]["dropped"] = []
            else:
                bad["events"].insert(3,"5|80|Pick|R1|O01-001|||R1|")
                bad["checks"].update(events=5,ticks=5)
                bad["report"]["events"]=5
            with self.subTest(change=change),self.assertRaisesRegex(ValueError,"withdrawal|return timing"):
                w.receipt(bad)

    def test_wrong_grade_and_type(self):
        s = sc.decode(w.fixture())
        d = tiny()
        a = w.measure(d)
        run = dict(data=d,metrics=a,problem="",trace="",seconds=1)
        g = w.grade(a,a,s)
        pair = dict(challenge=run,baseline=run,grade=g)
        q = dict(name="rule01",source="rule",attempt=1,valid=True,rejection="",outcome=pair)
        self.assertEqual(rep.actual("rule01",q,s),2)
        for field,val in (("level",False),("triple",0),("key","other"),("finishS",101)):
            with self.assertRaisesRegex(ValueError,"Severity"):
                rep.actual("rule01",dict(q,outcome=dict(pair,grade=dict(g,**{field:val}))),s)
        run["metrics"]["allowed"]=1
        with self.assertRaisesRegex(ValueError,"Grading"):
            rep.actual("rule01",q,s)
