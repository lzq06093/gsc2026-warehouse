"""Offline v66 controls. All order windows and host receipts used here are synthetic."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock,patch
from io import BytesIO
from zipfile import ZipFile

import ci_history as history
import ci_inputs as source
import ci_job as worker
import ci_pilots as pilot
import ci_reports as reports
import ci_windows as windows
import ci_workflows as plan
import compare_platforms as cross
import package_t1 as pkg
import reference_ready as ready
import rehearse_ci
import run_local as local
from verify_ci import summary,synthetic_blob


def synthetic_history():
    events=["1|0|Place|U1|A|x|x|P1","2|1|Drop|V1|B|x|x|RET"]
    ref=dict(events=events,jobs=[],tracks=[],decks=[],ids=["A","B"],report=dict(endS=1,orders=[]))
    obj=dict(ref,where=["P1","RET"],states=["Shipped","Returned"],conditions=[True]*6)
    entry=dict(index=2,series="gate",diagnostic="",matched=True,difference="",stalled=False,data=obj)
    return ref,entry


def expected_history(ref):
    obj=history.independent(ref)
    raw=history.timed.encoded(obj)
    fields={k:local.sha(history.timed.encoded(v)) for k,v in obj.items()}
    spec={"history":{"cases":{"g02":{"bytes":len(raw),"sha256":local.sha(raw)}}}}
    return raw,spec,{"fields":{"g02":fields}}


class ReadyChecks(unittest.TestCase):
    def scratch(self):
        base=pkg.ROOT/"out"
        base.mkdir(exist_ok=True)
        folder=TemporaryDirectory(dir=base)
        self.addCleanup(folder.cleanup)
        return Path(folder.name).resolve()

    def test_registry(self):
        files={"src/+rap/ciSmoke.m","src/+rap/ciSmokeStage.m","tests/ciSmokeTest.m","tests/fixtures/ci_smoke.json"}
        stages=pkg.load_manifest()["stages"]
        self.assertTrue(files<=set(stages["S1"]["files"]))
        self.assertFalse(any(files.intersection(v["files"]) for k,v in stages.items() if k!="S1"))
        self.assertTrue({"tools/ci_smoke.m","tools/ci_history.m","tools/ci_ample.m","tools/compare_ready.m"}
                        <=set(pkg.MODEL_TOOLS))
        self.assertTrue({"tools/ci_history.py","tools/ci_windows.py","tools/ci_pilots.py","tools/verify_ready.py",
                         "tools/reference_ready.py","ci/selection.json"}<=set(pkg.FILES))
        self.assertFalse(any(k.startswith(("data/","out/",".github/")) for k in pkg.FILES))

    def test_receipt_stamp_and_inventory(self):
        buf=reports.zip_items({"fixture.json":b"{}"})
        with ZipFile(BytesIO(buf)) as z:
            self.assertEqual(set(z.namelist()),{"fixture.json","SHA256SUMS.txt"})
            self.assertEqual({m.date_time for m in z.infolist()},{pkg.ZIP_TIME[pkg.RELEASE]})
        s=summary("S12")
        b=BytesIO(synthetic_blob(s))
        with ZipFile(b,"a") as z:
            z.writestr(local.DATA_NAME,b"synthetic payload")
        with self.assertRaisesRegex(ValueError,"Checkpoint files"):
            cross.inner(b.getvalue())

    def test_tree_type_before_manifest(self):
        stages=plan.benchmarks()["stages"]
        self.assertEqual(set(source.FROZEN),{k for k,x in stages.items() if "frozen" in x})
        for key in source.FROZEN:
            spec=stages[key]
            if key in ("s12","s13"):
                self.assertEqual(spec["frozen"]["tree"],"b6ef5339f2bf145da6d505b9ba0b6aa8200d319a")
            for kind in (b"commit\n",b"tag\n",b"blob\n"):
                with patch.object(source,"git",return_value=kind) as cat:
                    with self.assertRaisesRegex(ValueError,"tree object"):
                        source.frozen_files(spec)
                    cat.assert_called_once_with("cat-file","-t",spec["frozen"]["tree"])
        with patch.object(source,"git",side_effect=subprocess.CalledProcessError(128,"git")), \
             self.assertRaisesRegex(ValueError,"Missing frozen tree"):
            source.frozen_files(stages["s12"])

    def test_clock_examples_and_boundaries(self):
        ready.examples()
        self.assertEqual(ready.deadline([1]*5+[7075,1],0),[6,7080,7080,0])
        self.assertEqual(ready.deadline([1]*5+[7074,120],1),[7,7199,7200,0])
        self.assertEqual(ready.deadline([1]*5+[7074,120],0),[7,7199,7199,1])
        self.assertEqual(ready.deadline([6]*5+[4602,6],3),[7,4638,4641,1])
        for v in ([0]*6,[0]*8,[0]*6+[-1],[0]*6+[True]):
            with self.assertRaisesRegex(ValueError,"elapsed"):
                ready.deadline(v,0)

    def test_clock_record_order(self):
        folder=self.scratch()
        trace=folder/"observed.jsonl"
        trace.write_text('{"attempt":1}\n',encoding="ascii")
        data=[ready.HEADER]+[[1,k,*z] for k,z in enumerate(ready.timelines(1),1)]
        path=folder/"clock.csv"
        def save():
            path.write_text("".join(",".join(map(str,row))+"\n" for row in data),encoding="ascii")
        save()
        counts=ready.clocks([trace],1)
        self.assertEqual(counts.get("pass",0)+counts.get("refuse",0),6)
        data[3][-1]=0
        save()
        with self.assertRaisesRegex(ValueError,"1 trial 3"):
            ready.clocks([trace],1)

    def test_hosted_smoke_needs_every_probe(self):
        s=summary("S1")
        n=local.expected_tests()
        s.update(codeVersion=pkg.RELEASE,computeVersion=pkg.load_manifest()["stages"]["S1"]["computeVersion"],
                 platform="GLNXA64",matlabVersion="fixture R2026b",secondsBeforeExport=4638)
        s["probes"][0]["details"]=dict(validationTiming=dict(invalid=0))
        s["probes"][5]["details"]=dict(passed=n,total=n,failed=0,incomplete=0,names=sorted(worker.test_roster()),
                                        allPassed=True)
        with patch.object(pkg,"stage_versions",return_value={"S1":s["computeVersion"]}):
            self.assertEqual(worker.check_smoke(s,hosted=True)["passed"],n)
            for field,bad,reason in [("secondsBeforeExport",7200,"budget"),("priorSeconds",1,"fresh"),
                                     ("attempted",6,"fresh"),("remaining",1,"fresh"),("reused",1,"mandatory")]:
                with self.assertRaisesRegex(ValueError,reason):
                    worker.check_smoke(dict(s,**{field:bad}),hosted=True)
            for i in (1,6):
                z=deepcopy(s)
                z["probes"][i]["status"]="unavailable"
                with self.assertRaisesRegex(ValueError,"fresh"):
                    worker.check_smoke(z,hosted=True)
            z=deepcopy(s)
            z["probes"][5]["details"]["names"][0]=z["probes"][5]["details"]["names"][1]
            with self.assertRaisesRegex(ValueError,"duplicate"):
                worker.check_smoke(z,hosted=True)
            z["probes"][5]["details"]["names"][0]="extraTest/noop"
            with self.assertRaisesRegex(ValueError,"Unexpected S1 test name"):
                worker.check_smoke(z,hosted=True)
            z=deepcopy(s)
            z["probes"].pop()
            with self.assertRaisesRegex(ValueError,"mandatory"):
                worker.check_smoke(z,hosted=True)

    def test_after_export_receipt(self):
        root=self.scratch()
        target=root/"out"/"ci"/"smoke-receipt.json"
        target.parent.mkdir(parents=True)
        identity=dict(commit="1"*40,run="203")
        s=dict(resultZip="test.zip",secondsBeforeExport=7198)
        valid=dict(identity,archive="test.zip",elapsed=7199)
        with patch.object(worker,"ROOT",root):
            with self.assertRaisesRegex(ValueError,"Missing S1 export"):
                worker.exported(identity,s)
            target.write_text(json.dumps(valid),encoding="utf-8-sig")
            self.assertEqual(worker.exported(identity,s),7199)
            for field,bad,reason in [("elapsed",7200,"Late"),("elapsed",7197,"impossible"),
                                     ("run","201","identity"),("archive","old.zip","identity")]:
                target.write_text(json.dumps(dict(valid,**{field:bad})),encoding="ascii")
                with self.assertRaisesRegex(ValueError,reason):
                    worker.exported(identity,s)

    def test_verified_cache_rechecks_each_read(self):
        folder=self.scratch()
        cache=folder/"fixture"
        buf=b"synthetic"
        spec=dict(sha256=local.sha(buf),bytes=len(buf),direct="memory")
        supply=Mock(return_value=buf)
        for i in range(4):
            self.assertEqual(source.verified_cache(cache,spec,supply),buf)
        supply.assert_called_once_with("memory",spec)
        for alternate,reason in [(buf[:-1],"length"),(buf+b"!","length"),(buf.upper(),"checksum")]:
            cache.write_bytes(alternate)
            with self.assertRaisesRegex(ValueError,reason):
                source.verified_cache(cache,spec,supply)
            self.assertEqual(cache.read_bytes(),alternate)
            self.assertEqual(supply.call_count,1)
            bad=folder/"miss"
            with self.assertRaisesRegex(ValueError,reason):
                source.verified_cache(bad,spec,Mock(return_value=alternate))
            self.assertFalse(bad.exists())
        with self.assertRaisesRegex(ValueError,"Unsafe input cache"):
            source.verified_cache(folder/".."/"unsafe",spec,supply)

    def test_direct_response_without_io(self):
        target=plan.DIRECT
        payload=b"synthetic"
        spec=dict(bytes=len(payload),sha256=local.sha(payload))
        for status,address,buf,reason in [(200,target,payload,""),(302,target,payload,"response"),
                 (200,target+"/other",payload,"response"),(200,target,payload+b"!!","length"),
                 (200,target,payload[:-1],"length"),(200,target,payload.upper(),"checksum")]:
            response=Mock(status=status,url=address,read=Mock(side_effect=BytesIO(buf).read))
            if reason:
                with self.assertRaisesRegex(ValueError,reason):
                    source.direct_payload(response,target,spec)
            else:
                self.assertEqual(source.direct_payload(response,target,spec),payload)
            if reason=="response":
                response.read.assert_not_called()
            else:
                response.read.assert_called_once_with(len(payload)+1)

    def test_repository_cache_scope(self):
        spec=plan.benchmarks()
        raw=spec["input"]
        self.assertEqual(raw["direct"],"https://floriankagerer.github.io/assets/bed-bpp/bed-bpp_v1.json")
        self.assertEqual((raw["bytes"],raw["sha256"]),(78279099,local.DATA_SHA256))
        self.assertEqual(plan.CACHE_PATH,"out/ci/cache/bed-bpp_v1.json")
        expected={"path":plan.CACHE_PATH,"key":"bed-bpp-v1-"+raw["sha256"]}
        for ns,flow in plan.check().items():
            jobs=flow["jobs"]
            self.assertEqual("source" in jobs,ns not in ("python-checks","matlab-smoke"))
            for name,v in jobs.items():
                hits=[x["with"] for x in v["steps"] if x.get("uses")==plan.PINS["cache"]]
                needs_data=name not in {"checks","s1","arm","display","s18","s18-current"}
                self.assertEqual(hits,[expected] if needs_data else [])
                for step in v["steps"]:
                    if step.get("uses")==plan.PINS["upload"]:
                        path=step["with"]["path"]
                        if ns=="python-checks":
                            self.assertEqual(path,"out/ci/artifacts/$"+"{{ job.status == 'success' && 'python' || 'unverified' }}.zip")
                        else:
                            self.assertEqual(path,"out/ci/artifacts/*.zip")
                    if step.get("uses")==plan.PINS["download"]:
                        self.assertNotIn("digest-mismatch",step["with"])
        with patch.object(source,"download") as get,patch.object(source,"live",side_effect=ValueError("offline")):
            with self.assertRaisesRegex(ValueError,"offline"):
                source.cached_input()
            get.assert_not_called()

    def test_only_selected_windows(self):
        q=windows.inventory()
        self.assertEqual(len(q["tuning"]),50)
        self.assertEqual(q["history"]["ranks"],[4,5,6,7,8,13,14,15,16,17,49,50,51,52,53])
        self.assertEqual(list(q["fields"]),list(history.CASES))
        for names in q["fields"].values():
            self.assertEqual(set(names),set(history.timed.SOURCE_KEYS))
        index=self.scratch()/"windows.json"
        index.write_bytes(windows.INDEX.read_bytes()+b" ")
        with patch.object(windows,"INDEX",index),self.assertRaisesRegex(ValueError,"Changed input windows"):
            windows.inventory()
        with self.assertRaisesRegex(ValueError,"Unverified source"):
            windows.selected(b"","tuning")
        with patch.object(local,"DATA_BYTES",3),patch.object(local,"DATA_SHA256",local.sha(b"abc")), \
             self.assertRaisesRegex(ValueError,"Unknown reviewed group"):
            windows.selected(b"abc","final")

    def test_unselected_ranges_are_never_decoded(self):
        # Prefix, suffix and gap are deliberately invalid JSON. No real orders enter this test.
        keys=["00000003","00000007"]
        blob=b"not json "
        spans=[]
        for i,key in enumerate(keys,1):
            row=dict(zip(("sequence","length/mm","width/mm","height/mm","weight/kg","article"),
                         (1,10*i,12,5,1,"synthetic"),strict=True))
            chunk=(json.dumps(key)+":"+json.dumps(dict(item_sequence={"1":row}))).encode()
            spans.append([len(blob),len(blob)+len(chunk)])
            blob+=chunk+b" invalid "
        group=dict(spans=spans,ranks=[4,5],keysDigest=windows.orders.ids_digest(keys))
        with patch.object(local,"DATA_BYTES",len(blob)),patch.object(local,"DATA_SHA256",local.sha(blob)), \
             patch.object(windows,"inventory",return_value={"history":group}):
            self.assertEqual(windows.selected(blob,"history"),{4:[[10,12,5,1,1]],5:[[20,12,5,1,1]]})
            spans.reverse()
            with self.assertRaisesRegex(ValueError,"ordered keys"):
                windows.selected(blob,"history")
            spans[0][0]-=1
            with self.assertRaisesRegex(ValueError,"window boundary"):
                windows.selected(blob,"history")

    def test_mandatory_display_and_experiment_chain(self):
        groups=plan.check()
        smoke=groups["matlab-smoke"]["jobs"]
        display=smoke["display"]
        self.assertEqual(set(smoke),{"s1","display"})
        self.assertEqual(set(display),{"runs-on","timeout-minutes","if","steps"})
        self.assertEqual(display["if"],plan.PUBLIC)
        self.assertNotIn("needs",smoke["s1"])
        checkout,start,setup,probe=display["steps"]
        self.assertEqual(checkout,plan.setup(False)[0])
        self.assertEqual(setup["uses"],plan.PINS["matlab"])
        self.assertEqual(setup["with"],{"release":"R2026b","products":"Simulink"})
        self.assertEqual(probe,plan.step("Require a nonblank Simulink diagram","command",
                                        command="addpath('tools'); ci_display();"))
        self.check_display_chain(groups,start)

    def check_display_chain(self,groups,start):
        jobs=groups["experiments"]["jobs"]
        expected=["source","s11","s12","s13-part","s13","s14-part","s14","s15-part","s15","s16-part",
                  "s16","s18","s12-current","s13-current-part","s13-current","s18-current","s17"]
        self.assertEqual(list(jobs),expected)
        for left,right in zip(expected,expected[1:]):
            self.assertEqual(jobs[right]["needs"],left)
        active=[]
        for group,flow in groups.items():
            for key,job in flow["jobs"].items():
                for index,step in enumerate(job["steps"]):
                    if "Xvfb" in step.get("run",""):
                        self.assertEqual(step,start)
                        active.append((group,key))
                        self.assertLess(index,next(i for i,v in enumerate(job["steps"])
                                                  if v.get("uses") in (plan.PINS["matlab"],plan.PINS["command"])))
                        self.assertNotIn("continue-on-error",step)
        self.assertEqual(active,[("matlab-smoke","display"),("experiments","s17")])
        shell=start["run"]
        ordered=["Xvfb :99 -screen 0 1920x1080x24 -nolisten tcp","server=$!",'while [ "$i" -lt 100 ]',
                 'kill -0 "$server"','[ -S /tmp/.X11-unix/X99 ]',"echo 'DISPLAY=:99' >> \"$GITHUB_ENV\"",
                 "exit 0","sleep 0.1","exit 1"]
        points=[shell.index(k) for k in ordered]
        self.assertEqual(points,sorted(points))
        self.assertTrue(shell.endswith("exit 1"))

    def test_display_script_is_outside_s1(self):
        self.assertIn("tools/ci_display.m",pkg.MODEL_TOOLS)
        self.assertFalse(any("tools/ci_display.m" in s["files"] for s in pkg.load_manifest()["stages"].values()))
        text=pkg.read_member("tools/ci_display.m").decode("ascii")
        self.assertIn("print(['-s' name],'-dpng','-r115',char(imageFile));",text)
        self.assertIn("assert(isfile(imageFile)",text)
        self.assertIn("info.Width>=160 && info.Height>=80",text)
        self.assertIn("assert(any(pixels~=pixels(1,1,:),'all')",text)
        self.assertIn("onCleanup(@() close_system(name,0))",text)
        self.assertNotRegex(text,r"(?m)^\s*(?:try|catch|return)\b")

    def test_damaged_display_workflows(self):
        self.reject_display_changes("matlab-smoke","display")
        self.reject_display_changes("experiments","s17")

    def reject_display_changes(self,group,key):
        spec=plan.benchmarks()
        good=plan.definition(group,spec)
        changes=["missing","late","environment","socket","ignore","step"]
        changes+=["order"] if key=="s17" else ["dependency","skip"]
        for label in changes:
            doc=deepcopy(good)
            task=doc["jobs"][key]
            steps=task["steps"]
            i=next(j for j,s in enumerate(steps) if "Xvfb" in s.get("run",""))
            if label=="missing":
                steps.pop(i)
            elif label=="late":
                steps.append(steps.pop(i))
            elif label=="environment":
                steps[i]["run"]=steps[i]["run"].replace("DISPLAY=:99","UNSET=1")
            elif label=="socket":
                steps[i]["run"]=steps[i]["run"].replace("-S /tmp/.X11-unix/X99","-d /tmp")
            elif label=="ignore":
                task["continue-on-error"]=True
            elif label=="step":
                steps[-1]["continue-on-error"]=True
            elif label=="order":
                task["needs"]="s16"
                doc["jobs"]["s18"]["needs"]="s17"
            elif label=="dependency":
                task["needs"]="s1"
            else:
                task["if"]="false"
            raw=("\n".join(plan.header(group,doc,spec["stages"])+plan.emit(doc))+"\n").encode("ascii")
            with self.subTest(group=group,flaw=label),self.assertRaisesRegex(ValueError,"Workflow drift"):
                plan.review(group,raw,spec)

    def test_e7_commitment_and_order(self):
        spec=plan.benchmarks()
        self.assertEqual(set(spec["history"]),{"cases"})
        cases=spec["history"]["cases"]
        self.assertEqual(tuple(cases),history.CASES)
        self.assertEqual([x["bytes"] for x in cases.values()],[149773,179766,138638])
        flow=plan.definition("experiments")["jobs"]["s17"]
        steps=[s.get("run",s.get("with",{}).get("command")) for s in flow["steps"]]
        self.assertEqual([v for v in steps if v],[plan.XVFB,"python -B tools/ci_job.py prepare s17 1",
                         "addpath('tools'); ci_history()","python -B tools/ci_job.py history",
                         "addpath('tools'); ci_stage('s17',1)","python -B tools/ci_job.py finish s17 1"])
        cases["g05"]["sha256"]="0"*64
        f=self.scratch()/"wrong.json"
        f.write_text(json.dumps(spec),encoding="ascii")
        with self.assertRaisesRegex(ValueError,"projection commitments"):
            plan.benchmarks(f)

    def test_first_differing_event(self):
        ref,details=synthetic_history()
        expected,spec,index=expected_history(ref)
        with patch.object(plan,"benchmarks",return_value=spec),patch.object(windows,"inventory",return_value=index):
            self.assertEqual(history.compare_projection("g02",ref,details),expected)
            wrong=deepcopy(details)
            wrong["data"]["events"][1]=wrong["data"]["events"][1].replace("RET","BAD")
            with self.assertRaisesRegex(ValueError,r"g02.events\[2\] first different byte "+str(expected.index(b"RET")+1)):
                history.compare_projection("g02",ref,wrong)
            short=deepcopy(details)
            short["data"]["events"].pop()
            with self.assertRaisesRegex(ValueError,r"g02.events\[2\] .length. first different byte"):
                history.compare_projection("g02",ref,short)
            for bad in ([True]*5,[True]*7,[True]*5+[1],[True]*5+[False]):
                flags=deepcopy(details)
                flags["data"]["conditions"]=bad
                with self.assertRaisesRegex(ValueError,"unverified S9"):
                    history.compare_projection("g02",ref,flags)
            missing=deepcopy(details)
            del missing["data"]["report"]["endS"]
            with self.assertRaisesRegex(ValueError,"g02.report.endS missing"):
                history.compare_projection("g02",ref,missing)
            for k,v in [("matched",False),("stalled",True),("stalled",0),("diagnostic","bad"),("index",5),("series","repeat"),("difference","bad")]:
                with self.assertRaisesRegex(ValueError,"unverified S9"):
                    history.compare_projection("g02",ref,dict(details,**{k:v}))
            index["fields"]["g02"]["jobs"]="a"*64
            with self.assertRaisesRegex(ValueError,"g02.jobs"):
                history.compare_projection("g02",ref,details)

    def test_no_partial_history(self):
        work=self.scratch()
        folder=work/"history"/"p1"/"out"
        replay=folder/"replay"
        dest=work/"p1"/"warehouse-input"
        for k in history.CASES:
            source.fresh(replay/(k+".json"),json.dumps(dict(name="f"+k[1:],status="passed",details={},diagnostic="",seconds=1)).encode())
            source.fresh(folder/"flow-reference"/("f"+k[1:]+".json"),b"{}")
        with patch.object(history,"compare_projection",side_effect=[b"A",b"B",ValueError("g17.states")]), \
             self.assertRaisesRegex(ValueError,"g17.states"):
            history.project(work)
        self.assertFalse(dest.exists())
        source.fresh(replay/"g18.json",b"{}")
        with self.assertRaisesRegex(ValueError,"exactly three"):
            history.project(work)
        self.assertFalse(dest.exists())

    def test_all_seven_pins_and_versions(self):
        self.assertEqual(len(plan.ACTIONS),7)
        self.assertEqual(local.sha(json.dumps(plan.ACTIONS,sort_keys=True).encode()),
                         "ef248ed82d0335c81ceb3773f81207c5ce7b081b48473ccc235d635d4e0ce8fc")
        spec=plan.benchmarks()
        seen=set()
        for group in plan.GROUPS:
            doc=plan.serialized(group,spec)
            for line in doc.decode().splitlines():
                if line.strip().startswith("uses:"):
                    match=re.fullmatch(r"uses: ([a-z/-]+@[0-9a-f]{40})  # (v[0-9]+\.[0-9]+\.[0-9]+)",line.strip())
                    self.assertIsNotNone(match)
                    self.assertEqual(plan.VERSIONS[match[1]],match[2])
                    seen.add(match[1])
        self.assertEqual(seen,set(plan.PINS.values()))
        with patch.dict(plan.PINS,{"cache":"actions/cache@main"}),self.assertRaisesRegex(ValueError,"revision"):
            # Keep a changed action out of a local replay, even with a matching workflow document.
            with patch.object(plan,"check",return_value={}):
                rehearse_ci.read_steps()

    def test_moved_action_or_version(self):
        spec=plan.benchmarks()
        data=plan.serialized("experiments",spec)
        for project,tag,commit in plan.ACTIONS.values():
            marker=(project+"@"+commit+"  # "+tag).encode()
            self.assertIn(marker,data)
            for change in (project+"@"+tag,project+"@"+commit+"  # v0.0.1",project+"@"+"0"*40+"  # "+tag):
                with self.assertRaisesRegex(ValueError,"Unknown action"):
                    plan.review("experiments",data.replace(marker,change.encode(),1),spec)

    def test_current_rosters_and_timeout(self):
        runs=plan.benchmarks()["stages"]
        self.assertEqual({k for k in runs if k.endswith("-current")},{"s12-current","s13-current","s18-current"})
        for key,expected,n in (("s12",50,1),("s13",50,6),("s18",180,1)):
            current=key+"-current"
            cfg=source.configuration(current,1)
            self.assertIn("frozen",runs[key])
            self.assertNotIn("frozen",runs[current])
            self.assertEqual((len(cfg["all"]),cfg["codeVersion"],cfg["parts"]),(expected,pkg.RELEASE,n))
            self.assertNotEqual(cfg["computeVersion"],runs[key]["calculation"])
            self.assertEqual(cfg["all"],source.configuration(key,1)["all"])
        q=runs["s13-current"]
        whole,worker_time=plan.estimates(q)
        combined=[x+y for x,y in zip(q["times"],q["companion"]["times"],strict=True)]
        self.assertGreater(whole,600)
        self.assertGreater(worker_time,max(sum(combined[i::6]) for i in range(6))/10)
        prior,peak=plan.estimates(dict(q,workerSeconds=[1]*6))
        self.assertGreater(prior,600)
        self.assertGreater(peak,max(sum(combined[i::6]) for i in range(6))/10)
        self.assertGreaterEqual(worker_time,(max(q["workerSeconds"])+60)/10)
        self.assertGreaterEqual(whole,sum(q["workerSeconds"])/10)
        self.assertLess(worker_time+25,q["timeout"])
        self.assertLessEqual(q["timeout"],240)
        self.assertEqual([len(v) for v in source.configuration("s13-current",0)["groups"]],[9,9,8,8,8,8])
        self.assertLess(plan.artifact_budget(runs)[-1],500000000)

    def test_new_worker_charge_mandatory(self):
        f=self.scratch()/"wrong.json"
        for name,field,bad,reason in [("s13-current","timeout",241,"S13 budget"),
                                     ("s13-current","parts",1,"S13 budget"),
                                     ("s13-current","workerSeconds",[],"paired workers"),
                                     ("s17","historySeconds",0,"historical work"),
                                     ("s12-current","calculation","x","Unexpected current"),
                                     ("s1","source","v50","Stale S1 timing"),
                                     ("s1","calculation","old","Stale S1 timing"),
                                     ("s1","timeout",120,"S1 margin")]:
            data=plan.benchmarks()
            data["stages"][name][field]=bad
            f.write_text(json.dumps(data),encoding="ascii")
            with self.assertRaisesRegex(ValueError,reason):
                plan.benchmarks(f)
        data=plan.benchmarks()
        del data["stages"]["s13-current"]["companion"]
        f.write_text(json.dumps(data),encoding="ascii")
        with self.assertRaisesRegex(ValueError,"Missing ample"):
            plan.benchmarks(f)

    def test_mandatory_csv_decisions(self):
        def row(**fields):
            return pilot.Row(dict(label="pilot",tuningRank="1",computeSeconds="123.5",**fields),"S13",1)
        z=row(available="6",stage="arrange",cause="reach",mode="unavailable")
        z.numbers("available",[6])
        z.text("stage","arrange")
        z.text("cause","reach")
        z.text("mode","unavailable")
        z.close()
        for label in ("M1RB","M1RB2","rebuildAmple","rebuildFree"):
            with self.assertRaisesRegex(ValueError,"discrete decision"):
                row(**{label:"3/2"}).numbers(label,[3,3])
        for k in ("stage","reason"):
            with self.assertRaisesRegex(ValueError,k+" label"):
                row(**{k:"none"}).text(k,"arrange")
        with self.assertRaisesRegex(ValueError,"unconsumed"):
            row(extra="unused").close()
        with self.assertRaisesRegex(ValueError,"missing"):
            row().text("stage","none")

    def test_cost_motion_and_host_time(self):
        q=pilot.Row(dict(label="pilot",tuningRank="1",computeSeconds="99"),"S13",1)
        for key in ("seconds","minMarginMm","maxMeanError"):
            eps=1e-9 if key=="maxMeanError" else 1e-7
            q.equal(key,"0",eps,key)
            with self.assertRaisesRegex(ValueError,"exceeds"):
                q.equal(key,"0",eps*1.01,key)
        a=dict(result=dict(pools=[dict(timing=[[1,5,8,1.5]])]))
        b=deepcopy(a)
        b["result"]["pools"][0]["timing"][0][-1]=500
        counts=Counter()
        cross.inspect_value(a,b,"S12","E2",counts)
        self.assertEqual((counts["timings"],counts["exact"]),(1,3))
        for k,value in enumerate([2,6,9,-1]):
            c=deepcopy(b)
            c["result"]["pools"][0]["timing"][0][k]=value
            with self.assertRaisesRegex(ValueError,"host timing" if k==3 else "exceeds 0"):
                cross.inspect_value(a,c,"S12","E2",Counter())

    def test_ample_join(self):
        cfg=source.configuration("s13-current",0)
        identity=dict(commit="a"*40,run="1")
        def staged(mode):
            root=self.scratch()
            dest=root/"p1"/"out"/"S13"/cfg["computeVersion"]
            for j,roster in enumerate(cfg["groups"],1):
                item=dict(source.configuration("s13-current",j),identity=identity)
                s=summary("S13",roster)
                for d in [s,*s["probes"]]:
                    for k in ("codeVersion","computeVersion"):
                        d[k]=cfg[k]
                rows=[dict(rank=int(x[1:]),cases=[]) for x in roster]
                if j==len(cfg["groups"]) and mode:
                    if mode=="missing":
                        rows.pop()
                    else:
                        rows.reverse()
                decision=dict(partial=True,verifiedRows=len(roster),ample=rows)
                packet=reports.stage_bundle(s,synthetic_blob(s),item,decision)
                name="s13-current-part-"+str(j)
                source.fresh(root/"parts"/name/(name+".zip"),packet)
            return root,dest
        for kind,reason in (("missing","ample partition"),("order","Ample rank order")):
            root,dest=staged(kind)
            with self.assertRaisesRegex(ValueError,reason):
                source.assemble(cfg,dest,root/"parts",identity)
            self.assertFalse(dest.exists())
            self.assertFalse((dest.parent.parent/"ci-ample").exists())
        root,dest=staged("")
        self.assertEqual(source.assemble(cfg,dest,root/"parts",identity),50)
        self.assertEqual(sorted(f.stem for f in (dest.parent.parent/"ci-ample").iterdir()),cfg["all"])
        self.assertEqual(sorted(f.stem for f in dest.iterdir()),cfg["all"])
