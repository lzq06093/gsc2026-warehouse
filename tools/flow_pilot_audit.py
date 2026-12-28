"""Replay a recorded treatment from its manifest, custody records and physical traces."""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
import math
import re

from fault_model import RESCUE
import reference_flow_experiments as ref
import reference_supply
import supply_report
from freeze_p1 import require
from run_local import number

grid,flow = ref.grid,ref.flow
vector,matrix = flow.items,flow.matrix
POLICIES = ref.METHODS
MOVES = {"MakeRoom","Shift","PlaceBack","Buffer","Extract"}
TASKS = {"Unload","Shelve","Retrieve","Drop","Place","Sort"}


def check_input(d,source,record):
    v = record["control"]
    require(len(v)==10 and all(number(x) and x==int(x) for x in v),"Integral control fields")
    v = list(map(int,v))
    original,plan,swaps,asks = ref.build_input(source,v)
    require(d["inputSha"]==ref.gate.stamp(original,plan,plan["ranks"],[ref.gate.pipe(*v)]),"Pilot input digest")
    require(matrix(d["swaps"])==matrix(record["swaps"])==swaps,"Wrong disjoint risk exchanges")
    require(d["arrivals"]==[b[4] for o in original["orders"] for b in o["boxes"]],"Arrival permutation")
    ids = [f"{o['orderId']}-{j:03d}" for o in original["orders"] for j in range(1,len(o["boxes"])+1)]
    require(d["ids"]==ids and len(set(ids))==len(ids),"Carton sequence")
    o = d["report"]["orders"]
    require(len(o)==len(original["orders"]) and all(x["orderId"]==y["orderId"] and x["dueS"]==y["dueS"]
            and x["boxes"]==len(y["boxes"]) for x,y in zip(o,original["orders"],strict=True)),"Order schedule")
    if record["stage"]!="S16":
        require([(q["boxId"],q["timeS"]) for q in vector(d["requests"])]==[(ids[i-1],t) for i,t in asks],
                "Changed burst")
    return original,plan


def normalize(d):
    for f in ("events","jobs","tracks","decks","bargains","calls","requests","admissions","problemIds"):
        d[f] = vector(d.get(f,[]))
    d["delay"] = matrix(d.get("delay",[]))
    return d


def repair_hold(d,control,events):
    """Reconstruct a cancelled permanent-failure trip from its custody receipts."""
    pending = Counter()
    if tuple(control[7:9])!=(2,3):
        return pending
    unit = "R"+str(ref.draw(control[3],int(control[-1])+11)[0])
    begin = grid.CLOCK.window
    end = begin+RESCUE
    trace = d["report"]["faults"]
    def times(kind):
        return [(int(e[1]),e[3],e[8]) for e in events if e[2]==kind]
    require(times("RobotFailure")==[(begin,unit,"")] and times("Rescue")==[(end,unit,"robot")]
            and not times("RobotRecovery") and vector(trace["retired"])==[unit],"Robot rescue clock")
    carrying = None
    for _,t,kind,r,b,_,_,place,_ in events:
        if r!=unit or kind not in ("Pick","Drop"):
            continue
        require(int(t)<=begin,"Transport after retirement")
        if kind=="Pick":
            require(carrying is None and place==unit,"Rescue pickup custody")
            carrying = (int(t),kind,r,b)
        else:
            require(carrying is not None and carrying[-1]==b,"Rescue drop custody")
            carrying = None
    receipts = vector(trace["handling"])
    held = vector(trace["held"])
    require(len(receipts)==trace["manualMoves"]==len(held)<=1 and
            sum(o["withHuman"] for o in d["report"]["orders"])==len(held),"Robot rescue quantity")
    if held:
        box = held[0]
        require(box in d["ids"] and receipts==[f"{end}|{unit}|{box}|HOLD"] and
                vector(trace["restart"])==[f"{begin}|{unit}|{box}|-1"] and
                not trace["reassignments"],"Manual transfer witness")
        i = d["ids"].index(box)
        require(d["locations"][i]=="HOLD" and not d["rejected"][i] and
                d["states"][i] not in ("Shipped","Returned"),"Staff custody")
        history = [e for e in events if e[4]==box]
        require(history and int(history[-1][1])<=begin,"Transfer chronology")
        if carrying is None:
            require(history[-1][2] in ("Unload","Retrieve"),"Transfer before pickup")
        else:
            require(carrying[-1]==box and history[-1][2:5]==["Pick",unit,box],"Transfer after pickup")
            pending[carrying] = 1
    else:
        require(carrying is None,"Unaccounted pickup")
    return pending


