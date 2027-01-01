"""Compare complete stage evidence on two hosts without executing either archive."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import re
from zipfile import BadZipFile,ZipFile

from freeze_p1 import require,unique_object
from reference_ci import names
import run_local as local

LIMIT = 128*1024*1024
META = ("stage","computeVersion","frameworkVersion","matlabVersion","platform","codeVersion")
OBSERVED = {
    "S2":{"readSeconds"},"S4":{"readSeconds","seconds"},"S5":{"seconds"},"S6":{"seconds"},
    "S7":{"recallSeconds","auditSeconds"},"S8":{"simSeconds","loopSeconds"},"S9":{"data.seconds"},
    "S17":{"variants.simS","variants.loopS"},
    "S18":{f"outcome.{arm}.{field}" for arm in ("baseline","challenge") for field in ("seconds","data.bargainSeconds")}}
for st in ("S14","S15","S16"):
    OBSERVED[st]={"runs.seconds","runs.metrics.negotiationS","runs.metrics.simulationS"}
COSTS = {"erc","allMeans","meanErc","simpleErc","proposalErc","difference","simpleMeanErc",
         "proposalMeanErc","meanDifference","bootstrapLow","bootstrapHigh","tLow","tHigh",
         "maxMeanError","trueErc","estimatedErc","speedRatio","normalCdfAtZero","longer","errorM",
         "maxSettlingM","jointErrorDeg","density","timeS","idealS","activeEndS"}
CONTINUOUS = {"linkMm","linkHeldMm","linkLinkMm","carryMm","verticalMm","finalDeg","qDeg",
              "toolMm","lateralMm","minMarginMm"}
ZIP_NAME = re.compile(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,179}")
HASH = re.compile(r"[0-9a-f]{64}")


def invalid(_):
    raise ValueError("Nonfinite JSON number")


def read_json(raw):
    value=json.loads(raw,object_pairs_hook=unique_object,parse_constant=invalid)
    require(type(value) is dict,"Missing evidence object")
    return value


def safe_bytes(path):
    p=Path(path).absolute()
    require(p.is_file() and p.resolve()==p and 0<p.stat().st_size<=LIMIT,"Missing, redirected or oversized archive")
    return p.read_bytes()


def unpack(raw):
    require(0<len(raw)<=LIMIT,"Archive size")
    with ZipFile(io.BytesIO(raw)) as z:
        entries=z.infolist()
        require(0<len(entries)<=1024 and sum(i.file_size for i in entries)<=LIMIT,"Member budget")
        require(all(i.filename==i.orig_filename and ZIP_NAME.fullmatch(i.filename) and ".." not in i.filename and
                    not (i.flag_bits&1) and (i.external_attr>>28)!=10 and 0<i.file_size<=LIMIT//2 for i in entries)
                and len({i.filename.casefold() for i in entries})==len(entries),"Unsafe or duplicate member")
        return {i.filename:z.read(i) for i in entries}


def checksums(items):
    return "".join(sha256(items[k]).hexdigest()+"  "+k+"\n" for k in sorted(items)).encode("ascii")


def check_checksums(items):
    require("SHA256SUMS.txt" in items,"Missing checksums")
    lines=items["SHA256SUMS.txt"].decode("ascii").splitlines()
    expected=checksums({k:v for k,v in items.items() if k!="SHA256SUMS.txt"})
    require(sorted(lines)==sorted(expected.decode("ascii").splitlines()),"Checksum disagreement")


def finite(v):
    return type(v) in (float,int) and math.isfinite(v)


def valid_time(t):
    return finite(t) and t>=0


def validate_summary(s,roster=None,allow_local=False):
    require(type(s) is dict and set(s)==local.SUMMARY_FIELDS,"Summary fields")
    stage=s["stage"]
    desired=names(stage) if roster is None else roster
    require(all(isinstance(s[q],str) and s[q] for q in META) and
            s["frameworkVersion"]=="fb74aeca1d133477c" and re.fullmatch("c[0-9a-f]{16}",s["computeVersion"])
            and re.fullmatch(r"v[0-9]+",s["codeVersion"]) and s["selectionMode"]=="explicit" and
            type(s["previousStagesComplete"]) is bool and s["reviewRequired"] is True and
            all(type(s[k]) is int and s[k]>=0 for k in ("attempted","reused","remaining")) and
            s["attempted"]+s["reused"]==len(desired) and all(valid_time(s[k]) for k in ("priorSeconds","secondsBeforeExport")),
            "Stage identity or execution counters")
    dev=allow_local and stage=="S1" and s["status"]=="ERROR"
    require((s["status"]=="COMPLETE" and s["remaining"]==0) or (dev and s["remaining"]==1),"Incomplete stage")
    probes=s["probes"]
    require(isinstance(probes,list) and len(probes)==len(desired) and len(set(desired))==len(desired),"Checkpoint count")
    attempts=set()
    for p,key in zip(probes,desired,strict=True):
        require(type(p) is dict and set(p)==local.RECORD_FIELDS and p["name"]==key and
                all(p[q]==s[q] for q in META) and type(p["details"]) is dict and
                type(p["interruptions"]) is int and p["interruptions"] in (0,1) and p["halted"] is False
                and isinstance(p["attemptId"],str) and p["attemptId"] and p["attemptId"] not in attempts
                and isinstance(p["checkedJST"],str) and p["checkedJST"] and valid_time(p["seconds"])
                and isinstance(p["diagnostic"],str),"Checkpoint identity or order "+key)
        attempts.add(p["attemptId"])
        optional=stage=="S1" and key in ("memory","simulink")
        require((p["status"]=="passed" and not p["diagnostic"]) or (optional and p["status"]=="unavailable") or
                (dev and key=="statistics" and p["status"]=="failed" and "normcdf" in p["diagnostic"]),
                "Unexpected checkpoint status "+key)
    if dev:
        require(probes[3]["status"]=="failed","Missing local probe error")
    return s


def inner(raw,*,roster=None,allow_local=False):
    items=unpack(raw)
    required={"summary.json","session_log.csv","errors.txt","notes.txt"}
    require(required<=items.keys(),"Missing stage files")
    s=validate_summary(read_json(items["summary.json"]),roster,allow_local)
    required.update(q["name"]+".mat" for q in s["probes"])
    if s["stage"]=="S1":
        required.add("probe.png")
        require(items.get("probe.png",b"").startswith(b"\x89PNG\r\n\x1a\n"),"S1 image")
    extra=items.keys()-required
    require(required<=items.keys() and all(re.fullmatch(r"diagnostics_[0-9]{8}_[0-9]{6}_[0-9]{3}\.txt",k) for k in extra),
            "Checkpoint files")
    return s,items


def envelope(raw,*,roster=None,allow_local=False,direct_ci=False):
    outer=unpack(raw)
    require("unverified.zip" not in outer and "failure.json" not in outer,"Unverified diagnostic evidence")
    if direct_ci:
        require("run-verified.json" in outer,"Expected a direct CI receipt")
    if len(outer)==1 and next(iter(outer)).endswith(".zip"):
        # A downloaded artifact may contain the single uploaded archive.
        raw=next(iter(outer.values()))
        outer=unpack(raw)
    require("failure.json" not in outer,"Unverified diagnostic evidence")
    if "summary.json" in outer:
        q,_=inner(raw,roster=roster,allow_local=allow_local)
        return q,{},raw
    check_checksums(outer)
    candidates=[k for k in outer if re.fullmatch(r"run-[a-zA-Z0-9_.-]+\.json",k)]
    require(len(candidates)==1,"Expected one execution receipt")
    key=candidates[0]
    proof=read_json(outer[key])
    selected=proof.get("result_zip")
    require(isinstance(selected,str) and selected in outer and selected.endswith(".zip"),"Missing stage ZIP")
    if direct_ci:
        require(proof.get("schema")=="warehouse-ci/1","Wrong CI receipt schema")
    if proof.get("schema")=="warehouse-ci/1":
        require(set(outer)=={key,selected,"report.md","SHA256SUMS.txt"} and proof.get("verified") is True and
                proof.get("resultSha256")==sha256(outer[selected]).hexdigest(),"Unverified CI receipt")
    else:
        require(set(outer)=={key,selected,key.replace("run-","batch-")[:-4]+"log","SHA256SUMS.txt"} and
                proof.get("local_dev_check") is True and proof.get("timed_out") is False and
                not proof["reasons"] and HASH.fullmatch(proof["codeZipSha256"]),"Unverified local receipt")
    summary,_=inner(outer[selected],roster=roster,allow_local=allow_local)
    require(all(proof[k]==summary[k] for k in META if k!="frameworkVersion") and summary["resultZip"]==selected,
            "Outer and inner labels disagree")
    return summary,proof,outer[selected]


# One-based S13 columns for force balance residual, segment length and action duration.
S13_COLUMNS = {"survey":7,"segments":3,"trace":8}


def tolerance(stage,keys,indices):
    """Use the physical unit of a field. Never infer continuity from the JSON type."""
    key=keys[-1] if keys else ""
    if key in COSTS:
        return 1e-9
    if key in CONTINUOUS:
        return 1e-7
    # MATLAB encodes a one-row matrix as a vector. In both cases the column comes last.
    if stage=="S13" and len(indices) in (1,2) and indices[-1]+1==S13_COLUMNS.get(key):
        return 1e-9
    if stage=="S13" and key=="seconds" and "plans" in keys:
        return 1e-7
    if stage=="S8" and key=="segments" and len(indices) in (1,2) and indices[-1] in (2,3):
        return 1e-9
    if stage=="S8" and key=="trace" and len(indices)>=2 and 4<=indices[-1]<=9:
        return 1e-9
    if stage=="S17" and key in ("close","closest") and indices and indices[-1]==3:
        return 1e-7
    return 0.


def inspect_value(a,b,stage,label,metrics,keys=(),indices=()):
    path=".".join(keys)
    if isinstance(a,dict):
        require(isinstance(b,dict) and set(a)==set(b),label+" fields")
        for key in a:
            inspect_value(a[key],b[key],stage,label+"."+key,metrics,keys+(key,),())
    elif isinstance(a,list):
        require(isinstance(b,list) and len(a)==len(b),label+" shape")
        for j,(x,y) in enumerate(zip(a,b,strict=True)):
            inspect_value(x,y,stage,f"{label}[{j}]",metrics,keys,indices+(j,))
    elif (path in OBSERVED.get(stage,set()) or (stage=="S12" and path=="result.pools.timing"
                                                and len(indices)==2 and indices[1]==3)):
        require(valid_time(a) and valid_time(b),label+" invalid host timing")
        metrics["timings"]+=1
    elif type(a) in (float,int):
        require(finite(a) and finite(b),label+" numeric type")
        eps=tolerance(stage,keys,indices)
        gap=abs(a-b)
        require(gap<=eps,label+" exceeds "+str(eps))
        if eps:
            metrics["continuous"]+=1
            metrics["maximum"]=max(metrics["maximum"],gap)
        else:
            metrics["exact"]+=1
    else:
        require(type(a) is type(b) and a==b,label+" discrete value")
        metrics["exact"]+=1


def details(p,stage):
    d=p["details"]
    if stage!="S1":
        return d
    if p["name"]=="environment":
        return {k:v for k,v in d["validationTiming"].items() if k!="seconds"}
    if p["name"]=="memory":
        return {}
    if p["name"]=="tests":
        return {k:v for k,v in d.items() if k!="transcript"}
    if p["name"]=="simulink" and p["status"]=="passed":
        return {"libraryLoaded":d["libraryLoaded"]}
    return d


def repeat_digest(row,name):
    """A trials require two equal hashes on their own host. B trials run only once."""
    pair=row.get("repeat")
    require(row.get("equal") is True and type(pair) is list,"Invalid S10 repeat flag or list "+name)
    if name.startswith("b"):
        require(not pair,"Unexpected S10 B repeats "+name)
        return None
    require(name.startswith("a") and len(pair)==2 and all(isinstance(h,str) and HASH.fullmatch(h) for h in pair)
            and pair[0]==pair[1],"Invalid S10 repeat pair "+name)
    return pair[0]


def without_repeat(row):
    return {k:v for k,v in row.items() if k!="repeat"}


def pilot_traces(stage,left,right,same_platform,stats):
    """Compare only the trace digests here. Leave all other fields for inspect_value."""
    def detached(d):
        runs=d.get("runs")
        rows=runs if isinstance(runs,list) else [runs]
        require(rows and all(isinstance(row,dict) for row in rows),"Missing pilot runs")
        copies=[dict(row) for row in rows]
        return dict(d,runs=copies if isinstance(runs,list) else copies[0]),copies

    a,rows_a=detached(left)
    b,rows_b=detached(right)
    require(len(rows_a)==len(rows_b),"Pilot run count")
    for x,y in zip(rows_a,rows_b,strict=True):
        hx,hy=x.pop("traceSha",None),y.pop("traceSha",None)
        if x.get("status")=="unavailable" or y.get("status")=="unavailable":
            require(stage=="S16" and x.get("status")==y.get("status") and hx==hy=="",
                    "Unexpected unavailable trace")
            continue
        require(all(isinstance(h,str) and HASH.fullmatch(h) for h in (hx,hy)),"Invalid pilot traceSha")
        # v47 includes the measured negotiation time in checks.computeS inside the hashed history.
        timed=False
        if stage=="S14" and x.get("method")==y.get("method") and x.get("method") in ("oneway","twoway"):
            require(all(isinstance(r.get("metrics"),dict) and valid_time(r["metrics"].get("negotiationS"))
                        for r in (x,y)),"Invalid S14 metrics or invalid host timing")
            timed=x["metrics"]["negotiationS"]!=y["metrics"]["negotiationS"]
        require(not same_platform or timed or hx==hy,"Different same-platform traceSha")
        stats["traces"]+=1
        stats["traceMatches"]+=hx==hy
    return a,b


def compare(a,b):
    validate_summary(a)
    validate_summary(b)
    require(all(a[k]==b[k] for k in ("stage","computeVersion","frameworkVersion","status")),"Different computations")
    stats=Counter()
    stage=a["stage"]
    for x,y in zip(a["probes"],b["probes"],strict=True):
        prefix=stage+"/"+x["name"]
        require(x["name"]==y["name"],"Order mismatch")
        if stage=="S1" and x["name"]=="memory":
            continue
        require(x["status"]==y["status"],prefix+" status")
        left,right=details(x,stage),details(y,stage)
        if stage=="S10" and x["name"]!="gate":
            repeat_digest(left,x["name"])
            repeat_digest(right,y["name"])
            if a["platform"]!=b["platform"] and x["name"].startswith("a"):
                left,right=without_repeat(left),without_repeat(right)
        if stage in ("S14","S15","S16"):
            left,right=pilot_traces(stage,left,right,a["platform"]==b["platform"],stats)
        inspect_value(left,right,stage,prefix,stats)
    result={"stage":stage,"compute":a["computeVersion"],"checkpoints":len(a["probes"]),
            "sameHostLabel":all(a[k]==b[k] for k in ("platform","matlabVersion")),
            "exact":stats["exact"],"continuous":stats["continuous"],"hostTimings":stats["timings"],
            "maxAbsolute":stats["maximum"]}
    if stage in ("S14","S15","S16"):
        result["traceMatches"]=f"{stats['traceMatches']}/{stats['traces']}"
    return result


def compare_files(left,right):
    require(all(Path(path).name.lower()!="unverified.zip" for path in (left,right)),"Unverified diagnostic path")
    a,_,_=envelope(safe_bytes(left))
    b,_,_=envelope(safe_bytes(right))
    return compare(a,b)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--compare",action="store_true",help="Audit the five archived envelopes and embedded ZIPs")
    cli.add_argument("left",type=Path,nargs="?")
    cli.add_argument("right",type=Path,nargs="?")
    args=cli.parse_args()
    try:
        if args.compare:
            require(args.left is None and args.right is None,"Use two paths or --compare")
            import ci_workflows as plan
            spec=plan.benchmarks()
            for key in ("s6","s7","s9","s10-first","s10-repeat"):
                entry=spec["stages"][key]["evidence"]
                body=safe_bytes(plan.ROOT/"dist"/entry["file"])
                require(len(body)==entry["bytes"] and sha256(body).hexdigest()==entry["sha256"],"Archive commitment")
                summary,receipt,stage=envelope(body)
                require(receipt["codeZipSha256"]==entry["code"],"Unexpected solver")
                print(key,json.dumps(compare(summary,envelope(stage)[0]),sort_keys=True))
            print("Same-host packaging checks only. No other platform was run.")
            return
        require(args.left and args.right,"Supply two result paths or --compare")
        proof=compare_files(args.left,args.right)
    except (ValueError,OSError,TypeError,KeyError,OverflowError,BadZipFile) as exc:
        cli.exit(1,"Mismatch or invalid bundle. "+str(exc)[:160]+"\n")
    print(json.dumps(proof,sort_keys=True))
    print("Compared the supplied records. This comparison cannot certify either host.")


if __name__=="__main__":
    main()
