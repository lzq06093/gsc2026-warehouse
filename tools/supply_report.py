"""All three policies on paired priority-on tuning warehouses."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import math
import re
import statistics

import priority_report as prior
import reference_supply as supply
import reference_supply_small as small
from freeze_p1 import require

flow = supply.flow
ROOT = prior.ROOT
METHODS = supply.model.METHODS
OUTPUTS = ("p4_supply.json","p4_supply.md")


def build(job):
    folder,source,g,index = job
    for method in METHODS:
        data,plan = prior.plan_for(source,g,index)
        data["supply"] = method
        raw = flow.build(source,index,"rehearsal",prepared=(data,plan),fixed=[],priority=prior.ref.Ranking)
        raw["fair"] = supply.witness([source[k] for k in plan["ranks"]],plan["ranks"],raw["decks"])
        name = f"g{g:02d}-{prior.MODES[index-1]}-{method}.json"
        with (folder/name).open("x",encoding="ascii",newline="\n") as f:
            json.dump(raw,f,separators=(",",":"),allow_nan=False)
    return f"Group {g} {index} ready."


def prepare(folder):
    folder.mkdir(exist_ok=False,parents=True)
    path = ROOT/"data"/"raw"/flow.local.DATA_NAME
    sample = flow.dataset(path,"rehearsal")
    jobs = [(folder,{k:sample[k] for k in range(5*g-4,5*g+1)},g,i)
            for g in range(1,11) for i in (1,2)]
    with ProcessPoolExecutor(6) as pool:
        for status in pool.map(build,jobs):
            print(status,flush=True)
    require(flow.local.file_digest(path)==flow.local.DATA_SHA256,"Changed data source.")


def metrics(d):
    busy = set()
    end = {}
    durations = dict(Place=flow.sim.CLOCK.place,Scan=flow.sim.SCAN,NewPallet=flow.sim.CLOCK.swap)
    for line in d["events"]:
        _,t,op,arm,_,p,*_ = line.split("|")
        if op in durations:
            when = int(t)
            busy.update((arm,k) for k in range(when-durations[op],when))
            if op=="Place":
                end[p] = when
    idle = 0
    for line in d["report"]["priority"]["admissions"]:
        t,lane,p = line.split("|")
        idle += sum(("A"+lane,k) not in busy for k in range(int(t),end[p]))
    empty = 0
    for r,route in enumerate(d["tracks"],1):
        cargo = set()
        for trip in d["jobs"]:
            values = trip.split("|")
            if int(values[1])==r:
                cargo.update(range(int(values[8]),int(values[9])))
        t = 0
        for length,direction in re.findall(r"(\d+)([NEWS.])",route):
            if direction!=".":
                empty += sum(k not in cargo for k in range(t,t+int(length)))
            t += int(length)
        require(t==d["report"]["endS"],"Route length")
    return dict(lastPlaceS=max(end.values()),waitS=idle,emptyS=empty)


def collect(reference,observed):
    frozen = json.loads((ROOT/"results"/"p4_priority.json").read_bytes())["rows"]
    prior_runs = {(r["group"],r["mode"]):r for r in frozen}
    rows = []
    names = set()
    for g in range(1,11):
        for index,mode in enumerate(prior.MODES,1):
            old = prior_runs[g,mode]
            arrival = geometry = None
            for method in METHODS:
                name = f"g{g:02d}-{mode}-{method}.json"
                names.add(name)
                raw = json.loads((observed/name).read_bytes())
                expected = json.loads((reference/name).read_bytes())
                d = supply.check(raw,expected)
                plan = d["plan"]
                require((plan["index"],plan["series"],plan["stock"],plan["seed"],plan["ranks"])==
                        (index,"rehearsal",index==1,old["seed"],old["ranks"]) and not d["requests"] and
                        not d["choices"] and not plan["removed"] and not plan["desired"],"Pilot identity")
                require(arrival is None or arrival==d["arrivals"],"Arrivals differ")
                arrival = d["arrivals"]
                if method=="fixed":
                    require(prior.summary(d)["evidence"]==old["on"]["evidence"],"Frozen control drift")
                require(geometry is None or geometry==d["fair"],"Different ERC or pose")
                supply.check_fair(d["fair"],expected["fair"])
                geometry = d["fair"]
                actual = metrics(d)
                require(actual==d["metrics"],"Waiting or empty travel mismatch")
                clocks = [math.floor(q*1e6+0.5) for q in flow.items(d.get("bargainSeconds",[]))]
                rows.append(dict(group=g,mode=mode,method=method,passed=all(d["conditions"]),
                                 pallets=geometry["pallets"],erc=geometry["erc"],**actual,
                                 changes=sum("|supply|" in line for line in d["decks"]),
                                 negotiationUs=clocks))
    require(all(names=={x.name for x in path.glob("*.json")} for path in (reference,observed)),"Extra pilot file")
    return rows


def render(rows,exhaustive):
    stats = []
    for method in METHODS:
        selected = [r for r in rows if r["method"]==method]
        fixed = [r for r in rows if r["method"]=="fixed"]
        timing = [v for r in selected for v in r["negotiationUs"]]
        delta = [v["lastPlaceS"]-f["lastPlaceS"] for v,f in zip(selected,fixed,strict=True)]
        stats.append(dict(method=method,earlier=sum(x<0 for x in delta),equal=delta.count(0),later=sum(x>0 for x in delta),
                          lastPlaceS=sum(r["lastPlaceS"] for r in selected),waitS=sum(r["waitS"] for r in selected),
                          emptyS=sum(r["emptyS"] for r in selected),negotiations=len(timing),
                          medianUs=statistics.median(timing) if timing else 0,maxUs=max(timing,default=0)))
    body = dict(schema="supply/1",pilot=True,statistics=stats,rows=rows,staticComparison=exhaustive)
    out = ["# Supply order pilot","",
           "Ten tuning groups of five in both v38 modes, paired across all three policies. "
           "Priority is on. A mode is a repeat of the same five orders. No final evaluation was run.",
           "","Last placement is the time of the last Place event. Idle time counts arm-seconds with a pallet "
           "on the lane excluding scans, placements and exchanges. Empty travel counts moving robot-seconds "
           "without cargo, including returns. Computation uses local elapsed microseconds per decision. "
           "Every observation is in the companion JSON, in receipt order. These clocks are machine dependent.",
           "","## Totals and comparisons with fixed","","| Method | Earlier | Same | Later | Last (s) | Idle (s) | "
           "Empty (s) | Decisions | Median (us) | Max (us) |","|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    def table(values):
        out.append("| "+" | ".join(map(str,values))+" |")
    for a in stats:
        table(a.values())
    out.extend(["","## All paired runs","","| Group | Mode | Method | Pallets | ERC | Last (s) | Idle (s) | "
                "Empty (s) | Changes | Decisions | Mean (us) | Max (us) | Pass |",
                "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"])
    for r in rows:
        q = r["negotiationUs"]
        table([r["group"],r["mode"],r["method"],r["pallets"],f"{r['erc']:.9f}",r["lastPlaceS"],
               r["waitS"],r["emptyS"],r["changes"],len(q),round(statistics.mean(q),2) if q else 0,
               max(q,default=0),r["passed"]])
    out.extend(["","## Synthetic enumeration","",
                f"Ran all {exhaustive['sequences']} feasible static orders in {exhaustive['warehouses']} "
                "small warehouses. Signed gap is actual last placement minus the earliest static finish. "
                "A negative gap is possible because later revisions can change reservations. "
                "The static benchmark does not optimize over adaptive strategies. Two-way ordering has no "
                "guarantee of a best realized finish.","",
                "| Method | Mean gap (s) | Median (s) | Maximum (s) | Tied best | Earlier than static |",
                "|---|---:|---:|---:|---:|---:|"])
    for r in exhaustive["gaps"]:
        table(r.values())
    return ((json.dumps(body,separators=(",",":"),allow_nan=False)+"\n").encode("ascii"),
            ("\n".join(out)+"\n").encode("ascii"))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--prepare",type=Path)
    action.add_argument("--write",nargs=4,type=Path)
    action.add_argument("--compare",nargs=4,type=Path)
    opts = cli.parse_args()
    if opts.prepare:
        prepare(opts.prepare)
        return
    reference,observed,mini,results = opts.write or opts.compare
    rows = collect(reference,observed)
    payload = render(rows,small.compare(mini,[results]))
    paths = [ROOT/"results"/s for s in OUTPUTS]
    require(all(p.resolve()==p and len(b)<=131072 for p,b in zip(paths,payload)),"Report location or size")
    if opts.write:
        require(not any(p.exists() for p in paths),"Report exists")
    for p,b in zip(paths,payload,strict=True):
        if opts.write:
            with p.open("xb") as file:
                file.write(b)
        require(p.read_bytes()==b,f"Changed output {p.name}")
    print("Supply pilot",len(rows),"failed",sum(not r["passed"] for r in rows))
    print(json.loads(payload[0])["statistics"])


if __name__=="__main__":
    main()
