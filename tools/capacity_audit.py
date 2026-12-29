"""Audit matched capacity histories without calling a route, scheduler or packing decision."""
from collections import Counter
from hashlib import sha256
import json
from math import isfinite

from freeze_p1 import require
import flow_pilot_audit as audit
import supply_report


def integers(values):
    return all(type(x) in (int,float) and isfinite(x) and x==int(x) for x in values)


def controls(group,i,item):
    require(item["label"]=="pilot" and item["group"]==group and type(item["index"]) is int and
            item["index"]==i and integers(item["control"]) and type(item["rackS"]) is int,"Pilot identity")
    v = list(map(int,item["control"]))
    if group=="synthetic":
        seed = 2027570000+i
        p = audit.ref.draw(512,seed)
        expected = [1,1,0,3+p[0]%5,0,2+p[1]%5,1-i%2,0,0,seed]
        duration = 30+6*(p[2]%6)
    else:
        g = (i-1)//150
        fleet = (i-1)//30%5+3
        width = (i-1)//6%5+2
        expected = [g+1,1,0,fleet,0,width,0,0,0,2027470100+300*g]
        duration = 30+6*((i-1)%6)
    require(v==expected and duration==item["rackS"],"Pilot controls")
    return v,duration


def rack_work(events,reported,duration):
    busy = [0]*len(audit.grid.ISLANDS)
    next_free = [0]*len(busy)
    incoming,stored = {},{}
    counts = Counter()
    for _,tick,kind,arm,box,_,_,where,_ in events:
        t = int(tick)
        if kind=="Drop" and where.endswith("-IN"):
            require(box not in incoming and box not in stored,"Repeated rack arrival")
            incoming[box] = where[:-3],t
        if kind not in ("Retrieve","Shelve"):
            continue
        k = int(arm[1:])-1
        require(0<=k<len(busy) and arm=="K"+str(k+1) and t-duration>=next_free[k],"Overlapping rack work")
        next_free[k] = t
        busy[k] += duration
        if kind=="Shelve":
            origin,start = incoming.pop(box,("",-1))
            stored[box] = arm,t
            key = "shelved"
            require(audit.grid.SLOTS.get(where)==k+1,"Storage location")
        else:
            key = "retrieved" if box in stored else "passed"
            origin,start = (stored if box in stored else incoming).pop(box,("",-1))
            require(where==arm+"-OUT","Rack exit")
        require(arm==origin and start<=t-duration,"Rack custody clock")
        counts[k,key] += 1
    require(not incoming and not stored and len(reported)==len(busy),"Unresolved rack inventory")
    for k,r in enumerate(reported):
        require(r["busyS"]==busy[k] and all(counts[k,key]==r[key] for key in
                ("shelved","retrieved","passed")),"Rack accounting")
    return [sum(counts.values()),sum(busy),max(busy)]


def totals(d,control,seconds):
    r = d["report"]
    ev = [line.split("|") for line in d["events"]]
    require(ev and all(len(t)==9 for t in ev),"Event fields")
    audit.clocked(d,control,ev)
    held,manual = audit.inventory(d,ev)
    require(not manual and not d["calls"] and not d["requests"] and
            not d["bargains"] and not d["problemIds"],"Unexpected intervention")
    flags = d["checks"]
    require(not flags["issues"] and not any(flags["flags"]) and all(not flags[f] for f in
            ("lost","duplicate","unstable","collisions","mismatches","armMoves","computeS")),"Replay issues")
    work = rack_work(ev,r["rackArms"],seconds)
    busy = [0]*control[3]
    free = [0]*control[3]
    for job in d["jobs"]:
        fields = job.split("|")
        j = int(fields[1])-1
        t,pick,last = map(int,fields[7:10])
        require(0<=j<len(free) and free[j]<=t<=pick<=last,"Robot interval")
        free[j] = last
        busy[j] += last-t
    require(busy==r["busyS"] and len(d["tracks"])==len(busy),"Fleet accounting")
    orders = r["orders"]
    loaded = [o for o in orders if o["state"]=="Shipped"]
    require(loaded and all(o["state"] in ("Shipped","Empty") for o in orders),"Incomplete order")
    depart = [int(e[1]) for e in ev if e[2]=="Depart"]
    require(all(o["shippedS"] in depart for o in loaded),"Departure record")
    clock = int(ev[-1][1])
    ship = max(o["shippedS"] for o in loaded)
    seal = max(int(e[1]) for e in ev if e[-1]=="closed")
    require(clock==r["endS"] and seal==max(o["closedS"] or 0 for o in orders) and
            seal<=ship<=clock,"Warehouse time")
    due = sum(max(0,o["shippedS"]-o["dueS"]) for o in loaded)
    views = dict(r,priority=dict(admissions=d["admissions"]))
    use = supply_report.metrics(dict(d,report=views))
    return [clock,ship,seal,due,use["waitS"],use["emptyS"],sum(busy),*work,len(d["jobs"]),len(ev),
            sum(o["pallets"] for o in orders),held,sum(o["shipped"] for o in loaded)]


def check(group,i,source,observed,expected):
    v,dt = controls(group,i,observed["spec"])
    require(observed["spec"]==expected["spec"] and observed["status"]==expected["status"] and
            observed["status"] in ("ok","stalled"),"Trial status")
    require(observed["caseSha"]==expected["caseSha"],"Trial digest")
    row = (v[0],v[3],v[5],dt)
    if observed["status"]=="stalled":
        require("metrics" not in observed and "trace" not in observed,"Unfinished trial")
        return row,None,None
    d = audit.normalize(observed["trace"])
    audit.check_input(d,source,dict(stage="capacity",control=v,swaps=[]))
    require(observed["caseSha"]==sha256(f'pilot|{group}|{i}|{dt}|{d["inputSha"]}'.encode()).hexdigest(),
            "Receipt identity")
    values = totals(d,v,dt)
    require(integers(observed["metrics"]) and observed["metrics"]==values,"Pilot metrics")
    audit.independent(d,expected["trace"])
    require(d["report"]["rackArms"]==expected["trace"]["report"]["rackArms"],"Reference rack work")
    # Only the initial layout and arrival schedule must be invariant within a treatment block.
    plans = sorted(s.split("|",1)[1] for s in d["decks"] if s.split("|")[2]=="plan")
    require(plans,"Missing fixed plans")
    digest = sha256(json.dumps([plans,d["ids"],d["arrivals"]],separators=(",",":")).encode()).hexdigest()
    return row,values,digest