def clocked(d,control,events):
    _,_,design,fleet,limit,width,*_,seed = control
    schedule = {}
    task_ends = Counter()
    for line in d["jobs"]:
        fields = line.split("|")
        role,r,key = fields[:3]
        group = int(r),int(fields[7])
        require(group not in schedule and 1<=int(r)<=fleet,"Duplicate robot assignment")
        schedule[group] = fields
        for place in fields[10:12]:
            if place.startswith("F"):
                require(place in grid.FEEDS[int(place[1])][:width],"Feed prefix")
        for h,name in enumerate(("Pick","Drop")):
            task_ends[(int(fields[8+h]),name,"R"+r,key)]+=1
    actual = Counter((int(t),kind,r,b) for _,t,kind,r,b,*_ in events if kind in ("Pick","Drop"))
    require(task_ends+repair_hold(d,control,events)==actual,"Job completion clock")
    seen = [e for e in events if e[2]=="ServiceWait"]
    if not design or not limit:
        require(not d["delay"] and not seen,"Unexpected wait")
        return
    ids = d["ids"]
    stream = list(ref.pallet.uniform(len(ids)*8,seed+10))
    require(len(d["delay"])==len(schedule)*2,"Service count")
    waits = []
    resets = set()
    completed = set()
    for i,role,phase,r,begin,t,seconds,index in d["delay"]:
        require(1<=i<=len(ids) and role in range(1,5) and phase in (1,2),"Service identity")
        item = (r,begin,phase)
        require(item not in completed and (r,begin) in schedule,"Repeated service")
        completed.add(item)
        job = schedule[r,begin]
        require((job[0],job[2])==(("Store","Supply","Return","Reject")[role-1],ids[i-1]),"Service owner")
        k = ((i-1)*4+role-1)*2+phase
        require(index==k and seconds==int((1+limit)*stream[k-1]),"Service draw")
        require(t+seconds==int(job[phase+7]) and
                t-int(job[phase+6])>=(grid.CLOCK.pick if phase==1 else grid.CLOCK.drop),"Delayed service")
        if seconds:
            waits.append((t,"R"+str(r),job[2],job[10] if phase==1 else "R"+str(r)))
            resets.update((t,t+seconds))
    require(waits==[(int(e[1]),e[3],e[4],e[7]) for e in seen],"Wait observation or custody")
    require(len(resets)==d["report"]["reroutes"],"Route invalidation")


def plan_scores(d,source,design):
    labels = d["ids"]
    specs = {}
    true = []
    for k in range(5*design[0]-4,5*design[0]+1):
        boxes = source[k]
        true.extend(flow.orders.recall(len(boxes),.03,100000+k)[0])
        for b in boxes:
            specs[labels[len(specs)]] = b
    estimate = true.copy()
    for i,j in matrix(d["swaps"]):
        estimate[i-1],estimate[j-1] = true[j-1],true[i-1]
    a = reference_supply.fair(specs,d["decks"],dict(zip(labels,true,strict=True)))
    b = reference_supply.fair(specs,d["decks"],dict(zip(labels,estimate,strict=True))) if true!=estimate else a
    text = "\n".join(a["poses"])+"\n"
    return dict(trueErc=a["erc"],estimatedErc=b["erc"],initial=a["pallets"],
                layoutSha=sha256(text.encode("ascii")).hexdigest())


