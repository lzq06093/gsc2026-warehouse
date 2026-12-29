"""Replay the private capacity receipts. Publish only pilot setting means and a plot locally."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
from pathlib import Path
from statistics import mean

import capacity_audit as audit
import flow_pilot_report as prior
from freeze_p1 import read_json, require
import reference_capacity as ref
from capacity_plot import render

ROOT = ref.ROOT
REGISTER = ROOT/"out"/"capacity-v57.json"
TARGETS = [ROOT/"results"/("capacity_pilot."+ext) for ext in ("csv","svg")]
PANEL = [(k,*s) for k in range(1,11) for s in ref.SETTINGS]
FACTORS = (("fleet",1,3,7),("feeds",2,2,6),("rack",3,60,30))


def roster(folders,n):
    found = {}
    for folder in folders:
        path = ref.local_path(folder)
        for file in sorted(path.iterdir()):
            require(file.resolve()==file and file.is_file() and file.suffix==".json"
                    and len(file.stem)==4 and file.stem.isdigit(),"Trial file")
            i = int(file.stem)
            require(i not in found,"Duplicate trial")
            found[i] = file
    require(set(found)==set(range(1,n+1)),"Incomplete trial panel")
    return found


def archived(source):
    sizes = [len(source[k]) for k in range(1,51)]
    _,summary,folder,digest = prior.archived("S16",sizes)
    require(digest=="62ad5bc4df3bf1e5d25c1d42fa961f4628dc07fcc85efe911c2e8be9495663f2","S16 anchor")
    return {i:prior.audit.normalize(prior.load_receipt(folder,p["details"]["runs"][0]["traceSha"]))
            for i,p in enumerate(summary["probes"],1)}


def replay(group,observed,oracle,manifest=None):
    n = ref.SIZES[group]
    require(bool(manifest)==(group=="tuning"),"Tuning selection")
    data = ref.tuning(manifest) if manifest else {}
    anchor = archived(data) if manifest else {}
    cases = roster(observed,n)
    expected = roster([oracle],n)
    digest = sha256()
    history = {}
    matched = {}
    totals = Counter()
    for i in range(1,n+1):
        left = cases[i].read_bytes()
        right = expected[i].read_bytes()
        digest.update(sha256(left).digest()+sha256(right).digest())
        seen = read_json(left)
        want = read_json(right)
        source = data if manifest else ref.synthetic(i)
        key,values,layout = audit.check(group,i,source,seen,want)
        g = key[0]
        if group=="tuning":
            require(key==PANEL[i-1] and key not in history,"Treatment identity")
            if values is not None:
                require(matched.setdefault(g,layout)==layout,"Unequal packing or arrivals")
            if key[1:]==(7,6,42):
                for field in ("events","jobs","tracks","decks","arrivals","ids","inputSha","report"):
                    require(seen["trace"][field]==anchor[g][field],"Historical baseline "+field)
                totals["anchors"] += 1
        history[key if manifest else i] = values
        totals["trials"] += 1
        if values is None:
            totals["stalled"] += 1
        else:
            totals.update(events=values[11],jobs=values[10],rackOperations=values[7],held=values[13])
        if i%250==0:
            print("pilot replay",group,i,flush=True)
    print("pilot",group,dict(totals),"paired trace digest",digest.hexdigest())
    return history,digest.hexdigest()


def complete(values):
    return None if not values or None in values else mean(values)


def contrasts(history):
    require(set(history)==set(PANEL),"Full design required")
    stats = {}
    for label,axis,low,high in FACTORS:
        differences = []
        for key,x in history.items():
            if key[axis]!=low:
                continue
            target = list(key)
            target[axis] = high
            y = history[tuple(target)]
            differences.append(None if x is None or y is None else
                               tuple(a-b for a,b in zip(x,y,strict=True)))
        if None in differences:
            stats[label] = None
        else:
            values = [x[0] for x in differences]
            stats[label] = dict(pairs=len(values),end=mean(values),seal=mean(x[2] for x in differences),
                                late=mean(x[3] for x in differences),gain=sum(t>0 for t in values),
                                same=values.count(0),loss=sum(t<0 for t in values),low=min(values),high=max(values))
    return stats


def aggregates(history):
    require(set(history)==set(PANEL),"Full design required")
    result = {}
    for k in ref.SETTINGS:
        block = [history[g,*k] for g in range(1,11)]
        refrow = [history[g,7,6,42] for g in range(1,11)]
        good = sum(row is not None for row in block)
        averages = [complete([None if v is None else v[j] for v in block]) for j in range(len(ref.FIELDS))]
        deltas = [complete([None if a is None or b is None else a[j]-b[j]
                            for a,b in zip(block,refrow,strict=True)]) for j in (0,2)]
        result[k] = (good,*averages,*deltas)
    return result


def artifacts(history):
    table = aggregates(history)
    effects = contrasts(history)
    sink = io.StringIO()
    writer = csv.writer(sink,lineterminator="\n")
    writer.writerow(["label","vehicles","feedsPerLane","rackS","scheduled","ok","stalled",
        *("mean_"+f for f in ref.FIELDS),"meanEndMinusReferenceS","meanSealMinusReferenceS"])
    for setting,(good,*values) in table.items():
        writer.writerow(["pilot",*setting,10,good,10-good,*("NA" if v is None else f"{v:.1f}" for v in values)])
    return sink.getvalue().encode("ascii"),render(table,effects)


def relative(p):
    return ref.local_path(p).relative_to(ROOT).as_posix()


def publish(observed,oracle,manifest):
    info = dict(label="pilot",observed=list(map(relative,observed)),oracle=relative(oracle),manifest=relative(manifest))
    require(all(p.parent.resolve()==p.parent and not p.exists() and not p.is_symlink()
                for p in [REGISTER,*TARGETS]),"New destinations required")
    data,info["digest"] = replay("tuning",observed,oracle,manifest)
    payload = artifacts(data)
    for p,b in zip(TARGETS,payload,strict=True):
        with p.open("xb") as f:
            f.write(b)
    with REGISTER.open("xb") as f:
        f.write(ref.ref.pallet.encoded(info))
    return contrasts(data)


def compare():
    info = read_json(ref.local_path(REGISTER).read_bytes())
    require(info["label"]=="pilot","Pilot commitment")
    data,digest = replay("tuning",[ROOT/p for p in info["observed"]],ROOT/info["oracle"],ROOT/info["manifest"])
    require(digest==info["digest"],"Receipt bytes changed")
    for p,b in zip(TARGETS,artifacts(data),strict=True):
        require(p.resolve()==p and p.read_bytes()==b,"Changed pilot "+p.suffix)
        print("pilot",p.name,len(b),sha256(b).hexdigest())
    return contrasts(data)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group(required=True)
    for name in ("synthetic","write","compare"):
        action.add_argument("--"+name,action="store_true")
    cli.add_argument("--observed",nargs="+",type=Path)
    cli.add_argument("--oracle",type=Path)
    cli.add_argument("--manifest",type=Path)
    args = cli.parse_args()
    if args.compare:
        require(not (args.observed or args.oracle or args.manifest),"Use the recorded paths")
        stats = compare()
    else:
        require(args.observed and args.oracle and bool(args.manifest)==args.write,"Check replay inputs")
        if args.synthetic:
            replay("synthetic",args.observed,args.oracle)
            return
        stats = publish(args.observed,args.oracle,args.manifest)
    for name,item in stats.items():
        print("pilot",name,item)


if __name__=="__main__":
    main()
