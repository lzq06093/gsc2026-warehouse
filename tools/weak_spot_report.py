"""Two independent checks of the E6 evidence and an equal-attempt discovery table."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile

import package_t1 as pkg
import run_local as local
import reference_weak_spots as ref
import reference_scenarios as sc
from freeze_p1 import members,read_json,require
from warehouse_model_report import source_names

RELEASE = "v49"
STAMP = "ced9bba4ef0606cf6"
FRAME = "fb74aeca1d133477c"
ROOT = pkg.ROOT
FIRST = ""
LOCK = {}
VERSIONS = ("before","after")
LEVELS = range(5)


def fields(got,expected):
    return (isinstance(got,dict) and set(got)==set(expected) and
            all(local.equal_value(got[k],v) for k,v in expected.items()))


def actual(job,record,s):
    """Verify the logged observation independently before consulting any simulation."""
    key = s["source"]
    n = int(job[-2:])
    require(set(record)=={"name","source","attempt","valid","rejection","outcome"} and
            record["name"]==job and record["source"]==key and record["attempt"]==n and
            type(record["attempt"]) is int and type(record["valid"]) is bool,"Checkpoint identity "+job)
    rejection = ""
    try:
        sc.validate(s)
    except ValueError as ex:
        rejection = str(ex)
    require(record["rejection"]==rejection and record["valid"]==(not rejection),"Changed admission "+job)
    y = record["outcome"]
    if rejection:
        require(y=={},"A rejected attempt ran")
        return 0
    require(set(y)=={"challenge","baseline","grade"},"Missing pair")
    elapsed = 0
    for variant in ("challenge","baseline"):
        r = y[variant]
        require(set(r)=={"data","metrics","problem","trace","seconds"} and
                isinstance(r["problem"],str) and isinstance(r["trace"],str) and
                local.number(r["seconds"]) and r["seconds"]>=0 and
                (r["problem"] or not r["trace"]),"Missing observation "+job)
        require(fields(r["metrics"],ref.measure(r["data"],r["problem"])),"Grading evidence "+job)
        elapsed+=r["seconds"]
    g = ref.grade(y["challenge"]["metrics"],y["baseline"]["metrics"],s)
    require(fields(y["grade"],g),"Severity or group "+job)
    return elapsed


def validate(summary,release,stamp,expected):
    require(release==RELEASE and stamp and stamp in (STAMP,FIRST) and
            isinstance(summary,dict) and set(summary)==local.SUMMARY_FIELDS and
            summary["frameworkVersion"]==FRAME and summary["stage"]=="S18" and summary["status"]=="COMPLETE"
            and summary["codeVersion"]==release and summary["computeVersion"]==stamp
            and summary["reviewRequired"] is True and type(summary["previousStagesComplete"]) is bool
            and summary["selectionMode"]=="explicit" and summary["remaining"]==0
            and all(type(summary[k]) is int and summary[k]>=0 for k in ("attempted","reused","remaining"))
            and all(local.number(summary[k]) and summary[k]>=0 for k in ("priorSeconds","secondsBeforeExport"))
            and summary["attempted"]+summary["reused"]==len(summary["probes"])==len(sc.JOBS)
            and expected==sc.HASHES,"Incomplete S18 or changed proposal panel")
    proposals = sc.panels()
    seen = set()
    for name,probe in zip(sc.JOBS,summary["probes"],strict=True):
        require(set(probe)==local.RECORD_FIELDS and probe["name"]==name and probe["status"]=="passed" and
                probe["diagnostic"]=="" and probe["halted"] is False and type(probe["interruptions"]) is int and
                probe["interruptions"] in (0,1) and probe["attemptId"] and probe["attemptId"] not in seen and
                all(probe[k]==summary[k] for k in ("platform","matlabVersion","codeVersion","stage","computeVersion",
                    "frameworkVersion")) and local.number(probe["seconds"]) and probe["seconds"]>0,
                "Expected ordered E6 checkpoint "+name)
        seen.add(probe["attemptId"])
        elapsed = actual(name,probe["details"],proposals[name[:-2]][int(name[-2:])-1])
        require(probe["seconds"]+1e-5>=elapsed,"Inconsistent durations")
    return proposals


def archived(folder,stamp,version):
    outer = folder/"T2_v49_S18_local_results.zip"
    code = folder/"p1_code_v49.zip"
    require(all(k.is_file() and k.resolve()==k for k in (outer,code)),"E6 archives unavailable")
    code_sha,run_sha = map(local.file_digest,(code,outer))
    if version in LOCK:
        require((code_sha,run_sha)==LOCK[version],"Unexpected E6 originals")
    with ZipFile(code) as z:
        names = source_names(z)
        require(all("final_run.json" not in k and local.DATA_NAME not in k for k in names)
                and local.sha(z.read(pkg.FROZEN))==pkg.FROZEN_SHA,"Unexpected E6 source contents")
        manifest = read_json(z.read("stage_versions.json"))
        stage = manifest["stages"]["S18"]
        for part,label in ((manifest["framework"],FRAME),(stage,stamp)):
            digest = pkg.stage_digest(part["files"],part.get("revision"),reader=z.read)
            require(part["sha256"]==digest and digest.startswith(label[1:]) and
                    part.get("computeVersion",part.get("version"))==label,"Recorded calculation changed")
        hashes = {"docs/genai/"+k+"_scenarios.json":v for k,v in sc.HASHES.items()}
        hashes["docs/genai/scenario_schema.json"] = sc.SCHEMA_SHA
        require(all(k in stage["files"] and local.sha(z.read(k))==v for k,v in hashes.items()),"Input mismatch")
    with ZipFile(outer) as z:
        names = members(z)
        require(len(names)==4 and sorted(z.read("SHA256SUMS.txt").decode().splitlines())==
                sorted(local.sha(z.read(k))+"  "+k for k in names-{"SHA256SUMS.txt"}),"E6 bundle checksums")
        runs = [k for k in names if k.startswith("run-")]
        require(len(runs)==1,"E6 run record")
        r = read_json(z.read(runs[0]))
        rid,name = r["run_id"],r["result_zip"]
        require(re.fullmatch(r"\d{8}-\d{6}-\d{6}-JST",rid) and
                names=={f"run-{rid}.json",f"batch-{rid}.log",name,"SHA256SUMS.txt"} and
                name.startswith("results_v49_S18_") and name.endswith("_JST.zip") and
                r["codeVersion"]==RELEASE and r["codeZipSha256"]==code_sha and
                r["stage"]=="S18" and r["computeVersion"]==stamp and r["inputPlacement"]=="synthetic-only" and
                r["inputSha256Before"]==r["inputSha256After"]==sc.HASHES["ai"] and r["matlab_exit"]==0 and
                r["s18_complete"] is True and r["local_dev_check"] is True and r["official"] is False and
                r["timed_out"] is False and not r["reasons"],"Execution not verified")
        with ZipFile(io.BytesIO(z.read(name))) as q:
            inside = members(q)
            require(all(k+".mat" in inside for k in sc.JOBS),"Missing E6 checkpoint")
            s = read_json(q.read("summary.json"))
            require(s["matlabVersion"]==r["matlabVersion"] and s["resultZip"]==name,"E6 run metadata")
    path = ROOT/"out"/"local"/rid
    require(path.resolve()==path and path.is_dir() and not (path/"p1_data").exists(),"Synthetic-only workspace")
    panel = validate(s,RELEASE,stamp,sc.HASHES)
    metadata = dict(codeSha=code_sha,archiveSha=run_sha,stage=stamp,matlab=r["matlabVersion"],
                    platform=r["platform"],started=r["started"],ended=r["ended"],elapsedS=r["elapsed_s"])
    return metadata,panel,[p["details"] for p in s["probes"]]


def observation(record):
    if not record["valid"]:
        return -1,""
    q = record["outcome"]["grade"]
    return q["level"],q["key"]


def reconcile(panel,rows,controls):
    """All observations are retained. Return the full list of disagreements for diagnosis."""
    require(controls.resolve()==controls and len(rows)==len(sc.JOBS) and
            set(p.name for p in controls.iterdir())=={n+".json" for n in sc.JOBS},"Control roster")
    stats,bad = Counter(),{}
    for job,y in zip(sc.JOBS,rows,strict=True):
        src,no = job[:-2],int(job[-2:])
        require(job==y["name"],"Inventory of attempts")
        s = panel[src][no-1]
        path = controls/(job+".json")
        require(path.resolve()==path,"Control path")
        x = read_json(path.read_bytes())
        try:
            ref.compare_record(s,y,x,stats)
        except (ValueError,KeyError,AssertionError,TypeError,IndexError) as exc:
            bad[job] = type(exc).__name__+" "+str(exc)
    return dict(stats),bad


def summarize(rows):
    """Include invalid attempts in numbering and never increment a cause twice."""
    require([r["name"] for r in rows]==sc.JOBS,"Missing or reordered attempts")
    sources = {}
    by_key = {}
    for source in sc.SOURCES:
        part = [r for r in rows if r["source"]==source]
        observed,unique,why = Counter(),Counter(),Counter()
        seen = set()
        first,curve = None,[]
        for i,r in enumerate(part,1):
            level,key = observation(r)
            if level==-1:
                why[r["rejection"]]+=1
            else:
                observed[level]+=1
            if level>0:
                if first is None:
                    first = i
                if key not in seen:
                    unique[level]+=1
                    seen.add(key)
                a = by_key.setdefault(key,dict(level=level,discoveries=[]))
                require(a["level"]==level,"One cause has two severities")
                a["discoveries"].append(r["name"])
            curve.append(len(seen))
        require(len(part)==60 and sum(observed.values())+sum(why.values())==60,"Unbalanced budget")
        sources[source] = dict(attempts=len(part),valid=sum(observed.values()),rejected=dict(why),
                          invalid=sum(why.values()),distinct=len(seen),first=first,
                          levels=[observed[k] for k in LEVELS],unique=[unique[k] for k in LEVELS],
                          triple=sum(r["valid"] and r["outcome"]["grade"]["triple"] for r in part),
                          curve=curve)
    for a in by_key.values():
        a["discoveries"].sort(key=sc.JOBS.index)
    return dict(sources=sources,causes=by_key)


def inspect_run(folder,stamp,version,controls):
    metadata,panel,rows = archived(folder,stamp,version)
    summary = summarize(rows)
    checked,differences = reconcile(panel,rows,controls)
    print(version,stamp,len(rows),"attempts,",len(summary["causes"]),"distinct groups.",checked)
    for key,r in summary["sources"].items():
        print(key,"invalid",r["invalid"],"first",r["first"],"L0-L4",r["levels"],"unique L1-L4",r["unique"][1:])
    for job,msg in differences.items():
        print("Difference",job,msg)
    return dict(**summary,**metadata,compared=checked),rows,differences


def table(items):
    sink = io.StringIO(newline="")
    writer = csv.writer(sink,lineterminator="\n")
    writer.writerow(["pass","source","attempt","admitted","reason","level","signature","distinct_so_far",
                     "duration_s","reference_s","triple","active_quiet_s","human","explained","affected_side"])
    for version,(summary,rows) in items.items():
        for r in rows:
            source,n = r["source"],r["attempt"]
            g = r["outcome"].get("grade",{})
            writer.writerow([version,source,n,int(r["valid"]),r["rejection"],g.get("level",""),
                             g.get("key",""),summary["sources"][source]["curve"][n-1]]+
                            [g.get(key,"") for key in ("finishS","baseS","triple","quietS","held","allowed","side")])
    return sink.getvalue().encode("ascii")


def narrative(results):
    text = ["# E6 | Offline scenario discovery","",
            "All three sources had 60 attempts. Rejections consumed their assigned slots. "
            "These counts describe one synthetic discovery experiment on a local machine. "
            "No AI system selected actions inside the warehouse. No fourth panel was supplied.","",
            "| Pass | Source | Admitted | Invalid | First hit | Attempts L0/1/2/3/4 | Groups L1/2/3/4 | Groups | At least 3x |",
            "|---|---|---:|---:|---:|---|---|---:|---:|"]
    for phase in VERSIONS:
        for src,s in results[phase]["sources"].items():
            counts = "/".join(map(str,s["levels"]))
            unique = "/".join(map(str,s["unique"][1:]))
            text.append(f'| {phase} | {src} | {s["valid"]} | {s["invalid"]} | {s["first"] or "-"} | '
                        f'{counts} | {unique} | {s["distinct"]} | {s["triple"]} |')
    text.extend(["","First hit is one-based. A dash denotes no hit. Counts use the highest level per proposal. "
                 "The threefold sensitivity counts duration ratios even if another check outranks the delay. "
                 "The [row file](p5_weak_spots.csv) contains every attempt, reason for rejection and cumulative count.",
                 "","## Discovery curves","","| Pass | Source | 10 | 20 | 30 | 40 | 50 | 60 |",
                 "|---|---|---:|---:|---:|---:|---:|---:|"])
    for phase in VERSIONS:
        for src,s in results[phase]["sources"].items():
            text.append(f'| {phase} | {src} | '+" | ".join(map(str,s["curve"][9::10]))+" |")
    text.extend(["","## What happened to the original findings",""])
    for a in results["history"]:
        text.append("- "+a["story"])
    text.extend(["","The sample is small and the cases are related. Random sampling may produce invalid combinations. "
                 "A larger observed count is not evidence of a statistically significant advantage. "
                 "The replay uses the same observed inputs and is a regression check. "
                 "Only the initial pass measures discovery. The observations cannot establish safety on unseen inputs.",
                 "","See [methods and limitations](../docs/weak_spots.md) for definitions and [the review guide]"
                 "(../docs/review_v49.md) for replay checks. Repeat the complete panel after major changes."])
    return ("\n".join(text)+"\n").encode("ascii")


def documents():
    items = {}
    for phase,folder,v,key in (("before",ROOT/"dist"/"v49-first",FIRST,"v49-controls"),
                               ("after",ROOT/"dist",STAMP,"v49-after")):
        data,rows,bad = inspect_run(folder,v,phase,ROOT/"out"/"autopilot"/key)
        require(not bad,"Disagreements need explicit review")
        items[phase] = data,rows
    a,b = (items[x][0] for x in VERSIONS)
    require((a["platform"],a["matlab"])==(b["platform"],b["matlab"]),"Different platforms")
    require(all(x["rejection"]==y["rejection"] for x,y in zip(items["before"][1],items["after"][1],strict=True)),
            "Different admission")
    result = dict(officialEnvironment=False,panelSha=sc.HASHES,schemaSha=sc.SCHEMA_SHA,before=a,after=b,
                  history=history(items))
    return {"p5_weak_spots.csv":table(items),"p5_weak_spots.json":(sc.compact(result)+"\n").encode("ascii"),
            "p5_weak_spots.md":narrative(result)}


def history(items):
    require(not items["before"][0]["causes"] and not items["after"][0]["causes"],
            "Need a reduced regression and disposition for each original cause")
    return [dict(story="No failure signature was observed in either pass.")]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--inspect",type=Path)
    action.add_argument("--write",action="store_true")
    action.add_argument("--compare",action="store_true")
    args = cli.parse_args()
    if args.inspect:
        data,rows,bad = inspect_run(ROOT/"dist",STAMP,"before" if not FIRST else "after",args.inspect.absolute())
        print("Groups",sc.compact(data["causes"]))
        require(not bad,"At least one independently observed disagreement")
        return
    files = documents()
    for key,raw in files.items():
        to = ROOT/"results"/key
        require(to.resolve()==to and len(raw)<=131072 and (not args.write or not to.exists()),"Destination "+key)
    for key,raw in files.items():
        to = ROOT/"results"/key
        if args.write:
            with to.open("xb") as f:
                f.write(raw)
        require(to.read_bytes()==raw,"E6 output differs "+key)


if __name__=="__main__":
    main()
