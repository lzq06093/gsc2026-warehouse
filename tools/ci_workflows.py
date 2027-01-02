"""Canonical manual-only workflow definitions and a deliberately small, strict YAML reader."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import re

from freeze_p1 import read_json,require
from reference_ci import ROOT,check_order,jobs,names
import run_local
import package_t1

CI = ROOT/"ci"
BENCH = CI/"benchmarks.json"
GROUPS = {
    "python-checks":(),
    "matlab-smoke":("s1",),
    "gate1":("s2","s4","s5","s6"),
    "gate2":("s7","s8"),
    "gate3-4":("s9","s10-first","s10-repeat"),
    "experiments":tuple("s"+str(i) for i in range(11,19))+("s12-current","s13-current","s18-current")}
TITLES = {
    "python-checks":"Python contracts and independent controls",
    "matlab-smoke":"R2026b environment, S1 test suite and image",
    "gate1":"S2, S4, S5 and S6 with independent checks of every gate order",
    "gate2":"S7, S8 and UR20 verification using Robotics System Toolbox",
    "gate3-4":"Reproduce the frozen S9 and both S10 assessments without replacing either verdict",
    "experiments":"Frozen and current tuning pilots, rebuilt S17 inputs and synthetic S18"}
ACTIONS = {
    "checkout":("actions/checkout","v7.0.1","3d3c42e5aac5ba805825da76410c181273ba90b1"),
    "python":("actions/setup-python","v7.1.0","6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"),
    "upload":("actions/upload-artifact","v7.0.2","cf430e030ddbb5b0abf93d22962f4752f3646cd9"),
    "download":("actions/download-artifact","v8.0.2","9000827ccba6bdab643e8b6fd33ac0654aef8333"),
    "cache":("actions/cache","v6.1.0","55cc8345863c7cc4c66a329aec7e433d2d1c52a9"),
    "matlab":("matlab-actions/setup-matlab","v3.2.1","31e8a613854930ab264642ff7484d4461689f95c"),
    "command":("matlab-actions/run-command","v3.4.1","6ae2bf9f18a9a17cac2dea4f3b7c57b15ab36fde"),
}
PINS = {k:project+"@"+commit for k,(project,version,commit) in ACTIONS.items()}
VERSIONS = {PINS[k]:v[1] for k,v in ACTIONS.items()}
DIRECT = "https://floriankagerer.github.io/assets/bed-bpp/bed-bpp_v1.json"
CACHE_PATH = "out/ci/cache/"+run_local.DATA_NAME
CACHE_KEY = "bed-bpp-v1-"+run_local.DATA_SHA256
SMOKE = "addpath('tools'); ci_smoke()"
DISPLAY_CHECK = "addpath('tools'); ci_display();"
XVFB = """set -eu
test ! -e /tmp/.X11-unix/X99
Xvfb :99 -screen 0 1920x1080x24 -nolisten tcp </dev/null >"$RUNNER_TEMP/warehouse-xvfb.log" 2>&1 &
server=$!
i=0
while [ "$i" -lt 100 ]; do
    kill -0 "$server" || break
    if [ -S /tmp/.X11-unix/X99 ]; then
        echo 'DISPLAY=:99' >> "$GITHUB_ENV"
        exit 0
    fi
    i=$((i+1))
    sleep 0.1
