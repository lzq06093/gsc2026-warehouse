"""Replay candidate, custody, and counting evidence without invoking a policy selector."""
from collections import Counter
from itertools import groupby
import json
import math
import audit_pilots as prior
from freeze_p1 import require,read_json
import reference_repair as repair

NAMES = ("ok","heavy","pick","approach","reach","covered","place","carry","buffer")
METRICS = ("moves","seconds","added","manual","minMarginMm","restoreFailed")
ROLES = (*repair.ROLES,"rebuildFree")


def comparison(x,n,r,moves,handoff):
    require(isinstance(x,dict) and set(x)=={"n","r","bound","charged","difference"}
            and all(type(v) is int for v in x.values()),"Missing movement observation")
    require(all(type(k) is int for k in (n,r,moves,handoff)) and 1<=r<=n and moves>=0 and handoff in (0,1)
            and (x["n"],x["r"])==(n,r),"Movement population")
    require(x["bound"]==n+(n-r),"Full rebuild lower bound")
    delta = moves if handoff else moves-x["bound"]
    require(x["difference"]==delta and x["charged"]==x["bound"]+delta,"Local handoff charge")


def header(case,n):
    require(set(case)=={"code","deck","ids","plans","comparison","localReason"},"Free record fields")
    need = prior.seq(case["ids"])
    require(all(type(i) is int and 1<=i<=n for i in need) and len(need)==len(set(need))>0,"Requested cartons")
    plans = case["plans"]
    require(set(plans)==set(ROLES),"Four current policies required")
    for key,entry in plans.items():
        fields = set(METRICS)|{"trace","segments"}
        if key=="rebuildFree":
            fields.update(("stage","reason","trials","targets"))
        require(set(entry)==fields and entry["manual"] in (0,1) and entry['moves']>=0,"Strategy fields")
        actions = prior.table(entry["trace"],8)
        require(actions and (actions[-1][0]==9)==bool(entry["manual"])
                and sum(x[0]<=5 for x in actions)==entry['moves'],"Movement receipt")
    local = plans["local"]
    require(case["localReason"] in ("none","heavy","gate","access","buffer","home","arrange","attempts")
            and (case["localReason"]=="none")== (not local["manual"]),"Missing local reason")
    comparison(case["comparison"],n,len(need),local["moves"],local["manual"])
    free = plans["rebuildFree"]
    require((free["stage"]=="none")== (not free["manual"]) and (free["reason"]=="none")== (not free["manual"]),
            "Free handoff diagnosis")
    require(free["manual"] or free["moves"]==case["comparison"]["bound"],"Completed rebuild movement count")


def intersects(x,y):
    return all(min(x[a]+x[a+3],y[a]+y[a+3])-max(x[a],y[a])>0 for a in (0,1))


def check_trials(trials,allowed,phase,active,ids):
    """Verify a prefix of all eligible boxes and the stopping rule within each box."""
    require(trials and all(row[1:3]==[phase,active] for row in trials),"Missing phase or wrong deck")
    groups = [(box,list(values)) for box,values in groupby(trials,key=lambda r:r[3])]
    keys = [k for k,_ in groups]
    require(set(keys)<=set(allowed),"Covered unload attempt" if phase==1 else "Missing lower target")
    require(keys==allowed[:len(keys)],"Eligible candidate order")
    for index,(k,block) in enumerate(groups):
        width = block[0][5]
        require(0<=width<=8 and all(t[5]==width for t in block),"Port width")
        if phase==2 or k in ids:
            require(width==1,"One fixed destination")
        if not width:
            require(len(block)==1 and block[0][4:]==[0,0,8],"Unavailable buffer")
            continue
        require([t[4] for t in block]==list(range(1,len(block)+1)) and len(block)<=width
                and all(t[6] in range(8) for t in block),"Port order")
        require(all(r[6] in (4,5,6,7) for r in block[:-1]),"Retry after a terminal response")
        if not block[-1][6]:
            require(index+1==len(groups),"Extra attempts after success")
            return k,"none"
        require(block[-1][6] in (1,2,3) or len(block)==width,"Untried buffer positions")
    require(keys==allowed,"Untried exposed candidate")
    return None,NAMES[trials[-1][6]]


