"""Separate Python steps for the dormant public workflows. Never launch MATLAB from here."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os

import ci_inputs as inputs
import ci_reports as reports
import ci_workflows as plan
import compare_platforms as cross
from freeze_p1 import require
import package_t1 as pkg
import run_local as local

ROOT = pkg.ROOT
OUTPUT = ROOT/"out"/"ci"/"artifacts"


def check_smoke(summary,*,hosted):
    verdict=local.judge_s1(summary,pkg.RELEASE,local.expected_tests())
    require(verdict["local_dev_check"] and not verdict["reasons"] and
            summary["computeVersion"]==pkg.stage_versions()["S1"],"S1 mandatory checks failed")
    probes={p["name"]:p for p in summary["probes"]}
    names=probes["tests"]["details"]["names"]
    require(len(names)==len(set(names))==local.expected_tests() and probes["tests"]["details"]["allPassed"] is True,
            "Incomplete or duplicate S1 tests")
    if hosted:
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


def smoke(identity):
    files=list(ROOT.glob("results_*_S1_*.zip"))
    require(len(files)==1,"Expected a fresh S1 result")
    raw=cross.safe_bytes(files[0])
    s,_=cross.inner(raw)
    require(s["resultZip"]==files[0].name,"Incorrect smoke result name")
    facts=check_smoke(s,hosted=True)
    cfg=dict(identity=identity,stage="S1",key="s1",part=1,parts=1,selected=local.JOBS)
    store("s1",reports.stage_bundle(s,raw,cfg,facts))


def finish(key,part,identity):
    work=inputs.WORK
    request=cross.read_json((work/"request.json").read_bytes())
    cfg=inputs.configuration(key,part)
    loaded=len(cfg["all"])-len(cfg["terminal"]) if part==0 else 0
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


def standalone(kind,identity):
    if kind=="arm":
        candidates=list((ROOT/"out").glob("arm-*-JST/check_arm_model.json"))
        require(len(candidates)==1 and candidates[0].resolve()==candidates[0],"Expected UR20 result")
        raw=candidates[0].read_bytes()
        require("R2026b" in check_arm(raw)["matlab"],"Wrong toolbox release")
        members={"check_arm_model.json":raw}
    else:
        commands=[s["run"] for s in plan.python_steps()]
        members={"commands.txt":("\n".join(commands)+"\n").encode("ascii")}
    members["receipt.json"]=json.dumps(dict(identity=identity,kind=kind)).encode("ascii")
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


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest="action",required=True)
    for verb in ("python","smoke","arm","prepare","finish"):
        p=sub.add_parser(verb)
        if verb in ("prepare","finish"):
            p.add_argument("key",choices=list(plan.benchmarks()["stages"]))
            p.add_argument("part",type=int)
    args=cli.parse_args()
    if os.environ.get("WAREHOUSE_LOCAL_REHEARSAL")=="1":
        local_step(args.action)
        return
    identity=inputs.live()
    if args.action=="prepare":
        inputs.prepare(args.key,args.part)
        return
    try:
        if args.action=="finish":
            finish(args.key,args.part,identity)
        elif args.action=="smoke":
            smoke(identity)
        else:
            standalone(args.action,identity)
    except Exception as exc:
        # An invalid or partial archive must never be labeled as a verified result.
        if not OUTPUT.exists():
            record=dict(identity=identity,status="unverified",step=args.action,error=type(exc).__name__)
            store("unverified",reports.zip_items({"failure.json":json.dumps(record).encode("ascii")}))
        raise


if __name__=="__main__":
    main()
