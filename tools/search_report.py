"""Private S19 validation. Explicitly compare all trial proposals against Python."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from statistics import fmean
from zipfile import ZipFile

import audit_pack_search as audit
import compare_platforms as media
from freeze_p1 import require
import package_t1 as pkg
import reference_pack_search as ref
from reference_pallet import TUNING_SHA

JOBS = [f"o{k:03d}" for k in range(1,51)]
INPUT = pkg.ROOT/"out"/"pilot_tuning.json"


def tuning(group="tuning", *, destination=None):
    """Read only the authenticated 50-row projection. No order-source fallback."""
    require(group=="tuning","Group contents locked")
    require(INPUT.resolve()==INPUT and INPUT.is_file() and INPUT.stat().st_size==52471,
            "Expected the original pilot_tuning.json under out")
    data=INPUT.read_bytes()
    require(sha256(data).hexdigest()==TUNING_SHA,"Pilot input changed")
    source=media.read_json(data)
    require(source["label"]=="pilot" and source["group"]=="tuning" and
            [r["rank"] for r in source["orders"]]==list(range(1,51)),"Pilot roster")
    if destination is not None:
        folder=destination/"out"
        require(folder.resolve()==folder,"Redirected search destination")
        folder.mkdir(exist_ok=True)
        with (folder/"pilot_tuning.json").open("xb") as stream:
            stream.write(data)
    return [r["boxes"] for r in source["orders"]]


def validate(summary,version,orders):
    media.validate_summary(summary,roster=JOBS)
    require(version==summary["codeVersion"] and summary["stage"]=="S19" and
            summary["computeVersion"]==pkg.stage_versions()["S19"] and len(orders)==50,
            "Wrong S19 release, stage or pilot")
    for rank,(p,boxes) in enumerate(zip(summary["probes"],orders,strict=True),1):
        d=p["details"]
        require(set(d)=={"label","group","rank","recallRate","runs"} and type(d["rank"]) is int
                and d["rank"]==rank and d["recallRate"]==.03 and d["label"]=="pilot"
                and d["group"]=="tuning","Wrong tuning checkpoint")
        try:
            audit.inspect(boxes,rank,d["runs"],100,p["seconds"])
        except ValueError as ex:
            raise ValueError(f"S19 rank {rank}: {ex}") from ex


def compare_walk(got,want):
    """Keep all proposal and plan data exact except for independently computed costs."""
    maximum=0.
    for i,(a,b) in enumerate(zip(got["trace"],want["trace"],strict=True),1):
        for field,x,y in (("acceptance",a[0],b[0]),("pallets",a[1],b[1]),
                          ("lambda",a[3],b[3]),("sequence",a[4:],b[4:])):
            require(x==y,f"Trial {i} {field}")
        delta=abs(a[2]-b[2])
        require(delta<=ref.EPS,f"Trial {i} ERC")
        maximum=max(maximum,delta)

    def compare(a,b,name):
        nonlocal maximum
        if isinstance(b,dict):
            require(type(a) is dict and set(a)==set(b),name+" fields")
            for k in b:
                compare(a[k],b[k],name+"."+k)
        elif name.endswith((".erc",".startErc",".searchBest")):
            require(audit.number(a) and abs(a-b)<=ref.EPS,name+" cost")
            maximum=max(maximum,abs(a-b))
        else:
            require(a==b,name+" mismatch")

    compare({k:v for k,v in got.items() if k not in ("trace","answers")},
            {k:v for k,v in want.items() if k not in ("trace","answers")},"walk")
    for a,b in zip(got["answers"],want["answers"],strict=True):
        compare(a,b,"readout"+str(b["trials"]))
    return maximum


def check_one(job):
    boxes,rank,steps,measured=job
    observed=audit.inspect(boxes,rank,measured,steps)
    reference=ref.predict(boxes,rank,steps)
    gaps=[]
    for run,expected in zip(observed,reference,strict=True):
        try:
            gaps.append(compare_walk(run,expected))
        except ValueError as ex:
            raise ValueError(f"Rank {rank} extra {expected['extra']} {expected['method']}: {ex}") from ex
    return max(gaps),sum(len(run["trace"]) for run in observed)


def compare_jobs(jobs,count,trials):
    seen=total=0
    peak=0.
    with ProcessPoolExecutor(max_workers=8) as pool:
        for diff,size in pool.map(check_one,jobs,chunksize=1):
            peak=max(peak,diff)
            total+=size
            seen+=1
    require((seen,total)==(count,trials),"Incomplete trial coverage")
    print(f"Compared {count} orders, {total} proposals, {4*count} fallbacks. Maximum ERC difference {peak:.12g}.")
    return peak


def synthetic(paths):
    def jobs():
        next_index=1
        for path in paths:
            with path.open("rb") as f:
                for line in f:
                    d=media.read_json(line)
                    item=ref.synthetic(next_index)
                    require(set(d)=={"index","rank","label","runs"} and d["label"]=="synthetic"
                            and type(d["index"]) is int and type(d["rank"]) is int and
                            d["index"]==next_index and d["rank"]==item["rank"],"Synthetic roster or order")
                    next_index+=1
                    yield item["boxes"],d["rank"],20,d["runs"]
    return compare_jobs(jobs(),1000,80000)


def totals(summary):
    print("pilot, 50 original tuning orders, synthetic recall probability 3 percent")
    print("extra method trials mean_erc pallets mean_wall_s accepted over_limit search_wins fallback_strict_ranks")
    for extra in (0,1):
        samples={}
        for method in ref.METHODS:
            walks=[run for p in summary["probes"] for run in p["details"]["runs"]
                   if run["extra"]==extra and run["method"]==method]
            require(len(walks)==50,"Missing pilot observations")
            baseline=[r["fallback"] for r in walks]
            print(extra,{"M1RS":"M1RB2","B1B2S":"B1B2"}[method],0,
                  f"{fmean(x['erc'] for x in baseline):.12f}",sum(x["pallets"] for x in baseline))
            for pos,t in enumerate((30,100)):
                rows=[r["answers"][pos] for r in walks]
                values=[r["selected"]["erc"] for r in rows]
                samples[method,t]=values
                rescued=[str(i) for i,r in enumerate(rows,1) if r["searchBest"]-r["selected"]["erc"]>ref.EPS]
                print(extra,method,t,f"{fmean(values):.12f}",sum(a["selected"]["pallets"] for a in rows),
                      f"{fmean(a['seconds'] for a in rows):.6f}",sum(a["accepted"] for a in rows),
                      sum(a["overLimit"] for a in rows),sum(a["selected"]["found"]>0 for a in rows),
                      ",".join(rescued) or "-")
        for t in (30,100):
            delta=[x-y for x,y in zip(samples["M1RS",t],samples["B1B2S",t],strict=True)]
            print(extra,"M1RS-B1B2S",t,f"{fmean(delta):.12f}","better/tied/worse",
                  sum(x < -ref.EPS for x in delta),sum(abs(x)<=ref.EPS for x in delta),sum(x>ref.EPS for x in delta))


def compare_pilot(bundle):
    raw=media.safe_bytes(bundle)
    summary,proof,_=media.envelope(raw,roster=JOBS)
    require(proof.get("s19_complete") is True and proof["official"] is False and
            proof["inputPlacement"]=="tuning-only" and proof["matlab_exit"]==0
            and proof["inputSha256Before"]==proof["inputSha256After"]==TUNING_SHA,
            "Pilot input or completion receipt")
    source=media.safe_bytes(pkg.ROOT/"dist"/("p1_code_"+proof["codeVersion"]+".zip"))
    require(sha256(source).hexdigest()==proof["codeZipSha256"],"Wrong associated code ZIP")
    with ZipFile(BytesIO(source)) as z:
        spec=media.read_json(z.read("stage_versions.json"))
        require(spec["framework"]==pkg.load_manifest()["framework"] and
                spec["stages"]["S19"]==pkg.load_manifest()["stages"]["S19"] and
                pkg.computed_versions(spec,reader=z.read)["stages"]["S19"]["computeVersion"]==proof["computeVersion"]
                and pkg.stage_digest(spec["framework"]["files"],reader=z.read)==spec["framework"]["sha256"],
                "Solver archive or framework mismatch")
    orders=tuning()
    validate(summary,proof["codeVersion"],orders)
    jobs=((boxes,rank,100,p["details"]["runs"]) for rank,(boxes,p) in
          enumerate(zip(orders,summary["probes"],strict=True),1))
    compare_jobs(jobs,50,20000)
    totals(summary)
    print("S19 result SHA-256",sha256(raw).hexdigest())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--compare",type=Path,help="Local S19 result bundle")
    mode.add_argument("--synthetic",nargs="+",type=Path,help="Ordered MATLAB synthetic JSONL files")
    args=parser.parse_args()
    if args.synthetic:
        synthetic(args.synthetic)
    else:
        compare_pilot(args.compare)


if __name__=="__main__":
    main()