def compare_call(a,b):
    for k in ("timeS","palletId","station","takesS"):
        require(a[k]==b[k],"Arm call "+k)
    require(vector(a["wanted"])==b["wanted"],"Extracted target")
    rows = vector(a["steps"])
    require(len(rows)==len(b["steps"]),"Arm move count")
    for x,y in zip(rows,b["steps"],strict=True):
        require(set(x)==set(y),"Arm action fields")
        for k,v in y.items():
            if k=="legs":
                legs,v = vector(x[k]),vector(v)
                require(len(legs)==len(v),"Arm segment count")
                for a1,b1 in zip(legs,v,strict=True):
                    require(set(a1)==set(b1) and all(flow.packing.same(a1[z],t,1e-6 if z=="qDeg" else 0)
                            for z,t in b1.items()),"Arm trajectory")
            else:
                require(flow.packing.same(x[k],v,1e-6 if k=="yawDeg" else 0),"Arm action "+k)


def independent(d,oracle):
    require(oracle["status"]=="ok","Reference failure")
    for field in ("events","jobs","tracks","decks","bargains","ids","arrivals","inputSha","delay","requests"):
        require(d[field]==oracle.get(field,[]),"Different reference "+field)
    for key in ("orders","endS","reroutes","recalls","handoffs","moves","busyS"):
        require(d["report"][key]==oracle["report"][key],"Different report "+key)
    observed = dict(d["report"].get("faults",{}))
    if observed:
        for field in ("retired","held","handling","restart","reassignments","downtime"):
            observed[field] = vector(observed[field])
    require(observed==oracle["report"].get("faults",{}),"Different rescue ledger")
    require(d["admissions"]==oracle["report"]["heavyZone"]["admissions"],"Different lane assignment")
    require(len(d["calls"])==len(oracle["calls"]),"Extraction calls")
    for a,b in zip(d["calls"],oracle["calls"],strict=True):
        compare_call(a,b)


def inventory(d,events):
    report = d["report"]
    require(len(d["ids"])==len(d["states"])==len(d["locations"])==len(d["rejected"]),"Inventory lengths")
    returned = {q["boxId"] for q in d["requests"] if q["state"]=="Completed"}
    recalled = {q["boxId"] for q in d["requests"]}
    problems = set(d["problemIds"])
    require(len(problems)==len(d["problemIds"]),"Duplicate custody")
    require(len({e[0] for e in events})==len(events) and
            sorted(int(e[1]) for e in events)==[int(e[1]) for e in events],"Event identity or order")
    require(Counter(e[4] for e in events if e[2]=="BoxArrival")==Counter(d["ids"]),"Missing intake")
    manual = set(vector(report.get("faults",{}).get("held",[])))
    rejected = held = shipped = 0
    for b,state,place,bad in zip(d["ids"],d["states"],d["locations"],d["rejected"],strict=True):
        done = state=="Shipped"
        ret = state=="Returned" and (place=="RET" or b in problems)
        staff = place=="HOLD" and not bad
        screen = place=="HOLD" and bool(bad)
        require(done+ret+staff+screen==1 and not(done and b in recalled) and (b in returned)==ret,
                "Lost, duplicated, or recalled shipment")
        require(not (b in manual and not staff),"Manual custody mismatch")
        rejected += screen
        held += staff
        shipped += done
    orders = report["orders"]
    require(sum(o["shipped"] for o in orders)==shipped and sum(o["held"] for o in orders)==rejected,
            "Order totals")
    return rejected,held


