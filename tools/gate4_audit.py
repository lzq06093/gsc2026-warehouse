"""Gate-four replay using immutable inputs, starts, logs and final inventories."""
from collections import Counter
from copy import deepcopy
import re

import gate4_cases as g
import audit_stall
from freeze_p1 import require

flow = g.flow
seq = flow.items
REASON = g.fault.faults.REASONS


def normalize(raw):
    d = flow.normalized(deepcopy(raw))
    for key in ("ids","arrivals","states","where","rejected","jobs","tracks","events","decks","script","bargains","rounds"):
        d[key] = seq(d.get(key,[]))
    r = d["report"]
    for key,names in {"faults":"handling held downtime restart reassignments retired","heavyZone":"boxes admissions heavyOrders",
                      "changes":"kept dropped cancelled classes records","expressCart":"moves claims cycles",
                      "priority":"levels admissions promotions","battery":"last minimum seconds sessions holds ready denials"}.items():
        if key in r:
            for field in names.split():
                r[key][field] = seq(r[key][field])
    return d


def service(d,events):
    """Rebuild exactly the staff actions possible in the frozen incident list."""
    r = d["report"]
    faults = r.get("faults",{})
    ticket = [x.split("|") for x in d["script"] if x.startswith("fail|")]
    expected = []
    for _,unit,clock,length in ticket:
        start = int(clock)
        if int(length)<0 or int(length)>g.fault.faults.RESCUE:
            expected.append((start+g.fault.faults.RESCUE,unit,REASON[unit[0]]))
    alarms = [(int(t),u,why) for _,t,kind,u,_,_,_,_,why in events if kind=="Rescue"]
    if sorted(alarms)!=sorted(expected):
        return False
    counted = Counter(reason for _,_,reason in alarms)
    if faults and faults["calls"]!={k:counted[k] for k in REASON.values()}:
        return False
    moves = []
    held = set()
    current = {}
    for _,clock,op,u,b,_,_,place,reason in events:
        t = int(clock)
        if op in ("BoxArrival","Unload","Collect","Pick","Drop","Shelve","Retrieve","Sort","Place","Return"):
            current[b] = place
        if op in ("ManualRack","ManualStore"):
            moves.append(g.pipe(t,u[1:],b,place))
        if op!="Rescue":
            continue
        if reason=="intake":
            for key in list(current):
                if current[key]=="IN-"+u[1:] and key not in r["heavyZone"]["boxes"]:
                    target = "IN-"+str(3-int(u[1:]))
                    moves.append(g.pipe(t,u,key,target))
                    current[key] = target
        elif reason=="robot":
            stamp = g.pipe(t-g.fault.faults.RESCUE,u)+"|"
            names = [entry.split("|")[2] for entry in faults["restart"] if entry.startswith(stamp)]
            released = {v.split("|")[2] for v in faults["reassignments"] if v.startswith(stamp)}
            for name in names:
                if name not in released:
                    held.add(name)
                    moves.append(g.pipe(t,u,name,"HOLD"))
                    current[name] = "HOLD"
    where = {b for b,x in zip(d["ids"],d["where"],strict=True) if x=="HOLD"}
    return (sorted(moves)==sorted(faults.get("handling",[])) and len(moves)==faults.get("manualMoves",0)
            and sorted(held)==faults.get("held",[]) and held==where and len(held)==sum(o["withHuman"] for o in r["orders"])
            and not any(d["rejected"]))


def reduced(d,events):
    """Require a witnessed removal from an actual deck for every scanner exclusion."""
    labels = {x["boxId"]:x["problem"] for x in d["labels"]}
    removed = set()
    for b,reason in labels.items():
        scans = [x for x in events if x[2]=="Scan" and x[4]==b]
        if [x[8] for x in scans]!=["again","again",reason] or reason!="unreadable":
            return None
        decision = scans[-1]
        during = [x for x in events if x[2]=="Sort" and x[4]==b and x[7].startswith("Q")
                  and int(x[1])>int(decision[1])]
        if len(during)!=1 or any(x[2] in ("Collect","Place") and x[4]==b for x in events):
            return None
        layout = [x.split("|") for x in d["decks"] if x.startswith(g.pipe(decision[1],decision[5])+"|removed|")]
        if not layout or all(any(entry.split(",")[0]==b for entry in v[4:]) for v in layout):
            return None
        k = d["ids"].index(b)
        if d["states"][k]!="Returned" or d["where"][k]!=during[0][7] or b not in d["problemIds"]:
            return None
        removed.add(b)
    return removed


