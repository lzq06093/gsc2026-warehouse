"""Read-only S11-S13 verification and exclusive pilot CSV writer."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import math
from pathlib import Path
import statistics
from zipfile import ZipFile

from freeze_p1 import require,read_json,members
import audit_pilots as audit
import reference_pallet as ref
import reference_repair as repair
import package_t1 as pkg
import run_local as local

ROOT = pkg.ROOT
RELEASE = "v46"
FRAME = "fb74aeca1d133477c"
EXPERIMENTS = {"S11":"E1","S12":"E2","S13":"E4"}
STAMPS = {"S11": "c5529190711c312e1", "S12": "ca7a949223567a876", "S13": "cb9b716b92c066e19"}
POOL_RELEASE = "v63"
POOL_STAMP = "c2d4430e25a0e26f3"
AMPLE_RELEASE = "v62"
AMPLE_STAMP = "cf54d53ee36e4a3eb"
ALL_RELEASE = "v65"
ALL_STAMP = "cca03a5b96d1e6004"
FREE_RELEASE = "v64"
FREE_STAMP = "cb5a8cc67c33ed8bf"
mean = statistics.fmean


def validate(summary,stage,stamp,counts,version):
    require(stage in EXPERIMENTS and isinstance(summary,dict) and set(summary)==local.SUMMARY_FIELDS
            and summary["stage"]==stage and summary["codeVersion"]==version and summary["computeVersion"]==stamp
            and summary["frameworkVersion"]==FRAME and summary["selectionMode"]=="explicit"
            and summary["status"]=="COMPLETE" and summary["reviewRequired"] is True
            and isinstance(summary["previousStagesComplete"],bool) and len(counts)==len(summary["probes"])==50
            and all(type(summary[k]) is int and summary[k]>=0 for k in ("attempted","reused","remaining"))
            and summary["remaining"]==0 and summary["attempted"]+summary["reused"]==50
            and all(local.number(summary[k]) and summary[k]>=0 for k in ("priorSeconds","secondsBeforeExport")),
            "Expected an explicit complete tuning pilot")
    attempts = set()
    result = []
    for k,probe in enumerate(summary["probes"],1):
        require(isinstance(probe,dict) and set(probe)==local.RECORD_FIELDS and probe["name"]==f"o{k:03d}"
                and probe["status"]=="passed" and probe["diagnostic"]=="" and probe["halted"] is False
                and type(probe["interruptions"]) is int and probe["interruptions"] in (0,1)
                and probe["attemptId"] not in attempts and probe["attemptId"]
                and local.number(probe["seconds"]) and probe["seconds"]>=0 and
                all(summary[z]==probe[z] for z in ("codeVersion","computeVersion","frameworkVersion",
                                                  "stage","platform","matlabVersion")),"Probe identity")
        attempts.add(probe["attemptId"])
        d = probe["details"]
        require(set(d)=={"label","experiment","rank","group","result"} and d["label"]=="pilot" and
                d["experiment"]==EXPERIMENTS[stage] and d["rank"]==k and d["group"]=="tuning","Tuning identity")
        r = d["result"]
        if stage=="S11":
            audit.erc(r,k)
            require(sum(x[2] for x in r["observed"][::4])==counts[k-1],"E1 carton count")
        elif stage=="S12":
            require(stamp in (STAMPS["S12"],POOL_STAMP,ALL_STAMP),"Unknown E2 computation")
            if stamp==ALL_STAMP:
                import audit_all_rules
                audit_all_rules.measured(r,k,counts[k-1])
            elif stamp==POOL_STAMP:
                import reference_pools as pools
                audit.budget({key:value for key,value in r.items() if key!="pools"},counts[k-1])
                pools.audit_measured(r,k,counts[k-1])
            else:
                audit.budget(r,counts[k-1])
        else:
            require(stamp in (STAMPS["S13"], AMPLE_STAMP, FREE_STAMP), "Unknown E4 computation")
            roles = repair.EXPANDED if stamp==AMPLE_STAMP else repair.ROLES
            if stamp==FREE_STAMP:
                import audit_free
                roles = audit_free.ROLES
            require(set(r)=={"column","pallets","skipped","cases","survey","disagree"}
                    and len(audit.survey(r))==counts[k-1],"E4 removal coverage")
            seen = set()
            for case in audit.seq(r["cases"]):
                code = case["code"]
                require(code in range(1,7) and code not in seen and 1<=case["deck"]<=r["pallets"]
                        and set(case["plans"])==set(roles),"E4 repair evidence")
                seen.add(code)
                if stamp==FREE_STAMP:
                    size = sum(row[0]==case["deck"] for row in r["survey"])
                    audit_free.header(case,size)
                for z in case["plans"].values():
                    audit.timing(audit.table(z["trace"],8),audit.table(z["segments"],4))
        result.append(r)
    return result


def pilot_identity(stage,ample,pooled,free=False,extended=False):
    if extended:
        require(stage=="S12" and not (pooled or ample or free),"Unexpected all-rule stage")
        return ALL_RELEASE,ALL_STAMP
    if free:
        require(stage=="S13" and not ample and not pooled,"Unexpected flexible rebuild stage")
        return FREE_RELEASE,FREE_STAMP
    require(not ample or stage=="S13", "Unexpected ample stage")
    require(not pooled or stage=="S12", "Unexpected pool stage")
    if pooled:
        return POOL_RELEASE,POOL_STAMP
    return (AMPLE_RELEASE,AMPLE_STAMP) if ample else (RELEASE,STAMPS[stage])


def verify_source(stage,code,*,ample=False,pooled=False,free=False,extended=False):
    _,expected = pilot_identity(stage,ample,pooled,free,extended)
    require(code.resolve()==code and code.is_file(),"Missing original pilot code")
    with ZipFile(code) as z:
        require(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),"Corrupt code archive")
        require(local.sha(z.read(pkg.FROZEN))==pkg.FROZEN_SHA,"Frozen plan")
        manifest = read_json(z.read("stage_versions.json"))
        for spec,stamp in ((manifest["framework"],FRAME),(manifest["stages"][stage],expected)):
            h = sha256()
            def add(b):
                h.update(len(b).to_bytes(8,"big"))
                h.update(b)
            if "revision" in spec:
                add(str("revision").encode())
                add(str(spec["revision"]).encode())
            for name in spec["files"]:
                add(name.encode())
                add(z.read(name))
            require(h.hexdigest()==spec["sha256"] and h.hexdigest()[:16]==stamp[1:]
                    and spec.get("computeVersion",spec.get("version"))==stamp,"Incorrect pilot dependencies")
        require(not any("final_run.json" in k or local.DATA_NAME in k for k in z.namelist()),"Approval or data found")


def archived(stage,counts,*,ample=False,pooled=False,free=False,extended=False):
    release,stamp = pilot_identity(stage,ample,pooled,free,extended)
    bundle = ROOT/"dist"/f"T2_{release}_{stage}_local_results.zip"
    code = bundle.with_name(f"p1_code_{release}.zip")
    require(bundle.resolve()==bundle and bundle.is_file(),"Missing pilot archive")
    verify_source(stage,code,ample=ample,pooled=pooled,free=free,extended=extended)
    with ZipFile(bundle) as z:
        names = members(z)
        require("SHA256SUMS.txt" in names and len(names)==4,"Unexpected bundle members")
        hashes = z.read("SHA256SUMS.txt").decode("ascii").splitlines()
        require(sorted(hashes)==sorted(local.sha(z.read(k))+"  "+k for k in names-{"SHA256SUMS.txt"}),"Checksum")
        records = [n for n in names if n.startswith("run-") and n.endswith(".json")]
        require(len(records)==1,"Run metadata")
        run = read_json(z.read(records[0]))
        rid,inner = run["run_id"],run["result_zip"]
        require(names=={f"run-{rid}.json",f"batch-{rid}.log",inner,"SHA256SUMS.txt"} and
                inner.startswith(f"results_{release}_{stage}_") and inner.endswith("_JST.zip") and
                run["codeZipSha256"]==local.file_digest(code) and run["label"]=="pilot" and run["group"]=="tuning"
                and run["local_dev_check"] is True and run["official"] is False and run["reasons"]==[]
                and run["inputPlacement"]=="tuning-only" and run["inputSha256Before"]==run["inputSha256After"]==local.DATA_SHA256
                and run[stage.lower()+"_complete"] is True and run["timed_out"] is False and run["matlab_exit"]==0,
                "Failed or unverified pilot")
        with ZipFile(io.BytesIO(z.read(inner))) as child:
            files = members(child)
            require("summary.json" in files and local.DATA_NAME not in files and "pilot_tuning.json" not in files,
                    "Unexpected evidence")
            s = read_json(child.read("summary.json"))
            require(all(run[k]==s[k] for k in ("codeVersion","stage","frameworkVersion","computeVersion","matlabVersion")
                        if k in run) and s["resultZip"]==inner,"Pilot metadata differs")
            results = validate(s,stage,stamp,counts,release)
    timing = [q["seconds"] for q in s["probes"]]
    return results,timing,dict(bundle=local.file_digest(bundle),code=run["codeZipSha256"],stamp=stamp,
                               elapsed=run["elapsed_s"],work=sum(timing),estimate500=sum(timing)*10,
                               estimate500FourRates=sum(timing)*10*(4 if stage=="S13" else 1))


def verify(directory,repairs):
    items = ref.tuning()
    require(ref.local.sha(ref.manifest(items))==ref.TUNING_SHA,"Only the approved tuning pilot is permitted")
    counts = list(map(len,items.values()))
    measurements = {s:archived(s,counts) for s in EXPERIMENTS}
    checksum = sha256()
    inventory = []
    selected = []
    removal = []
    for k,boxes in items.items():
        oracle = []
        for folder,letter in ((directory,"p"),(repairs,"r")):
            path = folder/f"{letter}{k:02d}.json"
            require(path.resolve()==path,"Control path")
            raw = path.read_bytes()
            checksum.update(len(raw).to_bytes(8,"big")+raw)
            oracle.append(read_json(raw))
        a,b = oracle
        require(a["rank"]==b["record"]["rank"]==k and a["label"]==b["label"]=="pilot","Control identity")
        inventory.append(b["record"])
        selected.extend((k,int(q)) for q in b["checks"])
        removal.extend((k,d,i) for d,i,_,_ in b["removals"])
        for stage in ("S11","S12"):
            ref.equal(measurements[stage][0][k-1],a[EXPERIMENTS[stage]],f"{stage}/{k}")
        e1,e2,e4 = [measurements[s][0][k-1] for s in EXPERIMENTS]
        require(e1["column"]==e2["selection"][29][3]==e4["column"],"Pallet choice mismatch")
        audit.repairs(e4,boxes,b)
    first,second = repair.schedule(inventory)
    require(sorted(first)==sorted(selected) and sorted(second)==sorted(removal),"Unverified E4 sample")
    selection = read_json((repairs/"selection.json").read_bytes())
    require(ref.encoded(dict(label="pilot",trials=first,singles=second))==ref.encoded(selection),"Selection changed")
    density = sorted(r["density"] for r in measurements["S12"][0])
    require((density[16],density[33])==ref.BOUNDARIES,"Fill boundaries changed")
    return measurements,checksum.hexdigest()


def cell(values):
    return "/".join(format(x,".12g") for x in values)


def csv_file(fields,entries):
    output = io.StringIO(newline="")
    writer = csv.writer(output,lineterminator="\n")
    writer.writerow(["label","tuningRank","computeSeconds"]+fields)
    require(len(entries)==50,"One pilot row per order")
    for k,row in enumerate(entries,1):
        writer.writerow(["pilot",k]+row)
    return output.getvalue().encode("ascii")


def documents(measurements,checksum):
    files = {}
    summary = dict(label="pilot",release=RELEASE,official=False,group="tuning",orders=50,controls=checksum,
                   metadata={k:x[2] for k,x in measurements.items()},E1=[],E2=[],E4={})
    e1,t1,_ = measurements["S11"]
    e2,t2,_ = measurements["S12"]
    e4,t4,_ = measurements["S13"]
    fields = ["configuration","exactPallets","independentErc","pairCost","batchMean","perPallet"]
    methods = [f"{name}_{cap}" for cap in ("base","plus1","minus1","free") for name in ref.LABELS]
    for pct in ref.PERCENTS:
        event = []
        packs = []
        population = []
        for r,w in zip(e1,t1,strict=True):
            group = [x for x in r["observed"] if x[1]==pct]
            event.extend(group)
            packs.append([w,ref.catalog()[r["column"]-1][0],sum(x[4]>0 for x in group),
                          *[sum(x[k] for x in group) for k in (5,7,18)],"|".join(cell(x) for x in group)])
        files[f"p5_e1_{pct:02d}_pilot.csv"] = csv_file(fields,packs)
        summary["E1"].append(dict(rate=pct,pallets=len(event),exhaustive=sum(x[4]>0 for x in event),
            maxError=max((abs(x[5]-x[6]) for x in event if x[4]),default=0),covered=sum(x[14] for x in event),
            misses=[[k,x[0]] for k,r in enumerate(e1,1) for x in r["observed"] if x[1]==pct and not x[14]],
            meanErc=sum(x[5] for x in event)/50,pairExcess=sum(x[8] for x in event)/50,
            jointChange=sum(x[21] for x in event)/50,matchedMarginalChange=sum(x[22] for x in event)/50))
        trial = []
        for r,w in zip(e2,t2,strict=True):
            chosen = [x for x in r["selection"] if x[0]==pct]
            population.append((r["stratum"],chosen))
            curve = "|".join(cell(x[1:]) for x in r["front"] if x[0]==pct)
            packed = []
            for entry in chosen:
                volumes = [v[3] for v in r["fill"] if v[:2]==[pct,entry[3]]]
                packed.append(cell(entry[3:]+volumes))
            trial.append([w,r["density"],r["stratum"],*packed,curve])
        files[f"p5_e2_{pct:02d}_pilot.csv"] = csv_file(["baseFill","group",*methods,"frontier"],trial)
        for i,label in enumerate(methods):
            subset = [r[i] for _,r in population]
            strata = [mean(r[i][5]-r[i//5*5+1][5] for k,r in population if k==q) for q in (1,2,3)]
            summary["E2"].append(dict(rate=pct,comparison=label,pallets=mean(r[4] for r in subset),
                erc=mean(r[5] for r in subset),fallbackShare=mean(r[6] for r in subset),
                overRequestedShare=mean(r[9] for r in subset),overPairedShare=mean(r[10] for r in subset),
                differenceFromB1ByFill=strata))
    all_cases = []
    discrepancies = 0
    rows = []
    for r,w in zip(e4,t4,strict=True):
        cases = audit.seq(r["cases"])
        all_cases.extend(cases)
        fields = [w,r["column"],r["pallets"],r["skipped"],len(r["survey"]),r["disagree"]]
        disagreements = [z for z in r["survey"] if z[4]!=z[5]]
        discrepancies += len(disagreements)
        fields.append("|".join(cell(z) for z in disagreements))
        for code in range(1,7):
            match = next((q for q in cases if q["code"]==code),None)
            if match is None:
                fields.extend(["unavailable"]*4)
                continue
            fields.append(cell([match["deck"],*audit.seq(match["ids"])]))
            for name in repair.ROLES:
                q = match["plans"][name]
                fields.append(cell(q[k] for k in ("moves","seconds","added","manual","minMarginMm","restoreFailed")))
        rows.append(fields)
    headers = ["configColumn","pallets","ineligibleDecks","removals","differences","detail"]
    headers.extend(c+"_"+m for c in repair.QUESTIONS for m in ("request",*repair.ROLES))
    files["p5_e4_pilot.csv"] = csv_file(headers,rows)
    summary["E4"] = dict(scenarios=len(all_cases),missing=300-len(all_cases),independent=100,
        singleRemovals=sum(len(r["survey"]) for r in e4),independentRemovals=100,disagreements=discrepancies,
        kinds=dict(Counter(str(c["code"]) for c in all_cases)),
        restoreFailures=dict(Counter(str(c["plans"]["restore"]["restoreFailed"]) for c in all_cases)))
    for role in repair.ROLES:
        results = [q["plans"][role] for q in all_cases]
        summary["E4"][role] = dict(automatic=sum(1-r["manual"] for r in results),
            moves=sum(r["moves"] for r in results),seconds=sum(r["seconds"] for r in results),
            added=sum(r["added"] for r in results),minMargin=min(r["minMarginMm"] for r in results))
    summary["exhaustiveSynthetic"] = sum(len(q["synthetic"]) for q in e1)
    summary["syntheticMaxError"] = max(abs(r[3]-r[4]) for q in e1 for r in q["synthetic"])
    files["p5_cell_pilot.json"] = ref.encoded(summary)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--compare",nargs=2,type=Path)
    mode.add_argument("--write",nargs=2,type=Path)
    args = parser.parse_args()
    data = verify(*(p.absolute() for p in (args.compare or args.write)))
    files = documents(*data)
    for name,raw in files.items():
        f = ROOT/"results"/name
        require(f.resolve()==f and len(raw)<=131072 and (not args.write or not f.exists()),"Keep previous "+name)
    for name,raw in files.items():
        f = ROOT/"results"/name
        if args.write:
            with f.open("xb") as stream:
                stream.write(raw)
        require(f.read_bytes()==raw,"Pilot report changed "+name)
    result = read_json(files["p5_cell_pilot.json"])
    print("pilot",len(files),"files, E1/E2 50 orders each with four rates, E4",result["E4"])


if __name__=="__main__":
    main()
