"""Read-only warehouse pilot reconstruction and exclusive local publication."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import statistics
from zipfile import ZipFile

import flow_pilot_audit as audit
import reference_flow_experiments as ref
import package_t1 as pkg
import run_local as local
from freeze_p1 import require,read_json,members

ROOT = pkg.ROOT
RELEASE = "v47"
STAMPS = {"S14": "c364e07da016cc8c3", "S15": "cde753922587372a2", "S16": "cba0358d132f2b6dc"}
FRAME = "fb74aeca1d133477c"
CONTROL_SHA = "7e27658f8487a1a44f32acb518e74a3a0066183c21869f53c448b20eebde631d"
STATUS = ("ok","stalled","error","invalid","unavailable")


def validate(summary,stage,stamp,counts,version):
    """Check all scheduled warehouse indices, including recorded failures."""
    count = ref.COUNT[stage]
    require(isinstance(summary,dict) and set(summary)==local.SUMMARY_FIELDS and summary["stage"]==stage
            and summary["codeVersion"]==version and summary["computeVersion"]==stamp and
            summary["frameworkVersion"]==FRAME and summary["selectionMode"]=="explicit" and
            summary["status"]=="COMPLETE" and summary["reviewRequired"] is True and
            type(summary["previousStagesComplete"]) is bool and len(counts)==50 and
            all(type(v) is int and v>0 for v in counts) and
            all(type(summary[x]) is int and summary[x]>=0 for x in ("attempted","reused","remaining")) and
            summary["remaining"]==0 and summary["attempted"]+summary["reused"]==len(summary["probes"])==count
            and all(local.number(summary[x]) and summary[x]>=0 for x in ("priorSeconds","secondsBeforeExport")),
            "Expected complete tuning warehouse receipts")
    attempts = set()
    for k,p in enumerate(summary["probes"],1):
        require(isinstance(p,dict) and set(p)==local.RECORD_FIELDS and p["name"]==f"w{k:03d}" and
                p["status"]=="passed" and p["diagnostic"]=="" and p["halted"] is False and
                type(p["interruptions"]) is int and p["interruptions"] in (0,1) and
                p["attemptId"] and p["attemptId"] not in attempts and local.number(p["seconds"]) and
                p["seconds"]>=0 and all(p[z]==summary[z] for z in ("codeVersion","computeVersion",
                "frameworkVersion","stage","platform","matlabVersion")),"Warehouse checkpoint identity")
        attempts.add(p["attemptId"])
        d = p["details"]
        require(set(d)=={"label","group","stage","index","control","targets","swaps","runs","summary"}
                and d["label"]=="pilot" and d["group"]=="tuning" and d["index"]==k and d["stage"]==stage
                and d["control"]==ref.recipe(stage,k) and all(local.number(v) for v in d["control"]),
                "Pilot scope or design")
        rows = audit.vector(d["runs"])
        require(len(rows)=={"S14":3,"S15":1,"S16":22}[stage] and
                len(d["targets"])==(21 if stage=="S16" else 0),"Missing warehouse trial")
        for i,row in enumerate(rows):
            require(set(row)=={"label","method","status","diagnostic","inputSha","seconds","metrics","traceSha"}
                    and row["label"]=="pilot" and row["status"] in STATUS and local.number(row["seconds"])
                    and row["seconds"]>=0 and row["method"]==(ref.METHODS[i] if stage=="S14" else "fixed")
                    and re.fullmatch("[0-9a-f]{64}",row["inputSha"]) and
                    (row["status"]=="ok")==bool(not row["diagnostic"]),"Invalid observation")
            if row["status"]=="unavailable":
                require(stage=="S16" and i>0 and not d["targets"][i-1][2] and not row["traceSha"],"Missing target")
            else:
                require(re.fullmatch("[0-9a-f]{64}",row["traceSha"]),"Missing receipt")
            if row["status"]=="ok":
                m = row["metrics"]
                require(m["sealS"]>=0 and not m["stalled"] and m["lost"]==m["duplicate"]==m["collisions"]==0
                        and m["human"]==sum(m["calls"]) and len(m["calls"])==6 and
                        m["lateS"]==sum(m["lateness"]) and len(m["lateness"])==5,"Invalid success")
        require(sum(r["seconds"] for r in rows)<=p["seconds"]+1e-6,"Inconsistent run times")
        if stage=="S14":
            require(d["summary"]==audit.e3(rows),"Wrong primary contrast")
        if stage=="S15":
            require(d["summary"]=={"name":"stress","available":rows[0]["status"]=="ok"},"Stress availability")
        if stage=="S16":
            require(d["summary"]["name"]=="recall" and len(d["summary"]["pairs"])==21 and
                    all(len(r)==4 for r in d["summary"]["pairs"]),"Recall pairing")


def verify_code(filename,stage):
    with ZipFile(filename) as z:
        names = z.namelist()
        require(len(set(names))==len(names) and z.testzip() is None and
                all(re.fullmatch("[A-Za-z0-9_+./-]+",k) and not k.startswith("/") and ".." not in k.split("/")
                    for k in names),"Corrupt source")
        m = read_json(z.read("stage_versions.json"))
        for spec,stamp in ((m["framework"],FRAME),(m["stages"][stage],STAMPS[stage])):
            h = sha256()
            def add(b):
                h.update(len(b).to_bytes(8,"big")+b)
            if "revision" in spec:
                add(b"revision")
                add(str(spec["revision"]).encode("ascii"))
            for name in spec["files"]:
                add(name.encode("ascii"))
                add(z.read(name))
            require(spec["sha256"]==h.hexdigest() and spec["sha256"][:16]==stamp[1:] and
                    spec.get("version",spec.get("computeVersion"))==stamp,"Wrong calculation")
        require(local.sha(z.read(pkg.FROZEN))==pkg.FROZEN_SHA and
                all("final_run.json" not in x and local.DATA_NAME not in x for x in z.namelist()),"Input boundary")


def archived(stage,counts):
    archive = ROOT/"dist"/f"T2_{RELEASE}_{stage}_local_results.zip"
    code = archive.with_name(f"p1_code_{RELEASE}.zip")
    require(all(f.resolve()==f and f.is_file() for f in (archive,code)),"Expected original bundles")
    verify_code(code,stage)
    with ZipFile(archive) as z:
        keys = members(z)
        require(len(keys)==4 and "SHA256SUMS.txt" in keys and z.testzip() is None,"Evidence members")
        lines = z.read("SHA256SUMS.txt").decode("ascii").splitlines()
        require(sorted(lines)==sorted(local.sha(z.read(k))+"  "+k for k in keys-{"SHA256SUMS.txt"}),"Bundle checksum")
        records = [k for k in keys if k.startswith("run-") and k.endswith(".json")]
        require(len(records)==1,"Run record")
        r = read_json(z.read(records[0]))
        rid,inner = r["run_id"],r["result_zip"]
        require(re.fullmatch(r"\d{8}-\d{6}-\d{6}-JST",rid) and
                keys=={f"run-{rid}.json",f"batch-{rid}.log","SHA256SUMS.txt",inner} and
                inner.startswith(f"results_{RELEASE}_{stage}_") and inner.endswith("_JST.zip") and
                r["stage"]==stage and r["codeVersion"]==RELEASE and r["codeZipSha256"]==local.file_digest(code)
                and r["computeVersion"]==STAMPS[stage] and r["label"]=="pilot" and r["group"]=="tuning"
                and r["local_dev_check"] is True and r["official"] is False and r["reasons"]==[] and
                r["inputPlacement"]=="tuning-only" and r["inputSha256Before"]==r["inputSha256After"]==local.DATA_SHA256
                and r[stage.lower()+"_complete"] is True and r["timed_out"] is False and r["matlab_exit"]==0,
                "Unverified warehouse stage")
        with ZipFile(io.BytesIO(z.read(inner))) as b:
            names = members(b)
            require("summary.json" in names and b.testzip() is None and
                    all(x+".mat" in names for x in (f"w{j:03d}" for j in range(1,ref.COUNT[stage]+1))),
                    "Checkpoint archive incomplete")
            summary = read_json(b.read("summary.json"))
            require(summary["resultZip"]==inner and r["matlabVersion"]==summary["matlabVersion"],"Stage metadata")
            validate(summary,stage,STAMPS[stage],counts,RELEASE)
    folder = ROOT/"out"/"local"/rid/"p1"/"out"/stage/STAMPS[stage]/"receipts"
    require(folder.resolve()==folder and folder.is_dir(),"Original local receipts required")
    return r,summary,folder,local.file_digest(archive)


def load_receipt(folder,digest):
    require(re.fullmatch("[0-9a-f]{64}",digest),"Missing receipt digest")
    f = folder/(digest+".json")
    require(f.resolve()==f and f.is_file(),"Missing dated warehouse history")
    raw = f.read_bytes()
    require(local.sha(raw)==digest,"Altered warehouse history")
    return read_json(raw)


def read_controls(folder):
    require(folder.is_dir() and folder.resolve()==folder,"Controls directory")
    names = {f"{s}-{n:03d}.json" for s,num in ref.COUNT.items() for n in range(1,num+1) if ref.sample(s,n)}
    require(names=={p.name for p in folder.iterdir()},"Primary control roster")
    h = sha256()
    for name in sorted(names):
        f = folder/name
        require(f.resolve()==f and f.is_file(),"Unexpected control path")
        h.update(name.encode("ascii")+b"\0"+f.read_bytes())
    require(h.hexdigest()==CONTROL_SHA,"Independent controls changed")


def verify(controls):
    read_controls(controls)
    source = ref.tuning()
    batches = {}
    evidence = {}
    for stage in ref.COUNT:
        run,s,path,digest = archived(stage,list(map(len,source.values())))
        audits = Counter()
        work = []
        for n,probe in enumerate(s["probes"],1):
            d = probe["details"]
            row = controls/f"{stage}-{n:03d}.json"
            oracle = read_json(row.read_bytes()) if row.is_file() else None
            try:
                audits.update(audit.verify_case(d,source,lambda h:load_receipt(path,h),oracle))
            except Exception as exc:
                raise ValueError(f"{stage} w{n:03d}: {exc}") from exc
            work.append(probe["seconds"])
        batches[stage] = s["probes"]
        evidence[stage] = dict(stamp=STAMPS[stage],bundleSha=digest,codeSha=run["codeZipSha256"],
                               wallS=run["elapsed_s"],probeS=sum(work),longestS=max(work),estimate500S=sum(work)*10,
                               checkpoints=len(work),reused=s["reused"],audit=dict(audits))
        print("pilot",stage,dict(audits),flush=True)
    return batches,evidence


def csv_bytes(fields,rows):
    f = io.StringIO(newline="")
    w = csv.writer(f,lineterminator="\n")
    w.writerow(["label","checkpoint","warehouse","probeSeconds"]+fields)
    for k,record in enumerate(rows):
        require(len(record)==len(fields)+3,"Row schema")
        w.writerow(["pilot"]+record)
    return f.getvalue().encode("ascii")


def complete_mean(values):
    return statistics.fmean(values) if values and all(local.number(x) for x in values) else None


def paired_csv(series):
    fields = ["arrivalDraw","design","robots","maxS","feedLimit","mode","seed"]
    common = ["status","diagnostic","sealS","lateS","waitS","emptyS","negotiationS","simulationS","seconds",
              "initial","trueErc"]
    fields += [mode+"_"+k for mode in ref.METHODS for k in common]+["twowayMinusFixedSealS","twowayMinusOnewaySealS"]
    rows = []
    groups = {j:[] for j in range(1,13)}
    for p in series:
        d = p["details"]
        g,draw,j,bots,lag,w,stock,_,_,seed = d["control"]
        record = [d["index"],g,p["seconds"],draw,j,bots,lag,w,"stock" if stock else "through",int(seed)]
        for r in d["runs"]:
            values = dict(r["metrics"],status=r["status"],diagnostic=r["diagnostic"],seconds=r["seconds"])
            record.extend(values.get(k) for k in common)
        q = d["summary"]
        diff = q["differenceS"] if q["available"] else None
        record.extend((diff,q["versusOnewayS"] if local.number(q["versusOnewayS"]) else None))
        rows.append(record)
        groups[j].append(diff)
    info = []
    for j,diff in groups.items():
        require(len(diff)==30,"Incomplete design")
        good = [v for v in diff if v is not None]
        info.append(dict(design=j,settings=ref.recipe("S14",j)[3:7],trials=30,missing=30-len(good),
                         primaryMeanS=complete_mean(diff),faster=sum(v<0 for v in good),tied=good.count(0),
                         slower=sum(v>0 for v in good)))
    return csv_bytes(fields,rows),info


def stress_csv(series):
    fields = ["cause","level","setting","status","diagnostic","seed","swaps"]
    names = ["lost","duplicate","collisions","stalled","human","manualMoves","held","rejected","lateS",
             "initial","pallets","extra","trueErc","estimatedErc","requests","completed","moves","sealS"]
    reasons = ["robot","intake","rack","outbound","cart","arm"]
    rows = []
    groups = {}
    base = {}
    for p in series:
        d = p["details"]
        v = d["control"]
        g,c,l = v[0],v[7],v[8]
        row = audit.vector(d["runs"])[0]
        m = dict(row["metrics"])
        if row["status"]=="stalled":
            m["stalled"] = True
        cause = ref.CAUSES[c-1]
        first = [d["index"],g,p["seconds"],cause,l,ref.LEVELS[c-1][l],row["status"],row["diagnostic"],
                 int(v[-1]),len(audit.matrix(d["swaps"]))]
        if not l:
            base[g,c] = m.get("pallets") if row["status"]=="ok" else None
        delta = m["pallets"]-base[g,c] if base[g,c] is not None and row["status"]=="ok" else None
        values = [m.get(k) for k in names]
        rows.append(first+values+m.get("calls",[None]*6)+[delta])
        groups.setdefault((cause,l),[]).append((row["status"],m,delta))
    info = []
    for (cause,level),points in groups.items():
        require(len(points)==10,"Stress roster")
        calls = [sum(m["calls"][k] for _,m,_ in points if "calls" in m) for k in range(6)]
        info.append(dict(cause=cause,level=level,status=dict(Counter(r for r,_,_ in points)),
                         calls=dict(zip(reasons,calls,strict=True)),
                         meanLateS=complete_mean([m["lateS"] if status=="ok" else None for status,m,_ in points]),
                         meanDeltaPallets=complete_mean([t for _,_,t in points])))
    return csv_bytes(fields+names+reasons+["palletsMinusControl"],rows),info


def timing_csv(series):
    fields = ["slot","location","carton","startS","endExclusiveS","requestS","baselineStatus","status",
              "diagnostic","seconds","resolvedS","latencyS","extraMoves","otherLateDeltaS","palletDelta"]
    rows = []
    groups = {position:[] for position in flow_names()}
    for p in series:
        d = p["details"]
        before = d["runs"][0]
        for t,r,pair in zip(d["targets"],d["runs"][1:],d["summary"]["pairs"],strict=True):
            place = flow_names()[t[1]-1]
            rows.append([d["index"],d["control"][0],p["seconds"],t[0],place,*t[2:6],
                         before["status"],r["status"],r["diagnostic"],r["seconds"],r["metrics"].get("endedS"),*pair])
            groups[place].append(pair)
    info = []
    for name,group in groups.items():
        require(len(group)==30,"Missing E8 target")
        means = [complete_mean([p[k] for p in group]) for k in range(4)]
        info.append(dict(location=name,slots=len(group),missing=sum(p[0] is None for p in group),
                         meanLatencyS=means[0],meanExtraMoves=means[1],meanOtherLateDeltaS=means[2],meanDeckDelta=means[3]))
    return csv_bytes(fields,rows),info


def flow_names():
    return ref.flow.PLACES


def documents(batches,evidence):
    files = {}
    data = dict(label="pilot",group="tuning",orders=50,official=False,primary="twowayMinusFixedSealS",
                controlsSha=CONTROL_SHA,release=RELEASE,metadata=evidence)
    for tag,stage,func in (("E3","S14",paired_csv),("E5","S15",stress_csv),("E8","S16",timing_csv)):
        files[f"p5_{tag.lower()}_pilot.csv"],data[tag] = func(batches[stage])
    files["p5_flow_pilot.json"] = ref.pallet.encoded(data)
    return files


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--write",type=Path)
    action.add_argument("--compare",type=Path)
    args = cli.parse_args()
    records = documents(*verify((args.write or args.compare).absolute()))
    for name,raw in records.items():
        f = ROOT/"results"/name
        require(f.resolve()==f and len(raw)<=131072 and (not args.write or not f.exists()),"Keep existing "+name)
    for name,raw in records.items():
        file = ROOT/"results"/name
        if args.write:
            with file.open("xb") as stream:
                stream.write(raw)
        require(file.read_bytes()==raw,"Changed pilot output "+name)
    print("pilot checked 360 E3 triplets, 280 E5 observations and 210 E8 slots")


if __name__=="__main__":
    main()
