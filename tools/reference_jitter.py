"""Reproducible synthetic controls for physical handling and pilot treatments."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import flow_pilot_audit as audit
import reference_flow_experiments as ref
from freeze_p1 import require

FIXTURE = ref.FIXTURE.with_name("jitter.json")


def controls(i):
    seed = 2027473000+i
    picks = iter(ref.draw(2048,seed))
    parameters = ref.recipe("S14",5)
    parameters[9] = seed
    policy = ref.METHODS[(i-1)%3]
    if i<=500:
        parameters[3:7] = [3+next(picks)%5,1+next(picks)%16,2+next(picks)%4,int(i%4==0)]
    else:
        parameters = ref.recipe("S15",(i-501)%28+1) if i<=780 else ref.recipe("S16",1)
        parameters[9] = seed
        policy = "fixed"
    source = {}
    for j in range(1,6):
        if i>780:
            n = 5+next(picks)%2
        elif i>500 and parameters[7]==1:
            n = 10
        else:
            n = 1+next(picks)%(6 if j==1 else 3)
        source[j] = tuple((520+next(picks)%78,350+next(picks)%49,100+next(picks)%85,
                           2+next(picks)%5) for _ in range(n))
    return source,parameters,policy


def example(i):
    source,parameters,method = controls(i)
    baseline = ref.simulate(source,parameters,method)
    targets = []
    position = 0
    scenario = None
    if i>780 and baseline["status"]=="ok":
        targets = ref.select_boxes(baseline,parameters[-1])
        position = 1+(i-781)%21
        if targets[position-1][2]:
            scenario = ref.simulate(source,parameters,method,targets[position-1])
    cargo = [[j,*b] for j in source for b in source[j]]
    return dict(index=i,control=parameters,method=method,cargo=cargo,position=position,
                baseline=baseline,targets=targets,scenario=scenario)


def fixture():
    # Include an ordinary case and a packed bridge to exercise both limiting factors.
    return ref.pallet.encoded(dict(label="pilot",cases=[example(i) for i in (1,3,781)]))


def export(destination,count):
    require(0<count<=1000 and destination.resolve()==destination,"Synthetic count or path")
    destination.mkdir(exist_ok=False,parents=True)
    with (destination/"inputs.jsonl").open("xb") as inputs,(destination/"expected.jsonl").open("xb") as refs:
        with ProcessPoolExecutor(max_workers=8) as pool:
            for i,row in enumerate(pool.map(example,range(1,count+1),chunksize=3),1):
                inputs.write(ref.pallet.encoded({k:row[k] for k in ("index","control","method","cargo","position")}))
                refs.write(ref.pallet.encoded(row))
                if not i%100:
                    print(i,flush=True)


def match(data,x,seen):
    i = x["index"]
    require(data["index"]==i and not data.get("error"),"Execution "+str(i))
    source,v,method = controls(i)
    require(v==x["control"] and method==x["method"],"Design")
    pairs = [(x["baseline"],data["plain"],data["primary"])]
    if i>780:
        require(data["targets"]==x["targets"],"Location or common ID differs")
        if x["scenario"]:
            pairs.append((x["scenario"],data["recall"],data["secondary"]))
            seen["location "+str(x["targets"][x["position"]-1][1])] += 1
        else:
            require("recall" not in data,"Invented request")
            seen["unavailable"]+=1
    for pos,(control,trace,row) in enumerate(pairs):
        require(control["status"]==row["status"],"Run outcome")
        if row["status"]!="ok":
            require(row["status"]=="stalled","Program error")
            seen["stalled"]+=1
            continue
        audit.normalize(trace)
        audit.independent(trace,control)
        if pos:
            audit.observe_target(trace,x["targets"][x["position"]-1])
        audit.check_metrics(row["metrics"],audit.measures(trace,source,v),row["seconds"])
        seen.update(events=len(trace["events"]),jobs=len(trace["jobs"]),services=len(trace["delay"]),
                    lateActions=sum(row[6]>0 for row in trace["delay"]),matched=1)
    if i<=500:
        seen["jitter and feedLimit"]+=1
    elif i<=780:
        seen["stress"]+=1
    else:
        seen["seven windows"]+=1


def compare(reference,files,count=1000):
    cases = [json.loads(line) for line in (reference/"expected.jsonl").read_bytes().splitlines()]
    require(len(cases)==count,"Control set length")
    seen,errors = Counter(),[]
    for file in files:
        with file.open("rb") as reader:
            for line in reader:
                data = json.loads(line)
                k = data["index"]
                require(1<=k<=count and cases[k-1],"Repeated or invalid control")
                try:
                    match(data,cases[k-1],seen)
                except Exception as ex:
                    errors.append((k,str(ex)[:90]))
                cases[k-1] = None
    print("Synthetic controls",dict(seen),"mismatches",len(errors),errors[:15])
    require(not any(cases) and not errors,"Incomplete or incorrect handling comparison")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--export",type=Path)
    group.add_argument("--compare",nargs="+",type=Path)
    args = cli.parse_args()
    if args.export:
        export(args.export.absolute(),1000)
    elif args.compare:
        compare(args.compare[0],args.compare[1:])
    else:
        require(fixture()==FIXTURE.read_bytes(),"Different synthetic vehicle controls")
        print("Physical feed prefix, timed pickup and drop and common-carton controls matched.")


if __name__=="__main__":
    main()
