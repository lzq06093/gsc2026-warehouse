"""Matched fixed, one-way and two-way inputs and evidence."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import math

import reference_battery as power
import supply_model as model

f = power.base
flow = f.flow
FIXTURE = f.FIXTURE.with_name("supply.json")


def example(i,n,mode):
    sizes = [(598,390,150+j,3) for j in range(n)]
    o = f.cart.order(1,"official",list(range(10,10*n+1,10)),800,sizes)
    return dict(f.run(i,[o],[],power=(2,{}),supply=mode),supply=mode)


def random_case(i,mode):
    rng = iter(flow.orders.seeded_order(200,20284300+i))
    if i%4==0:
        number = 3*(i//4-1)+1
        energy = [4681+next(rng)*180 for _ in range(7)]
        return dict(f.random_case(number,power=(7,dict(start=energy)),supply=mode),supply=mode)
    n = 3+next(rng)%4
    count = 1+next(rng)%7
    dims = [(540+next(rng)%61,332+next(rng)%68,122+next(rng)%90,3) for _ in range(n)]
    onset = 0 if i%4==1 else 800
    group = [f.cart.order(1,"official",list(range(10,n*10+1,10)),onset,dims)]
    outage,closed,edits = [],[],[]
    if i%4==3:
        group.append(f.cart.order(2,"timed",[21,31,41],onset,[(280,190,145,20),(260,160,120,3),(265,155,130,3)]))
        outage = [f.fail("K1",onset+next(rng)%40,20+next(rng)%50)]
        closed = [f.close(onset+44,70,(6,6))]
        edits = [f.edit.change(onset+5,"due",3100,2)]
    energy = [4700+next(rng)*175 for _ in range(count)]
    return dict(f.run(i,group,outage,closed,edits,power=(count,dict(start=energy)),supply=mode),supply=mode)


def fixture():
    cases = [example(i,n,mode) for i,n in enumerate((3,4,5,6),1) for mode in model.METHODS]
    cases.extend(random_case(k,"twoway") for k in (1,3,4,8,12,16,208,220))
    return power.grid.json_bytes(dict(schema="supply/1",cases=cases))


def group(i):
    runs = [random_case(i,mode) for mode in model.METHODS]
    return dict(index=i,runs=runs)


def fair(rows,plans,risks):
    """A coordinate-sorted independent witness for all original decks."""
    import reference_erc as risk
    poses = []
    cost = 0
    n = 0
    for line in plans:
        _,pid,why,_,*members = line.split("|")
        if why!="plan":
            continue
        n += 1
        geom,probability = [],[]
        for member in sorted(members):
            key,x,y,z,r = member.split(",")
            poses.append(pid+","+member)
            l,w,h = rows[key][:3]
            if int(r):
                l,w = w,l
            geom.append((int(x),int(y),int(z),l,w,h))
            probability.append(risks[key])
        cost += sum(risk.contributions(risk.lifts(geom),probability))
    return dict(pallets=n,poses=sorted(poses),erc=float(cost))


def witness(groups,ranks,decks):
    shapes,risks = {},{}
    for j,(a,rank) in enumerate(zip(groups,ranks,strict=True),1):
        p,_ = flow.orders.recall(len(a),0.03,100000+rank)
        for k,(box,prob) in enumerate(zip(a,p,strict=True),1):
            name = f"O{j:02d}-{k:03d}"
            shapes[name] = box
            risks[name] = prob
    return fair(shapes,decks,risks)


def check_fair(actual,expected):
    flow.require(actual["pallets"]==expected["pallets"] and
                 sorted(flow.items(actual["poses"]))==expected["poses"],"Pallet poses differ")
    flow.require(math.isclose(actual["erc"],expected["erc"],abs_tol=1e-10,rel_tol=0),"ERC mismatch")


def check(actual,expected):
    if "battery" in actual["report"]:
        d = power.check(actual,expected)
    else:
        d = f.check(actual,expected)
    flow.require(flow.items(d.get("bargains",[]))==expected.get("bargains",[]),"Bargain mismatch")
    clocks = flow.items(d.get("bargainSeconds",[]))
    flow.require(len(clocks)==len(expected.get("bargains",[])) and all(x>=0 and math.isfinite(x) for x in clocks),
                 "Missing negotiation time")
    return d


def compare(path,outputs):
    refs = {r["index"]:r["runs"] for r in map(json.loads,path.read_bytes().splitlines())}
    flow.require(set(refs)==set(range(1,1001)),"Sample count")
    counts = Counter()
    for folder in outputs:
        with folder.open("rb") as f0:
            for obs in map(json.loads,f0):
                runs = refs.pop(obs["index"])
                d = []
                for raw,sample in zip(obs["data"],runs,strict=True):
                    a = check(raw,sample["reference"])
                    flow.require(a["faultChecks"]==f.conditions(a) and all(a["faultChecks"]),
                                 f"Supply replay failure {obs['index']}")
                    transcript = flow.items(a.get("bargains",[]))
                    counts.update(dict(events=len(a["events"]),jobs=len(a["jobs"]),bargains=len(transcript),
                                       offers=sum(int(x.split("|")[5]) for x in transcript),
                                       changes=sum("|supply|" in v for v in a["decks"])))
                    d.append(a)
                if not d[0]["requests"]:
                    flow.require(d[0]["fair"]==d[1]["fair"]==d[2]["fair"],"Changed packing or ERC")
                    groups = [o["boxes"] for o in runs[0]["orders"]]
                    expected = witness(groups,d[0]["plan"]["ranks"],d[0]["decks"])
                    check_fair(d[0]["fair"],expected)
                    counts["geometry"] += 1
    flow.require(not refs,"Missing history")
    print("Matched 1000 supply triplets",dict(counts))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group()
    action.add_argument("--batch",type=Path)
    action.add_argument("--compare",type=Path,nargs="+")
    args = cli.parse_args()
    if args.batch:
        with args.batch.open("x",encoding="ascii",newline="\n") as file, ProcessPoolExecutor(6) as pool:
            for item in pool.map(group,range(1,1001),chunksize=3):
                print(json.dumps(item,separators=(",",":"),allow_nan=False),file=file)
        print("Generated 1000 matched supply triplets.")
    elif args.compare:
        compare(args.compare[0],args.compare[1:])
    else:
        flow.require(fixture()==FIXTURE.read_bytes(),"Different supply controls.")
        print("Supply controls matched.")


if __name__=="__main__":
    main()
