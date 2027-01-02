"""Offline CI controls using generated measurements and in-memory archives."""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
from hashlib import sha256
import io
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import ci_inputs as inputs
import ci_job as worker
import ci_reports as reports
import ci_workflows as work
import compare_platforms as cross
import package_t1 as pkg
import reference_ci as ref
import rehearse_ci as rehearsal
import scan_release as scan


def summary(stage,roster=None):
    labels=ref.names(stage) if roster is None else roster
    v=dict(stage=stage,codeVersion="v51",computeVersion="c"+"1"*16,frameworkVersion=inputs.WALL,
           matlabVersion="test-A",platform="PCWIN64")
    records=[dict(**v,name=name,status="passed",diagnostic="",details=dict(index=i,erc=[1.4,2.1],
                  seconds=[.1,.2],events=["enter","claim","ship"]),seconds=2,checkedJST="test",
                  attemptId="id"+str(i),interruptions=0,halted=False) for i,name in enumerate(labels)]
    return dict(**v,status="COMPLETE",probes=records,selectionMode="explicit",previousStagesComplete=False,
                startedJST="test",attempted=len(labels),reused=0,remaining=0,reviewRequired=True,
                priorSeconds=0,logWarnings="",secondsBeforeExport=9,resultZip="record.zip")


def synthetic_blob(s):
    buf=io.BytesIO()
    with ZipFile(buf,"w") as z:
        for key in ("session_log.csv","errors.txt","notes.txt"):
            z.writestr(key,"test")
        z.writestr("summary.json",json.dumps(s))
        for p in s["probes"]:
            z.writestr(p["name"]+".mat",p["name"].encode())
    return buf.getvalue()


def historical_part(key,index,identity):
    cfg=inputs.configuration(key,index)
    cfg["identity"]=identity
    s=summary(cfg["stage"],cfg["selected"])
    for d in [s,*s["probes"]]:
        for k in ("computeVersion","codeVersion"):
            d[k]=cfg[k]
    return reports.stage_bundle(s,synthetic_blob(s),cfg,dict(partial=True))