done
cat "$RUNNER_TEMP/warehouse-xvfb.log" >&2
echo 'Virtual display :99 did not start' >&2
exit 1"""
NOT_CANCELLED = "$"+"{{ !cancelled() }}"
PYTHON_ARTIFACT = "out/ci/artifacts/$"+"{{ job.status == 'success' && 'python' || 'unverified' }}.zip"
PART = "$"+"{{ matrix.part }}"
PUBLIC = "$"+"{{ github.event.repository.private == false }}"
HISTORY = {"s9","s10-first","s10-repeat","s12","s13","s14","s15","s16","s17","s18"}
PROFILES = {"s1":"Simulink Optimization_Toolbox Statistics_and_Machine_Learning_Toolbox",
            "s8":"Simulink","s17":"Simulink","arm":"Robotics_System_Toolbox"}


def estimates(info):
    n = info["parts"]
    rows = info["times"]
    elapsed = info["seconds"]
    if "companion" in info:
        other=info["companion"]
        rows=[a+b for a,b in zip(rows,other["times"],strict=True)]
        elapsed+=other["seconds"]
    compute = rows[:-1] if info["stage"] in ("S9","S10") else rows
    slowest = max(sum(compute[j::n]) for j in range(n))
    # Charge every worker the observed overhead and an additional cold minute.
    corrected = max(elapsed/n,slowest+max(0,elapsed-sum(rows))+60) if n>1 else elapsed
    if "workerSeconds" in info:
        # The paired trial also charges startup, reading, serialization and closing.
        elapsed=max(elapsed,sum(info["workerSeconds"]))
        corrected=max(corrected,max(info["workerSeconds"])+60)
    if info["stage"]=="S17":
        # Three v35 scenes, including cold start, run in the same job before S17.
        elapsed+=info["historySeconds"]
        corrected+=info["historySeconds"]
    return elapsed/10,corrected/10


def benchmarks(path=BENCH):
    spec = read_json(path.read_bytes())
    require(spec["schema"]=="local-ci-benchmarks/1" and spec["factor"]==6 and spec["retentionDays"]==14 and
            spec["release"]=="R2026b","CI protocol")
    require(spec["input"]["bytes"]==run_local.DATA_BYTES and
            spec["input"]["sha256"]==run_local.DATA_SHA256,"Dataset commitment")
    require(spec["input"]["direct"]==DIRECT,"Unreviewed input URL")
    require(set(spec["history"])=={"cases"} and list(spec["history"]["cases"])==["g02","g05","g17"],
            "E7 input coverage")
    require(sha256(json.dumps(spec["history"]["cases"],sort_keys=True).encode("ascii")).hexdigest()==
            "668a9e3bff967be966f07cc1ec4ce6d3d090ca2216d1ec5d8c779e1095990ba5","Changed E7 projection commitments")
    runs = spec["stages"]
    require(list(runs)==[name for group in GROUPS.values() for name in group],"Stage list")
    for name,info in runs.items():
        stage = info["stage"]
        require(stage==name.split("-")[0].upper() and type(info["parts"]) is int and
                type(info["timeout"]) is int and 0<info["timeout"]<360,"Job identity or timeout")
        roster = names(stage)
        require(len(roster)==len(info["times"]) and all(type(v) in (float,int) and math.isfinite(v) and v>=0
                for v in [*info["times"],info["seconds"]]) and 0<info["payload"]<500000000,"Benchmarks")
        require(("companion" in info)==(name=="s13-current"),"Missing ample charge")
        if name=="s13-current":
            trials=info.get("workerSeconds")
            require(isinstance(trials,list) and len(trials)==info["parts"] and
                    all(type(t) in (float,int) and math.isfinite(t) and t>0 for t in trials),
                    "Current S13 budget needs all paired workers")
            extra=info["companion"]
            require(extra["source"]=="v62" and len(extra["times"])==50 and
                    all(type(t) in (float,int) and math.isfinite(t) and t>0 for t in extra["times"]) and
                    extra["seconds"]>=sum(extra["times"]) and extra["payload"]>0 and info["parts"]>1 and
                    info["timeout"]<=240,"Ample or current S13 budget")
        if name=="s17":
            prior=runs["s9"]
            overhead=max(0,prior["seconds"]-sum(prior["times"]))
            replay=info["historyReplay"]
            require(type(replay) in (float,int) and math.isfinite(replay) and replay>0,"Invalid v35 replay time")
            expected=round(max(sum(prior["times"][k-1] for k in (2,5,17))+overhead,replay)+60,6)
            require(info["historySeconds"]==expected,"E7 historical work missing")
        if name=="s1":
            require(info["source"]==package_t1.RELEASE and
                    info["calculation"]==package_t1.load_manifest()["stages"]["S1"]["computeVersion"],
                    "Stale S1 timing reference")
            require(info["timeout"]>=145 and 6*sum(info["times"])<7080 and info["parts"]==1,"Hosted S1 margin")
        if name.endswith("-current"):
            require(info["calculation"]==package_t1.load_manifest()["stages"][stage]["computeVersion"],
                    "Unexpected current calculation")
        parts,final = jobs(stage,info["parts"])
        check_order(roster,parts,final)
        full,worker = estimates(info)
        require((full<=240 or len(parts)>1) and worker<240 and worker+25<info["timeout"],"Worker budget")
        require(("frozen" in info)==(name in HISTORY),"Frozen tree inventory")
        if "frozen" in info:
            require(re.fullmatch("[0-9a-f]{40}",info["frozen"]["tree"]) and
                    all(re.fullmatch("[0-9a-f]{64}",info["frozen"][k]) for k in ("manifest","digest")),
                    "Frozen tree identity")
    return spec


def artifact_budget(runs):
    # Twice the published ZIP size plus 512 KiB per output for compression, the new receipt and image.
    raw = sum((q["payload"]+q.get("companion",{}).get("payload",0))*(1+int(q["parts"]>1))
              for q in runs.values())
    count = sum(q["parts"]+int(q["parts"]>1) for q in runs.values())+2
    return raw,count,raw*2+count*524288


def references():
    # S19 is explicitly local. Keep the existing hosted reference roster intact.
    nameset = sorted(p.name for p in (ROOT/"tools").glob("reference_*.py")
                     if p.name!="reference_pack_search.py")
    require(nameset and all(re.fullmatch("reference_[a-z0-9_]+[.]py",s) for s in nameset),"Python inventory")
    return nameset


def step(title,action=None,run=None,**options):
    entry={"name":title}
    if action is not None:
        entry["uses"]=PINS[action]
        entry["with"]=options
    else:
        entry["run"]=run
    return entry


def python_steps():
    checks=[]
    for name in ["transitions.py","verify_t1.py",*references()]:
        item=step(f"Check {name}",run="python -B tools/"+name)
        item["id"]="check_"+Path(name).stem
        item["if"]=NOT_CANCELLED
        checks.append(item)
    return checks


def python_job():
    checks=python_steps()
    finish=step("Report every Python check",run="python -B tools/ci_job.py python")
    finish["if"]=NOT_CANCELLED
    # Only the reviewed outcome strings enter the process. Never interpolate them into shell code.
    finish["env"]={"warehouse_job_status":"$"+"{{ job.status }}"}
    for check in checks:
        key=check["id"]
        finish["env"][key]="$"+"{{ steps."+key+".outcome }}"
    archive=upload("python-checks")
    archive["if"]=NOT_CANCELLED
    archive["with"]["path"]=PYTHON_ARTIFACT
    return job(150,setup(False)+checks+[finish,archive])


def setup(history,products=None):
    result=[step("Check out reviewed files","checkout",**{"persist-credentials":False,"fetch-depth":0 if history else 1}),
            step("Select Python 3.13","python",**{"python-version":"3.13"})]
    if products is not None:
        opts={"release":"R2026b"}
        if products:
            opts["products"]=products
        result.append(step("Select MATLAB R2026b","matlab",**opts))
    return result


def display_step():
    return step("Start the virtual display and wait for its socket",run=XVFB)


def display_job():
    checkout,_,matlab=setup(False,"Simulink")
    return job(30,[checkout,display_step(),matlab,
                   step("Require a nonblank Simulink diagram","command",command=DISPLAY_CHECK)])


def cached_source():
    return step("Restore the pinned input and retain it on a miss","cache",path=CACHE_PATH,key=CACHE_KEY)


def upload(name):
    result=step("Retain only the evidence package","upload",name=name,path="out/ci/artifacts/*.zip",
                **{"retention-days":14,"if-no-files-found":"error","compression-level":0})
    result["if"]="always()"
    return result


def job(timeout,steps,prior=None,parts=0):
    data={"runs-on":"ubuntu-latest","timeout-minutes":timeout,"if":PUBLIC}
    if prior:
        data["needs"]=prior
    if parts:
        data["strategy"]={"fail-fast":False,"max-parallel":4,"matrix":{"part":list(range(1,parts+1))}}
    data["steps"]=steps
    return data


def definition(group,spec=None):
    runs=(spec or benchmarks())["stages"]
    data={"name":TITLES[group],"on":{"workflow_dispatch":{}},"permissions":{"contents":"read"},"jobs":{}}
    batch=data["jobs"]
    if group=="python-checks":
        batch["checks"]=python_job()
        return data
    previous=None
    if group in ("gate1","gate2","gate3-4","experiments"):
        steps=setup(False)+[cached_source(),step("Check or fill the source cache",run="python -B tools/ci_job.py cache")]
        batch["source"]=job(20,steps)
        batch["source"]["concurrency"]={"group":CACHE_KEY,"cancel-in-progress":False}
        previous="source"
    order=GROUPS[group]
    if group=="experiments":
        # S18 uses synthetic panels. The current pallet jobs use tuning inputs or their own parts.
        order=tuple(key for key in order if key!="s17")+("s17",)
    for ident in order:
        info=runs[ident]
        parts=info["parts"]
        if ident=="s1":
            steps=setup(False,PROFILES[ident])
            steps.append(step("Run all S1 probes and save the image","command",command=SMOKE))
            finish=step("Require a complete smoke run",run="python -B tools/ci_job.py smoke")
            finish["if"]="always()"
            steps.extend([finish,upload("s1")])
            batch["s1"]=job(info["timeout"],steps)
            batch["display"]=display_job()
            continue
        for kind in (["part","join"] if parts>1 else ["full"]):
            index = PART if kind=="part" else "0" if kind=="join" else "1"
            label = ident+"-part" if kind=="part" else ident
            artifact = label+"-"+PART if kind=="part" else label
            steps = setup(ident in HISTORY,PROFILES.get(ident,""))
            if ident=="s17":
                steps.insert(-1,display_step())
            if ident=="s8":
                # A named artifact without a run override comes from this workflow run.
                matlab=steps.pop()
                steps.append(step("Get the verified S7 result from this run","download",
                                  name="s7",path="out/ci/incoming"))
            if info["stage"]!="S18":
                steps.append(cached_source())
            if kind=="join":
                steps.append(step("Collect only this run's partitions","download",pattern=ident+"-part-*",
                                  path="out/ci/incoming",**{"merge-multiple":False}))
            steps.append(step("Check inputs and prepare exact roster",run=f"python -B tools/ci_job.py prepare {ident} {index}"))
            if ident=="s8":
                steps.append(matlab)
            if ident=="s17":
                steps.append(step("Replay only f02 f05 f17 with v35","command",
                                  command="addpath('tools'); ci_history()"))
                steps.append(step("Require the three sealed projections",run="python -B tools/ci_job.py history"))
            command=f"addpath('tools'); ci_stage('{ident}',{index})"
            steps.append(step("Run MATLAB verification","command",command=command))
            end=step("Validate evidence in a separate process",run=f"python -B tools/ci_job.py finish {ident} {index}")
            end["if"]="always()"
            steps.extend([end,upload(artifact)])
            batch[label]=job(info["timeout"] if kind!="join" else 115,steps,previous,parts if kind=="part" else 0)
            previous=label
    if group=="gate2":
        steps=setup(False,PROFILES["arm"])
        steps.append(step("Check all UR20 pose paths","command",
                          command="addpath('tools'); [r,folder]=check_arm_model(); assert(isfield(r,'passed') && r.passed)"))
        steps.extend([step("Validate the 1000-pose report",run="python -B tools/ci_job.py arm"),upload("ur20")])
        batch["arm"]=job(90,steps)
    return data


def emit(obj,indent=0):
    pad=" "*indent
    lines=[]
    for k,v in obj.items():
        if isinstance(v,dict) and v:
            lines.append(pad+k+":")
            lines.extend(emit(v,indent+2))
        elif k=="uses":
            lines.append(pad+"uses: "+v+"  # "+VERSIONS[v])
        elif k=="steps":
            lines.append(pad+"steps:")
            for item in v:
                child=emit(item,indent+4)
                lines.append(pad+"  - "+child[0].lstrip())
                lines.extend(child[1:])
        else:
            lines.append(pad+k+": "+json.dumps(v,ensure_ascii=True))
    return lines


def header(group,doc,runs):
    timings=[math.ceil(estimates(runs[k])[1]) for k in GROUPS[group]]
    note=f"Approx. {max(timings)} min for the longest measured worker" if timings else "Allow 150 min for Python checks"
    maximum=max(x["timeout-minutes"] for x in doc["jobs"].values())
    return [f"# {TITLES[group]}.",f"# {note}. Per-job timeout at most {maximum} min. See docs/ci_plan.md.",
            "# Manual workflow_dispatch only. Keep ci/ and .github/workflows/ byte-identical."]


def serialized(group,spec):
    doc=definition(group,spec)
    return ("\n".join(header(group,doc,spec["stages"])+emit(doc))+"\n").encode("ascii")


def parse(data):
    """Only generated mapping blocks, step lists and JSON-style scalars. No implicit shell or YAML features."""
    require(data.isascii() and len(data)<=131072 and data.endswith(b"\n"),"YAML encoding")
    source=data.decode("ascii").split("\n")[:-1]
    require(len(source)>3 and all(x.startswith("# ") for x in source[:3]),"YAML header")
    lines=[]
    for line in source[3:]:
        match=re.fullmatch(r"( *)(- )?([a-z][a-z0-9_-]*):(?: (.*))?",line)
        require(match and len(match[1])%2==0,"Unsupported YAML line")
        lines.append((len(match[1]),bool(match[2]),match[3],match[4]))
    def mapping(i,depth,first=None):
        require(depth<=12,"YAML nesting")
        result={} if first is None else first
        while i<len(lines) and lines[i][0]>=depth:
            pad,dash,key,token=lines[i]
            require(pad==depth and not dash and key not in result,"Duplicate or misaligned YAML key")
            i+=1
            if key=="steps":
                require(token is None,"Step list")
                steps=[]
                while i<len(lines) and lines[i][0]>depth:
                    p,item,name,value=lines[i]
                    require(p==depth+2 and item and name=="name" and isinstance(value,str),"Step name")
                    entry,i=mapping(i+1,depth+4,{"name":json.loads(value)})
                    steps.append(entry)
                require(steps,"Empty steps")
                result[key]=steps
            elif token is None:
                result[key],i=mapping(i,depth+2)
            elif key=="uses" and not token.startswith('"'):
                name,sep,tag=token.partition("  # ")
                require(sep and name in VERSIONS and tag==VERSIONS[name],"Unknown action commit or version")
                result[key]=name
            else:
                value=json.loads(token)
                require(type(value) in (str,int,bool) or (type(value) is dict and token=="{}") or
                        (isinstance(value,list) and all(type(j) is int for j in value)),"Unsupported YAML scalar")
                result[key]=value
        require(result,"Empty mapping")
        return result,i
    doc,cursor=mapping(0,0)
    require(cursor==len(lines),"Unparsed YAML")
    return doc


def review(group,raw,spec):
    actual=parse(raw)
    require(raw==serialized(group,spec) and json.dumps(actual)==json.dumps(definition(group,spec)),"Workflow drift "+group)
    require(actual["permissions"]=={"contents":"read"} and actual["on"]=={"workflow_dispatch":{}},"Workflow access")
    return actual


def check_copies(root):
    """Check the entire active directory, including missing, extra and redirected entries."""
    templates=root/"ci"
    active=root/".github"/"workflows"
    for folder in (templates,active):
        require(folder.is_dir() and folder.resolve()==folder,"Missing or redirected workflow directory")
    expected={k+".yml" for k in GROUPS}
    files={p.name for p in templates.iterdir() if p.suffix.lower() in {".yml",".yaml"}}
    require(files==expected,"Workflow inventory")
    require({p.name for p in active.iterdir()}==expected,"Active workflow inventory")
    for name in sorted(expected):
        source,target=templates/name,active/name
        require(all(p.is_file() and p.resolve()==p for p in (source,target)),"Redirected workflow")
        require(source.read_bytes()==target.read_bytes(),"Active workflow differs from the reviewed template: "+name)


def check():
    spec=benchmarks()
    check_copies(ROOT)
    return {group:review(group,(CI/(group+".yml")).read_bytes(),spec) for group in GROUPS}


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--compare",action="store_true",required=True)
    cli.parse_args()
    docs=check()
    import ci_inputs
    ci_inputs.check_snapshots()
    raw,n,ceiling=artifact_budget(benchmarks()["stages"])
    require(ceiling<500000000,"Artifact estimate")
    print("Verified",len(docs),"manual templates,",len(references()),"independent Python entries,",n,
          "artifact uploads in the plan. Historical payload estimate",raw,"budget",ceiling,"bytes.")


if __name__=="__main__":
    main()
