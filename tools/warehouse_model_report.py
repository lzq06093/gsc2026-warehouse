"""Reconcile S17 with a sealed light schedule and independent vehicle profiles."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import io
from pathlib import Path
import re
from zipfile import ZipFile

import package_t1 as pkg
import run_local as local
import reference_execution as ref
from freeze_p1 import require,members,read_json

RELEASE = "v48"
STAMP = "cd29a919f4e9a27e8"
ROOT = pkg.ROOT
FRAME = "fb74aeca1d133477c"


def validate(summary,release,stamp,expected):
    require(release==RELEASE and stamp==STAMP and isinstance(summary,dict) and
            set(summary)==local.SUMMARY_FIELDS and summary["codeVersion"]==release and
            summary["computeVersion"]==stamp and summary["frameworkVersion"]==FRAME and
            summary["stage"]=="S17" and summary["status"]=="COMPLETE" and
            summary["reviewRequired"] is True and type(summary["previousStagesComplete"]) is bool and
            summary["selectionMode"]=="explicit" and summary["remaining"]==0 and
            all(type(summary[k]) is int and summary[k]>=0 for k in ("attempted","reused","remaining")) and
            all(local.number(summary[k]) and summary[k]>=0 for k in ("priorSeconds","secondsBeforeExport")) and
            summary["attempted"]+summary["reused"]==len(summary["probes"])==len(ref.NAMES),
            "Expected seven completed S17 jobs")
    source = ref.captures()
    require(expected=={k:local.sha(ref.encoded(source[k])) for k in ref.NAMES[4:]},"Archived history roster")
    attempts = set()
    for i,(name,probe) in enumerate(zip(ref.NAMES,summary["probes"],strict=True),1):
        require(set(probe)==local.RECORD_FIELDS and probe["name"]==name and probe["status"]=="passed" and
                probe["diagnostic"]=="" and probe["halted"] is False and type(probe["interruptions"]) is int and
                probe["interruptions"] in (0,1) and probe["attemptId"] and probe["attemptId"] not in attempts and
                all(probe[k]==summary[k] for k in ("platform","matlabVersion","codeVersion","stage","computeVersion",
                "frameworkVersion")) and local.number(probe["seconds"]) and probe["seconds"]>0,
                "Missing or failed E7 comparison")
        attempts.add(probe["attemptId"])
        elapsed = 0
        for _,_,r in ref.confirm(source[name],probe["details"],i):
            require(re.fullmatch("[0-9a-f]{64}",r["poseSha"]),"Missing trajectory commitment")
            elapsed+=r["simS"]+r["loopS"]
        require(elapsed<=probe["seconds"]+1e-6,"Inconsistent elapsed times")
    return source


def inputs():
    return {k:local.sha(ref.encoded(v)) for k,v in ref.saved().items()}


def source_names(z):
    """Source packages include directories. The two result ZIPs must remain flat."""
    names = z.namelist()
    require(len(set(names))==len(names) and z.testzip() is None,"Duplicate or corrupt code member")
    require(all(re.fullmatch(r"[A-Za-z0-9_+.-]+(?:/[A-Za-z0-9_+.-]+)*",s) and
                not {".",".."}.intersection(s.split("/")) for s in names),"Unexpected code member")
    return names


def archived():
    outer = ROOT/"dist"/"T2_v48_S17_local_results.zip"
    code = ROOT/"dist"/"p1_code_v48.zip"
    require(all(x.is_file() and x.resolve()==x for x in (outer,code)),"Missing original archives")
    require(local.file_digest(code)=="9ce1d37de4e8ba9476905c0c8e87c31bb18d0306ae7a56b6545cdfaada1c3e1d",
            "Expected the original v48 source archive")
    with ZipFile(code) as z:
        names = source_names(z)
        require(z.testzip() is None and all("final_run.json" not in k and local.DATA_NAME not in k for k in names)
                and local.sha(z.read(pkg.FROZEN))==pkg.FROZEN_SHA,"Changed source package")
        m = read_json(z.read("stage_versions.json"))
        for part,label in [(m["framework"],FRAME),(m["stages"]["S17"],STAMP)]:
            actual = pkg.stage_digest(part["files"],part.get("revision"),reader=z.read)
            require(part["sha256"]==actual and actual.startswith(label[1:]) and
                    part.get("computeVersion",part.get("version"))==label,"Calculation identity")
    with ZipFile(outer) as z:
        names = members(z)
        require(len(names)==4 and z.testzip() is None and
                sorted(z.read("SHA256SUMS.txt").decode().splitlines())==
                sorted(local.sha(z.read(k))+"  "+k for k in names-{"SHA256SUMS.txt"}),"Changed result archive")
        runs = [k for k in names if k.startswith("run-")]
        require(len(runs)==1,"Run record")
        r = read_json(z.read(runs[0]))
        rid,name = r["run_id"],r["result_zip"]
        require(re.fullmatch(r"\d{8}-\d{6}-\d{6}-JST",rid) and
                names=={f"run-{rid}.json",f"batch-{rid}.log",name,"SHA256SUMS.txt"} and
                name.startswith("results_v48_S17_") and name.endswith("_JST.zip") and
                r["codeVersion"]==RELEASE and r["codeZipSha256"]==local.file_digest(code) and
                r["stage"]=="S17" and r["computeVersion"]==STAMP and r["inputPlacement"]=="archived-S9" and
                r["inputSha256Before"]==r["inputSha256After"]==ref.ARCHIVE and r["matlab_exit"]==0 and
                r["s17_complete"] is True and r["local_dev_check"] is True and r["official"] is False and
                r["timed_out"] is False and not r["reasons"],"Unverified S17 execution")
        with ZipFile(io.BytesIO(z.read(name))) as q:
            inner = members(q)
            require(q.testzip() is None and all(k+".mat" in inner for k in ref.NAMES),"Missing E7 checkpoint")
            s = read_json(q.read("summary.json"))
            require(s["matlabVersion"]==r["matlabVersion"] and s["resultZip"]==name,"Run metadata")
    base = ROOT/"out"/"local"/rid/"p1"
    traces = base/"out"/"S17"/STAMP/"samples"
    require(traces.is_dir() and traces.resolve()==traces and not (base.parent/"p1_data").exists(),"Sample files")
    expected = inputs()
    packet = base/"warehouse-input"
    require(packet.resolve()==packet and sorted(x.name for x in packet.iterdir())==
            sorted(k+".json" for k in expected) and
            all(local.file_digest(packet/(k+".json"))==v for k,v in expected.items()),"Staged inputs changed")
    source = validate(s,RELEASE,STAMP,expected)
    return r,s,traces,source,local.file_digest(outer)


def table(rows):
    text = io.StringIO(newline="")
    writer = csv.writer(text,lineterminator="\n")
    writer.writerows(rows)
    return text.getvalue().encode("ascii")


def documents():
    run,s,traces,source,archive = archived()
    clearance = [["case","slowed","tick","first","second","gap_mm"]]
    time = [["case","slowed","milestone","light_s","simulink_s","fraction_longer"]]
    info = dict(source="synthetic and archived S9",official=False,stepS=1/ref.FREQ,
                stage=STAMP,archiveSha=archive,codeSha=run["codeZipSha256"],inputSha=ref.ARCHIVE,
                cases=[])
    count = Counter()
    for i,probe in enumerate(s["probes"],1):
        k = probe["name"]
        q = probe["details"]
        variants = []
        for nodes,grants,x in ref.confirm(source[k],q,i):
            err = ref.replay_pose(traces/(x["poseSha"]+".bin"),nodes,grants,x,q["seed"])
            slow = int(x["slow"])
            row = {a:x[a] for a in ("slow","activeEndS","longer","closest","under100","samples","errorM","grantSha",
                                    "poseSha","maxSettlingM","straights","coasting")}
            row["pythonMaxError"] = err
            variants.append(row)
            time.append([k,slow,"total",x["lightEndS"],x["activeEndS"],x["longer"]])
            for order,values in zip(source[k]["report"]["orders"],ref.matrix(x["orders"]),strict=True):
                time.append([k,slow,order["orderId"],*values])
            for t,u,v,d,*_ in ref.matrix(x["close"]):
                clearance.append([k,slow,t,u,v,format(d,".9f")])
            count.update(samples=x["samples"],near=x["under100"],trials=1,cartons=x["cartons"],decks=x["decks"])
        first = q["variants"][0]
        item = dict(name=k,segments=q["segments"],links=q["links"],seed=int(q["seed"]),cartons=first["cartons"],
                    pallets=first["decks"],arms=first["armActions"],lightS=first["lightEndS"],variants=variants)
        info["cases"].append(item)
        print("E7",k,q["segments"],q["links"],[t["samples"] for t in variants],
              "clearance mm",min(t["closest"][3] for t in variants),flush=True)
    info["totals"] = dict(count)
    print("All recorded profiles and precedence graphs matched",dict(count))
    return {"p5_e7.json":ref.encoded(info),"p5_e7_clearance.csv":table(clearance),"p5_e7_timing.csv":table(time)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument("--write",action="store_true")
    group.add_argument("--compare",action="store_true")
    args = cli.parse_args()
    files = documents()
    for key,raw in files.items():
        out = ROOT/"results"/key
        require(out.resolve()==out and len(raw)<=131072 and (not args.write or not out.exists()),"Keep "+key)
    for key,raw in files.items():
        out = ROOT/"results"/key
        if args.write:
            with out.open("xb") as f:
                f.write(raw)
        require(out.read_bytes()==raw,"Changed E7 output "+key)


if __name__=="__main__":
    main()
