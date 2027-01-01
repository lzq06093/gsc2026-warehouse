"""Separate Python steps for the manual public workflows. Never launch MATLAB from here."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re

import ci_diagnostics as diagnostics
import ci_inputs as inputs
import ci_reports as reports
import ci_workflows as plan
import compare_platforms as cross
from freeze_p1 import require
import package_t1 as pkg
import run_local as local

ROOT = pkg.ROOT
OUTPUT = ROOT/"out"/"ci"/"artifacts"


def test_roster():
    """Independently resolve the registered test method names, excluding test fixtures."""
    wanted=set()
    for member in pkg.FILES:
        if member.startswith("tests/") and member.endswith("Test.m"):
            raw=pkg.read_member(member).decode("utf-8")
            for block in re.findall(r"(?ms)^    methods \(Test\)\n(.*?)^    end$",raw):
                for method in re.findall(r"(?m)^        function (\w+)\(tc\)",block):
                    wanted.add(Path(member).stem+"/"+method)
    require(len(wanted)==local.expected_tests(),"Ambiguous S1 inventory")
    return wanted


def check_smoke(summary,*,hosted):
    verdict=local.judge_s1(summary,pkg.RELEASE,local.expected_tests())
    diagnostics.require_verdict(verdict,"S1 mandatory checks failed")
    require(summary["computeVersion"]==pkg.stage_versions()["S1"],"S1 mandatory checks failed")
    probes={p["name"]:p for p in summary["probes"]}
    names=probes["tests"]["details"]["names"]
    require(len(names)==len(set(names))==local.expected_tests() and probes["tests"]["details"]["allPassed"] is True,
            "Incomplete or duplicate S1 tests")
    require(set(names)==test_roster(),"Unexpected S1 test name")
    if hosted:
        require(summary["attempted"]==len(local.JOBS) and summary["remaining"]==summary["priorSeconds"]==0
                and [p["name"] for p in summary["probes"]]==list(local.JOBS) and
                all(p["status"]=="passed" and p["interruptions"]==0 for p in summary["probes"]),
                "Seven fresh hosted probes required")
        require(cross.valid_time(summary["secondsBeforeExport"]) and summary["secondsBeforeExport"]<7200,
                "Hosted S1 budget exceeded")
        require(summary["platform"]=="GLNXA64" and "R2026b" in summary["matlabVersion"] and verdict["s1_complete"]
                and not verdict["missing_toolboxes"] and probes["simulink"]["status"]=="passed","Incomplete Linux smoke")
    else:
        require(verdict["s1_complete"] or (verdict["missing_toolboxes"]==[local.STATS] and
                summary["status"]=="ERROR"),"Unexpected local result")
    return dict(passed=len(names),stageStatus=summary["status"],complete=verdict["s1_complete"],
                missing=verdict["missing_toolboxes"],image="probe.png",hosted=hosted)


def store(key,payload):
    # This is the only upload directory named in any template.
    require(not OUTPUT.exists() and cross.ZIP_NAME.fullmatch(key),"Invalid or reused upload target")
    inputs.fresh(OUTPUT/(key+".zip"),payload)
    print("Evidence",key,len(payload),"bytes SHA-256",sha256(payload).hexdigest())


def exported(identity,s):
    """An always-run verifier cannot promote a ZIP from a timed-out export."""
    path=ROOT/"out"/"ci"/"smoke-receipt.json"
    require(path.resolve()==path and path.is_file() and path.stat().st_size<1024,"Missing S1 export receipt")
    proof=cross.read_json(path.read_text(encoding="utf-8-sig").encode("utf-8"))
    elapsed=proof.get("elapsed")
    require(proof==dict(identity,archive=s["resultZip"],elapsed=elapsed),"Wrong S1 export identity")
    require(cross.valid_time(elapsed) and s["secondsBeforeExport"]<=elapsed<7200,"Late or impossible S1 export")
    return elapsed


def smoke(identity):
    files=list(ROOT.glob("results_*_S1_*.zip"))
    require(len(files)==1,"Expected a fresh S1 result")
    raw=cross.safe_bytes(files[0])
    s,_=cross.inner(raw)
    require(s["resultZip"]==files[0].name,"Incorrect smoke result name")
    facts=check_smoke(s,hosted=True)
    facts["afterExport"]=exported(identity,s)
    reports.verify_sessions(dict(selected=local.JOBS,part=1,preloaded=0),s,ROOT,[files[0].name])
    cfg=dict(identity=identity,stage="S1",key="s1",part=1,parts=1,selected=local.JOBS)
    store("s1",reports.stage_bundle(s,raw,cfg,facts))


def finish(key,part,identity):
    work=inputs.WORK
    path=work/"request.json"
    if key=="s8" and not path.is_file():
        # The always-run reporter also runs when the artifact download failed before prepare.
        inputs.read_s7(work.parent/"incoming",identity)
    require(path.is_file() and path.resolve()==path,"Missing or invalid prepared request")
    request=cross.read_json(path.read_bytes())
    cfg=inputs.configuration(key,part)
    loaded=len(cfg["all"])-len(cfg["terminal"]) if part==0 else 0
    if cfg["stage"]=="S8":
        digest=request.get("s7Sha256")
        require(isinstance(digest,str) and cross.HASH.fullmatch(digest),"Missing S7 preparation digest")
        cfg["s7Sha256"]=digest
    require(request==dict(cfg,identity=identity,preloaded=loaded),"Request changed after input validation")
    files=(work/"result-name.txt").read_text(encoding="utf-8-sig").splitlines()
    require(files and len(files)==len(set(files)) and all(cross.ZIP_NAME.fullmatch(name)
            and name.endswith(".zip") for name in files),"Invalid result filename")
    code=work/"p1"
    raw=cross.safe_bytes(code/files[-1])
    s,_=cross.inner(raw,roster=cfg["selected"])
    require(s["resultZip"]==files[-1],"Archive identity")
    sessions=reports.verify_sessions(request,s,code,files)
    if cfg["stage"] not in {*local.PILOTS,"S17","S18"}:
        original=work/"p1_data"/local.DATA_NAME
        require(original.resolve()==original and original.stat().st_size==local.DATA_BYTES and
                local.file_digest(original)==local.DATA_SHA256,"Input changed")
        if cfg["stage"]=="S8":
            # Keep the existing gate input check separate from reconstruction of the 20 trajectories.
            require(len(local.preflight(original,"S8")["orders"])==200,"Expected the S8 gate partition")
    facts=reports.verify_worker(request,s,code,sessions)
    facts["sessions"]=sessions
    tag=key+"-part-"+str(part) if request["parts"]>1 and part else key
    store(tag,reports.stage_bundle(s,raw,request,facts))


def check_arm(raw):
    q=cross.read_json(raw)
    require(q["status"]=="checked" and q["samples"]==1000 and q["seed"]==20270106 and q["passed"] is True and
            q["positionLimitMm"]==1e-6 and q["elementLimit"]==1e-9,"Missing UR20 cross-check")
    for role in "abc":
        v=q[role]
        require(v["passed"] is True and 0<=v["maxPositionMm"]<=1e-6 and 0<=v["maxRotationElement"]<=1e-9,
                "Robot pose disagreement")
    return q


def python_status(env):
    """Require every expected check, including commands after the first failure."""
    def outcome(key):
        value=env.get(key)
        if not value:
            return "missing"
        return value if value in ("success","failure","skipped","cancelled") else "invalid"

    failed=[]
    for check in plan.python_steps():
        status=outcome(check["id"])
        if status!="success":
            failed.append(dict(command=check["run"],outcome=status))
    job=outcome("warehouse_job_status")
    if failed or job!="success":
        return dict(status="failed",passed=False,jobStatus=job,failedChecks=failed)
    return dict(status="passed",passed=True,jobStatus=job,failedChecks=[])


def standalone(kind,identity):
    if kind=="arm":
        candidates=list((ROOT/"out").glob("arm-*-JST/check_arm_model.json"))
        require(len(candidates)==1 and candidates[0].resolve()==candidates[0],"Expected UR20 result")
        raw=candidates[0].read_bytes()
        require("R2026b" in check_arm(raw)["matlab"],"Wrong toolbox release")
        members={"check_arm_model.json":raw}
    else:
        require(kind=="python","Unknown independent job")
        status=python_status(os.environ)
        if not status["passed"]:
            record=dict(identity=identity,step=kind,**status)
            store("unverified",reports.zip_items({"failure.json":json.dumps(record).encode("ascii")}))
            print("Python verification failed",json.dumps(status),flush=True)
            raise ValueError("Python verification failed: "+json.dumps(status))
        commands=[s["run"] for s in plan.python_steps()]
        members={"commands.txt":("\n".join(commands)+"\n").encode("ascii")}
    receipt=dict(identity=identity,kind=kind)
    if kind=="python":
        receipt.update(status)
    members["receipt.json"]=json.dumps(receipt).encode("ascii")
    store(kind,reports.zip_items(members))


def local_step(action):
    require(os.environ.get("GITHUB_ACTIONS")!="true" and action in ("python","smoke") and
            ROOT.name=="repo" and ROOT.parent.parent.name=="ci-r","Rehearsal supports only checks and S1")
    state=ROOT.parent/"rehearsal.json"
    require(state.resolve()==state and state.is_file(),"Missing rehearsal state")
    meta=cross.read_json(state.read_bytes())
    require(meta["head"]==inputs.git("rev-parse","HEAD").decode().strip(),"Not the rehearsal checkout")
    directory=ROOT/"out"/"ci-local"
    if action=="python":
        status=python_status(os.environ)
        if not status["passed"]:
            inputs.fresh(directory/"failure.json",json.dumps(status).encode("ascii"))
            raise ValueError("Local Python verification failed: "+json.dumps(status))
        inputs.fresh(directory/"python.json",json.dumps([step["run"] for step in plan.python_steps()]).encode("ascii"))
        print("Rehearsal completed the Python list without publishing an artifact.")
        return
    package=ROOT/"dist"/f"T2_{pkg.RELEASE}_S1_local_results.zip"
    s,proof,body=cross.envelope(cross.safe_bytes(package),allow_local=True)
    require(proof["codeZipSha256"]==local.sha(pkg.build_bytes()) and proof["official"] is False,
            "Unverified local S1 source")
    facts=check_smoke(s,hosted=False)
    image=cross.unpack(body)["probe.png"]
    inputs.fresh(directory/"probe.png",image)
    inputs.fresh(directory/"smoke.json",json.dumps(facts).encode("ascii"))
    print(json.dumps(facts))


def hosted(args,identity):
    if args.action=="cache":
        payload=inputs.cached_input()
        print("Authenticated input",len(payload),"bytes")
    elif args.action=="history":
        import ci_history
        request=cross.read_json((inputs.WORK/"request.json").read_bytes())
        require(request==dict(inputs.configuration("s17",1),identity=identity,preloaded=0),"Foreign E7 job")
        ci_history.project(inputs.WORK)
    elif args.action=="prepare":
        inputs.prepare(args.key,args.part)
    elif args.action=="finish":
        finish(args.key,args.part,identity)
    elif args.action=="smoke":
        smoke(identity)
    else:
        standalone(args.action,identity)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest="action",required=True)
    for verb in ("python","smoke","arm","prepare","finish","cache","history"):
        p=sub.add_parser(verb)
        if verb in ("prepare","finish"):
            p.add_argument("key",choices=list(plan.benchmarks()["stages"]))
            p.add_argument("part",type=int)
    args=cli.parse_args()
    if os.environ.get("WAREHOUSE_LOCAL_REHEARSAL")=="1":
        local_step(args.action)
        return
    identity={}
    try:
        identity=inputs.live()
        hosted(args,identity)
    except Exception as exc:
        stage={"smoke":"S1","history":"S17"}.get(args.action)
        if args.action in ("prepare","finish"):
            stage=args.key.split("-")[0].upper()
        record=diagnostics.failure_record(identity,args.action,stage,exc)
        print("Verification failed",json.dumps(record,ensure_ascii=True),flush=True)
        if not OUTPUT.exists():
            try:
                store("unverified",diagnostics.failure_bundle(record,ROOT,inputs.WORK,reports.zip_items))
            except Exception:
                print("Unable to store the unverified diagnostic record.",flush=True)
        # Do not print a traceback containing local paths or exception arguments.
        raise SystemExit(1) from None


if __name__=="__main__":
    main()
