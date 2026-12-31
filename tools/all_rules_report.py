"""One-time E2 pilot export and strict readback of all seven existing and two additional choices."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from statistics import fmean,median

from freeze_p1 import require,read_json
import audit_all_rules as audit
import reference_all_rules as ref
import pool_report as historical
import pallet_report as archives

PRIOR_SHA = "d2f4807819658ac9224938ebf53dbbe096a0aaa50500cb4faa94b5502ae66eee"
CYCLES = {5:"M1R",6:"M1RB",8:"M1RB2"}
CLOCKS = ("M1RSeconds","M1RBSeconds","firstTimed")
NEW = [f"{role}_{cap}" for cap in ref.prior.CAPS for role in ref.NAMES]


def canonical(x):
    return json.dumps(x,sort_keys=True,allow_nan=False,separators=(",",":"))


def compatible(prior,current):
    """Clocks are measured again. All common plan, pick and physical fill records are immutable."""
    require(canonical({k:v for k,v in prior.items() if k!="pools"})==
            canonical({k:v for k,v in current.items() if k!="pools"}),"Earlier E2 records changed")
    for a,b in zip(prior["pools"],current["pools"],strict=True):
        require(a["rate"]==b["rate"] and canonical(a["choices"])==canonical(b["choices"]),
                "Earlier nine-plan selection changed")
        for method in (5,6):
            require(canonical([x for x in a["runs"] if x[0]==method])==
                    canonical([x for x in b["runs"] if x[0]==method]),"Earlier timed plan changed")


def files(old,times,current):
    outputs = {}
    for pos,rate in enumerate(ref.prior.RATES):
        name = f"p5_e2_pool_{rate:02d}_pilot.csv"
        source = csv.DictReader(io.StringIO(old[name].decode("ascii")),strict=True)
        require(tuple(source.fieldnames[-3:])==CLOCKS,"Prior E2 clock fields")
        fixed = source.fieldnames[3:-3]
        rows = []
        for rank,(row,elapsed,trial) in enumerate(zip(source,times,current,strict=True),1):
            event = trial["pools"][pos]
            require(row["label"]=="pilot" and int(row["tuningRank"])==rank and event["rate"]==rate,
                    "Order or rate changed")
            seconds = {group:dt for _,group,_,dt in event["timing"]}
            order = [CYCLES[item[1]] for item in event["timing"]]
            fields = [historical.fields(trial,[rate,*r]) for r in event["additional"]["picks"]]
            rows.append([elapsed,*[row[k] for k in fixed],seconds[5],seconds[6],order[0],
                         *fields,seconds[8],order[1],order[2]])
        header = [*fixed,*CLOCKS,*NEW,"M1RB2Seconds","secondTimed","thirdTimed"]
        outputs[f"p5_e2_all_{rate:02d}_pilot.csv"] = archives.csv_file(header,rows)
    return outputs


def observations(measured,rate):
    events = historical.observations(measured,rate)
    slot = ref.prior.RATES.index(rate)
    for x,trial in zip(events,measured,strict=True):
        x["additional"] = trial["pools"][slot]["additional"]
    return events


def check_measurements(results):
    require(len(results)==50,"Tuning orders")
    series = {k:[] for k in CYCLES}
    first = Counter()
    for z in results:
        for t in z["pools"]:
            first[t["timing"][0][1]] += 1
            for _,role,_,value in t["timing"]:
                series[role].append(value)
    require(first=={5:67,6:67,8:66} and all(len(a)==200 for a in series.values()),"Three-clock rotation")
    summaries = {}
    for pct in ref.prior.RATES:
        items = observations(results,pct)
        group = {name:ref.population(items,k) for k,name in enumerate(ref.prior.CAPS,1)}
        if pct==3:
            require(group==ref.controls(items,"tuning"),"Tuning readback")
        summaries[pct] = group
    return summaries,series,first


def verify(folder):
    require(folder.resolve()==folder and folder.is_dir(),"Private E2 tuning witnesses required")
    items = ref.pallet.tuning()
    require(ref.pallet.local.sha(ref.pallet.manifest(items))==ref.pallet.TUNING_SHA,"Tuning only")
    counts = list(map(len,items.values()))
    earlier,clocks,source = archives.archived("S12",counts,pooled=True)
    require(source["bundle"]==PRIOR_SHA,"Unexpected v63 S12 receipt")
    old_files = historical.files(earlier,clocks,True)
    for name,data in old_files.items():
        prior = historical.HOME/name
        require(prior.resolve()==prior and prior.read_bytes()==data,"Earlier CSV differs")
    measured,times,meta = archives.archived("S12",counts,extended=True)
    digest = sha256()
    for k,(old,new) in enumerate(zip(earlier,measured,strict=True),1):
        path = folder/f"p{k:02d}.json"
        require(path.resolve()==path and path.is_file(),"Missing tuning prediction")
        raw = path.read_bytes()
        digest.update(len(raw).to_bytes(8,"big")+raw)
        q = read_json(raw)
        require(set(q)=={"rank","label","baseline","choices","additional"} and q["label"]=="pilot","Witness fields")
        try:
            compatible(old,new)
            audit.measured(new,k,counts[k-1],q)
        except ValueError as ex:
            raise ValueError(f"Tuning rank {k}: {ex}") from ex
    decisions,series,first = check_measurements(measured)
    print("pilot",meta["stamp"],"50 tuning orders, 800 matched conditions, 3400 original plans and",
          "5600 common selections unchanged. Witness SHA-256",digest.hexdigest())
    for cap,row in decisions[3].items():
        print("pilot 3 percent",cap,"pallets",row["pallets"],"sources",row["source"],
              "mean ERC difference and improved", {k:v[:2] for k,v in row.items() if k in ref.AGAINST})
    for role in CYCLES:
        values = series[role]
        print("pilot",CYCLES[role],"clock n",len(values),"first",first[role],"mean s",fmean(values),
              "median s",median(values))
    return files(old_files,times,measured)


def save(results,write):
    targets = {historical.HOME/k:v for k,v in results.items()}
    require(set(targets)=={historical.HOME/f"p5_e2_all_{r:02d}_pilot.csv" for r in ref.prior.RATES},"Output set")
    for path,raw in targets.items():
        require(0<len(raw)<=131072 and path==path.resolve() and (not write or not path.exists()),
                "Retain existing files")
    for path,raw in targets.items():
        if write:
            with path.open("xb") as handle:
                require(handle.write(raw)==len(raw),"Incomplete pilot table")
        require(path.is_file() and path.read_bytes()==raw,"E2 report differs "+path.name)
        print(path.name,sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write",type=Path)
    group.add_argument("--compare",type=Path)
    args = parser.parse_args()
    save(verify((args.write or args.compare).absolute()),bool(args.write))


if __name__=="__main__":
    main()
