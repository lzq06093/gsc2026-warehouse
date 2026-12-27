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
    for line in r["events"]:
        _,_,op,_,b,p,_,target,_ = line.split("|")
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
             rejected=[""]*len(r["ids"]),orderStates=[v["state"] for v in r["report"]["orders"]],
             problemIds=[b for b,q in where.items() if q.startswith("Q")],
             checks=dict(lost=0,duplicate=0,traffic=[],island=[],issues=[],events=len(r["events"]),
                         mismatches=0,replayed=len(r["calls"]),unstable=0,collisions=0,queueEmpty=True),
             progress=dict(flags=[False]*4),rounds=[int(q.split("|")[4]) for q in r.get("bargains",[])])
    for k in r["calls"]:
        k.update(issues=[],same=True)
    return dict(name=name,series="rehearsal",matched=True,equal=True,stalled=False,repeat=["f"*64]*2,data=r)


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
            self.assertEqual(m["stages"]["S10"]["computeVersion"],report.COMPUTE)
        self.assertEqual(len(set(report.NAMES)),51)
        self.assertEqual(report.NAMES[0],"a01_fixed")
        self.assertEqual(report.NAMES[-2:],["b20","gate"])
        self.assertTrue({"tools/exception_report.py","tools/reference_gate4.py","tools/gate4_cases.py",
                         "tools/gate4_audit.py","tools/verify_gate4.py","docs/exception_gate.md",
                         "docs/options.md","docs/review_v45.md","tests/gate4Test.m","tests/fixtures/gate4.json",
                         "tests/fixtures/gate4_b.json"}<=set(pkg.FILES))
        self.assertTrue({"tools/film_gate4.m","tools/compare_gate4.m"}<=set(pkg.MODEL_TOOLS))
        self.assertNotIn("gateOrders",pkg.read_member("tools/compare_gate4.m").decode())
        self.assertEqual(pkg.read_member("src/+rap/probeS10.m").count(b"rap.gateOrders(200)"),1)
        for name in ("gate4Audit","gate4Help","gate4Verdict"):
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
