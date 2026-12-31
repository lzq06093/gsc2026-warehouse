"""Directional, interval, pairing and figure controls without reading raw observations."""
from copy import deepcopy
import json
import math
import unittest
from unittest.mock import Mock,patch

import figure_report as charts
import interval_report as report
import make_tables as tables
import package_t1 as pkg
import reference_figures as figs
import reference_statistics as stats


class StatisticsChecks(unittest.TestCase):
    def test_registration(self):
        self.assertTrue({"tools/compare_statistics.m","tools/make_figures.m"}<=set(pkg.MODEL_TOOLS))
        files = {"src/+rap/"+name+".m" for name in ("pairedSummary","analysisPlan","intervalCase","claimAnalysisOutput",
                 "figureControls","figureSources","figureSamples","figureRaster","drawFigure","FigurePage","writeFigureData")}
        files.update({"config/analysis_plan.json","tests/statisticsTest.m",
                      "tests/fixtures/statistics.json","tests/fixtures/figure_numbers.json"})
        spec = pkg.load_manifest()["stages"]
        self.assertTrue(files<=set(spec["S1"]["files"]))
        self.assertTrue(all(not files.intersection(v["files"]) for k,v in spec.items() if k!="S1"))
        self.assertTrue({"docs/analysis_plan.md","tools/reference_statistics.py","tools/interval_report.py",
                         "tools/verify_statistics.py","tools/reference_figures.py","tools/figure_report.py",
                         "tools/make_tables.py"}<=set(pkg.FILES))
        for name in files:
            self.assertNotRegex(pkg.read_member(name).decode("ascii"),
                                r"\b(?:loadBedBpp|finalOrders|tuningOrders|gateOrders|runWarehouse|comparePlans)\(")

    def test_unique_destinations(self):
        for script in ("tools/compare_statistics.m","tools/make_figures.m"):
            src = pkg.read_member(script).decode("ascii")
            self.assertEqual(src.count("rap.claimAnalysisOutput(folder)"),1)
            self.assertLess(src.index("rap.claimAnalysisOutput(folder)"),src.index("fopen("))
        with self.assertRaisesRegex(ValueError,"Distinct warehouse logs"):
            stats.compare_aux(None,[stats.FIXTURE,stats.FIXTURE.parent/".."/"fixtures"/stats.FIXTURE.name])
        with self.assertRaisesRegex(ValueError,"Distinct warehouse logs"):
            stats.compare_aux(None,[])

    def test_locked_contrasts(self):
        plan = stats.plan()
        self.assertEqual(plan["interval"],"bca")
        c = plan["primary"]
        # Pin every pre-amendment contrast, including the prior E4 reference.
        self.assertEqual([(p["first"],p["second"],p["metric"],p["seed"]) for p in
                          (c["E2"],c["E3"],plan["reference"]["E4TwoTables"])],
                         [("M1R","B1","ERC",20275002),("twoway","fixed","sealS",20275003),
                          ("local","rebuild","seconds",20275004)])
        self.assertEqual(plan["reference"]["E4Ample"],dict(plan["reference"]["E4TwoTables"],second="rebuildAmple"))
        self.assertEqual(c["E4"],dict(plan["reference"]["E4TwoTables"],second="rebuildFree",confidence=.975))
        self.assertEqual(c["E3Feed3"],dict(c["E3"],design=10,feedLimit=3))
        self.assertEqual(c["E3"]["confidence"],.975)
        self.assertEqual((c["E2"]["cap"],c["E2"]["pairedLimit"],c["E2"]["rate"]),("plus1","B1_actual",.03))
        self.assertEqual((c["E3"]["design"],c["E3"]["robots"],c["E3"]["mode"]),(5,7,"through"))
        self.assertEqual((c["E4"]["tier"],c["E4"]["requested"]),("lower",1))
        with self.assertRaisesRegex(ValueError,"Analysis mode"):
            stats.plan("auto")
        unselected = stats.FIXTURE.with_name("analysis_undecided.json")
        self.assertIn("tests/fixtures/"+unselected.name,pkg.FILES)
        self.assertEqual(stats.sha256(unselected.read_bytes()).hexdigest(),stats.SHA)
        self.assertEqual(stats.PLAN.read_bytes(),unselected.read_bytes().replace(b'"undecided"',b'"bca"'))
        with self.assertRaisesRegex(ValueError,"Choose the primary"):
            stats.plan("formal",unselected)
        with self.assertRaisesRegex(ValueError,"Formal results remain locked"):
            stats.plan("formal")
        obj = Mock()
        obj.is_file.return_value = True
        obj.resolve.return_value = obj
        raw = stats.PLAN.read_bytes()
        for name in stats.METHODS:
            obj.read_bytes.return_value=unselected.read_bytes().replace(b"undecided",name.encode())
            self.assertEqual(stats._validated_plan("formal",obj)["interval"],name)
            if name!="bca":
                with self.assertRaisesRegex(ValueError,"Primary interval must be BCa"):
                    stats.plan("pilot",obj)
        for a,b,why in ((b'"E2"',b'"E7"',"Unapproved"),(b'"local"',b'"restore"',"Unapproved"),
                        (b'0.95',b'0.94',"Unapproved"),(b'0.03',b'0.05',"Unapproved"),
                        (b'"bca"',b'"best"',"Unknown"),(b'"interval":',b'"interval":1,"interval":',"Duplicate")):
            obj.read_bytes.return_value = raw.replace(a,b)
            with self.subTest(key=a),self.assertRaisesRegex(ValueError,why):
                stats.plan("pilot",obj)

    def test_block_before_open(self):
        raw=stats.PLAN.read_bytes()
        fake=stats.FIXTURE.with_name("analysis_undecided.json").read_bytes()
        for plan,mode,why in [(raw,"formal","Formal results remain locked"),(fake,"formal","Choose the primary"),
                (raw.replace(b'"bca"',b'"percentile"'),"pilot","Primary interval must be BCa"),
                (raw.replace(b'"bca"',b'"best"'),"pilot","Unknown interval"),
                (raw.replace(b'"draws": 10000',b'"draws": 9999'),"pilot","Unapproved analysis plan")]:
            with self.subTest(reason=why),patch.object(type(stats.PLAN),"read_bytes",return_value=plan), \
                 patch.object(figs,"read",side_effect=AssertionError("No read permitted")) as reader:
                for action,args in ((figs.build,(None,mode)),(figs.check_e2,(None,None,mode)),
                                    (tables.pair_tables,(None,mode)),(tables.pool_tables,(None,None,mode)),
                                    (tables.documents,(None,None,None,mode)),(charts.verify,(None,mode,None))):
                    with self.assertRaisesRegex(ValueError,why):
                        action(*args)
                reader.assert_not_called()
        with patch.object(figs,"read",side_effect=AssertionError("No read permitted")) as reader:
            with self.assertRaisesRegex(ValueError,"Formal results remain locked"):
                figs.tagged(None,"mock","formal")
            reader.assert_not_called()

    def test_primary_labels_match_the_bounds(self):
        pairs = {"E2":dict(percentile=[-2,0],bca=[-1,1],studentized=[-3,2]),
                 "E2Pool":dict(percentile=[-4,-1],bca=[-3,-2],studentized=[-5,0])}
        tree = charts.ET.Element(charts.NS+"svg")
        for x,key in ((40,"E2"),(381,"E2Pool")):
            for i,(label,name) in enumerate(zip(("Percentile","BCa","Studentized"),stats.METHODS,strict=True)):
                a,b=pairs[key][name]
                for offset,text in ((0,label),(301,f"[{a:.3f}, {b:.3f}]")):
                    node=charts.ET.SubElement(tree,charts.NS+"text",{"x":str(x+offset),"y":str(358+16*i),
                                             "font-weight":"bold" if i==1 else "normal"})
                    node.text=text
        charts.interval_labels(tree,pairs)
        for i in (0,6):
            bad=deepcopy(tree)
            bad[i+1].text,bad[i+3].text=bad[i+3].text,bad[i+1].text
            with self.assertRaisesRegex(ValueError,"Interval labels"):
                charts.interval_labels(bad,pairs)
            bad=deepcopy(tree)
            bad[i+2].set("font-weight","normal")
            with self.assertRaisesRegex(ValueError,"primary emphasis"):
                charts.interval_labels(bad,pairs)

    def test_hand_pairs(self):
        self.assertEqual(stats.fixture(),stats.FIXTURE.read_bytes())
        cases = json.loads(stats.FIXTURE.read_bytes())["cases"]
        self.assertEqual(len(cases),5)
        for q in cases:
            stats.audit(q["a"],q["b"],q["expected"])
        centered,point,binary,skew,wild = [x["expected"] for x in cases]
        self.assertEqual([centered[k] for k in ("mean","median","better","tied","worse","worst")],[0,0,1,1,1,2])
        self.assertEqual([point[k] for k in stats.METHODS],[[-3,-3]]*3)
        self.assertEqual((point["usable"],point["worst"],point["constant"]),(0,0,True))
        self.assertEqual([binary[k] for k in stats.METHODS],[[-2,2],[-2,2],[0,0]])
        self.assertEqual(binary["usable"],5021)
        self.assertAlmostEqual(skew["mean"],-.1675)
        self.assertEqual((skew["better"],skew["worse"],skew["tied"]),(17,3,0))
        self.assertEqual((wild["median"],wild["worst"],wild["usable"]),(-.25,34,9999))
        self.assertEqual(stats.paired([2,3],[2,3],stats.MAX_SEED)["worst"],0)
        self.assertEqual(stats.paired([1,2],[1,2],1)["tied"],2)

    def test_input_errors(self):
        for a,b in (([],[]),([1],[1]),([1,2],[3]),([1,2],[math.inf,1]),([1,2],[1,math.nan]),
                    ([1,2],[False,2]),([1,"a"],[1,2])):
            with self.assertRaisesRegex(ValueError,"Finite paired observations"):
                stats.paired(a,b,6)
        with self.assertRaisesRegex(ValueError,"Difference overflow"):
            stats.paired([1e308,0],[-1e308,0],6)
        for seed in [True,0,2.,-1,stats.MAX_SEED+1]:
            with self.assertRaisesRegex(ValueError,"Bootstrap seed"):
                stats.paired([1,2],[1,2],seed)

    def test_distribution(self):
        self.assertEqual(stats.thresholds(2,1),(stats.WORD//4,stats.WORD*3//4))
        self.assertEqual(stats.thresholds(3,1),tuple((x*stats.WORD+26)//27 for x in (8,20,26)))
        self.assertEqual(list(stats.words(7,103)),[int(round(x*stats.WORD)) for x in stats.stream.uniform(7,103)])
        for p,w in [(0,-5),(.2,-5),(.25,-4),(.5,-1),(.8,4),(1,4)]:
            self.assertAlmostEqual(stats.quantile([-5,-5,-1,-1,4,4],p),w)
            self.assertAlmostEqual(stats.grouped_quantile([-5,-1,4],[2,2,2],p),w)
        x,y = [3,8,10,1,6],[2,10,8,5,6]
        f,g = stats.paired(x,y,337),stats.paired(y,x,337)
        for k in stats.METHODS:
            self.assertLess(max(abs(a+b) for a,b in zip(f[k],reversed(g[k]))),1e-9)
        self.assertEqual((f["better"],f["worse"],f["tied"]),(2,2,1))
        self.assertEqual(stats.compare(f,stats.paired(x,y,337)),0)
        self.assertNotEqual(f["bias"],stats.paired(x,y,338)["bias"])

    def test_unequal_neighbors(self):
        v = [0,1.03,3.41,4,8.7,19.2,21.4,32.1,41.7,54,102.52]
        b = [12,23,0,40,17,11,5,70,40,21,44]
        r = stats.paired(v,b,20275046)
        self.assertAlmostEqual(r["mean"],.46,places=12)
        self.assertEqual((r["better"],r["tied"],r["worse"]),(5,0,6))
        for key,interval in zip(stats.METHODS,[[-14.971522727272726,17.412772727272724],
                                              [-14.230372248304317,18.39117570770365],
                                              [-17.028157384472884,22.782028849194788]],strict=True):
            for value,fixed in zip(r[key],interval,strict=True):
                self.assertLess(abs(value-fixed),1e-9)

    def test_damaged_summary(self):
        a,b = [0,2,5,5],[2,2,5,4]
        r = stats.paired(a,b,72)
        for key,value,why in (("seed",0,"schema"),("seed",True,"schema"),("seed",2.5,"schema"),
                              ("draws",9999,"schema"),("n",3,"schema"),
                              ("better",3,"Direction"),("tied",1,"Direction"),("worse",2,"Direction"),
                              ("worst",2,"Direction"),("mean",0,"Location"),("median",1,"Location"),
                              ("usable",0,"Degeneracy"),("constant",1,"Degeneracy"),
                              ("percentile",[-3,1],"Support"),("bca",[1,-2],"Reversed"),
                              ("studentized",[0,math.inf],"Reversed")):
            with self.subTest(field=key),self.assertRaisesRegex(ValueError,why):
                stats.audit(a,b,dict(r,**{key:value}))
        for k,v in r.items():
            other = deepcopy(r)
            if isinstance(v,list):
                other[k][0]+=2e-9
            else:
                other[k]+=1
            with self.subTest(field=k),self.assertRaises(ValueError):
                stats.compare(other,r)
        self.assertAlmostEqual(stats.compare(dict(r,mean=r["mean"]+1e-10),r),1e-10)
        with self.assertRaisesRegex(ValueError,"Constant"):
            stats.audit([0,0],[0,0],dict(stats.paired([0,0],[0,0],33),studentized=[0,1]))

    def test_coverage(self):
        item = stats.study_row(2,1,1)
        self.assertEqual(item[:6],("skew85",50,1,2027710001,2077710001,5))
        row = report.parse(list(map(str,item)))
        self.assertEqual(report.review(row,2,1,1),dict.fromkeys(stats.METHODS,"covered"))
        self.assertEqual((row["usable"],row["constant"],row["upper"]),(9952,0,5))
        self.assertAlmostEqual(row["truth"],-.1675)
        self.assertAlmostEqual(row["studentizedHi"],.117857142857143)
        for k,x,err in [("shape","symmetric","roster"),("trial",2,"roster"),("bootstrapSeed",2,"roster"),
                        ("sampleSeed",3,"roster"),("truth",1,"Population"),("upper",51,"sample"),
                        ("upper",6,"Location"),("better",44,"Direction"),("constant",2,"flag"),
                        ("bcaLo",1.82,"Reversed"),("usable",10001,"Degeneracy")]:
            with self.subTest(key=k),self.assertRaisesRegex(ValueError,err):
                report.review(dict(row,**{k:x}),2,1,1)
        for i,x,why in ((1,"4.5","Nonintegral"),(-1,"nan","Nonfinite")):
            line=list(map(str,item))
            line[i]=x
            with self.assertRaisesRegex(ValueError,why):
                report.parse(line)
        for t,want in ((-1.1,"below"),(-1,"covered"),(0,"covered"),(1,"covered"),(1.1,"above")):
            self.assertEqual(report.counts([-1,1],t),want)
        with self.assertRaisesRegex(ValueError,"Interval order"):
            report.counts([2,1],0)
        self.assertEqual(report.counts([1,1],1-5e-13),"covered")
        self.assertEqual(report.counts([1,1],1+2e-12),"above")

    def test_floor_and_stack(self):
        self.assertEqual(figs.fixture(),figs.FIXTURE.read_bytes())
        floor,s = figs.geometry()
        self.assertEqual([r[0] for r in floor if r[4]],["U2","K8","A3"])
        self.assertEqual([r[-1] for r in floor if r[1]=="direction"],[-1,1,-1,1])
        self.assertEqual([r[2] for r in s],[2,1,0])
        self.assertAlmostEqual(s[1][3],.08)
        self.assertAlmostEqual(s[2][3],.266)
        self.assertAlmostEqual(sum(a[3] for a in s),.346)
        self.assertAlmostEqual(sum(a[4] for a in s),.4)
        self.assertEqual(len(figs.NAMES),len(set(figs.HEADERS)))
        self.assertEqual(len(figs.NAMES),12)

    def test_weighted_sampling(self):
        for n in (1,160,161,1001):
            rows = [[3,i,1,i,2*i,3*i,4*i] for i in range(n,0,-1)]
            v = figs.samples(rows)
            self.assertEqual(sum(r[7] for r in v),n)
            self.assertEqual({r[8] for r in v},{n})
            self.assertEqual(len(v),math.ceil(n/math.ceil(n/160)))
            self.assertEqual([sum(r[7]*r[j] for r in v) for j in range(3,7)],
                             [sum(r[j] for r in rows) for j in range(3,7)])
            if n<=160:
                self.assertEqual(v,[r+[1,n] for r in rows])
            else:
                self.assertTrue(all(a[3]<b[3] for a,b in zip(v,v[1:])))
                self.assertEqual(v[-1][2],len(v))
                self.assertEqual(v[0][1],0)

    def test_pallet_costs_and_individual_limit(self):
        def pilot(folder,name,mode):
            rate = int(name[-2:])
            if name.startswith("e1"):
                d = [1,rate,0,0,0,.3,0,.4,.1,30000,0,.3]+[0]*11
                return [dict(perPallet="/".join(map(str,d)),independentErc=".3")]*2
            all_methods = {method+"_"+budget:"1/1/2/0/2/1/0/0/1" for budget in figs.BUDGETS for method in figs.PACK}
            return [dict(all_methods,M1R_plus1=f"1/1/{q}/0/2/1/0/0/1") for q in (3,1)]
        with patch.object(figs,"tagged",side_effect=pilot):
            samples,trial,points,values = figs.experiments12(None,"pilot")
        self.assertEqual(samples[0],[1,1,1,.3,.3,.4,.1,1,2])
        self.assertEqual(len(trial),80)
        self.assertEqual(points,[[1,2,1,2,-1,1,1],[2,1,3,2,1,1,1]])
        self.assertEqual(values,([3,1],[2,2]))
        def broken(folder,name,mode):
            r = pilot(folder,name,mode)
            if name=="e2_03":
                r[0]["M1R_plus1"]="1/2/2/0/2/1/0/1/1/1"
            return r
        with patch.object(figs,"tagged",side_effect=broken),self.assertRaisesRegex(ValueError,"B1 cap"):
            figs.experiments12(None,"pilot")

    def test_supply_clusters(self):
        rows = []
        settings = [(3,4,6),(4,4,6),(5,4,6),(6,4,6),(7,4,6),(7,0,6),(7,8,6),(7,16,6),
                    (7,4,2),(7,4,3),(7,4,4),(7,4,6)]
        for key,(bots,wait,slots) in enumerate(settings,1):
            for i in range(30):
                w,d = i//3+1,i%3+1
                rows.append(dict(design=key,warehouse=w,arrivalDraw=d,seed=2027470100+100*i,
                                 fixed_status="ok",oneway_status="ok",twoway_status="ok",
                                 fixed_sealS=1000,oneway_sealS=1200,twoway_sealS=1000+w*d-key,
                                 robots=bots,maxS=wait,feedLimit=slots,mode="stock" if key==12 else "through"))
        rows.reverse()
        with patch.object(figs,"tagged",return_value=rows):
            trial,pairs = figs.experiments3(None,"pilot")
            self.assertEqual(len(trial),36)
            self.assertEqual(trial[14],[5,7,4,6,"through","twoway",30,10,1006,6])
            self.assertEqual(pairs,([995+2*g for g in range(1,11)],[1000]*10))
            for key,value,why in (("seed",0,"seed"),("robots",3,"Design"),("fixed_status","failed","pair")):
                initial = rows[0][key]
                rows[0][key] = value
                with self.assertRaisesRegex(ValueError,why):
                    figs.experiments3(None,"pilot")
                rows[0][key] = initial
            rows.append(rows[0])
            with self.assertRaisesRegex(ValueError,"pair"):
                figs.experiments3(None,"pilot")

    def test_gates_retain_failures(self):
        data = {}
        for key in ("p2_recall_first","p2_recall_runs"):
            data[key] = [dict(tier="lower" if i<7 else "upper",collisions=0,unstable=0,mismatches=0,
                              outcome="done") for i in range(20)]
        data["p2_recall_first"][3]["outcome"]="arrange"
        data["p3_flow_runs"]=[dict(checks=json.dumps([True]*6)) for _ in range(20)]
        for key in ("p4_exceptions_runs","p4_exceptions_repeat_runs"):
            data[key]=[dict(passed="True",failedConditions="") for _ in range(50)]
        data["p4_exceptions_runs"][5]=dict(passed="False",failedConditions="2/4")
        with patch.object(figs,"read",side_effect=lambda folder,key:data[key]):
            trial = figs.gates(None)
            self.assertEqual([v[2] for v in trial],[19,20,20,49,50])
            self.assertEqual([v[-1] for v in trial],[0,1,1,0,1])
            for key in ("collisions","unstable","mismatches"):
                data["p2_recall_runs"][8][key]=1
                self.assertEqual(figs.gates(None)[1][-1],0)
                data["p2_recall_runs"][8][key]=0
            data["p3_flow_runs"][0]["checks"]=json.dumps([True]*5+[False])
            self.assertEqual(figs.gates(None)[2][-1],0)
            data["p4_exceptions_runs"][5]["failedConditions"]=""
            with self.assertRaisesRegex(ValueError,"S10 checks"):
                figs.gates(None)

    def test_two_repair_populations(self):
        def data(manual,seconds):
            return f"3/{seconds}/0/{manual}/80/0"
        panel = []
        for mask in ([0,1,0],[0,0,0],[1,0,0],[0,0,1],None):
            row = {}
            for tier in figs.TIERS:
                row[tier+"_request"] = "1/2" if mask else "unavailable"
                for i,k in enumerate(figs.REPAIR):
                    row[tier+"_"+k]=data(mask[i],40-10*i) if mask else "unavailable"
            panel.append(row)
        with patch.object(figs,"tagged",return_value=panel):
            values,pairs = figs.experiments4(None,"pilot")
            self.assertEqual(values[0],["lower","rebuild",5,4,1,1,3,40,12,160])
            self.assertEqual(pairs,([20,20],[40,40]))
            for name,x,err in (("request","1/2/3","Single"),("rebuild","unavailable","Missing"),
                               ("local","1/3/1/2/1/0","Repair"),("restore","1/-1/0/0/0/0","Repair")):
                index = -1 if name=="rebuild" else 0
                key = "lower_"+name
                baseline = panel[index][key]
                panel[index][key]="1/2/3/0/1/0" if index==-1 else x
                with self.assertRaisesRegex(ValueError,err):
                    figs.experiments4(None,"pilot")
                panel[index][key]=baseline

    def test_proposal_duplicates(self):
        panel = []
        for name in figs.SOURCES:
            for i in range(1,61):
                panel.append(dict(source=name,attempt=i,**{"pass":"before"},admitted=int(i>1),
                                  level="" if i==1 else "0" if i==2 else "1",signature=str(i%2),
                                  distinct_so_far=min(max(0,i-2),2)))
        with patch.object(figs,"read",return_value=panel):
            records = figs.discovery(None)
            self.assertEqual(records[:2],[["random",1,0,-1,0],["random",2,1,0,0]])
            self.assertEqual(records[-1],["ai",60,1,1,2])
            for key,value,why in (("attempt",1,"order"),("admitted",0,"validity"),("level","5","level"),
                                  ("signature","","key"),("distinct_so_far",50,"Cumulative")):
                old = panel[-1][key]
                panel[-1][key]=value
                with self.assertRaisesRegex(ValueError,why):
                    figs.discovery(None)
                panel[-1][key]=old

    def test_report_faults(self):
        with self.assertRaisesRegex(ValueError,"PNG signature"):
            charts.png(b"broken")
        with self.assertRaisesRegex(ValueError,"PNG block"):
            charts.png(b"\x89PNG\r\n\x1a\nbad")
        with self.assertRaisesRegex(ValueError,"SVG page"):
            charts.vector(b"<svg/>",1,"pilot")
        with self.assertRaisesRegex(ValueError,"Table width"):
            tables.table(["a"],[[1,2]])
        self.assertIn("a\\|b",tables.table(["text"],[["a|b"]]))
        with self.assertRaisesRegex(ValueError,"Nonfinite"):
            figs.number("inf")
        self.assertEqual(tables.cell(-1.275),"-1.275")
        self.assertEqual(tables.cell(0.),"0")
        self.assertEqual(tables.cell(1500.),"1,500")
