"""Independent mixed express-cart scenarios and evidence comparison."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path

import express_route as road
import reference_priority as ranking

flow = ranking.flow
FIXTURE = flow.FIXTURE.with_name("express_cart.json")
SMALL = (300,200,150,3)
BULK = (655,475,420,20)


def order(j, kind, times, known=0, dims=None, due=5400):
    items = dims or [SMALL]*len(times)
    return dict(orderId=f"O{j:02d}", knownS=known, dueS=due,
                boxes=[[*a,t] for a,t in zip(items,times,strict=True)], **{"class":kind})


def run(i, schedule, recalls=(), stops=(), labels=()):
    source, ids = {}, []
    for j,o in enumerate(schedule,1):
        source[j] = tuple(tuple(b[:4]) for b in o["boxes"])
        ids.extend(f"O{j:02d}-{k+1:03d}" for k in range(len(o["boxes"])))
    data = dict(orders=schedule,name="cart",robots=len(road.grid.HOMES),slotCount=len(road.grid.SLOTS),
                stops=list(stops),labels=list(labels),recalls=[],arm=[],pallets=[])
    choices = [[2,2,j,t,t+1,t,1,1] for j,t in recalls]
    plan = dict(series="rehearsal",index=3,knownS=0,stock=False,ranks=list(source),
                removed=[],seed=20283900+i,desired=["inbound"]*len(choices))
    ref = flow.build(source,3,"rehearsal",zone=ranking.heavy.Zone,priority=ranking.policies(schedule),
                     cart=road.Carrier,prepared=(data,plan),fixed=choices)
    return dict(index=i,orders=schedule,reference=ref)


def controls():
    rush = order(1,"urgent",[10,20,30])
    big = order(1,"urgent",[10,20,30,40,50,60,70,80],dims=[BULK]*8)
    normal = order(2,"normal",[12,15,25])
    return [run(1,[rush]),run(2,[big,normal]),run(3,[rush,normal],[(3,12)]),
            run(4,[rush,normal],[(1,90)]),run(5,[order(1,"urgent",[10,20,30],50),normal]),
            run(6,[rush,order(2,"urgent",[35,55,70],due=3600)]),
            run(7,[order(1,"urgent",[40])],[(1,10)]),
            run(8,[order(1,"normal",[1,2,3])]),random_case(71),
            run(10,[rush,order(2,"urgent",[230,245,260],known=120)]),
            run(11,[rush,normal],[(1,21)]),run(12,[rush,normal],[(3,34)]),random_case(151),
            run(14,[rush],labels=[["O01-001","mismatch"]])]


def random_case(i):
    v = iter(flow.orders.seeded_order(180,20283900+i))
    def boxes(n):
        return [(210+next(v)%95,155+next(v)%60,120+next(v)%70,20 if next(v)%5==0 else 3)
                for _ in range(n)]
    first = 12+next(v)%50
    n = 8 if i%6==0 else 2+next(v)%3
    times = [first+8*k for k in range(n)]
    notice = (0,first+2,times[-1]+50,first+1,0)[i%5]
    sizes = [BULK]*n if n==8 else boxes(n)
    urgent = order(1,"urgent",times,notice,sizes,1800)
    n2 = 2+next(v)%4
    second = order(2,"urgent" if i%8==0 else "normal",[2+12*j for j in range(n2)],0,boxes(n2),3600)
    third = order(3,("official","normal","timed")[i%3],[7,21],0,boxes(2),1800)
    stops = [] if i%4==0 else [[1+next(v)%len(road.grid.HOMES),14+next(v)%100,30+next(v)]]
    recalls = []
    if i%5==0 or i%5==4:
        recalls = [(n,first-1)] if i%2 else [(1,first+24)]
    elif i%3==0:
        recalls = [(n+1,10)]
    return run(i,[urgent,second,third],recalls,stops)


def check(raw,expected):
    d = dict(raw,report=dict(raw["report"]))
    if "expressCart" in d["report"]:
        record = dict(d["report"]["expressCart"])
        for name in ("moves","cycles","claims"):
            record[name] = flow.items(record[name])
        d["report"]["expressCart"] = record
    if "priority" in d["report"]:
        d["report"]["priority"]["levels"] = flow.items(d["report"]["priority"]["levels"])
    for key in ("ids","arrivals","states","where","rejected","jobs","decks","events"):
        d[key] = flow.items(d[key])
    return ranking.check(d,expected,fixed=True)


def fixture():
    return road.grid.json_bytes(dict(schema="express-cart/1",cases=controls()))


def approved():
    """Keep every historical input and all unaffected observations byte-for-byte."""
    old = FIXTURE.read_bytes()
    flow.require(hashlib.sha256(old).hexdigest()=="e5eb0546f8459be1c4d0f3a155236cfc04077ed4c1a43dab3211358dd0af7b08",
                 "Changed legacy cart fixture")
    rows = json.loads(old)
    replacement = json.loads(FIXTURE.with_name("cart_scan.json").read_bytes())["cases"][13]
    previous = rows["cases"][13]
    flow.require(replacement["orders"]==previous["orders"] and replacement["index"]==previous["index"]==14,
                 "Changed cart input")
    for key in ("events", "jobs", "tracks", "decks", "report"):
        previous["reference"][key] = replacement["reference"][key]
    return road.grid.json_bytes(rows)


def compare(file,logs):
    rows = {r["index"]:r["reference"] for r in map(json.loads,file.read_bytes().splitlines())}
    flow.require(set(rows)==set(range(1,1001)),"Cart sample count")
    counts = dict.fromkeys(("events","jobs","calls","requests","cycles","moves","retries","forced","collected"),0)
    for path in logs:
        with path.open("rb") as f:
            for item in map(json.loads,f):
                d = check(item["data"],rows.pop(item["index"]))
                flow.require(all(d["conditions"]),f"Cart check {item['index']}")
                values = dict(d,**d["report"]["expressCart"])
                for key in counts:
                    x = values[key]
                    counts[key] += len(x) if isinstance(x,list) else x
    flow.require(not rows,"Missing results")
    print("Matched 1000 express histories",counts)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group()
    action.add_argument("--batch",type=Path)
    action.add_argument("--compare",type=Path,nargs="+")
    args = cli.parse_args()
    if args.batch:
        with args.batch.open("x",encoding="ascii",newline="\n") as f, ProcessPoolExecutor(6) as pool:
            for item in pool.map(random_case,range(1,1001),chunksize=4):
                print(json.dumps(item,separators=(",",":"),allow_nan=False),file=f)
        print("Generated 1000 cart histories.")
    elif args.compare:
        compare(args.compare[0],args.compare[1:])
    else:
        flow.require(fixture()==approved(),"Cart control mismatch")
        print("Express controls matched. Loaded and empty minima and corner radius",road.coverage())


if __name__=="__main__":
    main()