def measures(d,source,v):
    events = [line.split("|") for line in d["events"]]
    require(all(len(e)==9 for e in events),"Event fields")
    clocked(d,v,events)
    reject,held = inventory(d,events)
    report = d["report"]
    charges = report["recalls"]
    checks = d["checks"]
    require(not checks["issues"] and not any(checks["flags"]) and
            not any(checks[x] for x in ("lost","duplicate","collisions","unstable","mismatches")),
            "Simulator audit failure")
    value = plan_scores(d,source,v)
    orders = report["orders"]
    seal = max([o["closedS"] or 0 for o in orders],default=0)
    idle = empty = -1
    if v[2]:
        finishes = [int(e[1]) for e in events if e[-1]=="closed"]
        require(finishes and seal==max(finishes),"Final seal time")
        q = supply_report.metrics(dict(d,report=dict(report,priority=dict(admissions=d["admissions"]))))
        idle,empty = q["waitS"],q["emptyS"]
    late = [max(0,o["shippedS"]-o["dueS"]) if o["shippedS"] is not None else 0 for o in orders]
    require(all(o["state"] in ("Shipped","Empty") and (o["shippedS"] is not None or o["state"]=="Empty")
                for o in orders),"Unfinished order")
    tally = Counter(e[-1] for e in events if e[2]=="Rescue")
    calls = [tally[c] for c in ("robot","intake","rack","outbound","cart")]
    calls.append(sum(e[-1]=="handedToHuman" and e[2]=="Recall" for e in events))
    physical = sum(1 for c in d["calls"] for step in vector(c["steps"]) if step["kind"] in MOVES)
    require(physical==checks["armMoves"],"Handling task count")
    requests = d["requests"]
    value.update(sealS=seal,pallets=sum(o["pallets"] for o in orders),
                 extra=charges["extraPallets"]+charges["splitPallets"],lateness=late,lateS=sum(late),
                 waitS=idle,emptyS=empty,calls=calls,manualMoves=len(vector(report.get("faults",{}).get("handling",[]))),
                 moves=physical+sum(e[2] in TASKS for e in events),human=sum(calls),rejected=reject,held=held,
                 requests=len(requests),completed=sum(q["state"]=="Completed" for q in requests),
                 endedS=requests[0]["endedS"] if len(requests)==1 and requests[0]["state"]=="Completed" else -1,
                 events=len(events),jobs=len(d["jobs"]),reroutes=report["reroutes"],lost=0,duplicate=0,
                 collisions=0,stalled=False,negotiationS=checks["computeS"])
    return value


def check_metrics(m,want,seconds):
    require(set(m)==set(want)|{"simulationS"},"Metric fields")
    require(number(m["simulationS"]) and 0<=m["negotiationS"]<=m["simulationS"]<=seconds,"Compute clocks")
    for k,x in want.items():
        if k in ("trueErc","estimatedErc"):
            require(number(m[k]) and abs(m[k]-x)<=1e-10,"Wrong "+k)
        else:
            require(m[k]==x,"Wrong "+k)


def e3(rows):
    require(len(rows)==3 and tuple(q["method"] for q in rows)==POLICIES,"Method roster")
    require(len({q["inputSha"] for q in rows})==1,"Different paired input")
    good = [q["status"]=="ok" for q in rows]
    values = [q["metrics"] for q in rows]
    require(len({q["layoutSha"] for q,ok in zip(values,good) if ok})<=1,"Different initial poses")
    require(len({q["initial"] for q,ok in zip(values,good) if ok})<=1,"Different initial pallet count")
    costs = [q["trueErc"] for q,ok in zip(values,good) if ok]
    require(not costs or max(costs)-min(costs)<=1e-10,"Different initial ERC")
    differences = [values[2]["sealS"]-values[j]["sealS"] if good[j] and good[2] else [] for j in (0,1)]
    return dict(name="twowayMinusFixedSealS",available=good[0] and good[2],
                differenceS=differences[0],versusOnewayS=differences[1])


def pair(control,trial,slot,ids):
    if not slot[2] or control["status"]!="ok" or trial["status"]!="ok":
        return [None]*4
    a,b = control["metrics"],trial["metrics"]
    owner = int(ids[slot[2]-1][1:3])-1
    elapsed = b["endedS"]-slot[5] if b["endedS"]>=slot[5] else None
    other = sum(y-x for i,(x,y) in enumerate(zip(a["lateness"],b["lateness"],strict=True)) if i!=owner)
    return [elapsed,b["moves"]-a["moves"],other,b["pallets"]-a["pallets"]]