class CiChecks(unittest.TestCase):
    def test_registration(self):
        files={"src/+rap/"+name+".m" for name in ("ciPartition","ciRoster","ciSelection")}
        files.update({"tests/ciTest.m","tests/fixtures/ci.json"})
        spec=pkg.load_manifest()["stages"]
        self.assertTrue(files<=set(spec["S1"]["files"]))
        self.assertTrue(all(not files.intersection(d["files"]) for k,d in spec.items() if k!="S1"))
        self.assertTrue({"tools/ci_stage.m","tools/compare_ci.m"}<=set(pkg.MODEL_TOOLS))
        for name in ("ci_workflows","ci_inputs","ci_reports","ci_job","compare_platforms",
                     "rehearse_ci","reference_ci","scan_release","verify_ci"):
            self.assertIn("tools/"+name+".py",pkg.FILES)
        self.assertTrue({"ci/"+name+".yml" for name in work.GROUPS}<=set(pkg.FILES))
        self.assertIn("ci/benchmarks.json",pkg.FILES)
        self.assertIn("docs/ci_plan.md",pkg.FILES)
        self.assertNotIn(".github/workflows",",".join(pkg.FILES))
        self.assertEqual(ref.FIXTURE.read_bytes(),ref.fixture())

    def test_rosters(self):
        blocks,last=ref.partitions(8,3,True)
        self.assertEqual((blocks,last),([[1,4,7],[2,5],[3,6]],8))
        self.assertEqual(ref.partitions(7,1,True),([list(range(1,8))],None))
        self.assertEqual(ref.partitions(257,256,True)[0][-1],[256])
        for q in [(258,257,True),(1,1,True),(2,2,True),(5,0,False),(True,1,False),(8,1,0)]:
            with self.subTest(parameters=q),self.assertRaisesRegex(ValueError,"Partition"):
                ref.partitions(*q)
        full=["a","b","c","gate"]
        for groups,terminal,reason in [([["a","c"],["a"]],["gate"],"union"),([["b"],["a","c"]],["gate"],"order"),
                     ([["a","c"],["b"]],["a"],"Verdict"),([["a","c"],[]],["gate"],"Empty")]:
            with self.assertRaisesRegex(ValueError,reason):
                ref.check_order(full,groups,terminal)
        self.assertEqual(ref.names("S10")[:3],["a01_fixed","a01_oneway","a01_twoway"])
        with self.assertRaisesRegex(ValueError,"Unregistered"):
            ref.names("S3")

    def test_workflow_contract(self):
        docs=work.check()
        self.assertEqual(len(docs),6)
        seen=set()
        for flow in docs.values():
            self.assertEqual(flow["on"],{"workflow_dispatch":{}})
            self.assertEqual(flow["permissions"],{"contents":"read"})
            for k,q in flow["jobs"].items():
                self.assertEqual(q["if"],work.PUBLIC)
                self.assertTrue(0<q["timeout-minutes"]<360)
                self.assertEqual(q["runs-on"],"ubuntu-latest")
                out=q["steps"][-1]
                if k=="source":
                    self.assertEqual(out,dict(name="Check or fill the source cache",run="python -B tools/ci_job.py cache"))
                    self.assertEqual(q["steps"][:-1],work.setup(False)+[work.cached_source()])
                    self.assertEqual(q["concurrency"],{"group":work.CACHE_KEY,"cancel-in-progress":False})
                    continue
                if k=="display":
                    self.assertEqual(out["uses"],work.PINS["command"])
                    self.assertEqual(out["with"],{"command":"addpath('tools'); ci_display();"})
                    self.assertEqual(q,work.display_job())
                    continue
                self.assertEqual(out["uses"],work.PINS["upload"])
                self.assertEqual(out["with"]["retention-days"],14)
                expected=work.PYTHON_ARTIFACT if k=="checks" else "out/ci/artifacts/*.zip"
                self.assertEqual(out["with"]["path"],expected)
                self.assertFalse(q["steps"][0]["with"]["persist-credentials"])
                for v in q["steps"]:
                    if "uses" in v:
                        self.assertIn(v["uses"],work.PINS.values())
                        if v["uses"]==work.PINS["matlab"]:
                            self.assertEqual(v["with"]["release"],"R2026b")
                if "strategy" in q:
                    self.assertLessEqual(len(q["strategy"]["matrix"]["part"]),256)
                    self.assertLessEqual(q["strategy"]["max-parallel"],4)
                seen.add(k)
        self.assertTrue(set(work.benchmarks()["stages"])<=seen)
        self.assertNotIn("reference_pack_search.py",work.references())
        self.assertEqual(set(work.references())|{"reference_pack_search.py"},
                         {p.name for p in (pkg.ROOT/"tools").glob("reference_*.py")})
        settings=work.benchmarks()["stages"]
        self.assertEqual([k for k,v in settings.items() if work.estimates(v)[0]>240],
                         ["s9","s10-first","s10-repeat","s13","s14","s15","s16","s13-current"])
        self.assertTrue(all(work.estimates(v)[1]<240 for v in settings.values()))
        # Keep the old inventory check independent of the latest S1 calibration.
        original={k:v for k,v in settings.items() if not k.endswith("-current")}
        original["s1"]=dict(original["s1"],payload=73809)
        self.assertEqual(work.artifact_budget(original),(41467673,84,126975538))
        raw=41467673-73809+settings["s1"]["payload"]+486607+2*(4930032+3321063)+3492962
        self.assertEqual(work.artifact_budget(settings),(raw,93,2*raw+93*524288))

    def test_workflow_copies(self):
        base=pkg.ROOT/"out"
        base.mkdir(exist_ok=True)
        refs=work.references()
        for flaw,reason in (("none",None),("no-directory","directory"),("missing","inventory"),
                            ("missing-template","inventory"),("extra","inventory"),("hidden","inventory"),
                            ("byte","differs")):
            with self.subTest(flaw=flaw),TemporaryDirectory(dir=base) as temp:
                root=Path(temp).resolve()
                template=root/"ci"
                active=root/".github"/"workflows"
                for key in work.GROUPS:
                    path=key+".yml"
                    data=(work.CI/path).read_bytes()
                    if key!="gate1" or flaw!="missing-template":
                        inputs.fresh(template/path,data)
                    if flaw=="no-directory" or (key=="gate1" and flaw=="missing"):
                        continue
                    if key=="gate1" and flaw=="byte":
                        data=b"!"+data[1:]
                    inputs.fresh(active/path,data)
                if flaw in ("extra","hidden"):
                    inputs.fresh(active/("other.yaml" if flaw=="extra" else ".extra"),b"extra")
                with patch.object(work,"ROOT",root),patch.object(work,"CI",template), \
                     patch.object(work,"references",return_value=refs):
                    if reason:
                        for action in (work.check,rehearsal.read_steps,lambda:rehearsal.clean(root)):
                            with self.assertRaisesRegex(ValueError,reason):
                                action()
                    else:
                        self.assertEqual(set(work.check()),set(work.GROUPS))
                        rehearsal.clean(root)
                        self.assertEqual(len(rehearsal.read_steps()[0]),len(refs)+3)

    def test_check_outcomes(self):
        docs=work.check()
        steps=docs["python-checks"]["jobs"]["checks"]["steps"]
        commands=steps[2:-2]
        finish,archive=steps[-2:]
        names=["transitions.py","verify_t1.py",*work.references()]
        self.assertEqual([v["run"] for v in commands],["python -B tools/"+f for f in names])
        ids=["check_"+Path(name).stem for name in names]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual([v["id"] for v in commands],ids)
        for unit in steps[2:]:
            self.assertEqual(unit["if"],"${{ !cancelled() }}")
            self.assertNotIn("continue-on-error",unit)
        self.assertNotIn("continue-on-error",docs["python-checks"]["jobs"]["checks"])
        self.assertEqual(finish["run"],"python -B tools/ci_job.py python")
        env={k:"${{ steps."+k+".outcome }}" for k in ids}
        env["warehouse_job_status"]="${{ job.status }}"
        self.assertEqual(finish["env"],env)
        self.assertEqual(archive["with"]["path"],"out/ci/artifacts/${{ job.status == 'success' && 'python' || 'unverified' }}.zip")
        for group,document in docs.items():
            if group!="python-checks":
                for job in document["jobs"].values():
                    for unit in job["steps"]:
                        self.assertNotIn("continue-on-error",unit)
                        self.assertNotIn("cancelled",unit.get("if",""))
                        if "if" in unit:
                            self.assertEqual(unit["if"],"always()")
                            self.assertTrue(unit.get("uses")==work.PINS["upload"] or
                                            unit.get("run","").startswith(("python -B tools/ci_job.py finish ",
                                                                           "python -B tools/ci_job.py smoke")))

    def test_python_evidence(self):
        identity={"commit":"b"*40,"run":"123"}
        checks=work.python_steps()
        good={x["id"]:"success" for x in checks}
        good["warehouse_job_status"]="success"
        base=pkg.ROOT/"out"
        base.mkdir(exist_ok=True)
        for issue in ("none","multiple","missing","skipped","cancelled","other","invalid"):
            env=good.copy()
            failures=[]
            if issue=="multiple":
                env["warehouse_job_status"]="failure"
                for i in (1,2,-1):
                    env[checks[i]["id"]]="failure"
                    failures.append((checks[i]["run"],"failure"))
            elif issue=="other":
                env["warehouse_job_status"]="failure"
            elif issue!="none":
                key=checks[0]["id"]
                if issue=="missing":
                    del env[key]
                else:
                    env[key]="unknown" if issue=="invalid" else issue
                failures=[(checks[0]["run"],issue)]
            with self.subTest(issue=issue),TemporaryDirectory(dir=base) as temp:
                target=Path(temp).resolve()/"artifacts"
                with patch.object(worker,"OUTPUT",target),patch.object(worker,"os",SimpleNamespace(environ=env)), \
                     patch("sys.stdout",new=io.StringIO()):
                    if issue=="none":
                        worker.standalone("python",identity)
                    else:
                        with self.assertRaisesRegex(ValueError,"Python verification failed"):
                            worker.standalone("python",identity)
                archive,=target.iterdir()
                members=cross.unpack(archive.read_bytes())
                cross.check_checksums(members)
                if issue=="none":
                    self.assertEqual(archive.name,"python.zip")
                    self.assertEqual(set(members),{"commands.txt","receipt.json","SHA256SUMS.txt"})
                    result=json.loads(members["receipt.json"])
                    self.assertTrue(result["passed"])
                    self.assertEqual(result["status"],"passed")
                    self.assertEqual(members["commands.txt"].decode().splitlines(),[q["run"] for q in checks])
                else:
                    self.assertEqual(archive.name,"unverified.zip")
                    self.assertEqual(set(members),{"failure.json","SHA256SUMS.txt"})
                    result=json.loads(members["failure.json"])
                    self.assertFalse(result["passed"])
                    self.assertEqual(result["status"],"failed")
                    self.assertEqual([(q["command"],q["outcome"]) for q in result["failedChecks"]],failures)
                self.assertEqual(result["identity"],identity)

    def test_local_failure_collection(self):
        checks=work.python_steps()
        entries=[dict(command=q["run"],exit=0) for q in checks]
        for broken in (entries[:-1],entries[::-1],entries+[entries[0]]):
            with self.assertRaisesRegex(ValueError,"Incomplete Python audit"):
                rehearsal.python_environment(broken)
        entries[1]["exit"]=1
        entries[-1]["exit"]=124
        env=rehearsal.python_environment(entries)
        self.assertEqual(env["warehouse_job_status"],"failure")
        base=pkg.ROOT/"out"
        base.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=base) as tmp:
            home=Path(tmp).resolve()/"ci-r"/"local"
            repo=home/"repo"
            repo.mkdir(parents=True)
            inputs.fresh(home/"rehearsal.json",b'{"head":"test"}')
            with patch.object(worker,"ROOT",repo),patch.object(inputs,"ROOT",repo), \
                 patch.object(inputs,"git",return_value=b"test"),patch.object(worker,"os",SimpleNamespace(environ=env)):
                with self.assertRaisesRegex(ValueError,"Local Python verification failed"):
                    worker.local_step("python")
            proof,=(repo/"out"/"ci-local").iterdir()
            self.assertEqual(proof.name,"failure.json")
            result=json.loads(proof.read_bytes())
            self.assertFalse(result["passed"])
            self.assertEqual([q["command"] for q in result["failedChecks"]],[checks[1]["run"],checks[-1]["run"]])
            records=[]
            outcomes=[SimpleNamespace(returncode=1),subprocess.TimeoutExpired("fake",900),SimpleNamespace(returncode=0)]
            with patch.object(rehearsal.subprocess,"run",side_effect=outcomes),patch("sys.stdout",new=io.StringIO()):
                for check in checks[:3]:
                    rehearsal.execute(repo,check["run"],["unused"],900,records)
            self.assertEqual([r["exit"] for r in records],[1,124,0])

    def test_yaml_rejections(self):
        spec=work.benchmarks()
        data=work.serialized("gate3-4",spec)
        for old,new in [(b"workflow_dispatch",b"push"),(b"contents: \x22read",b"contents: \x22write"),
                        (b"@31e8a613854930ab264642ff7484d4461689f95c",b"@main"),(b"R2026b",b"R2025a"),(b"timeout-minutes: 195",b"timeout-minutes: 360"),
                        (b"retention-days: 14",b"retention-days: 30"),(b"max-parallel: 4",b"max-parallel: 21"),
                        (b"private == false",b"private == true"),(b"fetch-depth: 0",b"fetch-depth: 1"),
                        (b"ci_stage(",b"unused("),(b"ci_job.py prepare",b"ci_job.py finish"),
                        (b"part: [1, 2",b"part: [1, 1"),(b"always()",b"success()"),
                        (b"permissions:",b"permissions:\n  contents: \x22read\x22")]:
            self.assertIn(old,data)
            with self.subTest(original=old),self.assertRaises(ValueError):
                work.review("gate3-4",data.replace(old,new,1),spec)
        for extra in (b"  run: |\n",b"alias: *default\n",b"name: \x22replaced\x22\n",b"bad: null\n"):
            with self.assertRaises(ValueError):
                work.review("gate3-4",data+extra,spec)

    def test_local_receipt_boundary(self):
        folder=pkg.ROOT/"out"
        folder.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=folder) as tmp:
            case=Path(tmp)/"ci-r"/"local"
            repo=case/"repo"
            repo.mkdir(parents=True)
            head="1"*40
            inputs.fresh(case/"rehearsal.json",json.dumps(dict(head=head)).encode("ascii"))
            env=rehearsal.python_environment([dict(command=q["run"],exit=0) for q in work.python_steps()])
            with patch.object(worker,"ROOT",repo),patch.object(inputs,"ROOT",repo), \
                 patch.object(inputs,"git",return_value=head.encode()),patch.object(worker,"os",SimpleNamespace(environ=env)), \
                 patch("sys.stdout",new=io.StringIO()):
                with self.assertRaisesRegex(ValueError,"external destination"):
                    inputs.fresh(case/"outside.txt",b"forbidden")
                worker.local_step("python")
                self.assertFalse((case/"python.json").exists())
                with self.assertRaises(FileExistsError):
                    worker.local_step("python")
            self.assertFalse((case/"outside.txt").exists())
            rehearsal.collect(repo,("python.json",))
            self.assertEqual(json.loads((case/"python.json").read_bytes()),[x["run"] for x in work.python_steps()])
            with self.assertRaises(FileExistsError):
                rehearsal.collect(repo,("python.json",))
            with self.assertRaisesRegex(ValueError,"receipt list"):
                rehearsal.collect(repo,("any-file",))

    def test_rehearsal_is_narrow(self):
        jobs,cmd,check=rehearsal.read_steps()
        self.assertEqual(cmd,"addpath('tools'); ci_smoke()")
        self.assertEqual(jobs[:2],["python -B tools/transitions.py","python -B tools/verify_t1.py"])
        self.assertEqual(check,"python -B tools/ci_job.py smoke")
        self.assertEqual(jobs[2:-1],["python -B tools/"+q for q in work.references()])
        for item in ("python -B tools/ci_job.py prepare s6 1","python -B tools/ci_job.py smoke && x",
                     "python -B tools/verify_t1.py --write","python -B tools/run_local.py --stage S2"):
            with self.assertRaisesRegex(ValueError,"Unapproved local step"):
                rehearsal.run_python(item)
        with patch.object(inputs,"os",SimpleNamespace(environ={})),self.assertRaisesRegex(ValueError,"manual Linux"):
            inputs.live()
        for dest in ("TODO(url)",work.benchmarks()["input"]["sourcePage"],"http://invalid","file:///local"):
            with self.assertRaises(ValueError):
                inputs.download(dest,{})
        for label,j in [("s19",1),("s1",1),("s9",9),("s6",0),("s16",-1),("s14",True)]:
            with self.assertRaises(ValueError):
                inputs.configuration(label,j)
        for label in ("s11","s12","s13","s14","s15","s16"):
            cfg=inputs.configuration(label,1)
            self.assertEqual(len(cfg["all"]),len(work.benchmarks()["stages"][label]["times"]))
            self.assertFalse(cfg["hasVerdict"])

    def test_historical_pilot_binding(self):
        runs = work.benchmarks()["stages"]
        self.assertEqual(set(inputs.FROZEN),work.HISTORY)
        for name in ("s14","s15","s16"):
            historical = runs[name]
            self.assertEqual(historical["source"],"v47")
            self.assertEqual(historical["frozen"]["tree"],"b51618ed5fbbfd7953b210e88a61025b2636ea30")
            self.assertEqual(historical["frozen"]["members"],344)
            for rank in (1,historical["parts"],0):
                cfg = inputs.configuration(name,rank)
                self.assertEqual((cfg["codeVersion"],cfg["computeVersion"]),("v47",historical["calculation"]))
            lost = deepcopy(runs)
            del lost[name]["frozen"]
            with patch.object(work,"benchmarks",return_value={"stages":lost}):
                with self.assertRaisesRegex(ValueError,"changed computation"):
                    inputs.configuration(name,1)

    def test_abstract_cross_platform(self):
        left=summary("S6")
        right=deepcopy(left)
        for q in [right,*right["probes"]]:
            q["platform"]="GLNXA64"
            q["matlabVersion"]="simulated-host"
        r=right["probes"][0]
        r["seconds"]+=13
        r["details"]["seconds"][0]=.6
        r["details"]["erc"][0]+=5e-10
        result=cross.compare(left,right)
        self.assertFalse(result["sameHostLabel"])
        self.assertGreater(result["maxAbsolute"],4e-10)
        self.assertEqual(result["hostTimings"],402)
        for field,change,reason in (("index",.0000000001,"exceeds"),("index",False,"numeric"),
                                    ("events",["claim","enter","ship"],"discrete"),
                                    ("erc",[1.4+2e-9,2.1],"exceeds"),("erc",[1.4],"shape"),
                                    ("seconds",[-1,.2],"invalid host")):
            bad=deepcopy(right)
            bad["probes"][0]["details"][field]=change
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,reason):
                cross.compare(left,bad)
        self.assertEqual(cross.tolerance("S8",("trace",),(2,3)),0)
        self.assertEqual(cross.tolerance("S8",("trace",),(2,4)),1e-9)
        self.assertEqual(cross.tolerance("S13",("result","plans","local","seconds"),()),1e-7)
        self.assertEqual(cross.tolerance("S17",("closest",),(3,)),1e-7)
        for path in (("data","report","battery","seconds"),("ranks",),("boxCount",),("choice",)):
            with self.assertRaisesRegex(ValueError,"exceeds"):
                cross.inspect_value(12,12.0000000001,"S10","discrete",Counter(),path)

    @staticmethod
    def pilot_pair(stage,method):
        before=summary(stage)
        for p in before["probes"]:
            run=dict(method=method,status="ok",traceSha="a"*64,inputSha="c"*64,seconds=1,
                     metrics=dict(negotiationS=.5,simulationS=1,layoutSha="d"*64,events=10))
            p["details"]=dict(runs=run if stage=="S15" else [run])
        after=deepcopy(before)
        for p in [after,*after["probes"]]:
            p["platform"]="GLNXA64"
        runs=after["probes"][0]["details"]["runs"]
        return before,after,runs if isinstance(runs,dict) else runs[0]

    def test_cross_platform_pilot_traces(self):
        self.check_traces("S14","oneway")
        self.check_traces("S14","twoway")
        self.check_traces("S14","fixed")
        self.check_traces("S15","fixed")
        self.check_traces("S16","fixed")

    def check_traces(self,stage,method):
        a,b,row=self.pilot_pair(stage,method)
        size=len(a["probes"])
        self.assertEqual(cross.compare(a,b)["traceMatches"],f"{size}/{size}")
        row["traceSha"]="b"*64
        self.assertEqual(cross.compare(a,b)["traceMatches"],f"{size-1}/{size}")
        self.assertEqual(cross.compare(b,a)["traceMatches"],f"{size-1}/{size}")
        for malformed in ("","c"*63,"g"*64,False):
            row["traceSha"]=malformed
            with self.assertRaisesRegex(ValueError,"traceSha"):
                cross.compare(a,b)
        del row["traceSha"]
        with self.assertRaisesRegex(ValueError,"traceSha"):
            cross.compare(a,b)
        row["traceSha"]="b"*64
        for owner,key,change in ((row,"inputSha","e"*64),(row["metrics"],"layoutSha","f"*64),
                                 (row["metrics"],"events",11)):
            previous=owner[key]
            owner[key]=change
            with self.assertRaisesRegex(ValueError,key):
                cross.compare(a,b)
            owner[key]=previous
        for item in [b,*b["probes"]]:
            item["platform"]=a["platform"]
        for timing in (.5,.6):
            row["metrics"]["negotiationS"]=timing
            for left,right in ((a,b),(b,a)):
                comparison=cross.compare(left,right)
                self.assertTrue(comparison["sameHostLabel"])
                self.assertEqual(comparison["traceMatches"],f"{size-1}/{size}")
        for invalid in (-1,True,None,float("inf")):
            row["metrics"]["negotiationS"]=invalid
            with self.assertRaisesRegex(ValueError,"invalid host timing"):
                cross.compare(a,b)
        if stage=="S14" and method!="fixed":
            original=a["probes"][0]["details"]["runs"][0]
            with patch.dict(original["metrics"],{},clear=True),patch.dict(row["metrics"],{},clear=True), \
                    self.assertRaisesRegex(ValueError,"invalid host timing"):
                cross.compare(a,b)
        row["metrics"]=None
        with self.assertRaisesRegex(ValueError,"metrics"):
            cross.compare(a,b)

    def test_unavailable_s16_has_no_digest(self):
        a,b,row=self.pilot_pair("S16","fixed")
        first=a["probes"][0]["details"]["runs"][0]
        first.update(status="unavailable",traceSha="")
        row.update(status="unavailable",traceSha="")
        self.assertEqual(cross.compare(a,b)["traceMatches"],"9/9")
        row["traceSha"]="e"*64
        with self.assertRaisesRegex(ValueError,"unavailable trace"):
            cross.compare(a,b)

    def test_s8_segment_columns(self):
        self.check_segment([2,1,0.0,0.0,1],2)
        self.check_segment([2,1,0.0,0.0,1],3)

    def check_segment(self,row,column):
        for matrix in (True,False):
            def inspect(index,change):
                copy=row.copy()
                copy[index]+=change
                a,b=([row,row],[row,copy]) if matrix else (row,copy)
                metrics=Counter()
                cross.inspect_value(a,b,"S8","S8 segments",metrics,("segments",))
                return metrics
            with self.subTest(matrix=matrix,column=column):
                self.assertEqual(inspect(column,5.7e-14)["maximum"],5.7e-14)
                self.assertEqual(inspect(column,1e-9)["maximum"],1e-9)
                for delta in (1.00001e-9,1e-6):
                    with self.assertRaisesRegex(ValueError,"exceeds"):
                        inspect(column,delta)
                for discrete in (0,1,4):
                    with self.assertRaisesRegex(ValueError,"exceeds"):
                        inspect(discrete,1e-12)

    @staticmethod
    def gate4_sample(key="s10-first"):
        cfg=inputs.configuration(key,0)
        data=summary("S10")
        for record in [data,*data["probes"]]:
            record.update(codeVersion=cfg["codeVersion"],computeVersion=cfg["computeVersion"])
        for p in data["probes"][:-1]:
            name=p["name"]
            p["details"]=dict(name=name,repeat=["a"*64]*2 if name.startswith("a") else [],equal=True,
                              data=dict(calls=[]),count=1)
        return data

    def test_s10_same_platform_requires_identical_repeats(self):
        self.check_platforms(self.gate4_sample())

    def check_platforms(self,original):
        other=deepcopy(original)
        other["probes"][0]["details"]["repeat"]=["b"*64]*2
        # The two repeats inside one record must agree, even on a common host.
        self.assertEqual(cross.compare(original,original)["repeatMatches"],"30/30")
        for platform,version in (("PCWIN64","test-A"),("PCWIN64","test-B"),("GLNXA64","test-B")):
            for item in [other,*other["probes"]]:
                item.update(platform=platform,matlabVersion=version)
            for x,y in ((original,other),(other,original)):
                self.assertEqual(cross.compare(x,y)["repeatMatches"],"29/30")
            self.assertEqual(cross.compare(original,other)["sameHostLabel"],version=="test-A")
            row=other["probes"][0]["details"]
            row["repeat"][1]="c"*64
            with self.assertRaisesRegex(ValueError,"S10 repeat"):
                cross.compare(original,other)
            row["repeat"][1]="b"*64
            row["count"]=2
            with self.assertRaisesRegex(ValueError,"count exceeds"):
                cross.compare(original,other)
            row["count"]=1

    def test_s9_replay_compares_every_saved_row(self):
        import flow_report as flow
        result=summary("S9")
        cfg=inputs.configuration("s9",0)
        for row in [result,*result["probes"]]:
            row.update(codeVersion=cfg["codeVersion"],computeVersion=cfg["computeVersion"])
        gate=dict(qualified=True,series="gate",failed=[])
        old=dict(rows=deepcopy([p["details"] for p in result["probes"][:-1]]),gate=gate)
        with patch.object(reports,"saved",return_value=old),patch.object(flow,"validate",return_value=gate), \
                patch.object(flow,"row_details",side_effect=lambda x:x):
            self.assertTrue(reports.replay("s9",result)["qualified"])
            for i,r in enumerate(old["rows"]):
                r["events"][-1]="different"
                with self.subTest(row=i),self.assertRaisesRegex(ValueError,rf"s9\[{i}\].events.*discrete"):
                    reports.replay("s9",result)
                r["events"][-1]="ship"

    def test_s10_pairs_checked_on_both_hosts(self):
        self.bad_gate4_pairs()

    def bad_gate4_pairs(self):
        original=self.gate4_sample()
        for update in (dict(repeat=["a"*64,"b"*64]),dict(repeat=["a"*64]),dict(repeat=["g"*64]*2),
                       dict(repeat=["1"*63]*2),dict(repeat=["2"*65]*2),dict(repeat=[]),
                       dict(equal=False),dict(equal=1)):
            other=deepcopy(original)
            for item in [other,*other["probes"]]:
                item["platform"]="GLNXA64"
            other["probes"][0]["details"].update(update)
            with self.subTest(update=update):
                for left,right in ((original,other),(other,original)):
                    with self.assertRaisesRegex(ValueError,"S10 repeat"):
                        cross.compare(left,right)
        other=deepcopy(original)
        other["probes"][30]["details"]["repeat"]=["a"*64]*2
        with self.assertRaisesRegex(ValueError,"B repeats"):
            cross.compare(original,other)

    @staticmethod
    def calls_with_distances():
        audit=dict(linkMm=1.,linkHeldMm=2.,linkLinkMm=3.,carryMm=-4.)
        row=dict(name="b15",data=dict(calls=[dict(topDown=True,audit={}),dict(audit=audit)]))
        expected=[dict(name="b15",call=1),dict(name="b15",call=2,**audit)]
        return row,expected

    def test_s10_clearance_values_and_roster(self):
        row,expected=self.calls_with_distances()
        reports.check_clearances([row],expected)
        self.bad_clearances(row,expected)
        expected[1]["linkMm"]=0.0
        row["data"]["calls"][1]["audit"]["linkMm"]=1e-7
        reports.check_clearances([row],expected)
        row["data"]["calls"][0]["audit"]["carryMm"]=0
        with self.assertRaisesRegex(ValueError,"top-down"):
            reports.check_clearances([row],expected)

    def bad_clearances(self,row,expected):
        for field in ("linkMm","linkHeldMm","linkLinkMm","carryMm"):
            damaged=deepcopy(row)
            audit=damaged["data"]["calls"][1]["audit"]
            audit[field]+=5e-8
            reports.check_clearances([damaged],expected)
            audit[field]=expected[1][field]+1e-6
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,field):
                reports.check_clearances([damaged],expected)
            del audit[field]
            with self.assertRaisesRegex(ValueError,field):
                reports.check_clearances([damaged],expected)
        for wrong in (expected[:1],expected+[expected[-1]],expected[::-1],
                      [expected[0],dict(expected[1],call=1)],[expected[0],dict(expected[1],name="b14")],
                      [expected[0],dict(expected[1],carryMm=False)]):
            with self.subTest(table=wrong),self.assertRaises(ValueError):
                reports.check_clearances([row],wrong)

    def test_s10_replay_both_series(self):
        self.check_s10_replay("s10-first",False)
        self.check_s10_replay("s10-repeat",True)

    def check_s10_replay(self,key,qualified):
        import exception_report as fault
        data=self.gate4_sample(key)
        row,expected=self.calls_with_distances()
        records=[p["details"] for p in data["probes"][:-1]]
        records[44]["data"]=row["data"]
        gate=dict(qualified=qualified,series=key,failed=[] if qualified else ["b06"],a=[[]]*30,b=[[]]*20)
        def compact(r,_):
            return {k:r[k] for k in ("name","count","repeat")}
        saved=dict(rows=deepcopy([compact(r,None) for r in records]),gate=gate)
        tables={"s10-first":[],"s10-repeat":[]}
        tables[key]=expected
        original_read=pkg.read_member
        def read(name):
            return json.dumps(tables).encode() if name=="ci/gate4_distances.json" else original_read(name)
        with patch.object(fault,"validate",return_value=gate),patch.object(fault,"compact",side_effect=compact), \
                patch.object(reports,"saved",return_value=saved),patch.object(pkg,"read_member",side_effect=read):
            records[23]["repeat"]=["b"*64]*2
            decision=reports.replay(key,data)
            self.assertEqual(decision["repeatMatches"],"29/30")
            self.assertEqual(decision["qualified"],qualified)
            self.assertEqual(decision["failed"],gate["failed"])
            cfg=dict(inputs.configuration(key,0),identity={"commit":"d"*40,"run":"1"})
            packet=cross.unpack(reports.stage_bundle(data,synthetic_blob(data),cfg,decision))
            self.assertIn(b"29/30",packet["report.md"])
            self.assertEqual(cross.read_json(packet["run-verified.json"])["decision"],decision)
            self.assertEqual(saved["rows"][23]["repeat"],["a"*64]*2)
            self.assertEqual(records[23]["repeat"],["b"*64]*2)
            records[23]["equal"]=False
            with self.assertRaisesRegex(ValueError,"S10 repeat"):
                reports.replay(key,data)
            records[23]["equal"]=True
            records[23]["repeat"][1]="c"*64
            with self.assertRaisesRegex(ValueError,"S10 repeat"):
                reports.replay(key,data)
            records[23]["repeat"][1]="b"*64
            records[23]["count"]+=1
            with self.assertRaisesRegex(ValueError,"count exceeds"):
                reports.replay(key,data)
            records[23]["count"]-=1
            del saved["rows"][23]["count"]
            with self.assertRaisesRegex(ValueError,"fields"):
                reports.replay(key,data)
            saved["rows"][23]["count"]=1
            tables[key]=expected[:1]
            with self.assertRaisesRegex(ValueError,"Missing S10 clearance"):
                reports.replay(key,data)

    def test_earlier_rehearsal_requires_all_windows_pairs(self):
        head="a"*40
        facts=dict(failed=["b06"],qualified=False,repeatMatches="30/30")
        with patch.object(inputs,"git",return_value=b"") as tree:
            saved=rehearsal.archived_format(head,"s10-first",facts)
            tree.assert_called_once_with("ls-tree","--name-only",head,"--","ci/gate4_distances.json")
            self.assertEqual(saved,dict(failed=["b06"],qualified=False))
            with self.assertRaisesRegex(ValueError,"historical Windows repeats"):
                rehearsal.archived_format(head,"s10-repeat",dict(facts,repeatMatches="29/30"))
        with patch.object(inputs,"git",return_value=b"ci/gate4_distances.json"):
            self.assertEqual(rehearsal.archived_format(head,"s10-first",facts)["repeatMatches"],"30/30")

    def test_registered_s10_distances(self):
        self.assertIn("ci/gate4_distances.json",pkg.FILES)
        raw=pkg.read_member("ci/gate4_distances.json")
        self.assertEqual(sha256(raw).hexdigest(),"49a2d1d9b3abc7b1989ccf55f337caee781170faac0c9bc19eb151517e42ff58")
        tables=cross.read_json(raw)
        self.assertEqual([len(tables[k]) for k in ("s10-first","s10-repeat")],[8,10])

    def test_s13_numeric_columns(self):
        self.check_s13_table("survey",7,7)
        self.check_s13_table("segments",4,3)
        self.check_s13_table("trace",8,8)

    def check_s13_table(self,key,width,column):
        # MATLAB writes a single row as a vector. The last index is the column in either shape.
        keys=("result",key) if key=="survey" else ("result","cases","plans","local",key)
        row=list(range(1,width+1))
        row[column-1]=0.0
        for matrix in (False,True):
            def inspect(index,delta):
                other=row.copy()
                other[index]+=delta
                a,b=([row,row],[row,other]) if matrix else (row,other)
                metrics=Counter()
                cross.inspect_value(a,b,"S13",key,metrics,keys)
                return metrics
            with self.subTest(field=key,matrix=matrix):
                self.assertEqual(inspect(column-1,1.1e-13)["maximum"],1.1e-13)
                limit=inspect(column-1,1e-9)
                self.assertEqual(limit["continuous"],2 if matrix else 1)
                self.assertEqual(limit["exact"],(width-1)*(2 if matrix else 1))
                for delta in (1.00001e-9,1e-6):
                    with self.assertRaisesRegex(ValueError,"exceeds"):
                        inspect(column-1,delta)
                for j in range(width):
                    if j!=column-1:
                        for delta in (1e-13,1):
                            with self.assertRaisesRegex(ValueError,"exceeds"):
                                inspect(j,delta)
        self.assertEqual(cross.tolerance("S12",keys,(1,column-1)),0)

    def test_invalid_records(self):
        original=summary("S9")
        for key,value,why in [("remaining",1,"Incomplete"),("status","CONTINUE","Incomplete"),
                              ("attempted",20,"counters"),("frameworkVersion","other","identity"),
                              ("reviewRequired",False,"identity")]:
            with self.assertRaisesRegex(ValueError,why):
                cross.validate_summary(dict(original,**{key:value}))
        bad=deepcopy(original)
        bad["probes"][2]["attemptId"]=bad["probes"][1]["attemptId"]
        with self.assertRaisesRegex(ValueError,"order"):
            cross.validate_summary(bad)
        for k,v in (("stage","S10"),("status","failed"),("diagnostic","wrong"),("name","f19"),("seconds",float("inf"))):
            bad=deepcopy(original)
            bad["probes"][0][k]=v
            with self.assertRaises(ValueError):
                cross.validate_summary(bad)
        other=deepcopy(original)
        for d in [other,*other["probes"]]:
            d["computeVersion"]="c"+"0"*16
        with self.assertRaisesRegex(ValueError,"Different computations"):
            cross.compare(original,other)

    def test_input_integrity(self):
        good=b"verified input"
        check={"bytes":len(good),"sha256":sha256(good).hexdigest()}
        self.assertEqual(inputs.validate_bytes(good,check),good)
        with self.assertRaisesRegex(ValueError,"length"):
            inputs.validate_bytes(good[:-1],check)
        with self.assertRaisesRegex(ValueError,"checksum"):
            inputs.validate_bytes(good[::-1],check)
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            cross.read_json(b'{"a":1,"a":2}')
        with self.assertRaisesRegex(ValueError,"Nonfinite"):
            cross.read_json(b'{"a":NaN}')
        for members in (["../a"],["a","A"],["a/b"],[".hidden"],["a:b"]):
            out=io.BytesIO()
            with ZipFile(out,"w") as z:
                for item in members:z.writestr(item,b"x")
            with self.assertRaisesRegex(ValueError,"Unsafe"):
                cross.unpack(out.getvalue())
        items=cross.unpack(reports.zip_items({"record.txt":b"hello"}))
        cross.check_checksums(items)
        items["record.txt"]=b"HELLO"
        with self.assertRaisesRegex(ValueError,"Checksum"):
            cross.check_checksums(items)

    def test_synthetic_placements(self):
        rows=[{"orderId":"synthetic-"+str(i)} for i in range(1,201)]
        item={"length/mm":300,"width/mm":210,"height/mm":170,"weight/kg":5}
        data={x["orderId"]:{"item_sequence":{"1":item}} for x in rows}
        original=summary("S6")
        for row in original["probes"][:-1]:
            row["details"]=dict(configId=cross.local.gate_catalog()[0],pallets=[1]*17,erc=[0.]*17)
        raw=json.dumps(data).encode("ascii")
        reports.verify_gate_costs(original,raw,dict(orders=rows))
        original["probes"][-2]["details"]["pallets"][-1]+=1
        with self.assertRaisesRegex(ValueError,"placement disagreement"):
            reports.verify_gate_costs(original,raw,dict(orders=rows))

    def test_fresh_sessions(self):
        s=summary("S5")
        s.update(priorSeconds=8.25,attempted=31,reused=20,secondsBeforeExport=10.0)
        s["resultZip"]="results_2.zip"
        cfg=dict(selected=ref.names("S5"),part=1,preloaded=0)
        partial=deepcopy(s)
        partial.update(priorSeconds=0,attempted=20,reused=0,remaining=31,
                       secondsBeforeExport=8.25,status="CONTINUE",resultZip="results_1.zip")
        partial["probes"][20:]=[[]]*31
        head="status,stage,code_version,compute_version,matlab_version,attempted,reused,remaining,seconds\n"
        def line(a):
            return (f'{a["status"]},S5,{a["codeVersion"]},{a["computeVersion"]},test-A,{a["attempted"]},'
                    f'{a["reused"]},{a["remaining"]},{a["secondsBeforeExport"]}\n')
        def archive(a,log):
            return reports.zip_items({"summary.json":json.dumps(a).encode(),"session_log.csv":log.encode()})
        root=pkg.ROOT/"out"
        root.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=root) as folder:
            code=Path(folder).resolve()
            files=["results_1.zip","results_2.zip"]
            f,g=[code/k for k in files]
            log=head+line(partial)
            f.write_bytes(archive(partial,log))
            g.write_bytes(archive(s,log+line(s)))
            rows=reports.verify_sessions(cfg,s,code,files)
            self.assertEqual([r["fresh"] for r in rows],[20,31])
            with self.assertRaisesRegex(ValueError,"session set"):
                reports.verify_sessions(cfg,s,code,files[1:])
            for field,value in [("priorSeconds",12),("attempted",19),("status","ERROR"),("reused",1)]:
                f.write_bytes(archive(dict(partial,**{field:value}),log))
                with self.assertRaisesRegex(ValueError,"progression|history"):
                    reports.verify_sessions(cfg,s,code,files)
            bad=deepcopy(partial)
            bad["probes"][0]["details"]["index"]=2
            f.write_bytes(archive(bad,log))
            with self.assertRaisesRegex(ValueError,"history"):
                reports.verify_sessions(cfg,s,code,files)
            f.write_bytes(archive(partial,log))
            for invalid in (head+line(s),log.replace("8.25","8.35")+line(s)):
                g.write_bytes(archive(s,invalid))
                with self.assertRaisesRegex(ValueError,"log mismatch"):
                    reports.verify_sessions(cfg,s,code,files)

    def test_automatic_budget_break(self):
        from verify_t1 import tuning_fixture
        s,expected=tuning_fixture("S5")
        s.update(attempted=31,reused=20,priorSeconds=520)
        sessions=[dict(fresh=20,prior=0),dict(fresh=31,prior=20)]
        reports.continued_gate(s,expected,sessions)
        for column,bad in [("fresh",30),("prior",19)]:
            broken=deepcopy(sessions)
            broken[-1][column]=bad
            with self.assertRaisesRegex(ValueError,"cold-start"):
                reports.continued_gate(s,expected,broken)
        changed=deepcopy(s)
        changed["probes"][10]["details"]["issueCounts"][0]=1
        with self.assertRaisesRegex(ValueError,"Changed row"):
            reports.continued_gate(changed,expected,sessions)
        changed=deepcopy(s)
        changed["probes"][-1]["details"]["choices"][1]["tiedCount"]+=1
        with self.assertRaisesRegex(ValueError,"tuning outcome"):
            reports.continued_gate(changed,expected,sessions)

    def test_worker_barrier(self):
        home=pkg.ROOT/"out"
        home.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=home) as d:
            dest=Path(d).resolve()
            cfg=inputs.configuration("s9",0)
            proof=dict(commit="a"*40,run="135")
            incoming=dest/"parts"
            incoming.mkdir()
            for i in range(1,cfg["parts"]+1):
                name="s9-part-"+str(i)
                path=incoming/name/(name+".zip")
                inputs.fresh(path,historical_part("s9",i,proof))
            self.assertEqual(inputs.assemble(cfg,dest/"good",incoming,proof),20)
            self.assertFalse((dest/"good"/"gate.mat").exists())
            self.assertEqual((dest/"good"/"f20.mat").read_bytes(),b"f20")
            with self.assertRaisesRegex(ValueError,"Unrelated partition"):
                inputs.assemble(cfg,dest/"bad-run",incoming,dict(proof,run="136"))
            self.assertFalse((dest/"bad-run").exists())
            (incoming/"alien").mkdir()
            with self.assertRaisesRegex(ValueError,"partition set"):
                inputs.assemble(cfg,dest/"extra",incoming,proof)
            self.assertFalse((dest/"extra").exists())

    def test_license_scope(self):
        names={"LICENSE","THIRD_PARTY_NOTICES.md"}
        self.assertEqual(set(scan.KNOWN_LICENSES),names)
        self.assertTrue(names<=set(pkg.FILES))
        for name in names:
            raw=pkg.read_member(name)
            self.assertTrue(scan.known_license(name,raw))
            self.assertFalse(scan.contents_flags(raw,name,b"")["credit_or_license"])
            for other in ("docs/"+name,name.lower(),"example.py",scan.blob_name({name,"x.md"})):
                self.assertGreater(scan.contents_flags(raw,other,b"")["credit_or_license"],0)
            altered=raw+b"\nfixture"+b"@example.invalid\n"
            self.assertFalse(scan.known_license(name,altered))
            flags=scan.contents_flags(altered,name,b"")
            self.assertGreater(flags["credit_or_license"],0)
            self.assertEqual(flags["other_email"],1)
        self.assertEqual(sha256(pkg.read_member("LICENSE")).hexdigest(),"1588d828ae112aa19133d10a6c62d89c86ec763c43976c7319c3bf39429f1501")
        notice=pkg.read_member("THIRD_PARTY_NOTICES.md")
        self.assertEqual(sha256(notice[-1459:]).hexdigest(),
                         "143077f9f6a8de5a99f78c2c2472801fb53cf240277ef661642f079b9acdfff8")
        self.assertIn(b"upstream license file does not name a copyright holder",notice)
        for value in (b"UR10e",b"UR20",b"176.2",b"39.3",b"260",b"43",b"armModel.m",b"check_arm_model.m"):
            self.assertIn(value,notice)

    def test_scanner_preserves_privacy(self):
        name=b"private"+"person".encode()
        msg=name+b"@" + b"example.invalid"
        src=b"data "+msg+b" "+b"gh"+b"p_"+b"x"*30+b" "+b"D"+b":/workspace"
        r=scan.signatures(src,name)
        self.assertEqual(r,Counter(other_email=1,local_username=1,drive_path=1,token=1))
        self.assertNotIn(name.decode(),scan.safe_name(msg.decode(),name))
        self.assertFalse(scan.signatures(b"actions/checkout"+b"@v4.2.2",name))
        self.assertTrue(scan.contents_flags(b"# derived "+b"from prior source","test.py",name)["code_provenance_review"])
        who=b"77+safe"+b"@users.noreply.github.com"
        controls=scan.identity_counts([("a",msg,msg),("b",who,who),("c",b"robot"+b"@host",who)])
        self.assertEqual([controls[q] for q in ("otherAuthor","otherCommitter","commitsWithEmail",
                         "uniqueNonNoreplyEmails","otherNonDomainFields")],[2,1,1,1,1])
        self.assertFalse(scan.category("tools/example.py",scan.BIG))
        self.assertEqual(scan.category("vendor/a.py",scan.BIG+1),Counter(over_5_MB=1,vendor_path=1))
        self.assertTrue(scan.category("data/raw/file",12)["raw_file"])
        marked=b'{"1234'+b'5678":{"item_' + b'sequence":{"article":"x","weight/'+b'kg":1}}}'
        self.assertTrue(scan.signatures(marked,name)["raw_order_object"])

    def test_arm_limit(self):
        q=dict(status="checked",samples=1000,seed=20270106,positionLimitMm=1e-6,elementLimit=1e-9,passed=True)
        for key in "abc":
            q[key]=dict(passed=True,maxPositionMm=1e-6,maxRotationElement=1e-9)
        self.assertEqual(worker.check_arm(json.dumps(q).encode()),q)
        for key in "abc":
            a=deepcopy(q)
            a[key]["maxPositionMm"]+=1e-12
            with self.assertRaisesRegex(ValueError,"pose"):
                worker.check_arm(json.dumps(a).encode())
        q["samples"]-=1
        with self.assertRaisesRegex(ValueError,"cross-check"):
            worker.check_arm(json.dumps(q).encode())
