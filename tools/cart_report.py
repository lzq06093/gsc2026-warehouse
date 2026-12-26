"""Compare three fixed local tuning pilots with identical arrival and demand clocks."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import priority_report as prior
import reference_cart as ref
from freeze_p1 import require

ROOT = prior.ROOT
flow = ref.flow
STATES = ("base","priority","cart")
OUTPUTS = ("p4_cart.json","p4_cart.md")
FIRST = 900
RUSH = ref.ranking.PILOT.index("urgent")


def schedule(source,g):
    data,plan = prior.plan_for(source,g,2)
    groups = data["orders"]
    sizes = [len(o["boxes"]) for o in groups]
    gap = min(ref.road.grid.CLOCK.arrival_gap,(FIRST-1)//(sum(sizes)-sizes[RUSH]))
    require(gap>0,"Prior arrival schedule")
    ordinal = 0
    for j,o in enumerate(groups):
        order = sorted(o["boxes"],key=lambda b:b[-1])
        for i,parcel in enumerate(order):
            if j==RUSH:
                parcel[-1] = FIRST+i*ref.road.grid.CLOCK.arrival_gap
            else:
                ordinal += 1
                parcel[-1] = gap*ordinal
    return data,plan


def task(args):
    source,g,state,folder = args
    refdata = flow.build(source,2,"rehearsal",prepared=schedule(source,g),fixed=[],zone=ref.ranking.heavy.Zone,
                         priority=ref.ranking.Ranking if state!="base" else None,
                         cart=ref.road.Carrier if state=="cart" else None)
    name = f"g{g:02d}-{state}.json"
    with (folder/name).open("x",encoding="ascii",newline="\n") as stream:
        json.dump(refdata,stream,separators=(",",":"),allow_nan=False)
    return name,len(refdata["events"]),len(refdata["jobs"])


def prepare(folder):
    folder.mkdir(exist_ok=False,parents=True)
    path = ROOT/"data"/"raw"/flow.local.DATA_NAME
    tuning = flow.dataset(path,"rehearsal")
    tasks = [({k:tuning[k] for k in range(5*g-4,5*g+1)},g,v,folder)
             for g in range(1,11) for v in STATES]
    with ProcessPoolExecutor(max_workers=6) as pool:
        for name,events,jobs in pool.map(task,tasks):
            print(name,events,jobs,flush=True)
    require(flow.local.file_digest(path)==flow.local.DATA_SHA256,"Source changed.")


def delays(earlier,later):
    rows = [prior.difference(a,b) for a,b in zip(earlier["orders"],later["orders"],strict=True)]
    require(all(x["savedS"] is not None for x in rows),"Unpaired clock")
    delta = [-r["savedS"] for r in rows]
    others = [s for j,s in enumerate(delta) if j!=RUSH]
    return dict(delayS=delta,urgentSavedS=-delta[RUSH],othersLater=sum(s>0 for s in others),
                othersDelayS=sum(max(s,0) for s in others),othersEarlier=sum(s<0 for s in others),
                othersSavedS=sum(max(-s,0) for s in others))


def match(refs,dirs):
    actual = {}
    for p in dirs:
        for path in p.glob("*.json"):
            require(path.name not in actual,"Duplicate result")
            actual[path.name] = path
    files = {f"g{g:02d}-{v}.json" for g in range(1,11) for v in STATES}
    require(files==set(actual)=={p.name for p in refs.glob("*.json")},"Coverage")
    rows = []
    for g in range(1,11):
        row = dict(group=g,ranks=list(range(5*g-4,5*g+1)),seed=20270800+10*g)
        arrivals = None
        for state in STATES:
            name = f"g{g:02d}-{state}.json"
            raw = json.loads(actual[name].read_bytes())
            prediction = json.loads((refs/name).read_bytes())
            d = ref.check(raw,prediction)
            p = d["plan"]
            require((p["series"],p["index"],p["ranks"],p["seed"],p["knownS"])==
                    ("rehearsal",2,row["ranks"],row["seed"],0) and not p["removed"] and not d["requests"],
                    "Schedule")
            r = d["report"]
            require(("expressCart" in r)==(state=="cart") and ("priority" in r)==(state!="base")
                    and "heavyZone" in r,"Pilot feature mix")
            require(arrivals is None or d["arrivals"]==arrivals,"Input changed between states")
            arrivals = d["arrivals"]
            early = sorted(t for box,t in zip(d["ids"],arrivals,strict=True) if not box.startswith("O03-"))
            rush = sorted(t for box,t in zip(d["ids"],arrivals,strict=True) if box.startswith("O03-"))
            row["gapS"] = min((FIRST-1)//len(early),ref.road.grid.CLOCK.arrival_gap)
            require(early==[row["gapS"]*j for j in range(1,len(early)+1)]
                    and rush==[FIRST+j*ref.road.grid.CLOCK.arrival_gap for j in range(len(rush))],"Arrival timing")
            info = prior.summary(d)
            info["doorBusyS"] = [a["busyS"] for a in r["doorArms"]]
            info["lastIntakeS"] = max(int(x.split("|")[1]) for x in d["events"]
                                      if x.split("|")[2] in ("Collect","Unload"))
            if state=="cart":
                c = r["expressCart"]
                require(c["claims"]==["0|O03"] and c["collected"]==len(rush)-r["orders"][RUSH]["held"],
                        "Wrong cart collection")
                info["cart"] = dict(steps=len(c["moves"]),trips=len(c["cycles"]),
                                    scanS=c["scanS"],retries=c["retries"],forced=c["forced"])
            row[state] = info
        row["priorityVsBase"] = delays(row["base"],row["priority"])
        row["cartVsPriority"] = delays(row["priority"],row["cart"])
        row["cartVsBase"] = delays(row["base"],row["cart"])
        row["extraBusyS"] = sum(row["cart"]["doorBusyS"])-sum(row["priority"]["doorBusyS"])
        require(row["extraBusyS"]==row["cart"]["cart"]["scanS"],"Unattributed door time")
        rows.append(row)
    return rows


def render(rows):
    failed = [(r["group"],s) for r in rows for s in STATES if not all(r[s]["checks"])]
    doc = dict(schema="express-cart/1",pilot=True,classes=ref.ranking.PILOT,failed=failed,rows=rows)
    md = ["# Express cart pilot", "",
          "Ten local groups of five tuning orders. Heavy hardware is the same in all runs. "
          "The urgent order starts arriving last at 900 s. Earlier arrivals are compressed to fit before it. "
          "The baseline uses neither priority nor E1. Compare priority alone with priority plus E1.",
          "",f"Failed runs out of {3*len(rows)} = {len(failed)}. All clocks are in model seconds. "
          "Extra busy time counts scanning on both intake arms. Last intake includes any queueing changes.",
          "","| Group | Gap | Urgent shipment, base / priority / cart | E1 trips | Extra busy | "
          "Last intake, base / priority / cart | Other orders later vs priority | Gross delay vs priority |",
          "|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for row in rows:
        clocks = " / ".join(str(row[s]["orders"][RUSH]["shippedS"]) for s in STATES)
        last = " / ".join(str(row[s]["lastIntakeS"]) for s in STATES)
        z = row["cartVsPriority"]
        md.append(f"| {row['group']} | {row['gapS']} | {clocks} | {row['cart']['cart']['trips']} | "
                  f"{row['extraBusyS']} | {last} | {z['othersLater']} | {z['othersDelayS']} |")
    md.extend(["","## Both gains and delays","","| Contrast | Urgent earlier | Same | Later | Urgent net saved | "
               "Other earlier | Other gains | Other later | Other delays |","|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for label,key in (("Priority vs base","priorityVsBase"),("Cart vs priority","cartVsPriority"),("Cart vs base","cartVsBase")):
        values = [r[key] for r in rows]
        saved = [z["urgentSavedS"] for z in values]
        sums = [sum(z[k] for z in values) for k in ("othersEarlier","othersSavedS","othersLater","othersDelayS")]
        md.append("| "+" | ".join(map(str,[label,sum(s>0 for s in saved),saved.count(0),sum(s<0 for s in saved),
                                             sum(saved),*sums]))+" |")
        doc[key] = dict(urgentSavedS=saved,otherEarlier=sums[0],otherSavedS=sums[1],
                        otherLater=sums[2],otherDelayS=sums[3])
    md.extend(["","## Per order","","Positive delay means a later truck. Negative means an earlier one.",
               "","| Group | Rank | Class | Shipment, base / priority / cart | Delay, priority vs base | "
               "Delay, cart vs priority | Delay, cart vs base |","|---:|---:|---|---:|---:|---:|---:|"])
    for row in rows:
        for j,(rank,kind) in enumerate(zip(row["ranks"],ref.ranking.PILOT,strict=True)):
            clocks = " / ".join(str(row[s]["orders"][j]["shippedS"]) for s in STATES)
            z = [row[k]["delayS"][j] for k in ("priorityVsBase","cartVsPriority","cartVsBase")]
            md.append("| "+" | ".join(map(str,[row["group"],rank,kind,clocks,*z]))+" |")
    return ((json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n").encode("ascii"),
            ("\n".join(md)+"\n").encode("ascii"))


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
    print("Local groups",len(rows),"failed runs",len(doc["failed"]),"extra busy",sum(x["extraBusyS"] for x in rows))
    for key in ("priorityVsBase","cartVsPriority","cartVsBase"):
        print(key,doc[key])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare",type=Path)
    mode.add_argument("--compare",type=Path,nargs='+')
    mode.add_argument("--write",type=Path,nargs='+')
    args = cli.parse_args()
    if args.prepare:
        prepare(args.prepare)
    else:
        paths = args.compare or args.write
        report(paths[0],paths[1:],bool(args.write))


if __name__=="__main__":
    main()
