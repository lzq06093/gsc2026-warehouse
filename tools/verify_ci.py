"""Offline CI controls using generated measurements and in-memory archives."""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
from hashlib import sha256
import io
import json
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
                self.assertEqual(out["uses"],work.PINS["upload"])
                self.assertEqual(out["with"]["retention-days"],14)
                self.assertEqual(out["with"]["path"],"out/ci/artifacts/*.zip")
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
        self.assertEqual(set(work.references()),{p.name for p in (pkg.ROOT/"tools").glob("reference_*.py")})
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
            with patch.object(worker,"ROOT",repo),patch.object(inputs,"ROOT",repo), \
                 patch.object(inputs,"git",return_value=head.encode()),patch.object(worker,"os",SimpleNamespace(environ={})), \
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
