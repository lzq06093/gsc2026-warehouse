"""Progress checks and reference execution, with no evaluation inputs."""
from collections import Counter
from itertools import groupby
from pathlib import Path
import json
import math
import re
from functools import lru_cache

import stall_cases as cases
from freeze_p1 import require

grid = cases.GRID
flow = cases.FLOW
ref = cases.ref
LIMIT = 3600
BELTS = list(grid.DOORS)+list(grid.RACK_IN.values())+list(grid.RACK_OUT.values())
MOVES = {"BoxArrival","Unload","Pick","Drop","Shelve","Retrieve","Sort","Place","Return","Fetch",
         "Collect","CartSwap","Convey","Load","Depart","ManualRack","ManualStore"}
STAGES = {p for a in grid.FEEDS.values() for p in a}
FIXTURE = ref.FIXTURE.with_name("stall.json")


@lru_cache(maxsize=1)
def reachable():
    # Check each ordinary robot can return to its own home without using
    # any other home once temporary closures have ended.
    count = 0
    for home in grid.HOMES.values():
        free = grid.CELLS-(set(grid.HOMES.values())-{home})
        seen = {home}
        stack = [home]
        while stack:
            for p in grid.NEAR[stack.pop()]:
                if p in free and p not in seen:
                    seen.add(p)
                    stack.append(p)
        require(free==seen,"Home is unreachable")
        count += len(free)
    return count


def opposing(seed):
    a,b = flow.orders.seeded_order(len(grid.FEEDS[1]),seed+84000)[:2]
    left = grid.STOPS[grid.FEEDS[1][a-1]]
    right = grid.STOPS[grid.FEEDS[2][b-1]]
    tracks = {1:[left],2:[right]}
    times = grid.settle(tracks,0,{1:[right],2:[left]})
    require(set(times)=={1,2},"Mutual cell request did not resolve")
    for r,target in ((1,right),(2,left)):
        require(grid.at(tracks[r],times[r][0])==target and tracks[r][-1]==grid.HOMES[r],"Exchange route")
    for t in range(max(map(len,tracks.values()))):
        require({grid.at(tracks[1],t),grid.at(tracks[1],t+1)}.isdisjoint(
                 {grid.at(tracks[2],t),grid.at(tracks[2],t+1)}),"Opposing tracks collide")
    return dict(positions=[list(left),list(right)],times=[times[1][0],times[2][0]],
                paths=[grid.encode(tracks[j]) for j in (1,2)])


class Observer:
    """Check preconditions at dispatch. Never make a routing decision."""
    def __init__(self):
        self.checked = Counter()
        self.broken = Counter()
        self.last = {}
        self.clock = -1
        self.waits = {}
        self.max_wait = 0
        self.episodes = 0

    def __call__(self,t,plans,stacked,lanes,queues,members,reserved,assigned,worker,requests,returning,
                 locations,arms,paths,events,jobs):
        self.clock = t
        self.events,self.paths,self.jobs = events,paths,jobs
        self.checked["ticks"] += 1
        for k in grid.ISLANDS:
            for b in queues[grid.RACK_IN[k]]:
                self.checked["input"] += 1
                if assigned.get(b) not in grid.SLOTS or grid.SLOTS[assigned[b]]!=k:
                    self.broken["input"] += 1
            for b in queues[grid.RACK_OUT[k]]:
                self.checked["output"] += 1
                if b not in reserved.values() and b not in returning:
                    self.broken["output"] += 1
        blocked = []
        for p,j in lanes.items():
            if stacked[p]>=len(plans[p]):
                continue
            head = members(p,plans[p][stacked[p]:stacked[p]+1])[0]
            spots = [reserved.get(code) for code in grid.FEEDS[j]]
            self.checked["feed"] += 1
            if head not in spots and None not in spots:
                self.broken["feed"] += 1
                blocked.append((j,head,spots))
        waiting = {(j,head) for j,head,_ in blocked}
        for key in list(self.waits):
            if key not in waiting:
                self.max_wait = max(self.max_wait,t-self.waits.pop(key))
        for key in waiting-self.waits.keys():
            self.waits[key] = t
            self.episodes += 1
        count = sum(bool(arm and arm[0] in ("Stand","Fetch","Recall")) for arm in arms.values())
        self.checked["exclusive"] += 1
        if count>1:
            self.broken["exclusive"] += 1
        self.last = dict(clock=t,blocked=blocked,lanes=dict(lanes),positions=dict(locations),
                         pending=[b for b,v in requests.items() if v[4] is None])


