"""Gate-four synthetic evidence, independent rule mutations, archive and holdout guards."""
from copy import deepcopy
import json
import re
import unittest
from unittest.mock import patch
from pathlib import Path

import package_t1 as pkg
import run_local as local
import gate4_cases as g
import gate4_audit as audit
import reference_gate4 as ref
import exception_report as report


def physical(expected,name):
    """Build a small negative-test ledger only from the supplied history."""
    r = deepcopy(expected)
    where = {}
    states = {}
    rejected = {}
    for line in r["events"]:
        _,_,op,_,b,p,_,target,reason = line.split("|")
        if op=="BoxArrival" and target=="HOLD":
            rejected[b] = reason
            where[b],states[b] = "HOLD","Held"
        if op in ("Place","Collect"):
            where[b],states[b] = p,"Shipped"
        if op in ("Return","Sort") or (op=="Drop" and target=="RET"):
            where[b],states[b] = target,"Returned"
    held = r["report"].get("faults",{}).get("held",[])
    for b in held:
        states[b],where[b] = "Held","HOLD"
    for b in r["report"].get("changes",{}).get("kept",[]):
        states[b],where[b] = "Stored",next(iter(g.grid.SLOTS))
    r.update(states=[states[b] for b in r["ids"]],where=[where[b] for b in r["ids"]],
             rejected=[rejected.get(b,"") for b in r["ids"]],orderStates=[v["state"] for v in r["report"]["orders"]],
             problemIds=[b for b,q in where.items() if q.startswith("Q")],
             checks=dict(lost=0,duplicate=0,traffic=[],island=[],issues=[],events=len(r["events"]),
                         mismatches=0,replayed=len(r["calls"]),unstable=0,collisions=0,queueEmpty=True),
             progress=dict(flags=[False]*4),rounds=[int(q.split("|")[4]) for q in r.get("bargains",[])])
    for k in r["calls"]:
        k.update(issues=[],same=True)
    return dict(name=name,series=r["plan"]["series"],matched=True,equal=True,stalled=False,repeat=["f"*64]*2,data=r)


