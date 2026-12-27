"""Independent checks on historical receipts, inputs and final traces only."""
import math
import reference_stall as ref
import reference_supply as supply

flow = ref.flow
need = flow.require
grid = ref.grid


def exchange(d):
    """Identify re-admissions in the same dispatch round and verify each pair."""
    report = d["report"]
    admissions = flow.items(report["priority"]["admissions"])
    need(admissions==flow.items(report["heavyZone"]["admissions"]),"Conflicting lane histories")
    seen = {}
    n = i = 0
    while i<len(admissions):
        stamp,j,pid = admissions[i].split("|")
        key = (stamp,j)
        i += 1
        if key not in seen:
            seen[key] = pid
            continue
        need(i<len(admissions),"Half an exchange")
        time,k,other = admissions[i].split("|")
        i += 1
        need(time==stamp and int(k)>int(j) and pid!=other and seen[key]==other
             and seen.get((time,k))==pid,"Unpaired re-admission")
        n += 1
        for lane,deck in ((int(j),pid),(int(k),other)):
            clock = int(time)
            unit = "A"+str(lane)
            down = False
            slots = {}
            blocked = set()
            current = None
            for line in d["decks"]:
                when,p,_,built,*boxes = line.split("|")
                if int(when)<=clock and p==deck:
                    need(int(built)==0,"Exchange on a started deck")
                    current = [b.split(",")[0] for b in boxes[:grid.FEED_COUNT]]
            need(current and len(set(current))==grid.FEED_COUNT,"Incomplete deck")
            heavy = flow.items(report["heavyZone"]["heavyOrders"])
            group = int(deck.split("-")[0][1:])-1
            need(not heavy[group] or lane==grid.ARM_COUNT,"Wrong arm class")
            for line in d["events"]:
                _,time_s,op,u,b,pallet,_,place,_ = line.split("|")
                if int(time_s)>clock:
                    break
                if op in ("RobotFailure","RobotRecovery") and u==unit:
                    down = op=="RobotFailure"
                if op=="Place" and pallet==deck:
                    raise ValueError("Exchange on a started deck")
                if op=="RecallRequest":
                    blocked.add(b)
                if op=="Drop" and place in grid.FEEDS[lane]:
                    slots[place] = b
                elif op in ("Pick","Place","Return","Collect","Sort"):
                    slots = {k:v for k,v in slots.items() if v!=b}
            need(not down,"Exchange during outage")
            need(set(slots.values())==set(current) and not blocked.intersection(current),"Foreign window")
            for line in d["jobs"]:
                _,_,b,_,_,_,_,start,_,end,_,_ = line.split("|")
                if b in current:
                    need(not int(start)<=clock<int(end),"Exchange during transfer")
        seen[key],seen[time,k] = pid,other
    return n


def compare_side(actual,expected):
    for key in ("log","items","endS","busyS"):
        value = flow.matrix(actual[key]) if key in ("items","log") else actual[key]
        need(value==expected[key],"Oversize "+key)
    routes = flow.matrix(actual["legs"])
    need(len(routes)==len(expected["legs"]),"Oversize route count")
    for a,b in zip(routes,expected["legs"],strict=True):
        need(len(a)==len(b) and all(math.isclose(u,v,rel_tol=0,abs_tol=1e-7)
                                    for u,v in zip(a,b,strict=True)),"Oversize route")


def compare(raw,row):
    expected = row["reference"]
    d = supply.check(raw,expected)
    need(d["faultChecks"]==ref.ref.conditions(d) and all(d["faultChecks"]),"Independent flow checks")
    report = d["report"]
    side = bool(row["side"])
    need(("side" in d)==side,"Missing side route")
    if side:
        compare_side(d["side"],expected["side"])
    if row["family"]=="opposed":
        need(d["opposing"]==expected["opposing"],"Reciprocal route")
    obs = d["proof"]
    need(obs["home"]==ref.reachable() and obs["requests"]==len(row["asks"])==len(d["requests"])
         and obs["calls"]==len(d["calls"]) and obs["ticks"]==len({e.split("|")[1] for e in d["events"]}),
         "Progress premises")
    need(obs["feed"]==sum(e.split("|")[2]=="Place" for e in d["events"]) and
         obs["input"]==sum(j.startswith("Store|") for j in d["jobs"]) and
         obs["output"]==sum(j.split("|")[-2] in grid.RACK_OUT.values() for j in d["jobs"]),"Transfer counts")
    jobs = []
    for job in d["jobs"]:
        _,rob,b,_,_,_,_,start,_,end,_,_ = job.split("|")
        jobs.append((None,int(rob),b,None,None,int(start),None,int(end)))
    end = report["endS"]
    tracks = [ref.track(i,v) for i,v in enumerate(d["tracks"],1)]
    need(all(len(p)==end+1 for p in tracks),"Track horizon")
    actual = ref.profile(d["events"],tracks,jobs,row["battery"],end,False,
                         manual=report.get("faults",{}).get("handling",[]),
                         retained=report.get("changes",{}).get("kept",[]))
    need(actual==row["progress"]==d["progress"] and not any(actual["flags"]),"Stall replay")
    return dict(exchanges=exchange(d),events=len(d["events"]),jobs=len(jobs),side=int(side),
                reciprocal=int("opposing" in d),ticks=obs["ticks"],calls=obs["calls"],requests=obs["requests"])
