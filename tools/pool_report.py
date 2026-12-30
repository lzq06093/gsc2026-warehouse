"""Keep the five E2 portfolios intact and publish separately verified tuning-only pool results."""
import argparse
from hashlib import sha256
import math
from pathlib import Path
from statistics import fmean,median

from freeze_p1 import read_json,require
import pallet_report as report
import reference_pools as ref

HOME = ref.ROOT/"results"
LIMITS = ("base","plus1","minus1","free")


def old_methods_match(legacy,observed):
    """The complete historical frontier, choices, raw ERC and individual fills must agree."""
    for old,entry in zip(legacy,observed,strict=True):
        require({k:v for k,v in entry.items() if k!="pools"}==old,"Original E2 trajectory or metric changed")


def fields(result,row):
    fill = [r[3] for r in result["fill"] if r[:2]==[row[0],row[3]]]
    require(len(fill)==row[4],"Missing fill record")
    return report.cell(row[3:]+fill)


def files(results,times,expanded):
    original = [k+"_"+limit for limit in LIMITS for k in ref.pallet.LABELS]
    added = [k+"_"+limit for limit in LIMITS for k in ref.NAMES]
    labels = ["baseFill","group",*original,"frontier"]
    if expanded:
        labels += [*added,"M1RSeconds","M1RBSeconds","firstTimed"]
    outputs = {}
    for index,rate in enumerate(ref.RATES):
        data = []
        for r,t in zip(results,times,strict=True):
            picks = [row for row in r["selection"] if row[0]==rate]
            require(len(picks)==20,"Five original methods at four limits")
            curve = "|".join(report.cell(row[1:]) for row in r["front"] if row[0]==rate)
            line = [t,r["density"],r["stratum"],*[fields(r,row) for row in picks],curve]
            if expanded:
                trial = r["pools"][index]
                require(trial["rate"]==rate and len(trial["choices"]["picks"])==8,"Missing pooled method")
                line += [fields(r,[rate,*q]) for q in trial["choices"]["picks"]]
                timing = trial["timing"]
                measured = {row[1]:row[3] for row in timing}
                line += [measured[5],measured[6],{5:"M1R",6:"M1RB"}[timing[0][1]]]
            require(len(line)==len(labels)+1,"Incorrect CSV width")
            data.append(line)
        marker = "pool_" if expanded else ""
        outputs[f"p5_e2_{marker}{rate:02d}_pilot.csv"] = report.csv_file(labels,data)
    return outputs


def observations(entries,rate):
    slot = ref.RATES.index(rate)
    cases = []
    for r in entries:
        raw = [q for q in r["raw"] if q[0]==rate]
        cases.append(dict(counts=[q[2] for q in raw],costs=[q[3] for q in raw],
                          choices=r["pools"][slot]["choices"]))
    return cases


def checks(entries):
    """Retain all sixteen cells. The historical gate is never recomputed here."""
    misses = 0
    comparisons = 0
    for rate in ref.RATES:
        cases = observations(entries,rate)
        for k,limit in enumerate(LIMITS):
            receipt = ref.effects(cases,k+1)
            for q in cases:
                base,prior,over = q["choices"]["basis"][k]
                current,other = q["choices"]["picks"][2*k:2*k+2]
                b1 = q["costs"][base-1]
                bound = b1 if over else min(b1,q["costs"][prior-1])
                require(abs(current[4]-bound)<=ref.EPS,"M1RB did not take the feasible minimum")
                require(max(current[3],other[3])<=current[7] and current[7]==other[7] and
                        (k==3 or current[7]==q["counts"][base-1]),"Effective capacity")
                misses += over
                comparisons += 1
            if rate==3:
                print("pilot",limit,receipt["pallets"],receipt["comparisons"])
                if limit=="plus1":
                    a,b = receipt["comparisons"][:2]
                    require(abs(a["mean"]+.134605609882)<=ref.EPS and abs(b["mean"]+.456982021200)<=ref.EPS
                            and (b["better"],b["tied"],b["worse"])==(44,6,0),"Tuning controls")
    require(comparisons==800,"Incomplete selection inventory")
    durations = {5:[],6:[]}
    for r in entries:
        for trial in r["pools"]:
            for _,family,_,secs in trial["timing"]:
                require(math.isfinite(secs) and secs>0,"Timing receipt")
                durations[family].append(secs)
    before,after = durations.values()
    require(len(before)==len(after)==200,"Timing coverage")
    print("pilot E2 matched",comparisons,"order-rate-limit rows, infeasible legacy M1R",misses)
    print("pilot seconds per order and rate, M1R / M1RB means",fmean(before),fmean(after),
          "medians",median(before),median(after),"paired increase",fmean(b-a for a,b in zip(before,after)))


def verify(folder):
    require(folder.resolve()==folder and folder.is_dir(),"Private tuning reference folder")
    source = ref.pallet.tuning()
    require(ref.pallet.local.sha(ref.pallet.manifest(source))==ref.pallet.TUNING_SHA,"Tuning only")
    counts = [len(source[k]) for k in range(1,51)]
    old,old_time,_ = report.archived("S12",counts)
    measured,times,meta = report.archived("S12",counts,pooled=True)
    old_methods_match(old,measured)
    for name,payload in files(measured,old_time,False).items():
        dest = HOME/name
        require(dest.resolve()==dest and dest.read_bytes()==payload,"Original five-method CSV changed")
    digest = sha256()
    for rank,trial in enumerate(measured,1):
        path = folder/f"p{rank:02d}.json"
        require(path.resolve()==path and path.is_file(),"Missing independent calculation")
        raw = path.read_bytes()
        digest.update(len(raw).to_bytes(8,"big")+raw)
        expected = read_json(raw)
        require(expected["label"]=="pilot" and set(expected)=={"label","rank","baseline","choices"},"Pilot fields")
        ref.observe(trial,rank,counts[rank-1],expected)
    print("pilot E2",meta["stamp"],"tuning orders",len(measured),"Python controls SHA-256",digest.hexdigest())
    checks(measured)
    return files(measured,times,True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write",type=Path)
    mode.add_argument("--compare",type=Path)
    args = cli.parse_args()
    outputs = verify((args.write or args.compare).absolute())
    for name,payload in outputs.items():
        dest = HOME/name
        require(0<len(payload)<=131072 and dest==dest.resolve() and (not args.write or not dest.exists()),
                "Retain all existing pilot files")
    for name,payload in outputs.items():
        dest = HOME/name
        if args.write:
            with dest.open("xb") as f:
                require(f.write(payload)==len(payload),"Incomplete pooled CSV")
        require(dest.read_bytes()==payload,"Pooled pilot differs "+name)
        print(name,sha256(payload).hexdigest())


if __name__=="__main__":
    main()
