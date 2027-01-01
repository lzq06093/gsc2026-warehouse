"""Run the approved offline subset of the manual workflows in a fresh, private local clone."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

import ci_inputs as inputs
import ci_reports as reports
import ci_workflows as spec
import compare_platforms as cross
import package_t1 as pkg
from freeze_p1 import require
from run_local import now

ROOT=pkg.ROOT
PARENT=ROOT/"out"/"ci-r"
EMPTY=("out","dist","AGENTS.md","data","inbox",".team",".learnings")
FLAG=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0


def read_steps():
    templates=spec.check()
    pinned={
        "checkout":"actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1",
        "python":"actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0",
        "upload":"actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9",
        "download":"actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333",
        "cache":"actions/cache@55cc8345863c7cc4c66a329aec7e433d2d1c52a9",
        "matlab":"matlab-actions/setup-matlab@31e8a613854930ab264642ff7484d4461689f95c",
        "command":"matlab-actions/run-command@6ae2bf9f18a9a17cac2dea4f3b7c57b15ab36fde",
    }
    require(spec.PINS==pinned,"Unapproved action revision")
    steps=templates["python-checks"]["jobs"]["checks"]["steps"]
    python=[q["run"] for q in steps if "run" in q]
    require(python==[q["run"] for q in spec.python_steps()]+["python -B tools/ci_job.py python"],"Python command list")
    main=templates["matlab-smoke"]["jobs"]["s1"]["steps"]
    command=[q["with"]["command"] for q in main if q.get("uses")==spec.PINS["command"]]
    verify=[q["run"] for q in main if "run" in q]
    require(command==["addpath('tools'); ci_smoke()"] and verify==["python -B tools/ci_job.py smoke"],"Smoke entry")
    return python,command[0],verify[0]


def run_python(command):
    require(command in {s["run"] for s in spec.python_steps()}|
            {"python -B tools/ci_job.py python","python -B tools/ci_job.py smoke"},"Unapproved local step")
    args=command.split()
    require(args[:2]==["python","-B"] and re.fullmatch("tools/[a-z0-9_]+[.]py",args[2]),"Local command")
    return [sys.executable,*args[1:]]


def write_json(path,value):
    inputs.fresh(path,(json.dumps(value,indent=2,sort_keys=True,ensure_ascii=True,allow_nan=False)+"\n").encode("ascii"))


def clean(root):
    require(root.is_absolute() and root.resolve()==root and not any((root/k).exists() for k in EMPTY),
            "The clone is not clean")
    spec.check_copies(root)
    require(not any((root/"ci").glob("*.zip")),"Unexpected CI payload")


def clone(dest,head):
    repo=dest/"repo"
    require(not repo.exists() and dest.resolve()==dest and dest.parent==PARENT,"Fresh clone destination")
    hooks=dest/"hooks"
    hooks.mkdir()
    env=dict(os.environ,GIT_ALLOW_PROTOCOL="file",GIT_TERMINAL_PROMPT="0",GIT_NO_LAZY_FETCH="1",GIT_NO_REPLACE_OBJECTS="1")
    subprocess.run(["git","-c","core.hooksPath="+str(hooks),"clone","--quiet","--local","--no-hardlinks",
                    "--no-recurse-submodules","--single-branch","--no-tags","--",str(ROOT),str(repo)],
                   env=env,check=True,creationflags=FLAG)
    clean(repo)
    actual=subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],env=env,creationflags=FLAG)
    require(actual.decode().strip()==head,"Branch changed during local copy")
    for k in spec.GROUPS:
        name="ci/"+k+".yml"
        require((repo/name).read_bytes()==(ROOT/name).read_bytes(),"Uncommitted template")
    return repo


def python_environment(entries):
    """Derive local outcomes from the exact executed roster, never from planned command names alone."""
    checks=spec.python_steps()
    require([row["command"] for row in entries]==[s["run"] for s in checks],"Incomplete Python audit")
    outcomes={check["id"]:"failure" if row["exit"] else "success"
              for check,row in zip(checks,entries,strict=True)}
    outcomes["warehouse_job_status"]="failure" if "failure" in outcomes.values() else "success"
    return outcomes


def execute(root,label,args,timer,commands):
    case=root.parent
    step=len(commands)+1
    target=case/"logs"/f"{step:02d}.log"
    target.parent.mkdir(exist_ok=True)
    tmp=case/"tmp"
    tmp.mkdir(exist_ok=True)
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",PYTHONUTF8="1",WAREHOUSE_LOCAL_REHEARSAL="1",
             TMP=str(tmp),TEMP=str(tmp),TMPDIR=str(tmp),GIT_NO_LAZY_FETCH="1",
             GIT_ALLOW_PROTOCOL="",GIT_TERMINAL_PROMPT="0")
    for k in ("PYTHONPATH","MATLABPATH","GITHUB_TOKEN","GH_TOKEN","MLM_LICENSE_TOKEN"):
        env.pop(k,None)
    check=label in {s["run"] for s in spec.python_steps()}
    if label=="python -B tools/ci_job.py python":
        env.update(python_environment(commands))
    start=now()
    t=time.monotonic()
    with target.open("xb") as log:
        try:
            result=subprocess.run(args,cwd=root,stdout=log,stderr=subprocess.STDOUT,creationflags=FLAG,
                                  env=env,timeout=timer)
            code=result.returncode
        except subprocess.TimeoutExpired:
            if not check:
                raise
            log.write(b"\nPython check timed out.\n")
            code=124
    entry=dict(command=label,exit=code,start=start.isoformat(),end=now().isoformat(),
               seconds=round(time.monotonic()-t,3),log=target.name,sha256=sha256(target.read_bytes()).hexdigest())
    commands.append(entry)
    write_json(case/"logs"/f"{step:02d}.json",entry)
    print(step,label,entry["exit"],entry["seconds"],"s",flush=True)
    require(check or not code,"Rehearsal step failed. Inspect its private log.")


def collect(repo,names):
    """The child may only write under its own root. The parent collects known receipts."""
    require(names in (("python.json",),("probe.png","smoke.json")),"Unexpected receipt list")
    for name in names:
        inputs.fresh(repo.parent/name,cross.safe_bytes(repo/"out"/"ci-local"/name))


def copies(dest,archives):
    if archives is None:
        return {}
    origin=archives.absolute()
    require(origin.resolve()==origin and origin==ROOT/"dist","Use this checkout's existing evidence only")
    out={}
    for key in reports.KEYS:
        entry=spec.benchmarks()["stages"][key]["evidence"]
        target=dest/"downloads"/entry["file"]
        blob=cross.safe_bytes(origin/entry["file"])
        inputs.fresh(target,blob)
        proof=reports.replay_archive(key,cross.safe_bytes(target))
        inputs.fresh(dest/"reports"/(key+".md"),reports.public_note(key,proof,"Local archived replay"))
        print("Local archive",key,proof["status"],proof.get("qualified",proof.get("conditions2to4")),flush=True)
        out[key]=proof
    return out


def local_code_matches(repo):
    binary=cross.safe_bytes(repo/"dist"/pkg.NAME)
    pkg.verify(binary)
    return binary==pkg.build_bytes()


def run(exe,archives,only_python):
    require(os.environ.get("GITHUB_ACTIONS")!="true" and not os.environ.get("WAREHOUSE_LOCAL_REHEARSAL"),
            "Nested or hosted rehearsal disabled")
    require(not inputs.git("status","--porcelain","--untracked-files=all"),"Commit the source before rehearsing")
    require(sys.version_info[:2]==(3,13),"Use Python 3.13")
    jobs,matlab,last=read_steps()
    if not only_python:
        require(os.name=="nt" and exe and exe.is_absolute() and exe.is_file() and exe.name.lower()=="matlab.exe",
                "Supply the full path of the installed MATLAB executable")
    head=inputs.git("rev-parse","HEAD").decode().strip()
    stamp=now().strftime("%Y%m%d-%H%M%S-%f-JST")
    home=PARENT/stamp
    require(home.resolve()==home,"Fresh rehearsal path")
    home.mkdir(parents=True)
    print("Rehearsal",stamp,head,flush=True)
    meta=dict(head=head,release=pkg.RELEASE,start=now().isoformat(),schema="ci-rehearsal/1",
              offline=True,pythonOnly=only_python)
    write_json(home/"rehearsal.json",meta)
    repo=clone(home,head)
    contents=inputs.check_snapshots()
    print("Verified six active copies. Started without private files, data, output, distribution or team metadata.",flush=True)
    entries=[]
    for cmd in jobs:
        execute(repo,cmd,run_python(cmd),900,entries)
    require(all(row["exit"]==0 for row in entries),"A Python check failed")
    collect(repo,("python.json",))
    smoke={}
    if not only_python:
        # Map only the hosted smoke step to the unchanged Windows S1 launcher.
        subprocess.run([sys.executable,"-B","tools/package_t1.py"],cwd=repo,check=True,
                       stdout=subprocess.DEVNULL,creationflags=FLAG)
        require(local_code_matches(repo),"Packaged source differs from the original checkout")
        launcher=[sys.executable,"-B","tools/run_local.py","--stage","S1","--timeout-seconds","3600","--exe",str(exe)]
        execute(repo,matlab,launcher,None,entries)
        execute(repo,last,run_python(last),900,entries)
        collect(repo,("probe.png","smoke.json"))
        smoke=cross.read_json((home/"smoke.json").read_bytes())
        archive=repo/"dist"/f"T2_{pkg.RELEASE}_S1_local_results.zip"
        smoke.update(package=archive.name,sha256=sha256(archive.read_bytes()).hexdigest())
    spec.check_copies(repo)
    require(not any((repo/f).exists() for f in ("data","AGENTS.md","inbox",".team")),
            "Unexpected material in the clean clone")
    require(not subprocess.check_output(["git","-C",str(repo),"status","--porcelain","--untracked-files=all"],
                                      creationflags=FLAG),"Rehearsal modified release files")
    history=copies(home,archives)
    meta.update(end=now().isoformat(),commands=entries,smoke=smoke,archives=history,sourceCounts=contents)
    write_json(home/"receipt.json",meta)
    print("Rehearsed",len(entries),"commands,",len(history),"archived outcomes. Remote work not run.")
    return home


def archived_format(head,key,facts):
    """Reproduce the earlier local Windows report only for a checkout predating the new reference."""
    if key in ("s10-first","s10-repeat") and not inputs.git(
            "ls-tree","--name-only",head,"--","ci/gate4_distances.json"):
        require(facts["repeatMatches"]=="30/30","Changed historical Windows repeats")
        return {name:value for name,value in facts.items() if name!="repeatMatches"}
    return facts


def check(home=None):
    spec.check_copies(ROOT)
    if home is None:
        candidates=sorted(q.parent for q in PARENT.glob("*/receipt.json"))
        require(candidates,"No completed local rehearsal")
        home=candidates[-1]
    home=home.absolute()
    require(home.resolve()==home and home.parent==PARENT and re.fullmatch(r"[0-9]{8}-[0-9]{6}-[0-9]{6}-JST",home.name),
            "Unknown rehearsal destination")
    record=cross.read_json((home/"receipt.json").read_bytes())
    require(record["schema"]=="ci-rehearsal/1" and record["offline"] is True and not record["pythonOnly"],
            "A complete Python and S1 rehearsal is required")
    head=record["head"]
    require(re.fullmatch(r"[a-f0-9]{40}",head) and not inputs.git("merge-base","--is-ancestor",head,"HEAD"),
            "Review the rehearsal branch")
    repo=home/"repo"
    require(repo.resolve()==repo and subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],
            creationflags=FLAG).decode().strip()==head,"Rehearsal commit")
    for group in spec.GROUPS:
        name="ci/"+group+".yml"
        require((repo/name).read_bytes()==inputs.git("show",head+":"+name),"Rehearsal template differs")
    if record["release"]==pkg.RELEASE:
        spec.check_copies(repo)
        jobs,stage,last=read_steps()
    else:
        old=spec.parse((repo/"ci"/"python-checks.yml").read_bytes())
        jobs=[q["run"] for q in old["jobs"]["checks"]["steps"] if "run" in q]
        smoke=spec.parse((repo/"ci"/"matlab-smoke.yml").read_bytes())["jobs"]["s1"]["steps"]
        stage,=[q["with"]["command"] for q in smoke if "command" in q.get("with",{})]
        last,=[q["run"] for q in smoke if "run" in q]
        require(stage=="START_HERE('S1')" and last=="python -B tools/ci_job.py smoke","Historical command")
    rows=record["commands"]
    require([r["command"] for r in rows]==[*jobs,stage,last],"Steps differ from the templates")
    for i,row in enumerate(rows,1):
        log=home/"logs"/f"{i:02d}.log"
        require(log.resolve()==log and row["exit"]==0 and row["log"]==log.name and
                row==cross.read_json(log.with_suffix(".json").read_bytes()) and
                sha256(log.read_bytes()).hexdigest()==row["sha256"],"Bad step log")
    for name in ("python.json","probe.png","smoke.json"):
        require(cross.safe_bytes(home/name)==cross.safe_bytes(repo/"out"/"ci-local"/name),"Receipt mismatch")
    require(json.loads((home/"python.json").read_bytes())==jobs[:-1],"Python audit")
    s=record["smoke"]
    raw=cross.safe_bytes(repo/"dist"/s["package"])
    summary,proof,nested=cross.envelope(raw,allow_local=True)
    saved_source=repo/"dist"/("p1_code_"+record["release"]+".zip")
    require(sha256(cross.safe_bytes(saved_source)).hexdigest()==proof["codeZipSha256"],"Rehearsal code archive")
    require(sha256(raw).hexdigest()==s["sha256"] and proof["official"] is False and s["hosted"] is False and
            proof["stage"]=="S1" and proof["local_dev_check"] and proof["s1_complete"]==s["complete"]
            and proof["missing_toolboxes"]==s["missing"] and proof["codeVersion"]==record["release"]
            and s["stageStatus"]==summary["status"] and s["passed"]==proof["expected_tests"]
            and summary["probes"][5]["details"]["passed"]==s["passed"]
            and (home/"probe.png").read_bytes()==cross.unpack(nested)["probe.png"],"Smoke evidence")
    require(set(record["archives"])==set(reports.KEYS),"All historical checks are required")
    for key in reports.KEYS:
        info=spec.benchmarks()["stages"][key]["evidence"]
        facts=reports.replay_archive(key,cross.safe_bytes(home/"downloads"/info["file"]))
        facts=archived_format(head,key,facts)
        require(facts==record["archives"][key] and (home/"reports"/(key+".md")).read_bytes()==
                reports.public_note(key,facts,"Local archived replay"),"Rehearsal outcome changed")
    require(record["sourceCounts"]==inputs.check_snapshots(),"Historical solver files changed")
    print("Rehearsal",home.name,record["release"],"Python steps",len(jobs),"S1 tests",s["passed"],
          "local status",s["stageStatus"],"S1 complete",s["complete"],"hosted",s["hosted"])
    print("Read back five archived decisions, including the failed B06 and the separate repeat.")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run",action="store_true")
    mode.add_argument("--compare",action="store_true")
    cli.add_argument("--exe",type=Path)
    cli.add_argument("--evidence",type=Path)
    cli.add_argument("--folder",type=Path)
    cli.add_argument("--python-only",action="store_true")
    args=cli.parse_args()
    if args.compare:
        require(not (args.exe or args.evidence or args.python_only),"Use --folder only for comparison")
        check(args.folder)
    else:
        require(not args.folder,"A new rehearsal always creates its own folder")
        run(args.exe,args.evidence,args.python_only)


if __name__=="__main__":
    main()