def side_disposition(d):
    meta = [q.split("|") for q in d["script"] if q.startswith("side|")]
    if not meta:
        return "side" not in d
    if "side" not in d:
        return False
    items = flow.matrix(d["side"]["items"])
    m = g.wide
    if len(items)!=len(meta) or d["side"]["sentAsItem"]:
        return False
    for x,q in zip(items,meta,strict=True):
        if x[5] or x[0]!=(m.RETURNS if int(q[3]) else m.SENT):
            return False
    return True


def evidence(d):
    events = [e.split("|") for e in d["events"]]
    checks,report = d["checks"],d["report"]
    progress = d["progress"]
    finished = (checks["queueEmpty"] and not any(progress["flags"]) and report["endS"]<=g.clock.limit
                and all(o["state"] in ("Shipped","Cancelled","Empty") for o in report["orders"])
                and len(events)==checks["events"]==report["events"] and len(d["jobs"])==report["jobs"])
    basic = g.fault.conditions(d)
    safe = (basic[1] and basic[2] and checks["lost"]==checks["duplicate"]==0 and
            len(d["ids"])==len(d["states"])==len(d["where"]) and not any(d["rejected"]))
    status = dict(zip(d["ids"],d["states"],strict=True))
    sent = {b for b in status if status[b]=="Shipped"}
    staff = {b for b,loc in zip(d["ids"],d["where"],strict=True) if loc=="HOLD"}
    active = set()
    valid_requests = len(d["requests"])==len(d["choices"])
    observed = [q.split("|")[1:] for q in d["script"] if q.startswith("ask|")]
    valid_requests &= len(observed)==len(d["requests"])
    loads = {entry[5]:int(entry[1]) for entry in events if entry[2]=="Load"}
    sites = dict(zip(d["ids"],d["where"],strict=True))
    for x,choice,receipt in zip(d["requests"],d["choices"],observed):
        b,t = x["boxId"],x["timeS"]
        valid_requests &= (receipt==[b,str(t)] and d["ids"][choice[2]-1]==b and t==choice[5]
                           and flow.local.number(x["endedS"]) and x["endedS"]>=t)
        late = x["stage"] in ("loaded","shipped")
        if late:
            valid_requests &= b in sent and sites[b] in loads and loads[sites[b]]<=t
        else:
            active.add(b)
            valid_requests &= (b not in sent and
                (x["state"]=="HandedToHuman" and b in staff or
                 x["state"]=="Completed" and status[b]=="Returned" and (sites[b]=="RET" or b in d["problemIds"])))
    changed = report.get("changes",{})
    excluded = set(changed.get("kept",[])+changed.get("dropped",[]))
    edits = {x.split("|")[3] for x in changed.get("records",[]) if x.split("|")[2] in ("drop","cancel")
             and x.split("|")[4] in ("kept","returned")}
    control = set(d["ids"])-active-staff-excluded
    auto = reduced(d,events)
    strict = control==sent
    shipping = auto is not None and excluded==edits and control-auto==sent and side_disposition(d)
    # These windows are asserted on actual observations, independently of the selector.
    witness = [v.split("|") for v in d["script"] if v.startswith("witness|")]
    if witness:
        w = witness[0]
        if len(w)==8:
            mid,unit,b,a,z = int(w[1]),w[2],w[3],int(w[4]),int(w[5])
            taken = any(q[1:5]==[str(a),"Pick",unit,b] for q in events)
            placing = any(q[1:5]==[str(a),"Scan",unit,b] and q[8]=="stack" for q in events)
            safe &= ((a+z)//2==mid and z-a>=4 and (taken if unit.startswith("R") else placing)
                      and any(q[1:4]==[str(mid),"RobotFailure",unit] for q in events))
        else:
            times = [int(q[1]) for q in events if q[2] in ("RobotFailure","RecallRequest")
                     or q[2]=="Scan" and q[8]=="unreadable"]
            safe &= len(times)==7 and max(times)-min(times)<=g.clock.window
    return [bool(finished),bool(safe),bool(valid_requests),bool(service(d,events)),bool(shipping)],strict


def replay(raw):
    d = normalize(raw)
    flow.replay(d,fixed=True)
    r = d["report"]
    jobs = []
    for job in d["jobs"]:
        _,k,b,_,_,_,_,start,_,end,_,_ = job.split("|")
        jobs.append((None,int(k),b,None,None,int(start),None,int(end)))
    tracks = [g.monitor.track(i,v) for i,v in enumerate(d["tracks"],1)]
    battery = None
    for row in d["script"]:
        if row.startswith("energy|"):
            battery = {"start":[int(row.split("|")[1])]*len(tracks)}
    require(all(len(t)==r["endS"]+1 for t in tracks),"Track duration")
    clock = g.monitor.profile(d["events"],tracks,jobs,battery,r["endS"],
        not all(o["state"] in ("Empty","Shipped","Cancelled") for o in r["orders"]),
        manual=r.get("faults",{}).get("handling",[]),retained=r.get("changes",{}).get("kept",[]))
    require(clock==d["progress"],"Progress snapshot")
    require(d["rounds"]==[int(e.split("|")[4]) for e in d["bargains"]],"Negotiation rounds")
    return d


