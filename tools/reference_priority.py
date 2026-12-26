"""Independent service levels and deterministic island controls."""
import argparse
import json
from pathlib import Path

import reference_flow_gate as flow
import reference_heavy as heavy
import reference_islands as sim

FIXTURE = flow.FIXTURE.with_name("priority.json")
CLASSES = ("urgent", "timed", "official", "normal")
PILOT = ("normal", "normal", "urgent", "timed", "official")


def forecast(t, boxes, pallets):
    a = len(sim.STATIONS)
    p = boxes*(sim.SCAN+sim.CLOCK.place)
    return t+(p+a-1)//a+sim.CLOCK.swap*((pallets+a-1)//a)+sim.CLOCK.convey


class Ranking:
    def __init__(self, spec):
        self.due = {k:v["dueS"] for k,v in spec.items()}
        self.level = {k: CLASSES.index(v.get("class", "normal"))+1 for k,v in spec.items()}
        self.promotions, self.arrivals = [], []
        self.previous = -1

    def order(self, k):
        return self.level[k],self.due[k],k

    def evaluate(self, t, queue, owner, plans, active, built):
        if self.previous == t:
            return
        self.previous = t
        pending = sorted(queue, key=lambda p: self.order(owner(p)))
        open_boxes = sum(len(plans[p])-built[p] for p in active)
        for k in sorted(self.due):
            indices = [j for j,p in enumerate(pending) if owner(p) == k]
            if self.level[k]!=2 or not indices:
                continue
            prefix = pending[:indices[-1]+1]
            estimate = forecast(t, open_boxes+sum(len(plans[p]) for p in prefix), len(prefix))
            close = self.due[k]//sim.CLOCK.truck*sim.CLOCK.truck-sim.CLOCK.window
            if estimate > close:
                self.level[k] = 1
                self.promotions.append(flow.pipe([t,k,estimate,close]))
                pending.sort(key=lambda p: self.order(owner(p)))
        queue.clear()
        queue.extend(pending)

    def check_reservations(self, owners):
        seen_ordinary = False
        for key in owners:
            if self.level[key] > 1:
                seen_ordinary = True
            elif seen_ordinary:
                raise ValueError("Late level-one reservation")

    def report(self):
        return dict(promotions=self.promotions, admissions=self.arrivals, levels=list(self.level.values()))


def policies(order_specs):
    return Ranking if any(row.get("class", "normal")!="normal" for row in order_specs) else None


def scenario(index, s, kinds, deadlines, heavy_count, fault=False, label=False):
    ranks = flow.rank_list(s,"gate")
    weights = set(flow.orders.seeded_order(5, 20280400+index)[:heavy_count])
    sizes = iter(flow.orders.seeded_order(200, 20282400+index))
    source = {}
    for j,rank in enumerate(ranks,1):
        source[rank] = tuple((240+10*(next(sizes)%8),180+10*(next(sizes)%5),120+10*(next(sizes)%4),
                              20 if j in weights and i==1 else 3) for i in range(3))
    data,plan = flow.inputs(source,s,"gate")
    for o,c,due in zip(data["orders"],kinds,deadlines,strict=True):
        o["class"] = c
        o["dueS"] = due
    if fault:
        data["stops"] = [[1+index%len(sim.HOMES),plan["knownS"]+30+index%100,60+index%60]]
    if label:
        data["labels"] = [[f"O{1+index%5:02d}-002","unreadable" if index%2 else "mismatch"]]
    ref = flow.build(source,s,"gate",prepared=(data,plan),zone=heavy.Zone if heavy_count else None,
                     priority=policies(data["orders"]))
    return dict(index=index,boxes=[source[k] for k in ranks],classes=list(kinds),dueS=deadlines,
                heavy=bool(heavy_count),reference=ref)


def random_case(i):
    v = iter(flow.orders.seeded_order(128,20284400+i))
    s = 1+next(v)%9
    classes = (*CLASSES,CLASSES[next(v)%4])
    names = [classes[k-1] for k in flow.orders.seeded_order(5,20286400+i)]
    due = [sim.CLOCK.truck*(1+next(v)%6)+next(v) for _ in names]
    return scenario(i,s,names,due,next(v)%4,i%3!=0,i%4!=0)


def fixture():
    cases = [scenario(1,1,PILOT,[4000,4100,9000,4000,7000],0),
             scenario(2,1,PILOT,[4000,4100,9000,9000,7000],2),
             scenario(3,2,PILOT,[300,1500,6000,5000,1500],1,True,True),
             scenario(4,8,PILOT,[8000,9000,4000,200,5500],1,True,True),
             scenario(5,9,PILOT,[8000,9000,4000,200,5500],0,True,True),
             scenario(6,1,["normal"]*5,[3000]*5,2)]
    return sim.json_bytes(dict(schema="priority/1",cases=cases))


def batch(path):
    from concurrent.futures import ProcessPoolExecutor
    with path.open("x",encoding="ascii",newline="\n") as stream, ProcessPoolExecutor(6) as pool:
        for row in pool.map(random_case,range(1,1001),chunksize=5):
            print(json.dumps(row,separators=(",",":"),allow_nan=False),file=stream)
    print("1000 synthetic priority warehouses generated.")


def check(raw,expected,*,fixed=False):
    d = dict(raw,report=dict(raw["report"]),stops=flow.matrix(raw["stops"]))
    if "priority" in d["report"]:
        r = dict(d["report"]["priority"])
        for field in ("admissions","promotions"):
            r[field] = flow.items(r[field])
        d["report"]["priority"] = r
    return heavy.check(d,expected,fixed=fixed)


def compare(path,outputs):
    rows = {a["index"]:a["reference"] for a in map(json.loads,path.read_bytes().splitlines())}
    flow.require(len(rows)==1000, "Synthetic case count")
    events = trips = promotions = recalls = 0
    for file in outputs:
        with file.open("rb") as source:
            for r in map(json.loads,source):
                d = check(r["data"],rows.pop(r["index"]))
                fifth = d["plan"]["index"]>2 or not d["labels"]
                flow.require(d["conditions"] == [True, True, True, True, fifth, True], "Synthetic priority condition")
                events += len(d["events"])
                trips += len(d["jobs"])
                promotions += len(d["report"]["priority"]["promotions"])
                recalls += len(d["requests"])
    flow.require(not rows,"Missing synthetic results")
    print(f"Matched 1000 priority warehouses, events={events}, jobs={trips}, promotions={promotions}, requests={recalls}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--batch",type=Path)
    group.add_argument("--compare",type=Path,nargs="+")
    args = cli.parse_args()
    if args.batch:
        batch(args.batch)
    elif args.compare:
        compare(args.compare[0],args.compare[1:])
    else:
        flow.require(fixture()==FIXTURE.read_bytes(),"Priority records differ")
        print("Six service-class controls matched.")


if __name__=="__main__":
    main()