class Gate4Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {}
        for path in [ref.FIXTURE,ref.FIXTURE.with_name("gate4_b.json")]:
            for item in json.loads(path.read_bytes())["cases"]:
                cls.rows[item["name"]] = item["reference"]

    def test_scope(self):
        m = pkg.load_manifest()
        self.assertEqual(m["framework"]["version"],report.FRAMEWORK)
        self.assertEqual(list(m["stages"])[-1],"S10")
        self.assertEqual(pkg.dependency_errors("S10",m["stages"]["S10"]),[])
        self.assertEqual(set(m["stages"]["S10"]["files"]),{pkg.FROZEN}|{
            s.split(": ")[-1] for s in pkg.dependency_errors("S10",{"files":[pkg.FROZEN]})})
        self.assertEqual(local.JUDGES["S10"],local.judge_s10)
        if pkg.RELEASE==ref.RELEASE:
            self.assertEqual(m["stages"]["S10"]["computeVersion"],report.REPEAT_COMPUTE)
            self.assertEqual(report.COMPUTE,"cb80caf56a5ecc870")
        self.assertEqual(len(set(report.NAMES)),51)
        self.assertEqual(report.NAMES[0],"a01_fixed")
        self.assertEqual(report.NAMES[-2:],["b20","gate"])
        self.assertTrue({"tools/exception_report.py","tools/reference_gate4.py","tools/gate4_cases.py",
                         "tools/gate4_audit.py","tools/verify_gate4.py","docs/exception_gate.md",
                         "docs/options.md","docs/review_v45.md","tests/gate4Test.m","tests/fixtures/gate4.json",
                         "tests/fixtures/gate4_b.json","tests/fixtures/gate4_transfer.json",
                         "tests/fixtures/gate4_brake.json"}<=set(pkg.FILES))
        self.assertTrue({"tools/film_gate4.m","tools/compare_gate4.m"}<=set(pkg.MODEL_TOOLS))
        self.assertNotIn("gateOrders",pkg.read_member("tools/compare_gate4.m").decode())
        self.assertEqual(pkg.read_member("src/+rap/probeS10.m").count(b"rap.gateOrders(200)"),1)
        for name in ("gate4Audit","gate4Help","gate4Verdict","gate4Diversion"):
            self.assertNotRegex(pkg.read_member("src/+rap/"+name+".m").decode(),
                                r"rap\.(?:runWarehouse|decideWarehouse|gate4Case|applyWarehouse|supplyRound)")
        self.assertNotRegex(pkg.read_member("tools/film_gate4.m").decode(),
                            r"rap\.(?:runWarehouse|gateOrders|gate4Case|tuningOrders)")

    def test_design(self):
        self.assertEqual(ref.fixture(),ref.FIXTURE.read_bytes())
        self.assertEqual(ref.fixture(1),ref.FIXTURE.with_name("gate4_b.json").read_bytes())
        self.assertEqual(g.identity("a10_fixed","gate")[2],[193,194,195,196,197])
        self.assertEqual(g.identity("b20","gate")[2],[197,198,199,200,121])
        self.assertEqual(g.identity("b20","repeat")[3],2027212000)
        self.assertEqual(g.identity("a01_fixed","repeat")[3],2027200100)
        for name in g.NAMES:
            self.assertTrue(all(121<=x<=200 for x in g.identity(name,"gate")[2]))
            self.assertTrue(all(1<=x<=50 for x in g.identity(name,"rehearsal")[2]))
        with self.assertRaises(ValueError):
            g.identity("a11_fixed","gate")
        with self.assertRaises(ValueError):
            g.identity("b21","repeat")
        self.assertEqual(self.rows["a01_fixed"]["inputSha"],
                         "a79c9af16daaae43bc28868588a3fe57c330f0de6def02c72b237cc87c8a9004")
        self.assertEqual(self.rows["a01_fixed"]["arrivals"][:5],[10,20,30,40,80])
        self.assertEqual(self.rows["a07_fixed"]["stops"],[[7,4200,120],[6,4800,180]])
        self.assertEqual([x["timeS"] for x in self.rows["a07_fixed"]["requests"]],[4500,5400])

    def test_occupied_windows(self):
        job = "Store|2|O01-001|8|1|6|5|3|18|39|B1|K1-IN"
        self.assertEqual(g.target({"jobs":[job]},2,2027110200),(28,["R2","O01-001",18,39,1,1]))
        events = ["1|59|Place|A2|O02-001|O02-P01||O02-P01|","2|79|Place|A2|O02-002|O02-P01||O02-P01|closed"]
        self.assertEqual(g.target({"events":events},5,2027110500),(70,["A2","O02-002",61,79,1,1]))
        r = self.rows["b02"]
        self.assertEqual(r["script"],["witness|187|R5|O04-005|178|197|30|39","fail|R5|187|900"])
        self.assertEqual(r["report"]["faults"]["handling"],["787|R5|O04-005|HOLD"])
        self.assertEqual(self.rows["b05"]["script"][0],"witness|271|A2|O02-001|262|280|1|4")
        self.assertEqual(self.rows["b15"]["report"]["recalls"]["completed"],10)
        self.assertEqual([x[0] for x in self.rows["b18"]["side"]["items"]],[11,8,11,11])
        self.assertEqual([x[0] for x in self.rows["b20"]["side"]["items"]],[8,11,11,11])
        self.assertIn("332|A1|O02-P01|300",self.rows["b20"]["report"]["faults"]["restart"])

    def test_pair_damage(self):
        a = [physical(self.rows[name],name) for name in g.NAMES[:3]]
        self.assertTrue(all(all(row) for row in audit.conditions(a,False)[0].values()))
        for k,why in enumerate([0,1,1,1,2,3,3]):
            rows = deepcopy(a)
            x = rows[2]["data"]
            if k==0:
                x["inputSha"] = "0"*64
            elif k==1:
                x["fair"]["pallets"] += 1
            elif k==2:
                x["fair"]["poses"].pop()
            elif k==3:
                x["fair"]["erc"] += 1e-14
            elif k==4:
                x["checks"]["duplicate"] = 1
            elif k==5:
                x["rounds"][0] = 4
            else:
                rows[2]["repeat"][1] = "1"*64
            self.assertFalse(audit.conditions(rows,False)[0][g.NAMES[2]][why])

    def test_recovery_damage(self):
        for k,(case,why) in enumerate([("b19",0),("b19",1),("b19",2),("b02",3),("b02",3),
                                      ("b19",4),("b19",5),("b18",4),("b05",1),("b19",4),
                                      ("b02",3),("b19",2)]):
            row = physical(self.rows[case],case)
            self.assertEqual(audit.conditions([row],False)[0][case],[True]*6)
            x = row["data"]
            if k==0:
                x["progress"]["flags"][2] = True
            elif k==1:
                x["checks"]["collisions"] = 1
            elif k==2:
                x["states"][x["choices"][0][2]-1] = "Shipped"
            elif k==3:
                x["report"]["faults"]["calls"]["robot"] = 2
            elif k==4:
                x["report"]["faults"]["handling"].clear()
            elif k==5:
                x["states"][x["states"].index("Shipped")] = "Returned"
            elif k==6:
                row["matched"] = False
            elif k==7:
                x["side"]["items"][1][0] = 11
            elif k==8:
                x["script"][0] = x["script"][0].replace("|271|","|272|")
            elif k==9:
                x["events"] = [e for e in x["events"] if "|again" not in e]
            elif k==10:
                x["report"]["faults"]["manualMoves"] += 1
            else:
                target = x["choices"][0][2]-1
                x["requests"][0]["state"] = "HandedToHuman"
                x["states"][target] = "Shipped"
                x["where"][target] = "HOLD"
            self.assertFalse(audit.conditions([row],False)[0][case][why])

    def test_rotation_and_transfer(self):
        for k in g.NAMES:
            self.assertEqual(g.identity(k,"gate")[2],g.identity(k,"repeat")[2])
            self.assertEqual(g.identity(k,"rehearsal")[2],g.identity(k,"practice")[2])
            self.assertEqual(g.identity(k,"repeat")[3],g.identity(k,"practice")[3])
        self.assertEqual(ref.transfer_fixture(),ref.FIXTURE.with_name("gate4_transfer.json").read_bytes())
        r = json.loads(ref.transfer_fixture())["cases"]
        self.assertEqual(r[0]["reference"]["side"]["items"],[[11,30,0,4860,5400,0]])
        self.assertEqual(r[1]["reference"]["side"]["items"],[[11,10,0,1260,1800,0]])
        self.assertEqual(r[2]["reference"]["side"]["items"],[[8,10,0,-1,243,0]])
        self.assertEqual(r[4]["reference"]["side"]["sentAsItem"],["O01-003","O01-001","O01-002"])
        for trial in r:
            obs = physical(trial["reference"],trial["name"])
            self.assertTrue(all(audit.evidence(obs["data"])[0]))

    def test_unroutable_screen(self):
        trials = ref.small(1)
        rank = g.identity("b06","practice")[2][0]
        trials[rank] = ((2001,300,320,10),)+trials[rank][1:]
        r = g.compute("b06","practice",trials)
        self.assertEqual(r["side"]["items"][0][0],g.wide.HUMAN)
        flags,_ = audit.evidence(physical(r,"b06")["data"])
        self.assertEqual([flags[k] for k in (1,3,4)],[False]*3)
        old = g.compute("b06","rehearsal",trials)
        self.assertNotIn("side",old)
        self.assertEqual(audit.evidence(physical(old,"b06")["data"])[0],[True,False,True,False,True])

    def test_transfer_damage(self):
        items = json.loads(ref.transfer_fixture())["cases"]
        for bad in range(13):
            row = items[2 if bad in (8,9) else 4]
            d = physical(row["reference"],row["name"])["data"]
            side = d["side"]
            if bad==0:
                side["sentAsItem"].pop()
            elif bad==1:
                side["sentAsItem"].reverse()
            elif bad==2:
                side["sentAsItem"][1] = side["sentAsItem"][0]
            elif bad==3:
                side["items"][0][5] = 1
            elif bad==4:
                side["items"][0][0] = g.wide.HUMAN
            elif bad==5:
                side["log"] = [x for x in side["log"] if x[1]!=g.wide.DEPART]
            elif bad==6:
                side["log"] = [x for x in side["log"] if x[1]!=g.wide.LOAD]
            elif bad==7:
                side["log"][0][0] += 1
            elif bad==8:
                side["items"][0][0] = g.wide.SENT
            elif bad==9:
                side["log"] = [x for x in side["log"] if x[1]!=g.wide.ASK]
            elif bad==10:
                d["states"][0] = "Shipped"
            elif bad==11:
                d["rejected"][0] = "invalid"
            else:
                del d["side"]
            flags,_ = audit.evidence(d)
            self.assertFalse(flags[1],bad)
            self.assertFalse(flags[3],bad)
            self.assertFalse(flags[4],bad)

    def test_braking_transfer(self):
        import math
        data = json.loads(ref.braking_fixture())
        self.assertEqual(ref.braking_fixture(),ref.FIXTURE.with_name("gate4_brake.json").read_bytes())
        x = data["reference"]
        side = x["side"]
        self.assertEqual([entry[0] for entry in side["items"]],[g.wide.RETURNS]*2)
        leg = side["legs"][3]
        self.assertEqual(leg[:2],[144,148])
        self.assertEqual(leg[4:6],side["legs"][4][2:4])
        self.assertEqual(leg[4:6],[6936.170212765958,6744.68085106383])
        audit.match_side(x,side)
        damaged = deepcopy(side)
        damaged["legs"][3][4] = math.nextafter(leg[4],-math.inf)
        with self.assertRaisesRegex(ValueError,"Exact carrier coordinates"):
            audit.match_side(x,damaged)
        # Compare both integrations independently for every pair of docks and interior second.
        points = [g.wide.abscissa(p) for p in range(g.wide.ENTER,g.wide.EXIT+1)]
        total = 0
        for start in points:
            for finish in points:
                first = g.wide.Journey(0,start,finish,1)
                candidate = g.RecordedJourney(0,start,finish,1)
                for tick in range(1,first.duration):
                    a,b = first.brake(tick)[0],candidate.brake(tick)[0]
                    self.assertEqual(a[:2]+a[6:],b[:2]+b[6:])
                    self.assertLess(max(abs(s-t) for s,t in zip(a[2:6],b[2:6])),1e-10)
                    total += 1
        self.assertGreater(total,400)

    def test_frozen_attempt(self):
        from tempfile import TemporaryDirectory
        self.assertEqual(report.attempt(report.COMPUTE),"gate")
        self.assertEqual(report.attempt(report.REPEAT_COMPUTE),"repeat")
        self.assertNotEqual(report.REPEAT_COMPUTE,report.COMPUTE)
        self.assertEqual(ref.ACTIVE,"repeat")
        self.assertEqual(local.sha(pkg.read_member("src/+rap/gate4Scenario.m")),
                         "de309ff7a36af4604375297dbb12d16f2934607979ec175b2bf3418eab8bc802")
        with self.assertRaisesRegex(ValueError,"Unknown S10"):
            report.attempt("c"+"0"*16)
        base = pkg.ROOT/"out"
        base.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=base) as temp, patch.object(local,"ROOT",Path(temp)), \
                patch.object(local,"RELEASE",ref.RELEASE), \
                patch.object(local,"stage_versions",return_value={"S10":report.REPEAT_COMPUTE}), \
                patch.object(ref.gen,"dataset",return_value={}) as source, patch.object(ref,"export") as export:
            root = Path(temp)
            case = root/"out"/"local"/"new"
            code = case/"p1"
            attempt = code/"src"/"+rap"/"gate4Attempt.m"
            attempt.parent.mkdir(parents=True)
            attempt.write_text('series = "repeat";',encoding="ascii")
            dist = root/"dist"
            dist.mkdir()
            a = dist/"p1_code_v45_repeat.zip"
            a.write_bytes(b"second")
            digest = local.file_digest(a)
            def prepare():
                local.prepare_exceptions(root/"unused",code,case,digest)
            with self.assertRaisesRegex(local.InputError,"original S10"):
                prepare()
            (case.parent/"S10-gate.lock").write_text("old "+report.FIRST_CODE,encoding="ascii")
            prior = dist/"T2_v45_S10_local_results.zip"
            prior.write_bytes(b"fixture")
            with self.assertRaisesRegex(local.InputError,"original S10"):
                prepare()
            with patch.object(report,"FIRST_ARCHIVE",local.file_digest(prior)), \
                    patch.object(report,"open_bundle",return_value=({},{"series":"gate","qualified":True})) as earlier:
                with self.assertRaisesRegex(local.InputError,"unsuccessful"):
                    prepare()
                earlier.return_value = {},{"series":"gate","qualified":False}
                cert = root/"out"/"autopilot"/"v45-regression-repeat.json"
                cert.parent.mkdir(parents=True)
                cert.write_text('{"check":20}',encoding="ascii")
                with patch.object(ref,"prior_certificate",return_value={"check":20}):
                    source.assert_not_called()
                    export.side_effect = lambda data,series,folder: folder.mkdir(parents=True)
                    prepare()
                    with self.assertRaisesRegex(local.InputError,"attempt exists"):
                        prepare()
                    (dist/"T2_v45_S10_local_results_2.zip").write_bytes(b"new")
                    with self.assertRaisesRegex(local.InputError,"no second result"):
                        prepare()
                    source.assert_called_once_with(root/"unused","repeat")
                    export.assert_called_once_with({},"repeat",code/"out"/"exception-reference")

    def test_guard(self):
        with self.assertRaisesRegex(ValueError,"S10 summary"):
            report.validate({},ref.RELEASE,"broken")
        with self.assertRaisesRegex(ValueError,"workers|directory"):
            ref.export({},"rehearsal",Path("."),13)
        with self.assertRaisesRegex(ValueError,"trial|Trial|Job order"):
            audit.verdict([])
        with self.assertRaisesRegex(ValueError,"20 pairs"):
            ref.baseline(Path("."),[])
        with patch.object(local,"collect_result",return_value=(None,{"status":"CONTINUE","probes":[]},[])), \
                patch.object(local,"run_batch") as launch:
            local.continue_station("S10",[],Path("."),{},None,1,report.COMPUTE,0,False,0)
            launch.assert_not_called()
        self.assertFalse(local.judge_s10({},ref.RELEASE,None)["local_dev_check"])

    def test_options(self):
        text = pkg.read_member("docs/options.md").decode()
        rows = re.findall(r"^\| (\w+) \| ([^|]+) \| ([^|]+) \| \[.+?\]\((.+?)\) \|$",text,re.M)
        self.assertEqual(len(rows),18)
        self.assertEqual(len({r[0] for r in rows}),18)
        code = "\n".join(pkg.read_member("src/+rap/"+n+".m").decode() for n in
                         ("openWarehouse","runWarehouse","openCart","openBattery","openChanges","openSupply",
                          "openFaults","prioritySetup"))
        for key,default,requires,path in rows:
            self.assertIn("docs/"+path,pkg.FILES)
            self.assertIn("'"+key+"'",code)
        self.assertIn("robots = 3;",code)
        self.assertIn("count = numel(map.slots);",code)
        self.assertIn("planner = @rap.warehousePlan;",code)
        self.assertIn("W.arm = @rap.warehouseArm;",code)
        self.assertIn('method=="fixed"',code)
        self.assertIn("q.capacity = 13*3600;",code)