def replay(rows,ids,plan,expected=None):
    actions = prior.table(plan["trace"],8)
    trials = prior.table(plan["trials"],7)
    targets = prior.table(plan["targets"],9)
    n = len(rows)
    require(trials and all(all(type(x) is int for x in q) and 1<=q[0]<=len(actions) for q in trials)
            and [t[0] for t in trials]==sorted(t[0] for t in trials),"Trial identity")
    require(all(all(type(x) is int for x in t) and t[0]>0 and 1<=t[1]<=n for t in targets)
            and [t[0] for t in targets]==sorted(q[0] for q in targets),"B0 goal order")
    require(sorted(t[1] for t in targets)==([] if plan['stage']=='unload' else sorted(set(range(1,n+1))-set(ids))),
            "Target inventory")
    for t in targets:
        row = rows[t[1]-1]
        shape = row[3:6] if t[8]==row[7] else (row[4],row[3],row[5])
        require(t[8] in (0,90) and t[5:8]==list(shape),"Target shape")
    by_event = {e:list(group) for e,group in groupby(trials,key=lambda t:t[0])}
    unopened = dict(enumerate(rows,1))
    placed = set()
    active = 1
    failure = ("none","none")
    for k,step in enumerate(actions,1):
        kind,i,pid = step[:3]
        attempt = by_event.get(k,[])
        goals = [t for t in targets if t[0]==active and t[1] not in placed]
        if unopened:
            allowed = [a for a in sorted(unopened,reverse=True) if not any(b[2]>unopened[a][2] and
                       intersects(b,unopened[a]) for b in unopened.values())]
            phase = 1
        elif goals:
            allowed = [t[1] for t in goals if not any(b[4]<t[4] and intersects(t[2:],b[2:]) for b in goals)]
            phase = 2
        else:
            require(not attempt and kind in (6,7,8,9),"Unexpected attempt on empty deck")
            more = len(placed)<len(targets)
            if kind==7:
                require(more and pid==active+1,"Target deck order")
                active = pid
            elif kind==8:
                require(not more and k==len(actions),"Unplaced targets")
            elif kind==9:
                failure = ("exchange" if more else "close","home")
            continue
        winner,why = check_trials(attempt,allowed,phase,active,ids)
        if winner is None:
            require(kind==9 and k==len(actions),"Missing exhaustion handoff")
            failure = ("unload" if phase==1 else "refill",why)
            continue
        require(winner==i and pid==active,"Accepted candidate")
        if phase==1:
            require(kind==(4 if i in ids else 1),"Unloading destination")
            del unopened[i]
        else:
            goal, = [t for t in goals if t[1]==i]
            require(kind==5 and step[3:7]==goal[2:5]+[goal[8]],"B0 target changed")
            placed.add(i)
    require((plan["stage"],plan["reason"])==failure,"Stop phase or reason")
    if "segments" in plan:
        prior.timing(actions,prior.table(plan["segments"],4))
    metrics = repair.check_trace(rows,ids,actions,"rebuildFree",0)
    repair.pallet.equal({k:plan[k] for k in METRICS},metrics,"Free metrics",1e-7)
    if expected is not None:
        actual = dict(metrics,trace=actions,trials=trials,targets=targets,stage=plan["stage"],reason=plan["reason"])
        repair.pallet.equal(actual,expected,"Independent free plan",1e-7)


def compare(inputs,paths):
    batch = list(map(read_json,inputs.read_bytes().splitlines()))
    require([z["index"] for z in batch]==list(range(1,1001)),"Expected 1000 ordered synthetic inputs")
    pending = {q["index"]:q for q in batch}
    totals = Counter()
    for path in paths:
        for item in map(read_json,path.read_bytes().splitlines()):
            require(item["index"] in pending,"Duplicate or unrelated record")
            q = pending.pop(item["index"])
            rows,ids = q["rows"],q["ids"]
            a,b = item["free"],item["local"]
            replay(rows,ids,a,q["free"])
            trace = prior.table(b["trace"],8)
            prior.timing(trace,prior.table(b["segments"],4))
            measured = repair.check_trace(rows,ids,trace,"local",0)
            repair.pallet.equal(dict(measured,trace=trace),q["local"],"Local reference",1e-7)
            repair.pallet.equal({k:b[k] for k in METRICS},measured,"Local replay",1e-7)
            comparison(item["comparison"],len(rows),len(ids),b["moves"],b["manual"])
            require(item["comparison"]==q["comparison"],"Bound mismatch")
            totals.update(cases=1,localHandoffs=b["manual"],freeHandoffs=a["manual"],moves=a["moves"],
                          refused=sum(t[6]>0 for t in prior.table(a["trials"],7)))
            totals[a["stage"]+"_"+a["reason"]] += 1
    require(not pending,"Missing comparisons")
    print("Matched all flexible and local actions, dependencies, reasons and costs",dict(totals))
