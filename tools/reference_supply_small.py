"""Enumerate every legal static sequence in 200 separate one-lane warehouses."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import statistics

import reference_supply as ref
from freeze_p1 import require

flow = ref.flow
grid = ref.model.grid
FIXTURE = ref.FIXTURE.with_name("supply_small.json")


def warehouse(i):
    n = 3+(i-1)%4
    count = 1+(i-1)%3
    seed = 20284300+2000+i
    heights = flow.orders.seeded_order(100,seed)
    times = flow.orders.seeded_order(n,seed+300)
    items = [(598,390,135+heights[j],3) for j in range(n)]
    spec = ref.f.cart.order(1,"normal",[10*x for x in times],800,items)
    data = dict(name="single",orders=[spec],robots=count,slotCount=len(grid.SLOTS),
                stops=[],recalls=[],labels=[],pallets=[],arm=[])
    decks = flow.choose_decks(tuple(items),1,tuple(range(1,n+1)))
    require(len(decks)==1 and len(decks[0])==n,"Single pallet expected")
    layout = decks[0]
    bodies = ref.model.bodies(layout,items)
    ref.model.stable(bodies)
    allowed = ref.model.orders(bodies)

    def execute(seq,method):
        plan = [layout[j] for j in seq]
        def make(name,valid):
            assert tuple(valid)==tuple(range(1,n+1))
            return [dict(palletId=name+"-P01",boxes=plan)]
        out = grid.simulate(dict(data,supply=method),planner=make)
        events = [row.split("|") for row in out["events"]]
        placed = [(int(r[1]),r[3],r[4]) for r in events if r[2]=="Place"]
        slots = [r[7].split("-")[0] for r in events if r[2]=="Shelve" and int(r[1])<800]
        require(len(set(slots))==n and len(placed)==n and all(r[1]=="A1" for r in placed),"Single lane or islands")
        return placed[-1][0]

    raw = [execute(p,"fixed") for p in allowed]
    chosen = [raw[0]]+[execute(allowed[0],method) for method in ref.model.METHODS[1:]]
    return dict(index=i,seed=seed,robots=count,order=spec,
                sequences=["".join(str(j+1) for j in p) for p in allowed],finish=raw,methods=chosen)


def fixture():
    return ref.power.grid.json_bytes(dict(schema="supply-small/1",cases=[warehouse(j) for j in (1,2,3,4)]))


def summary(rows):
    lines = []
    for k,method in enumerate(ref.model.METHODS):
        gaps = [v["methods"][k]-min(v["finish"]) for v in rows]
        lines.append(dict(method=method,mean=statistics.mean(gaps),median=statistics.median(gaps),
                          maximum=max(gaps),best=gaps.count(0),earlier=sum(d<0 for d in gaps)))
    return dict(warehouses=len(rows),sequences=sum(len(a["finish"]) for a in rows),gaps=lines)


def compare(path,logs):
    cases = {r["index"]:r for r in map(json.loads,path.read_bytes().splitlines())}
    require(set(cases)==set(range(1,201)),"Small case coverage")
    completed = []
    for p in logs:
        for a in map(json.loads,p.read_bytes().splitlines()):
            expected = cases.pop(a["index"])
            for field in ("sequences","finish","methods"):
                require(a[field]==expected[field],f"Small case {a['index']} at {field}")
            completed.append(expected)
    require(not cases,"Missing sequence result")
    return summary(completed)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    op = cli.add_mutually_exclusive_group()
    op.add_argument("--batch",type=Path)
    op.add_argument("--compare",type=Path,nargs="+")
    args = cli.parse_args()
    if args.batch:
        with args.batch.open("x",encoding="ascii",newline="\n") as file, ProcessPoolExecutor(6) as pool:
            for item in pool.map(warehouse,range(1,201)):
                print(json.dumps(item,separators=(",",":"),allow_nan=False),file=file)
        print("Enumerated 200 warehouses.")
    elif args.compare:
        print(json.dumps(compare(args.compare[0],args.compare[1:])))
    else:
        require(fixture()==FIXTURE.read_bytes(),"Small enumeration mismatch")
        print("Small enumeration controls matched.")


if __name__=="__main__":
    main()
