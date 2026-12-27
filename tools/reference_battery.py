"""Fixed rule checks and seeded differential battery workloads."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import reference_faults as base
from battery_model import CAPACITY

flow = base.flow
grid = base.cart.road.grid
FIXTURE = base.FIXTURE.with_name("battery.json")


def controls():
    small = base.cart.order(1,"official",[10])
    three = base.cart.order(1,"official",[10,20,30])
    def one(i,q,stop=(),spec=small,**extra):
        return base.run(i,[spec],list(stop),power=(len(q),dict(start=q,**extra)))
    edge = [base.fail("R1",0,28)]
    return [one(1,[9460],[base.fail("R1",39,550)]),one(2,[4680]),
            one(3,[109],edge,floor=60,low=110,high=330),
            one(4,[110],edge,floor=60,low=110,high=330),
            one(5,[5000]*3,spec=three),one(6,[5000]*3,spec=three,together=2),
            one(7,[4680]*3,spec=three),one(8,[CAPACITY]*7,spec=three),
            one(9,[9460],[base.fail("R1",39,480)]),
            one(10,[5000,6000,6500],[base.fail("R1",41,700)],three),
            one(11,[150],[base.fail("R1",0,60)],floor=140,low=180,high=390),
            one(12,[9460],spec=base.cart.order(1,"official",list(range(10,121,10)))),
            one(13,[5000,5000],[base.fail("R2",0,40)],three,low=5900,high=6000),
            one(14,[9460],[base.fail("R1",39,514)]),
            one(15,[109]*2,edge,floor=60,low=110,high=330),
            one(16,[110],edge,floor=61,low=120,high=300),
            random_case(60),random_case(95),random_case(235),
            one(20,[5000,4950,5000],[base.fail("R2",51,130),base.fail("R3",51,120)],three,
                floor=2000,low=5760,high=6000),random_case(175)]


def fixture():
    return grid.json_bytes(dict(schema="battery/1",cases=controls()))


def random_case(i):
    draws = iter(flow.orders.seeded_order(100,20284200+i))
    if i%5==0:
        n = 1
    else:
        n = len(base.faults.sim.HOMES)
    energy = [4680+((next(draws)-1)*42120)//99 for _ in range(n)]
    if i%4==1:
        energy = [4681+next(draws)*40 for _ in range(n)]
    if i%17==0:
        energy = [4680]*n
    if i%27==0:
        energy = [CAPACITY]*n
    power = (n,dict(start=energy,together=1+next(draws)%n))
    if n>1:
        return base.random_case(i,power=power)
    sizes = [(230+next(draws),160+next(draws),120+next(draws),3) for _ in range(4)]
    spec = base.cart.order(1,"official",[10,20,30,40],0,sizes)
    return base.run(i,[spec],[base.fail("R1",39+next(draws),5+next(draws)*5)],
                    [base.close(77,119,(6,5))],power=power)


def check(raw,expected):
    data = dict(raw,report=dict(raw["report"]))
    data["tracks"] = flow.items(raw["tracks"])
    for key in ("busyS","moves"):
        data["report"][key] = flow.items(data["report"][key])
    data["report"]["battery"] = {k:flow.items(v) for k,v in data["report"]["battery"].items()}
    return base.check(data,expected)


def compare(ref,logs):
    expected = {a["index"]:a for a in map(json.loads,ref.read_bytes().splitlines())}
    flow.require(set(expected)==set(range(1,1001)),"Battery count")
    acc = Counter()
    lowest = CAPACITY
    for path in logs:
        with path.open("rb") as f:
            for item in map(json.loads,f):
                row = expected.pop(item["index"])
                d = check(item["data"],row["reference"])
                flow.require(d["faultChecks"]==base.conditions(d) and all(d["faultChecks"]),
                             f"Battery recovery failed {row['index']}")
                report = d["report"]["battery"]
                lowest = min(lowest,min(report["minimum"]))
                acc.update(dict(events=len(d["events"]),jobs=len(d["jobs"]),
                                single=row["robots"]==1,allLow=max(row["battery"]["start"])<=9360,
                                low=sum("|LowBattery|" in x for x in d["events"]),
                                enforced=len(report["holds"]),sessions=sum(report["sessions"])))
    flow.require(not expected and lowest>0,"Battery coverage")
    print("Matched 1000 battery histories, minimum",lowest,dict(acc))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    op = cli.add_mutually_exclusive_group()
    op.add_argument("--batch",type=Path)
    op.add_argument("--compare",type=Path,nargs="+")
    args = cli.parse_args()
    if args.batch:
        with args.batch.open("x",encoding="ascii",newline="\n") as f, ProcessPoolExecutor(6) as pool:
            for row in pool.map(random_case,range(1,1001),chunksize=4):
                print(json.dumps(row,separators=(",",":"),allow_nan=False),file=f)
        print("Generated 1000 independent battery histories.")
    elif args.compare:
        compare(args.compare[0],args.compare[1:])
    else:
        flow.require(fixture()==FIXTURE.read_bytes(),"Battery control mismatch.")
        print("Battery controls matched.")


if __name__=="__main__":
    main()