def track(j,text):
    x,y = grid.HOMES[j]
    out = [(x,y)]
    for n,d in re.findall(r"(\d+)([NEWS.])",text):
        for _ in range(int(n)):
            x += int(d=="E")-int(d=="W")
            y += int(d=="N")-int(d=="S")
            out.append((x,y))
    return out


def profile(events,paths,jobs,battery,end,unfinished,over=False,manual=(),retained=()):
    """Replay gaps with a runnable physical backlog. Half-open time intervals."""
    timeline = [(int(x[1]),x[2],x[3],x[4],x[5],x[6],x[7],x[8]) for x in (e.split("|") for e in events)]
    stopped = {}
    outages = [[] for _ in paths]
    suppress = bytearray(end)
    def exclude(x,y):
        a,b = max(x,0),min(y,end)
        if b>a:
            suppress[a:b] = b"\1"*(b-a)
    def close(u,t):
        if u in stopped:
            a = stopped.pop(u)
            exclude(a,t)
            if u.startswith("R"):
                outages[int(u[1:])-1].append((a,t))
    retire = {}
    for t,op,u,*_ in timeline:
        if op=="RobotFailure" and u not in retire:
            if u in stopped:
                close(u,t)
            stopped[u] = t
        if op=="RobotRecovery":
            if stopped.get(u)!=t:
                close(u,t)
        if op=="Rescue":
            close(u,t)
            if u.startswith("R"):
                retire[u] = t
        if op in ("ManualStore","ManualRack"):
            exclude(t-ref.faults.HELP,t)
    for u in list(stopped):
        close(u,end)
    resets = {(u,t) for t,op,u,*_ in timeline if op in ("Pick","Drop")}
    longest = 0
    for j,path in enumerate(paths,1):
        fail = bytearray(end)
        for a,b in outages[j-1]:
            fail[a:b] = b"\1"*(b-a)
        last = retire.get("R"+str(j),end)
        q = (battery or {}).get("start",[46800]*len(paths))[j-1]
        streak = 0
        u = f"R{j}"
        for t in range(last):
            if (u,t) in resets:
                streak = 0
            prev,after = path[t],path[t+1]
            if prev==after:
                streak = 0
            else:
                streak += 1
                longest = max(longest,streak)
            if battery is not None and prev==after==grid.HOMES[j] and not fail[t]:
                if q<46800:
                    suppress[t] = 1
                q = min(46800,q+16)
            else:
                q -= 1
    # Only state transitions on the box ledger reset a quiet clock.
    current = {}
    known = set()
    closed = set()
    vehicles = {f'R{i+1}' for i in range(len(paths))}
    past = 0
    busy = False
    span = peak = begin = 0
    holds = {(int(a),u):[] for a,u,b,d in (s.split("|") for s in manual)}
    for line in manual:
        a,u,b,d = line.split("|")
        holds[int(a),u].append((b,d))
    def score(a,b):
        nonlocal span,peak,begin
        for tick in range(a,b):
            span = span+1 if busy and not suppress[tick] else 0
            if span>peak:
                peak,begin = span,tick+1-span
    def physical(time,group,where):
        progress = False
        for _,op,u,b,p,k,d,out in group:
            if op=="OrderArrival":
                known.add(k)
            elif op=="OrderChange":
                pass
            elif op=="Rescue":
                for key,target in holds.get((time,u),()):
                    where[key] = target
                    progress = True
            elif op in MOVES:
                if op=="Depart":
                    progress |= any(loc=="TRUCK" for loc in where.values())
                    for key in list(where):
                        if where[key]=="TRUCK":
                            where[key] = "SENT"
                elif b:
                    where[b] = d
                    progress = True
                elif p:
                    if op=="Convey":
                        closed.add(p)
                    if op=="Fetch":
                        closed.discard(p)
                    if op=="Load":
                        for key in list(where):
                            if where[key]==p:
                                where[key] = "TRUCK"
                    progress = True
        return progress
    for t,group in groupby(timeline,key=lambda x:x[0]):
        score(past,t)
        burst = list(group)
        if physical(t,burst,current):
            span = 0
        busy = any(loc in BELTS or loc in STAGES or loc in grid.wh.PORTS
                   or loc in vehicles or loc in grid.SLOTS and key.split("-")[0] in known and key not in retained
                   or "-P" in loc and loc not in closed and not loc.startswith("Q") for key,loc in current.items())
        past = t
    score(past,end)
    # Reconstruct FIFO contents rather than relying on a final live queue.
    where = {}
    lines = {k:[] for k in BELTS}
    failed = set()
    for t,group in groupby(timeline,key=lambda x:x[0]):
        if t>begin:
            break
        for e in group:
            _,op,u,b,p,k,d,out = e
            if op=="RobotFailure":
                failed.add(u)
            elif op=="RobotRecovery":
                failed.discard(u)
            prior = dict(where)
            physical(t,[e],where)
            for key,target in where.items():
                old = prior.get(key)
                if target!=old:
                    if old in lines:
                        lines[old].remove(key)
                    if target in lines:
                        lines[target].append(key)
    cars = []
    for j,path in enumerate(paths,1):
        u = f"R{j}"
        load = next((key for key,x in where.items() if x==u),"")
        task = next((job[2] for job in jobs if job[1]==j and job[5]<=begin<(job[7] or end+1)),"")
        state = "gone" if retire.get(u,end+1)<=begin else "down" if u in failed else "active" if task else "idle"
        cars.append("|".join(map(str,[u,*path[begin],state,task,load])))
    belts = [key+"|"+",".join(items) for key,items in lines.items()]
    flags = [bool(unfinished),bool(over or end>grid.CLOCK.limit),peak>=LIMIT,longest>=LIMIT]
    return dict(quietS=peak,startS=begin,endS=begin+peak,movingS=longest,flags=flags,robots=cars,belts=belts)


