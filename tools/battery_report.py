"""Paired tuning workloads using both v38 arrival modes and priority on."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

from freeze_p1 import require
import priority_report as old
import reference_battery as ref

ROOT = old.ROOT
flow = old.flow
STATES = ("full","half","thirty","mixed")
OUTPUT = ROOT/"results"/"p4_battery.md"


def charge(g,mode):
    n = len(ref.base.faults.sim.HOMES)
    if mode=="mixed":
        levels = [10,15,20,30,50,80,100]
        assert len(levels)==n
        indexes = flow.orders.seeded_order(n,20284290+g)
        return [ref.CAPACITY*levels[i-1]//100 for i in indexes]
    return [ref.CAPACITY*dict(full=100,half=50,thirty=30)[mode]//100]*n


def worker(job):
    folder,source,g,index = job
    mode = old.MODES[index-1]
    from battery_model import Batteries
    for setting in STATES:
        data,plan = old.plan_for(source,g,index)
        data["battery"] = dict(start=charge(g,setting))
        r = flow.build(source,index,"rehearsal",prepared=(data,plan),fixed=[],
                       priority=old.ref.Ranking,battery=Batteries)
        name = f"g{g:02d}-{mode}-{setting}.json"
        with (folder/name).open("x",encoding="ascii",newline="\n") as f:
            json.dump(r,f,separators=(",",":"),allow_nan=False)
    return f"Group {g} {mode} generated."


def prepare(folder):
    folder.mkdir(exist_ok=False,parents=True)
    path = ROOT/"data"/"raw"/flow.local.DATA_NAME
    source = flow.dataset(path,"rehearsal")
    work = [(folder,{k:source[k] for k in range(5*g-4,5*g+1)},g,i)
            for g in range(1,11) for i in (1,2)]
    with ProcessPoolExecutor(6) as pool:
        for name in pool.map(worker,work):
            print(name,flush=True)
    require(flow.local.file_digest(path)==flow.local.DATA_SHA256,"Input file changed.")


def collect(reference,folder):
    frozen = json.loads((ROOT/"results"/"p4_priority.json").read_bytes())["rows"]
    history = {(a["group"],a["mode"]):a for a in frozen}
    names = set()
    result = []
    for g in range(1,11):
        for index,mode in enumerate(old.MODES,1):
            prior = history[g,mode]
            schedule = None
            for state in STATES:
                name = f"g{g:02d}-{mode}-{state}.json"
                names.add(name)
                raw = json.loads((folder/name).read_bytes())
                expected = json.loads((reference/name).read_bytes())
                d = ref.check(raw,expected)
                plan = d["plan"]
                require(plan["index"]==index and plan["series"]=="rehearsal" and plan["stock"]==(index==1)
                        and plan["ranks"]==prior["ranks"] and plan["seed"]==prior["seed"]
                        and not d["requests"] and not d["choices"],"Incorrect sample")
                require(schedule is None or schedule==d["arrivals"],"Arrival clocks changed")
                schedule = d["arrivals"]
                if state=="full":
                    require(old.summary(d)["evidence"]==prior["on"]["evidence"],"Full-charge baseline changed")
                r = d["report"]
                b = r["battery"]
                require(min(b["minimum"])>0 and len(b["holds"])==len(b["ready"])
                        and len(b["last"])==len(charge(g,state)) and "priority" in r,"Incomplete accounting")
                require(raw["initial"]==charge(g,state),"Changed starting energy")
                result.append([g,mode,state,r["endS"],max(x["shippedS"] or 0 for x in r["orders"]),
                               sum(b["sessions"]),len(b["holds"]),sum(b["seconds"]),min(b["minimum"]),
                               int(all(d["conditions"]))])
    for p in (reference,folder):
        require(names=={x.name for x in p.glob("*.json")},"Unexpected pilot evidence")
    return result


def render(rows):
    lines = ["# Battery pilot","","Local tuning orders only. The ten groups of five from the priority pilot "
             "each run in two modes with priority on. All four starting profiles use the same arrivals. "
             "Mixed uses 10, 15, 20, 30, 50, 80 and 100 percent assigned by permutation seed 20284290 + group.",
             "","End includes mandatory recharge after the last delivery. Departure is the latest shipment. "
             "Sessions count positive home recharge intervals separated by at least one noncharging second. "
             "Forced counts mandatory admissions, including returns. Charge time sums robot-seconds. "
             "Minimum is remaining energy in units. These are pilot observations only.","",
             "| Start | Runs | Total end (s) | Total departure (s) | Sessions | Forced | Charge time (s) | Minimum | Passed |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for state in STATES:
        subset = [r for r in rows if r[2]==state]
        values = [state,len(subset),*[sum(r[j] for r in subset) for j in range(3,8)],
                  min(r[8] for r in subset),sum(r[9] for r in subset)]
        lines.append("| "+" | ".join(map(str,values))+" |")
    lines.extend(["","## Per warehouse","","| Group | Mode | Start | End (s) | Departure (s) | Sessions | Forced | "
                  "Charge time (s) | Minimum | Passed |","|---:|---|---|---:|---:|---:|---:|---:|---:|---:|"])
    lines.extend("| "+" | ".join(map(str,r))+" |" for r in rows)
    return ("\n".join(lines)+"\n").encode("ascii")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--prepare",type=Path)
    action.add_argument("--compare",type=Path,nargs=2)
    action.add_argument("--write",type=Path,nargs=2)
    a = cli.parse_args()
    if a.prepare:
        prepare(a.prepare)
        return
    rows = collect(*(a.write or a.compare))
    payload = render(rows)
    require(len(payload)<=131072 and OUTPUT.resolve()==OUTPUT,"Report path or size")
    if a.write:
        with OUTPUT.open("xb") as f:
            f.write(payload)
    require(OUTPUT.read_bytes()==payload,"Report mismatch")
    print("Battery pilot runs",len(rows),"failed",sum(1-r[9] for r in rows))
    print("\n".join(payload.decode().splitlines()[8:12]))


if __name__=="__main__":
    main()