def observe_target(d,t):
    q = d["requests"]
    require(len(q)==1 and q[0]["boxId"]==d["ids"][t[2]-1] and q[0]["timeS"]==t[5],
            "Target or midpoint changed")
    request = [line.split("|") for line in d["events"] if "|RecallRequest|" in line]
    require(len(request)==1 and request[0][4]==q[0]["boxId"] and int(request[0][1])==t[5],"Withdrawal timestamp")
    location = request[0][7]
    kind = t[1]
    accepted = (not location,location.startswith(("IN-","B")),location in grid.SLOTS,
                location.startswith("R") and location!="RET",location.startswith("F"),
                "-P" in location,"-P" in location)
    states = ({"expected"},{"inbound"},{"stored"},{"storing","supplying"},{"staged"},{"stacking"},{"closed","loading"})
    require(accepted[kind-1] and q[0]["stage"] in states[kind-1],"Request outside intended location")
    if kind==4:
        require(any(j[2]==q[0]["boxId"] and int(j[8])<=t[5]<int(j[9])
                    for j in (row.split("|") for row in d["jobs"])),"No vehicle custody")
    if kind==7:
        require(not any(e[2]=="Load" and e[5]==location and int(e[1])<=t[5]
                        for e in (line.split("|") for line in d["events"])),"Already loaded")
    require(1<=t[7]<=t[6],"Selection outside the pre-draw pool")
    require(t[4]-t[3]>=4 and t[5]==(t[3]+t[4])//2,"Short dwell or changed midpoint")


def verify_case(entry,source,lookup,oracle=None):
    stage,n = entry["stage"],entry["index"]
    control = ref.recipe(stage,n)
    require(entry["label"]=="pilot" and entry["group"]=="tuning" and control==entry["control"],"Trial identity")
    rows = vector(entry["runs"])
    require(len(rows)=={"S14":3,"S15":1,"S16":22}[stage],"Missing run")
    targets = entry["targets"]
    if oracle is not None:
        require((oracle["stage"],oracle["index"],oracle["label"])==(stage,n,"pilot") and
                oracle["control"]==control and oracle["targets"]==targets and
                sorted(map(int,oracle["rows"]))==ref.sample(stage,n),"Changed control sample")
    ids = []
    counts = Counter()
    for k,row in enumerate(rows):
        i = k if stage=="S16" else k+1
        expected = oracle["rows"].get(str(i)) if oracle else None
        status = row["status"]
        require(row["label"]=="pilot" and status in ("ok","invalid","error","stalled","unavailable"),"Trial status")
        require(row["method"]==(POLICIES[k] if stage=="S14" else "fixed"),"Supply rule")
        counts[status] += 1
        if status=="unavailable":
            require(stage=="S16" and i>0 and targets[i-1][2]==0 and not row["traceSha"],"Unjustified omission")
            continue
        d = lookup(row["traceSha"])
        require(number(row["seconds"]) and row["seconds"]>=0,"Run clock")
        if status!="ok":
            require(row["diagnostic"] and not (status=="stalled" and row["diagnostic"]!="rap:WarehouseStalled"),
                    "Failure reason")
            if expected:
                counts["failed comparisons"] += 1
            continue
        require(d["label"]=="pilot" and not row["diagnostic"] and d["inputSha"]==row["inputSha"],"Receipt identity")
        normalize(d)
        check_input(d,source,entry)
        if expected:
            independent(d,expected)
            counts["reproduced"] += 1
        if stage=="S16":
            if i==0:
                require(not d["requests"] and targets==ref.select_boxes(d,control[-1]),"Common candidate selection")
                ids = d["ids"]
            else:
                observe_target(d,targets[i-1])
        check_metrics(row["metrics"],measures(d,source,control),row["seconds"])
        counts.update(events=len(d["events"]),jobs=len(d["jobs"]),delays=len(d["delay"]))
    if stage=="S14":
        want = e3(rows)
    elif stage=="S15":
        want = dict(name="stress",available=rows[0]["status"]=="ok")
    else:
        want = dict(name="recall",pairs=[pair(rows[0],r,t,ids) for r,t in zip(rows[1:],targets,strict=True)])
    require(want==entry["summary"],"Wrong paired outcome")
    return counts