def run(row):
    orders = row["orders"]
    source = {k:tuple(tuple(b[:4]) for b in v["boxes"]) for k,v in zip(row["ranks"],orders,strict=True)}
    witness = Observer()
    script = [dict(x,lengthS=math.inf if x["lengthS"]==-1 else x["lengthS"]) for x in row["outages"]]
    data = dict(orders=orders,name="stall",robots=row["robots"],slotCount=row["slotCount"],stops=row["stops"],
                labels=row["labels"],recalls=[],arm=[],pallets=[],changes=row["edits"],outages=script,
                closures=row["closures"],approach=row["approach"],supply=row["supply"],battery=row["battery"],
                progress=witness)
    choices = []
    for group,i,t in row["asks"]:
        item = i+sum(len(o["boxes"]) for o in orders[:group-1])
        choices.append([2,2,item,t,t+1,t,1,1])
    plan = dict(series="rehearsal",index=3,knownS=0,stock=False,ranks=row["ranks"],
                removed=[],seed=20283900+row["index"],desired=["inbound"]*len(choices))
    from battery_model import Batteries
    try:
        raw = flow.build(source,3,"rehearsal",zone=ref.cart.ranking.heavy.Zone,
                         priority=ref.edit.Ranking if row["edits"] else ref.edit.policies(orders),
                         cart=ref.cart.road.Carrier if row["vehicle"] else None,prepared=(data,plan),
                         fixed=choices,edits=ref.edit.Changes,battery=Batteries,
                         fault=ref.faults.Failures if script or row["closures"] else None)
    except Exception as ex:
        if str(ex)=="rap:WarehouseStalled":
            return dict(problem="limit",summary=witness.last)
        raise
    if row["side"]:
        raw["side"] = cases.wide.collect(dict(orders=orders,events=raw["events"]),row["side"])
    r = raw["report"]
    unfinished = any(o["state"] not in ("Shipped","Cancelled","Empty") for o in r["orders"])
    unfinished |= any(a["endedS"] is None for a in raw["requests"])
    unfinished |= any(x in BELTS or x in STAGES or x in grid.wh.PORTS or re.fullmatch("R[0-9]+",x)
                      for x in witness.last["positions"].values())
    audit = profile(raw["events"],[track(i,v) for i,v in enumerate(raw["tracks"],1)],witness.jobs,row["battery"],
                    r["endS"],unfinished,manual=r.get("faults",{}).get("handling",[]),
                    retained=r.get("changes",{}).get("kept",[]))
    witness.checked.update(home=reachable(),requests=len(row["asks"]),calls=len(raw["calls"]))
    if len(raw["requests"])!=len(row["asks"]) or any(not (0<=x["takesS"]<=grid.CLOCK.limit)
                                                        for x in raw["calls"]):
        witness.broken["request"] += 1
    if row["family"]=="opposed":
        raw["opposing"] = opposing(row["seed"])
        witness.checked["opposing"] += 1
    if witness.waits:
        witness.broken["unresolved"] += len(witness.waits)
    problem = "stalled" if any(audit["flags"]) else ""
    return dict(problem=problem,progress=audit,reference=raw,checked=dict(witness.checked),
                violated=dict(witness.broken),summary=witness.last,
                blocked=dict(episodes=witness.episodes,maximumS=witness.max_wait))


