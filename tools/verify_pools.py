"""Controlled portfolios and timing corruption. Never open an order source."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import ci_inputs
import ci_workflows
import package_t1 as pkg
import pallet_report
import pool_report as report
import reference_figures as figures
import reference_pools as ref
import reference_statistics as stats


def event(rank=1):
    """Independent fixture of the receipt schema for fault injection."""
    inputs = ref.synthetic(rank)
    oracle = ref.prediction((rank,inputs["boxes"]))
    result = deepcopy(oracle["baseline"])
    result["pools"] = []
    for pos,(rate,picks) in enumerate(zip(ref.RATES,oracle["choices"],strict=True),1):
        order = [5,6] if (rank+pos)%2==0 else [6,5]
        records = []
        clocks = []
        for i,g in enumerate(order,1):
            ids = ref.RISK if g==5 else ref.SETS[0]
            clocks.append([i,g,len(ids),.1*i])
            records.extend([[g,*result["raw"][17*(pos-1)+j-1][1:]] for j in ids])
        result["pools"].append(dict(rate=rate,choices=deepcopy(picks),timing=clocks,runs=records))
    return result,oracle,len(inputs["boxes"])


class PoolChecks(unittest.TestCase):
    def test_stage_ownership(self):
        stages = pkg.load_manifest()["stages"]
        self.assertEqual(stages["S12"]["computeVersion"],pallet_report.ALL_STAMP)
        self.assertEqual(pallet_report.POOL_STAMP,"c2d4430e25a0e26f3")
        self.assertNotEqual(pallet_report.POOL_STAMP,pallet_report.STAMPS["S12"])
        self.assertEqual(pkg.dependency_errors("S12",stages["S12"]),[])
        for name in ("poolChoices","auditPools","auditPoolBudget"):
            f = "src/+rap/"+name+".m"
            self.assertEqual({s for s,q in stages.items() if f in q["files"]},{"S1","S12"})
        self.assertIn("tools/compare_pools.m",pkg.MODEL_TOOLS)
        self.assertTrue({"tests/fixtures/pool_choices.json","tests/poolChoiceTest.m","tools/reference_pools.py",
                         "tools/pool_report.py","tools/verify_pools.py"}<=set(pkg.FILES))
        self.assertEqual(stages["S13"]["computeVersion"],pallet_report.FREE_STAMP)
        self.assertEqual(pallet_report.AMPLE_STAMP,"cf54d53ee36e4a3eb")
        self.assertEqual(stages["S11"]["computeVersion"],pallet_report.STAMPS["S11"])

    def test_historical_timers(self):
        historical = ci_workflows.benchmarks()["stages"]["s12"]
        self.assertIn("s12",ci_inputs.FROZEN)
        self.assertEqual(historical["frozen"]["members"],323)
        self.assertEqual(historical["calculation"],pallet_report.STAMPS["S12"])
        self.assertEqual(ci_inputs.configuration("s12",1)["codeVersion"],"v46")
        self.assertEqual(pallet_report.pilot_identity("S12",False,True),("v63",pallet_report.POOL_STAMP))
        with self.assertRaisesRegex(ValueError,"Unexpected pool stage"):
            pallet_report.pilot_identity("S13",False,True)

    def test_portfolios(self):
        self.assertEqual(ref.fixture(),ref.FIXTURE.read_bytes())
        self.assertEqual(ref.SETS,((1,2,3,4,5,14,15,16,17),tuple(range(1,10))))
        self.assertEqual(ref.invented(1)["choices"]["picks"][2][2:5],[2,2,1.])
        self.assertEqual(ref.invented(1)["choices"]["picks"][3][2:5],[6,2,.5])
        self.assertEqual(ref.invented(2)["choices"]["picks"][2][2:5],[2,1,4.])
        self.assertEqual(ref.invented(2)["choices"]["picks"][6][2:5],[14,2,.25])

    def test_hand_cartons(self):
        for i,(box,n,col,cost) in enumerate([([300,240,100,5,1],1,1,0.),
                                             ([900,700,800,5,1],2,1,0.),
                                             ([900,700,150,5,1],1,2,(1/350)*(33/35))],1):
            trial = ref.prediction((i,[box]*(1 if i==1 else 2)))
            for row in trial["choices"][1]["picks"][2:4]:
                self.assertEqual(row[2:4],[col,n])
                self.assertAlmostEqual(row[4],cost,places=14)
        self.assertAlmostEqual(trial["baseline"]["raw"][17][3],(2/35)*(349/350),places=14)

    def test_nonbinding_free(self):
        t = ref.invented(2)
        p = t["choices"]["picks"]
        self.assertEqual([q[7] for q in p],[1]*6+[5,5])
        self.assertEqual(t["choices"]["basis"][0][2],1)
        self.assertEqual([q[9] for q in p],[0]*8)
        self.assertEqual(ref.invented(6)["choices"]["picks"][4][5:],[1,0,1,1,0])

    def test_minimum_relative_ties(self):
        case = ref.invented(4)
        self.assertEqual(case["choices"]["picks"][2][2],14)
        case["costs"][13] += 1e-15
        new = ref.choices(case["counts"],case["costs"],case["free"])
        self.assertEqual(new["picks"][2][2],2)
        self.assertEqual(ref.invented(7)["choices"]["picks"][2][2],2)
        self.assertEqual(ref.invented(3)["choices"]["picks"][2][2],3)

    def test_infeasible_legacy_is_flagged(self):
        q = ref.invented(5)
        profile = q["choices"]
        self.assertEqual(profile["basis"][1],[2,14,1])
        self.assertEqual(profile["picks"][2][4],5.)
        self.assertEqual(profile["picks"][6][4],.1)

    def test_property(self):
        for i in range(1,181):
            f = ref.invented(i)
            for j,(b,r,miss) in enumerate(f["choices"]["basis"]):
                selected = f["choices"]["picks"][2*j]
                valid = [c for c in (1,2,3,4,5,14,15,16,17) if f["counts"][c-1]<=selected[7]]
                self.assertTrue(valid)
                self.assertIn(selected[2],valid)
                self.assertLessEqual(abs(min(f["costs"][c-1] for c in valid)-selected[4]),1e-9)
                if not miss:
                    self.assertLessEqual(abs(min(f["costs"][b-1],f["costs"][r-1])-selected[4]),1e-9)

    def test_corrupt_decisions(self):
        result,oracle,count = event(3)
        ref.observe(result,3,count,oracle)
        for key,change in (("columns",lambda p:p[0].__setitem__(1,6)),
                           ("picks",lambda p:p[2].__setitem__(7,p[2][7]+1)),
                           ("picks",lambda p:p[2].__setitem__(2,17 if p[2][2]!=17 else 2)),
                           ("basis",lambda p:p[0].__setitem__(2,1-p[0][2]))):
            altered = deepcopy(result)
            change(altered["pools"][0]["choices"][key])
            with self.assertRaisesRegex(ValueError,"Pool identity, limit or tie"):
                ref.audit_measured(altered,3,count)
            with self.assertRaisesRegex(ValueError,"Independent pooled selection"):
                ref.observe(altered,3,count,oracle)

    def test_elapsed_damage(self):
        base,_,count = event(4)
        for issue in (0.,-1.,True,float("nan"),float("inf")):
            changed = deepcopy(base)
            changed["pools"][0]["timing"][0][-1] = issue
            with self.assertRaisesRegex(ValueError,"Timing observation"):
                ref.audit_measured(changed,4,count)
        changed = deepcopy(base)
        changed["pools"][1]["runs"][3][1] = 10
        with self.assertRaisesRegex(ValueError,"Timed input differs"):
            ref.audit_measured(changed,4,count)
        changed = deepcopy(base)
        changed["pools"][3]["timing"].reverse()
        with self.assertRaisesRegex(ValueError,"Timing observation"):
            ref.audit_measured(changed,4,count)

    def test_preserved_original_choices(self):
        item,oracle,_ = event(2)
        report.old_methods_match([oracle["baseline"]],[item])
        item["selection"][29][5] += 1e-15
        with self.assertRaisesRegex(ValueError,"Original E2"):
            report.old_methods_match([oracle["baseline"]],[item])

    def test_metadata(self):
        x = stats.plan()
        self.assertEqual(x["schema"],"rap-analysis/5")
        a = x["primary"]["E2"]
        self.assertEqual((a["first"],a["second"],a["rate"],a["cap"],a["seed"],a["confidence"]),
                         ("M1R","B1",.03,"plus1",20275002,.975))
        self.assertEqual(x["primary"]["E2Pool"],dict(a,first="M1RB",second="B1B2"))
        self.assertEqual(x["descriptive"]["E2Bound"],dict(a,first="M1RB",confidence=.95))
        self.assertEqual(x["poolAmendment"]["timing"],"after-gate-1-and-pilot-before-final")
        self.assertEqual(x["poolAmendment"]["otherConditions"],"exploratory")
        self.assertEqual(x["poolAmendment"]["e2Family"]["confidence"],.95)

    def test_malformed_table(self):
        for values in ([0.]*16,[0.]*16+[float("inf")],[0.]*16+[-1.]):
            with self.assertRaisesRegex(ValueError,"Pool inputs"):
                ref.choices([1]*17,values,2)
        with self.assertRaisesRegex(ValueError,"Pool inputs"):
            ref.choices([2]*17,[0.]*17,1)

    def test_paired_source_guards(self):
        items = [event(i)[0] for i in range(1,3)]
        def repeat(rows):
            return (rows*25)[:50]
        r = repeat(items)
        def data(more):
            import io,csv
            f = report.files(r,[1.]*50,more)
            return list(csv.DictReader(io.StringIO(next(iter(f.values())).decode("ascii"))))
        before,after = data(False),data(True)
        with patch.object(figures,"tagged",side_effect=lambda _,n,m:after if "pool" in n else before):
            self.assertEqual(len(figures.pool_data(None,1,"pilot")),50)
            saved = after[0]["M1RBSeconds"]
            after[0]["M1RBSeconds"] = "0"
            with self.assertRaisesRegex(ValueError,"Timing observation"):
                figures.pool_data(None,1,"pilot")
            after[0]["M1RBSeconds"] = saved
            after[0]["B1_plus1"] = "forged"
            with self.assertRaisesRegex(ValueError,"Historical E2 fields"):
                figures.pool_data(None,1,"pilot")

    def test_archived_prefix_extracts_only_one_object(self):
        import json
        import archived_prefix as prefix
        self.assertIn("tools/archived_prefix.py",pkg.FILES)
        chosen = {"number":3,"braces":["}",'"word"\\{',{"token":"{x"}]}
        selected = json.dumps(chosen).encode("ascii")
        blob = b'{"00000000":broken,"00000001": '+selected+b',"00000002":{"f":1}}'
        with patch.object(prefix,"read_json",wraps=prefix.read_json) as decode:
            self.assertEqual(prefix.object_at(blob,"00000001"),chosen)
            decode.assert_called_once_with(selected)
        for raw,key,reason in [(blob,"0000000","key"),(blob,"12345678","one historical"),
                               (blob+blob,"00000001","one historical"),(blob[:32],"00000001","Unterminated")]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError,reason):
                prefix.object_at(raw,key)
        self.assertEqual(prefix.field(b'{"gate1Ids":["ok"],"other":broken}',"gate1Ids"),["ok"])
        with self.assertRaisesRegex(ValueError,"Unknown split field"):
            prefix.field(b'{}',"other")

    def test_archived_prefix_has_no_read_fallback(self):
        import archived_prefix as prefix
        key = prefix.OPTION
        with patch.dict(prefix.os.environ,{key:"1"}), patch.object(prefix.local,"preflight") as full:
            for stage,write in [("S2",False),("S7",True),("S8",False)]:
                with self.assertRaisesRegex(ValueError,"read-only gate"):
                    prefix.expected(None,stage,write)
            for name in ("rehearsal","other"):
                with self.assertRaisesRegex(ValueError,"historical gate replay"):
                    prefix.selected(None,name)
            with patch.object(prefix,"selected",side_effect=ValueError("bad receipt")):
                with self.assertRaisesRegex(ValueError,"bad receipt"):
                    prefix.expected(None,"S6",False)
            full.assert_not_called()
        with patch.dict(prefix.os.environ,{key:"mistyped"}), self.assertRaisesRegex(ValueError,"Unknown archive"):
            prefix.enabled()
        with patch.dict(prefix.os.environ,{key:"0"}), patch.object(prefix.local,"preflight") as full:
            prefix.expected("synthetic","S7",False)
            full.assert_called_once_with("synthetic","S7")

    def test_archived_prefix_checks_both_receipts(self):
        import archived_prefix as prefix
        import json
        source = pkg.read_member("tools/run_local.py")
        old = prefix.contract(source)
        self.assertNotEqual(old,prefix.contract(source.replace(b"(43, 14)",b"(43, 13)")))
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            prefix.contract(b"")
        with self.assertRaisesRegex(ValueError,"checksum mismatch"):
            prefix.checked(pkg.ROOT/"tools"/"run_local.py","1"*64)
        ids = [f"{n:08d}" for n in range(900)]
        keys = [ids[k-1] for k in prefix.orders.seeded_order(len(ids),prefix.orders.SEED)[50:250]]
        data = dict(uniqueCount=len(ids),uniqueIds=ids,gate1Ids=keys)
        for bad,reason in [({},""),({"uniqueCount":899},"counts"),({"uniqueIds":ids[::-1]},"eligibility"),
                           ({"gate1Ids":keys[::-1]},"ranks")]:
            signed = json.dumps({**data,**bad}).encode("ascii")
            with patch.object(prefix.local,"REQUIRED_COUNTS",{"uniqueCount":900}), \
                    patch.object(prefix.local,"IDS_SHA256",prefix.orders.ids_digest(ids)), \
                    patch.object(prefix,"receipt",side_effect=[None,signed]) as archived:
                if reason:
                    with self.assertRaisesRegex(ValueError,reason):
                        prefix.gate_keys()
                else:
                    self.assertEqual(prefix.gate_keys(),keys)
                self.assertEqual([q.args for q in archived.call_args_list],
                                 [("v29","S7",prefix.PREFLIGHT),("v09","S2",prefix.SPLIT)])

    def test_archived_prefix_risks_and_cartons(self):
        import archived_prefix as prefix
        rows = {f"{n:08d}":{"item_sequence":list(range(n%19+10))} for n in range(200)}
        with patch.dict(prefix.os.environ,{prefix.OPTION:"1"}), patch.object(prefix,"selected",return_value=rows), \
                patch.object(prefix.orders,"recall",wraps=prefix.orders.recall) as generate:
            observed = prefix.expected(None,"S6",False)["orders"]
            self.assertEqual([x["orderId"] for x in observed],list(rows))
            self.assertEqual([x["boxCount"] for x in observed],[i%19+10 for i in range(200)])
            self.assertEqual([call.args[2] for call in generate.call_args_list],list(range(100051,100251)))
            self.assertEqual(prefix.expected(None,"S7",False)["orders"],[q["item_sequence"] for q in rows.values()])
            self.assertEqual(generate.call_count,200)

    def test_archived_prefix_windows(self):
        import archived_prefix as prefix
        import reference_flow_gate as flow
        import gate4_cases
        import io,contextlib
        cells = [(f"{n:08d}",{"item_sequence":{"1":{"length/mm":n+1,"width/mm":90,
                  "height/mm":80,"weight/kg":3}}}) for n in range(200)]
        keys = [k for k,_ in cells]
        source = prefix.local.ROOT/"data"/"raw"/prefix.local.DATA_NAME
        records = dict(cells)
        def selection(items,_):
            return {"unique":len(items)},sorted(items)
        with patch.dict(prefix.os.environ,{prefix.OPTION:"1"}), patch.object(prefix,"gate_keys",return_value=keys), \
                patch.object(prefix,"checked",return_value=b"synthetic"), \
                patch.object(type(source),"stat") as stat, patch.object(prefix.orders,"select",side_effect=selection), \
                patch.object(type(source),"resolve",return_value=source), patch.object(prefix.local,"file_digest",return_value=prefix.local.DATA_SHA256), \
                patch.object(prefix,"object_at",side_effect=lambda _,key:records[key]) as decode, \
                contextlib.redirect_stdout(io.StringIO()):
            stat.return_value.st_size = prefix.local.DATA_BYTES
            for series,start,stop in (("gate",0,60),("repeat",60,120),("gate1",0,200)):
                decode.reset_mock()
                if series=="gate1":
                    self.assertEqual(list(prefix.selected(source,series)),keys)
                else:
                    group = flow.dataset(source,series)
                    self.assertEqual(list(group),list(range(start+1,stop+1)))
                    self.assertTrue(all(row==((n,90,80,3),) for n,row in group.items()))
                self.assertEqual([q.args[1] for q in decode.call_args_list],keys[start:stop])
            for attempt in ("gate","repeat"):
                decode.reset_mock()
                group = gate4_cases.dataset(source,attempt)
                self.assertEqual(list(group),list(range(121,201)))
                self.assertTrue(all(row==((n,90,80,3),) for n,row in group.items()))
                self.assertEqual([q.args[1] for q in decode.call_args_list],keys[120:200])
            stat.return_value.st_size -= 1
            with self.assertRaisesRegex(ValueError,"size"):
                prefix.selected(source,"gate1")
