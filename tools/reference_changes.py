"""Independent dispatch edits, schedules and small warehouse controls."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from heapq import heapify
import json
from pathlib import Path

import reference_cart as cart
from reference_priority import CLASSES, Ranking, policies
from reference_islands import DOORS, RACK_IN, RACK_OUT, SLOTS, wh, CLOCK

flow = cart.flow
FIXTURE = flow.FIXTURE.with_name("order_change.json")


class Changes:
    def __init__(self,inputs,spec,ids):
        self.inputs = inputs
        self.groups = ids
        self.retained = set()
        self.dropped = set()
        self.cancelled = set()
        self.prune = []
        self.history = []
        self.kinds = {k:o.get("class","normal") for k,o in spec.items()}
        self.recalled = []
        self.order = list(spec)
        for row in inputs:
            k,when,kind,value = (row[x] for x in ("orderId","timeS","kind","value"))
            if k not in ids or type(when)!=int or when<spec[k]["knownS"]:
                raise ValueError("Invalid order or time")
            if not (kind=="due" and type(value)==int and value>=0 or
                    kind=="class" and value in CLASSES or kind=="cancel" and value==[] or
                    kind=="drop" and type(value)==list and value and all(b in ids[k] for b in value)):
                raise ValueError("Invalid change")

    def edit(self,row,policy,vehicle,now,loading,shipped,where,working,requests,bad,chosen,
             loaded,sent,carried,jobs,calendar,fleet,idle,released,restock):
        k,kind,val = row["orderId"],row["kind"],row["value"]
        out = []
        def save(item,result):
            out.append(result)
            self.history.append(flow.pipe([now,k,kind,item,result]))
        if kind in ("class","due"):
            if k in self.cancelled:
                status = "already"
            elif k in loading or k in shipped:
                status = "tooLate"
            else:
                status = "applied"
                if kind=="due":
                    policy.due[k] = val
                    if self.kinds[k]=="timed":
                        policy.level[k] = 2
                else:
                    old = self.kinds[k]
                    self.kinds[k] = val
                    if val!="timed" or old!="timed":
                        policy.level[k] = CLASSES.index(val)+1
                    if vehicle and k not in vehicle.selected:
                        vehicle.tentative.discard(k)
                        if val=="urgent" and all(b not in where or where[b]==wh.PORTS[-1] or bad[b]
                                                 for b in self.groups[k]) and not any(
                                action=="Unload" and b in self.groups[k] for action,b in working.values()):
                            vehicle.tentative.add(k)
            save(val,status)
            return status

        for b in self.groups[k] if kind=="cancel" else val:
            loc = where.get(b,"")
            if b in requests or b in self.retained or b in chosen or loc=="HOLD":
                save(b,"already")
            elif loc in loaded or loc in sent:
                save(b,"tooLate")
            elif (not loc or loc in wh.PORTS or loc in DOORS or loc in RACK_IN.values()
                    or loc in SLOTS and ("Retrieve",b) not in working.values()
                    or b in carried and carried[b][0]=="Store"):
                self.retained.add(b)
                self.prune.append(b)
                save(b,"kept")
                if loc in RACK_IN.values() and ("Retrieve",b) in working.values():
                    restock(b)
                if loc in DOORS and b in carried and carried[b][0]=="Supply":
                    job = carried.pop(b)
                    jobs.remove(job)
                    idle[job[1]] = fleet.paths[job[1]][min(now,len(fleet.paths[job[1]])-1)]
                    calendar[:] = [e for e in calendar if not (e[3]=="Pick" and e[4]==b)]
                    heapify(calendar)
                    fleet.changed = True
            else:
                save(b,"returned")
                self.dropped.add(b)
                requests[b] = [b,now,"dropped","Requested",None,False]
        if all(b in self.retained or b in requests or b in chosen or where.get(b)=="HOLD" for b in self.groups[k]):
            if k not in shipped and not any(where.get(b) in loaded for b in self.groups[k]):
                self.cancelled.add(k)
                released.setdefault(k,now)
        return ",".join(out)

    def report(self,where,requests):
        kept = sorted(b for b in self.retained if where.get(b) in SLOTS)
        back = sorted(b for b in self.dropped if (where.get(b)=="RET" or where.get(b,"").startswith("Q")))
        return dict(records=self.history,kept=kept,dropped=back,keptCount=len(kept),droppedCount=len(back),
                    classes=list(self.kinds.values()),cancelled=[k for k in self.order if k in self.cancelled])


def change(t,kind,value,k=1):
    name = f"O{k:02d}"
    if kind=="drop":
        value = [f"{name}-{i:03d}" for i in value]
    return dict(timeS=t,orderId=name,kind=kind,value=value)


def run(i,orders,edits,recalls=(),stops=(),labels=(),vehicle=True):
    source = {j:tuple(tuple(b[:4]) for b in o["boxes"]) for j,o in enumerate(orders,1)}
    data = dict(orders=orders,name="edits",robots=len(cart.road.grid.HOMES),slotCount=len(cart.road.grid.SLOTS),
                stops=list(stops),labels=list(labels),recalls=[],arm=[],pallets=[],changes=edits)
    choices = [[2,2,j,t,t+1,t,1,1] for j,t in recalls]
    plan = dict(series="rehearsal",index=3,knownS=0,stock=False,ranks=list(source),
                removed=[],seed=20283900+i,desired=["inbound"]*len(choices))
    ref = flow.build(source,3,"rehearsal",zone=cart.ranking.heavy.Zone,priority=Ranking if edits else policies(orders),
                     cart=cart.road.Carrier if vehicle else None,prepared=(data,plan),fixed=choices,edits=Changes)
    return dict(index=i,orders=orders,edits=edits,vehicle=vehicle,reference=ref)


def controls():
    normal = cart.order(1,"normal",[10,20,30])
    urgent = cart.order(1,"urgent",[10,20,30])
    stock = cart.order(1,"official",[10,20,30],350)
    def one(i,t,order=normal,recalls=()):
        return run(i,[order],[change(t,"drop",[1])],recalls)
    return [one(1,1),one(2,15),one(3,34),one(4,42),one(5,60),one(6,350,stock),
            one(7,355,stock),one(8,400,stock),one(9,415,stock),one(10,429,stock),
            one(11,460,stock),one(12,65,urgent),one(13,1259,urgent),one(14,1260,urgent),
            one(15,25,normal,[(1,25)]),one(16,10,normal,[(1,400)]),
            run(17,[normal],[change(2,"cancel",[]),change(3,"due",7),change(4,"class","urgent")]),
            run(18,[urgent],[change(22,"drop",[1]),change(22,"drop",[1])]),
            run(19,[normal],[change(0,"class","timed"),change(5,"due",60),
                             change(1200,"due",10000),change(1800,"class","normal")]),
            run(20,[urgent],[change(1261,"cancel",[])]),
            run(21,[normal],[change(0,"due",4000),change(0,"class","urgent"),change(40,"drop",[2,3])]),
            run(22,[normal],[],vehicle=False),
            run(23,[cart.order(1,"normal",[10,20],dims=[(700,210,150,2),cart.SMALL])],[change(12,"drop",[1])]),
            run(24,[normal],[change(550,"drop",[1])],labels=[["O01-001","mismatch"]]),
            one(25,34,cart.order(1,"normal",[10])),
            run(26,[normal],[change(5,"cancel",[]),change(5,"due",800)]),
            one(27,40,cart.order(1,"normal",[10])),
            run(28,[normal],[change(5,"class","timed"),change(15,"due",42),change(77,"due",7800)]),
            run(29,[normal],[change(50,"drop",[2])],[(2,270)]),random_case(286)]


def random_case(i):
    r = iter(flow.orders.seeded_order(400,20284000+i))
    def boxes(n):
        return [(245+next(r)%70,160+next(r)%80,115+next(r)%65,20 if next(r)%5==0 else 3) for _ in range(n)]
    n = 3+next(r)%2
    known = (0,0,220,0)[i%4]
    orders = [cart.order(1,"urgent" if i%2 else "official",[10*k+10 for k in range(n)],known,boxes(n),1800),
              cart.order(2,"timed",[5,25,45],0,boxes(3),1800*(1+i%3)),
              cart.order(3,"normal",[8,30],0,boxes(2),3600)]
    times = (0,5,17,22,35,42,53,76,88,105,135,154,190,232,279,350,470,650,1199,1200,1259,1260,1319,1730,1801)
    edits = []
    count = i%7
    for j in range(count):
        k = 1+next(r)%3
        kind = ("cancel","drop","class","due","drop","drop")[next(r)%6]
        t = max(orders[k-1]["knownS"],times[next(r)%len(times)])
        value = {"cancel":[],"drop":[1+next(r)%len(orders[k-1]["boxes"])],
                 "class":CLASSES[next(r)%4],"due":next(r)*25}[kind]
        edits.append(change(t,kind,value,k))
    recalls = []
    if count and i%6==0:
        edits[0] = change(40,"drop",[1],2)
        recalls = [(n+1,40)]
    elif count>=2 and i%5==0:
        edits[:2] = [change(20,"drop",[2],2)]*2
    elif count>=2 and i%4==0:
        edits[:2] = [change(0,"cancel",[],3),change(11,"due",9,3)]
    elif i%3==1:
        recalls = [(n+2,13+next(r)%300)]
    stop = [] if i%3==0 else [[1+next(r)%len(cart.road.grid.HOMES),16+next(r)%160,next(r)%75+10]]
    label = [["O03-002","unreadable"]] if i%9==0 and not any(x["kind"]=="class" and x["orderId"]=="O03"
                                                            and x["value"]=="urgent" for x in edits) else []
    return run(i,orders,edits,recalls,stop,label,i%5!=2)


def fixture():
    return cart.road.grid.json_bytes(dict(schema="changes/1",cases=controls()))


def check(raw,expected):
    if "changes" in raw["report"]:
        ledger = raw["report"]["changes"]
        for k in ("records","classes","kept","dropped","cancelled"):
            ledger[k] = flow.items(ledger[k])
    return cart.check(raw,expected)


def compare(file,logs):
    refs = {r["index"]:r["reference"] for r in map(json.loads,file.read_bytes().splitlines())}
    flow.require(set(refs)==set(range(1,1001)),"Control count")
    totals = dict.fromkeys(("events","jobs","requests","calls","kept","dropped","cancelled","records"),0)
    for path in logs:
        with path.open("rb") as f:
            for row in map(json.loads,f):
                d = check(row["data"],refs.pop(row["index"]))
                flow.require(all(d["conditions"]),f"Change checks at {row['index']}")
                for k in totals:
                    totals[k] += len(d.get(k,d["report"].get("changes",{}).get(k,[])))
    flow.require(not refs,"Missing controls")
    print("Order changes matched for 1000 histories",totals)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    args = cli.add_mutually_exclusive_group()
    args.add_argument("--batch",type=Path)
    args.add_argument("--compare",type=Path,nargs="+")
    opt = cli.parse_args()
    if opt.batch:
        with opt.batch.open("x",encoding="ascii",newline="\n") as f, ProcessPoolExecutor(6) as pool:
            for row in pool.map(random_case,range(1,1001),chunksize=5):
                print(json.dumps(row,separators=(",",":"),allow_nan=False),file=f)
        print("Generated 1000 order-change histories.")
    elif opt.compare:
        compare(opt.compare[0],opt.compare[1:])
    else:
        flow.require(fixture()==FIXTURE.read_bytes(),"Order-change fixture mismatch")
        print("Order-change controls match.")


if __name__=="__main__":
    main()
