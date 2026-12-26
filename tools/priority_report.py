"""Compare both sides of each fixed, non-evaluation service-class pilot."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import flow_report
import reference_priority as ref
from freeze_p1 import require

flow = ref.flow
ROOT = flow.local.ROOT
OUTPUTS = ("p4_priority.json", "p4_priority.md")
MODES = ("stock", "through")
STATES = ("off", "on")


def plan_for(source, group, s):
    require(1 <= group <= 10 and s in (1,2), "Unknown pilot.")
    ranks = list(range(group*5-4, group*5+1))
    remap = dict(zip(flow.rank_list(s,"rehearsal"), (source[k] for k in ranks), strict=True))
    data, plan = flow.inputs(remap, s, "rehearsal")
    require(len(plan["ranks"]) == 5 and not plan["desired"], "Order cap or requests changed.")
    plan.update(ranks=ranks, seed=20270800+10*group)
    prior = 0
    for j, order in enumerate(data["orders"],1):
        order["class"] = ref.PILOT[j-1]
        boxes = order["boxes"]
        for i in flow.orders.seeded_order(len(boxes), plan["seed"]+j):
            prior += 1
            boxes[i-1][-1] = prior*ref.sim.CLOCK.arrival_gap
    return data, plan


def worker(args):
    folder, source, g, s, state = args
    prepared = plan_for(source,g,s)
    control = flow.build(source,s,"rehearsal",prepared=prepared, fixed=[],
                         priority=ref.Ranking if state=="on" else None)
    name = f"g{g:02d}-{MODES[s-1]}-{state}.json"
    with (folder/name).open("x", encoding="ascii", newline="\n") as f:
        json.dump(control, f, separators=(",",":"), allow_nan=False)
    return f"{name} events={len(control['events'])} jobs={len(control['jobs'])}"


def prepare(folder):
    folder.mkdir(exist_ok=False, parents=True)
    path = ROOT/"data"/"raw"/flow.local.DATA_NAME
    source = flow.dataset(path, "rehearsal")
    jobs = [(folder, {i:source[i] for i in range(g*5-4,g*5+1)},g,s,b)
            for g in range(1,11) for s in (1,2) for b in STATES]
    with ProcessPoolExecutor(max_workers=6) as pool:
        for status in pool.map(worker, jobs):
            print(status, flush=True)
    require(flow.local.file_digest(path)==flow.local.DATA_SHA256, "Source changed.")


def summary(d):
    clocks = ("releaseS","closedS","shippedS","lateS","dueS","held","state","departures")
    orders = [{k:o[k] for k in clocks} for o in d["report"]["orders"]]
    return dict(events=len(d["events"]), jobs=len(d["jobs"]), checks=d["conditions"],
                evidence={k:flow_report.digest(d[k]) for k in ("events","jobs","decks","tracks")},
                service=d["report"].get("priority"), orders=orders)


def difference(before, after):
    period = ref.sim.CLOCK.truck
    require(before["dueS"]==after["dueS"] and before["held"]==after["held"], "Unpaired demand.")
    if before["state"]!="Shipped" or after["state"]!="Shipped":
        return dict(savedS=None, earlierTrucks=None)
    delta = before["shippedS"]-after["shippedS"]
    require(delta%period==0,"Unscheduled departure.")
    return dict(savedS=delta, earlierTrucks=delta//period)


def match(refs, dirs):
    require(len(dirs)==2, "Supply one result folder per state.")
    names = set()
    rows = []
    for g in range(1,11):
        ranks = list(range(g*5-4,g*5+1))
        for index, mode in enumerate(MODES,1):
            r = dict(group=g, mode=mode, ranks=ranks, seed=20270800+10*g)
            arrivals = None
            for folder,state in zip(dirs,STATES,strict=True):
                name = f"g{g:02d}-{mode}-{state}.json"
                names.add(name)
                data = json.loads((folder/name).read_bytes())
                control = json.loads((refs/name).read_bytes())
                d = ref.check(data,control,fixed=True)
                p = d["plan"]
                require((p["index"],p["stock"],p["series"],p["seed"],p["ranks"]) ==
                        (index,index==1,"rehearsal",r["seed"],ranks) and not d["requests"]
                        and not d["choices"] and not p["desired"] and not p["removed"],"Wrong pilot schedule.")
                require(("priority" in d["report"])==(state=="on"),"Service toggle.")
                require(arrivals is None or d["arrivals"]==arrivals,"Unpaired arrival times.")
                arrivals = d["arrivals"]
                r[state] = summary(d)
            r["delta"] = [difference(a,b) for a,b in zip(r["off"]["orders"],r["on"]["orders"],strict=True)]
            require(len(r["delta"])==5,"Short group.")
            rows.append(r)
    require(names=={p.name for p in refs.glob("*.json")} and
            all({p.name for p in folder.glob("*.json")}=={f for f in names if f.endswith("-"+state+".json")}
                for folder,state in zip(dirs,STATES,strict=True)),"Unexpected evidence.")
    return rows


def totals(rows, mode, kind):
    obs = [z["savedS"] for r in rows if mode=="both" or mode==r["mode"]
           for name,z in zip(ref.PILOT,r["delta"],strict=True)
           if name==kind or (kind=="other" and name!="urgent")]
    valid = [x for x in obs if x is not None]
    return dict(mode=mode, group=kind, count=len(obs), earlier=sum(v>0 for v in valid), same=valid.count(0),
                later=sum(v<0 for v in valid), missing=len(obs)-len(valid), savedS=sum(v for v in valid if v>0),
                delayedS=-sum(v for v in valid if v<0), netSavedS=sum(valid))


def render(rows):
    stats = [totals(rows,m,k) for m in (*MODES,"both") for k in ("urgent","other","normal","timed","official")]
    failures = [(r["group"], r["mode"], s) for r in rows for s in STATES if not all(r[s]["checks"])]
    doc = dict(schema="priority/1", pilot=True, classes=ref.PILOT, failed=failures, summary=stats, rows=rows)
    lines = ["# Service priority pilot", "",
             "Local tuning orders only. Ten consecutive groups of five run in two arrival modes. "
             "The same ranks appear twice. Each pair changes only service priority. "
             "Other includes normal, timed and official. A later departure misses at least one truck.",
             "", f"Failed checks in {len(failures)} of {2*len(rows)} runs. See JSON for check flags and promotion times.",
             "", "| Mode | Class | Orders | Earlier | Same | Later | Unpaired | Seconds gained | Seconds delayed | Net saved |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for a in stats:
        lines.append("| "+" | ".join(map(str,a.values()))+" |")
    lines.extend(["","## Individual orders","",
                  "All clocks use model seconds. Positive savings count earlier departures. Negative savings count delays. "
                  "Held boxes stay in the intake count. Partial shipments describe only accepted cargo.",
                  "", "| Group | Mode | Rank | Class | Held | Released off / on | Closed off / on | Shipped off / on | "
                  "Saved seconds | Trucks earlier |","|---:|---|---:|---|---:|---:|---:|---:|---:|---:|"])
    for r in rows:
        for rank,kind,a,b,z in zip(r["ranks"],ref.PILOT,r["off"]["orders"],r["on"]["orders"],r["delta"],strict=True):
            times = [f"{a[k]} / {b[k]}" for k in ("releaseS","closedS","shippedS")]
            lines.append("| "+" | ".join(map(str,[r["group"],r["mode"],rank,kind,a["held"],*times,
                                                    z["savedS"],z["earlierTrucks"]]))+" |")
    return ((json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n").encode("ascii"),
            ("\n".join(lines)+"\n").encode("ascii"))


def report(refs, dirs, write):
    rows = match(refs,dirs)
    raw = render(rows)
    paths = [ROOT/"results"/name for name in OUTPUTS]
    require(all(p.resolve()==p for p in paths) and all(len(b)<=131072 for b in raw),"Report path or size.")
    if write:
        require(not any(p.exists() for p in paths),"Report exists.")
    for p,b in zip(paths,raw,strict=True):
        if write:
            with p.open("xb") as stream:
                stream.write(b)
        else:
            require(p.read_bytes()==b, f"Report changed at {p.name}")
    doc = json.loads(raw[0])
    print("Local pilot pairs",len(rows),"failed runs",len(doc["failed"]))
    for a in doc["summary"]:
        if a["group"] in ("urgent","other"):
            print(a)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare",type=Path)
    mode.add_argument("--compare",type=Path,nargs=3)
    mode.add_argument("--write",type=Path,nargs=3)
    args = cli.parse_args()
    if args.prepare:
        prepare(args.prepare)
    else:
        paths = args.compare or args.write
        report(paths[0],paths[1:],bool(args.write))


if __name__=="__main__":
    main()