def check(row,expected):
    d = replay(row["data"])
    require(row["matched"] and not row["difference"],"Failed MATLAB comparison")
    require(d["inputSha"]==expected["inputSha"] and d["method"]==expected["method"] and
            d["script"]==expected["script"] and d["bargains"]==expected.get("bargains",[]),
            "External schedule or negotiation")
    checked = (g.supply.power.check if "battery" in d["report"] else g.fault.check)(deepcopy(row["data"]),expected)
    require(checked["faultChecks"]==g.fault.conditions(checked),"Mismatch in independent conditions")
    if "side" in expected:
        audit_stall.compare_side(d["side"],expected["side"])
        require(d["side"]["sentAsItem"]==expected["side"]["sentAsItem"],"Diversions")
    if "fair" in expected:
        g.supply.check_fair(d["fair"],expected["fair"])
    return d


def conditions(rows,complete=True):
    """Recompute each trial and cross-method predicates from final transactions."""
    grouped = {}
    verdicts = {}
    literal = {}
    for row in rows:
        name = row["name"]
        require(name in g.NAMES and name not in verdicts,"Case identity")
        a,index,ranks,seed = g.identity(name,row["series"])
        if row["stalled"]:
            verdicts[name] = [False]*(4 if a else 6)
            literal[name] = False
            continue
        d = normalize(row["data"])
        p = d["plan"]
        require(p["index"]==index and p["seed"]==seed and p["series"]==row["series"]
                and [k for k in p["ranks"] if k]+p["removed"]==ranks,"Wrong demand")
        status,literal[name] = evidence(d)
        if a:
            require(d["method"]==name[4:],"Method identity")
            grouped.setdefault(index,[]).append(d)
            hashes = seq(row["repeat"])
            same = (row["equal"] and len(hashes)==2 and hashes[0]==hashes[1]
                    and re.fullmatch("[0-9a-f]{64}",hashes[0]) is not None)
            verdicts[name] = [True,True,all(status),same and row["matched"] and
                              all(0<=x<=3 for x in d["rounds"])]
        else:
            verdicts[name] = status+[bool(row["matched"])]
    if complete:
        require(set(verdicts)==set(g.NAMES),"Incomplete trial set")
    for i,runs in grouped.items():
        ok = len(runs)==3 and all(d["inputSha"]==runs[0]["inputSha"] for d in runs)
        fair = i>5 or len(runs)==3 and all(d["fair"]==runs[0]["fair"] for d in runs)
        for m in g.MODES:
            k = f"a{i:02d}_{m}"
            if k in verdicts:
                verdicts[k][:2] = [ok,fair]
    return verdicts,literal


def verdict(rows):
    require([x["name"] for x in rows]==list(g.NAMES) and len(set(r["series"] for r in rows))==1,"Job order")
    checks,literal = conditions(rows)
    a,b = [checks[k] for k in g.NAMES[:30]],[checks[k] for k in g.NAMES[30:]]
    failed = [n for n in g.NAMES if not all(checks[n])]
    return dict(series=rows[0]["series"],a=a,b=b,passA=list(map(all,zip(*a))),passB=list(map(all,zip(*b))),
                editOnly=[literal[k] for k in g.NAMES[30:]],qualified=not failed,failed=failed)

def disagrees(d,expected):
    """Distinguish a failed comparison from a falsely recorded mismatch."""
    if (flow.difference(d,expected) or d["inputSha"]!=expected["inputSha"]
            or d["method"]!=expected["method"] or d["script"]!=expected["script"]
            or d["bargains"]!=expected.get("bargains",[]) or d["report"]!=expected["report"]
            or len(d["calls"])!=len(expected["calls"])):
        return True
    try:
        if "side" in expected:
            audit_stall.compare_side(d["side"],expected["side"])
        if "fair" in expected:
            g.supply.check_fair(d["fair"],expected["fair"])
        for k,(a,b) in enumerate(zip(d["calls"],expected["calls"],strict=True)):
            if a.get("topDown",False):
                for field in b:
                    v = seq(a[field]) if field in ("steps","members","wanted") else a[field]
                    if not flow.packing.same(v,b[field]):
                        return True
            else:
                flow.step_match(a,b,f"call {k}")
    except (ValueError,KeyError):
        return True
    return False
