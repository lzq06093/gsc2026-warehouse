"""Synthetic plant interruptions and full directed-floor blockage sweep."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path

import fault_model as faults
import reference_changes as edit

cart = edit.cart
flow = edit.flow
FIXTURE = flow.FIXTURE.with_name("faults.json")


def fail(unit,second,duration):
    return dict(unit=unit,startS=second,lengthS=duration)


def close(t,d,*cells):
    return dict(startS=t,lengthS=d,cells=[list(x) for x in cells])


def run(i,orders,failures,closures=(),edits=(),recalls=(),labels=(),vehicle=False,approach=None,stops=(),power=None,supply="fixed"):
    source = {j:tuple(tuple(b[:4]) for b in o["boxes"]) for j,o in enumerate(orders,1)}
    data = dict(orders=orders,name="fault",robots=len(faults.sim.HOMES),slotCount=len(faults.sim.SLOTS),
                stops=list(stops),labels=list(labels),recalls=[],arm=[],pallets=[],changes=edits,
                outages=failures,closures=closures,approach=approach)
    data["supply"] = supply
    battery = None
    if power:
        from battery_model import Batteries
        battery = Batteries
        data.update(robots=power[0],battery=power[1])
    choices = [[2,2,j,t,t+1,t,1,1] for j,t in recalls]
    plan = dict(series="rehearsal",index=3,knownS=0,stock=False,ranks=list(source),
                removed=[],seed=20283900+i,desired=["inbound"]*len(choices))
    ref = flow.build(source,3,"rehearsal",zone=cart.ranking.heavy.Zone,
                     priority=edit.Ranking if edits else edit.policies(orders),
                     cart=cart.road.Carrier if vehicle else None,prepared=(data,plan),fixed=choices,
                     edits=edit.Changes,fault=faults.Failures if failures or closures else None,battery=battery)
    outages = [dict(f,lengthS=-1 if f["lengthS"]==math.inf else f["lengthS"]) for f in failures]
    return dict(dict(robots=power[0],battery=power[1]) if power else {},index=i,orders=orders,edits=edits,vehicle=vehicle,outages=outages,
                closures=closures,approach=approach or [],reference=ref)


def sweep(n):
    target = sorted(faults.sim.CELLS)[n-1]
    unit,path = faults.approach(target)
    clock = len(path)-1
    return run(n,[cart.order(1,"official",[clock+3,clock+5]),cart.order(2,"normal",[clock+8])],
               [fail(f"R{unit}",clock,90)],approach=list(target))


def controls():
    def one(i,u,t,d,order=None,**opts):
        return run(i,[order or normal],[fail(u,t,d)],**opts)
    normal = cart.order(1,"official",[10,20,30])
    urgent = cart.order(1,"urgent",[10,20,30])
    stock = cart.order(1,"normal",[10,20,30],350)
    return [one(1,"R1",29,60),one(2,"R1",41,math.inf),one(3,"U1",15,600),
            one(4,"U1",15,601),one(5,"K1",65,math.inf,stock),one(6,"A1",145,601),
            one(7,"A1",145,600),one(8,"E1",81,75,urgent,vehicle=True),
            one(9,"E1",81,math.inf,urgent,vehicle=True),
            run(10,[normal],[fail("R7",33,70),fail("U1",38,599)],[close(32,78,(6,5))]),
            run(11,[normal],[],[close(25,100,(6,3)),close(60,100,(17,6))]),
            one(12,"A1",253,math.inf,normal,recalls=[(1,240)]),
            one(13,"U2",15,75,urgent,vehicle=True),one(14,"R1",35,601),
            run(15,[normal],[]),
            one(16,"E1",39,700,urgent,vehicle=True),
            one(17,"U2",39,631,urgent,vehicle=True),
            one(18,"A1",315,700,normal,recalls=[(1,240)]),
            one(19,"A1",315,35,normal,recalls=[(1,240)]),
            one(20,"A1",154,70),one(21,"R1",41,405),
            one(22,"R1",41,690,normal,recalls=[(1,44)]),
            random_case(126),random_case(127),random_case(1115),
            one(26,"R1",29,60,cart.order(1,"official",[10])),
            one(27,"A1",145,601,cart.order(1,"official",[10,20])),
            one(28,"K8",47,603,cart.order(1,"official",[10],0,[(300,200,150,20)])),
            run(29,[cart.order(1,"urgent",[10]),cart.order(2,"urgent",[800])],[fail("E1",35,700)],
                vehicle=True)]


def random_case(i,power=None,supply="fixed"):
    rng = iter(flow.orders.seeded_order(400,20284100+i))
    def boxes(n):
        return [(220+next(rng)%75,165+next(rng)%60,125+next(rng)%50,20 if next(rng)%6==0 else 3)
                for _ in range(n)]
    mode = i%12
    use = mode in (0,1,2,3)
    group = [cart.order(1,"urgent" if use else "official",[10,20,30],0,boxes(3),1800),
             cart.order(2,"timed",[6,18,24],0,boxes(3),3600)]
    lengths = [15,50,125,599,600,601,800,math.inf]
    duration = lengths[next(rng)%len(lengths)]
    units = ["E1","U1","R1","R7","K1","K2","A1","A2","U2","A3","K8","R2"]
    u = units[mode]
    if u in ("A3","K8","U2") and duration==math.inf:
        duration = 615
    times = {"E":35,"U":7,"R":28,"K":43,"A":85}
    at = times[u[0]]+next(rng)%({"E":110,"U":38,"R":84,"K":120,"A":155}[u[0]])
    outages = [fail(u,at,duration)]
    if i%4==0:
        outages.append(fail("R5",at,35+next(rng)%90))
    roads = [] if i%3==0 else [close(23+next(rng)%80,30+next(rng)%170,
                                    [(6,4),(6,6),(6,8),(11,3),(2,2),(2,13)][next(rng)%6])]
    edits = [edit.change(17,"drop",[2],2)] if i%5==0 else []
    if i%11==0:
        edits.append(edit.change(35,"due",2500,1))
    requests = [(3,57+next(rng)%150)] if i%3==1 else []
    labels = [["O02-003","mismatch"]] if i%7==0 else []
    stops = [[4,34,70]] if i%8==0 else []
    return run(i,group,outages,roads,edits,requests,labels,use,stops=stops,power=power,supply=supply)


def fixture():
    return cart.road.grid.json_bytes(dict(schema="fault/1",cases=controls()))


def check(raw,expected):
    d = dict(raw,report=dict(raw["report"]))
    if "faults" in d["report"]:
        q = dict(d["report"]["faults"])
        for k in ("handling","held","restart","reassignments","retired"):
            q[k] = flow.items(q[k])
        d["report"]["faults"] = q
    return edit.check(d,expected)


def conditions(d):
    c,r = d["checks"],d["report"]
    if "faults" not in r:
        return flow.conditions(d,True)
    n = len(d["ids"])
    shipped, rejected, manual, kept, returned = (set() for _ in range(5))
    for b,s,p,f in zip(d["ids"],d["states"],d["where"],d["rejected"],strict=True):
        if p=="HOLD":
            (rejected if f else manual).add(b)
        if s=="Shipped":
            shipped.add(b)
        if s=="Stored" and b in r.get("changes",{}).get("kept",[]):
            kept.add(b)
        if s=="Returned" and (p=="RET" or b in d["problemIds"]):
            returned.add(b)
    complete = (c["queueEmpty"] and all(x in ("Shipped","Cancelled","Empty") for x in d["orderStates"])
                and c["events"]==r["events"]==len(d["events"]) and r["jobs"]==len(d["jobs"]))
    inventory = (not c["lost"] and not c["duplicate"] and len(set(d["ids"]))==n==sum(o["boxes"] for o in r["orders"])
                 and len(shipped|rejected|manual|kept|returned)==n==sum(map(len,[shipped,rejected,manual,kept,returned])))
    safe = flow.conditions(d,True)[2]
    requests = (len(d["choices"])==len(d["requests"]) and all(
        rec["timeS"]==row[5] and rec["boxId"]==d["ids"][row[2]-1] and flow.local.number(rec["endedS"])
        and rec["boxId"] not in shipped and (rec["state"]=="Completed" and rec["boxId"] in returned or
            rec["state"]=="HandedToHuman" and rec["boxId"] in manual|rejected)
        for rec,row in zip(d["requests"],d["choices"])))
    f = r["faults"]
    staffed = (len(manual)==sum(x["withHuman"] for x in r["orders"]) and set(f["held"])<=manual
               and f["manualMoves"]==len(f["handling"]))
    return [complete,inventory,safe,requests,staffed,True]


def compare(file,logs,sweeping):
    size = 176 if sweeping else 1500
    refs = {x["index"]:x for x in map(json.loads,file.read_bytes().splitlines())}
    flow.require(set(refs)==set(range(1,size+1)),"Warehouse count")
    count = faults.Counter()
    cells = set()
    for path in logs:
        with path.open("rb") as f:
            for item in map(json.loads,f):
                r = refs.pop(item["index"])
                d = check(item["data"],r["reference"])
                flow.require(d["faultChecks"]==conditions(d) and all(d["faultChecks"]),
                             f"Fault recovery failed {r['index']}")
                a = d["report"]["faults"]
                count.update(a["calls"])
                count.update(dict(events=len(d["events"]),jobs=len(d["jobs"]),holds=len(a["held"]),
                                  reassign=len(a["reassignments"]),moves=a["manualMoves"],tasks=len(a["restart"])))
                if sweeping:
                    cells.add(tuple(r["approach"]))
                    flow.require(not a["held"] and all(o["state"]=="Shipped" for o in d["report"]["orders"]),
                                 "Blocked cell failed")
    flow.require(not refs and (not sweeping or cells==faults.sim.CELLS),"Incomplete coverage")
    print(f"Matched {size} fault scenarios",dict(count))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--batch",type=Path)
    group.add_argument("--compare",type=Path,nargs="+")
    cli.add_argument("--sweep",action="store_true")
    args = cli.parse_args()
    if args.batch:
        model, size = (sweep,176) if args.sweep else (random_case,1500)
        with args.batch.open("x",encoding="ascii",newline="\n") as f, ProcessPoolExecutor(6) as pool:
            for row in pool.map(model,range(1,size+1),chunksize=5):
                print(json.dumps(row,separators=(",",":"),allow_nan=False),file=f)
        print(f"Generated {size} fault histories.")
    elif args.compare:
        compare(args.compare[0],args.compare[1:],args.sweep)
    else:
        flow.require(fixture()==FIXTURE.read_bytes(),"Fault control mismatch")
        print("Fault controls matched.")


if __name__=="__main__":
    main()