EXAMPLES = (("opposed",3),("opposed",2),("tight",92),("blocked",3),("blocked",4),("blocked",5),
            ("mixed",1),("recall",2),("low",5))
REDUCED = FIXTURE.with_name("stall_reduced.json")


def fixture():
    import stall_panel
    import stall_search
    controls = [stall_panel.evidence(stall_search.make(name,i)) for name,i in EXAMPLES]
    delayed = cases.mutate(stall_search.make("opposed",3),2)
    controls.append(stall_panel.evidence(delayed))
    late = stall_search.make("mixed",1045)
    for step in (12,26,29,32,129,173):
        late = cases.mutate(late,step)
    controls.append(stall_panel.evidence(late))
    return (stall_search.encode(dict(schema="stall/1",cases=controls))+"\n").encode("ascii")


def reductions():
    import audit_stall
    import stall_search
    import reduce_stall
    entries = json.loads(REDUCED.read_bytes())["cases"]
    require([v["spec"]["index"] for v in entries]==list(range(3,201,4)),"Missing original stall")
    for r in entries:
        spec,before = r["spec"],r["before"]
        require(spec==stall_search.make("opposed",spec["index"]),"Reduced input drift")
        require(before["problem"]=="limit" and before["clock"]==grid.CLOCK.limit and
                before["index"]==spec["index"] and len(before["wait"])==2,"Historical stall")
        require(r["tried"]==sum(1 for _ in reduce_stall.candidates(spec))==17,"Incomplete reduction pass")
        value = run(spec)
        require(not value["problem"] and not value["violated"] and
                all(o["state"]=="Shipped" for o in value["reference"]["report"]["orders"]),
                "Unresolved reduced example")
        require(audit_stall.exchange(value["reference"])==1,"Exchange receipt missing")
    return len(entries)


def main():
    require(fixture()==FIXTURE.read_bytes(),"Stall fixture mismatch")
    print("Matched",len(EXAMPLES)+2,"stress controls and",reductions(),"reduced opposed examples.")


if __name__=="__main__":
    main()
