"""Independent E6 experiment translation, physical replay and severity classification."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import json
import re
from pathlib import Path

import reference_scenarios as sc
import reference_stall as monitor
import reduce_stall
import gate4_cases as gate
import audit_stall
from freeze_p1 import require
from battery_model import CAPACITY

grid,flow = sc.grid,gate.flow
FIXTURE = flow.FIXTURE.with_name("weak_spots.json")
ROWS = ("orders","asks","edits","vehicle","robots","slotCount","stops","outages","closures",
        "approach","battery","supply","labels","ranks","side")


def name(j,k):
    return f"O{j:02d}-{k:03d}"


def translate(s,i):
    n = sum(s["boxes"])
    labels = {tuple(v) for v in s["heavy"]}
    edges = s["sizeMm"]
    arrival = iter(flow.orders.seeded_order(n,s["seed"]+1))
    random = iter(sc.uniform(3*n,s["seed"]))
    orders = []
    for j,c in enumerate(s["boxes"],1):
        boxes = []
        for k in range(1,c+1):
            xyz = [a+int(next(random)*(b-a+1)) for a,b in zip(edges[::2],edges[1::2])]
            boxes.append([*xyz,20 if (j,k) in labels else 3,next(arrival)*s["gapS"]])
        orders.append({"orderId":f"O{j:02d}","boxes":boxes,"class":"urgent" if j in s["urgent"] else "normal",
                       "dueS":grid.CLOCK.first_due+grid.CLOCK.truck*(j-1),"knownS":300 if s["mode"]=="stock" else 0})
    changes = []
    for a in s["changes"]:
        k,v = a["kind"],a["value"]
        v = {"class":lambda:sc.LEVELS[v-1],"cancel":lambda:[],"drop":lambda:[v],"due":lambda:v}[k]()
        changes.append(gate.fault.edit.change(a["timeS"],k,v,a["order"]))
    roads = [gate.fault.close(t,w,sc.stall_cases.ROADS[idx-1]) for idx,t,w in s["closures"]]
    wide = [gate.wide.item(j,a,0,2500,None if x<0 else x) for j,(a,x) in enumerate(s["oversize"],1)]
    return dict(index=i,family="E6",seed=s["seed"],orders=orders,asks=sorted(s["recalls"],key=lambda a:a[2]),
                edits=changes,vehicle=True,robots=s["fleet"],slotCount=len(grid.SLOTS),stops=s["stops"],
                outages=s["failures"],closures=roads,approach=[],
                battery=dict(start=[s["chargePct"]*CAPACITY//100]*s["fleet"]),supply=s["supply"],
                labels=[[name(*v),"unreadable"] for v in s["unreadable"]],ranks=list(range(1,len(orders)+1)),
                side=wide)


def nominal(challenge):
    clean = deepcopy(challenge)
    for key in ("asks","edits","stops","outages","closures","labels"):
        clean[key] = []
    for order in clean["orders"]:
        order["class"] = "normal"
    for side in clean["side"]:
        side["recallS"] = None
    clean["battery"]["start"] = [CAPACITY]*clean["robots"]
    return clean


def family(s,at):
    flags = [any(t<=at for j,b,t in s["recalls"]),s["unreadable"],any(t<=at for r,t,w in s["stops"]),
             any(x["startS"]<=at for x in s["failures"]),any(t<=at for c,t,w in s["closures"]),
             s["chargePct"]<100,s["urgent"],any(x["timeS"]<=at for x in s["changes"]),s["heavy"],
             any(t<=at for t,_ in s["oversize"]),s["supply"]!="fixed"]
    return "+".join(label for label,on in zip(sc.FAMILIES,flags,strict=True) if on) or "none"


def grade(a,b,s):
    g = dict(level=0,test="",place="",incidents="",key="",side="",finishS=a["finishS"],baseS=b["finishS"],
             quietS=a["quietS"],held=a["held"],allowed=a["allowed"],
             triple=b["finishS"]>0 and a["finishS"]>=3*b["finishS"])
    def observe(level,key,where,time,control=False):
        code = "reference" if control else family(s,time)
        return dict(g,level=level,test=key,place=where,incidents=code,key="|".join([key,where,code]),
                    side="reference" if control else "challenge")
    clean_first = b["rank"]>a["rank"]
    q = b if clean_first else a
    if q["rank"]>=2:
        return observe(q["rank"],q["test"],q["place"],q["atS"],clean_first)
    if a["quietS"]>=1800:
        return observe(1,"quiet1800",a["waitPlace"],a["startS"]+1800)
    if b["finishS"]>0 and a["finishS"]>=2*b["finishS"]:
        return observe(1,"double",a["endPlace"],a["finishS"])
    return g


def required(d,staff):
    events = [e.split("|") for e in d["events"]]
    failures = d["report"].get("faults",{})
    calls = {(t,u) for _,t,k,u,*_ in events if k=="Rescue"}
    proved = {b for t,u,b,p in (x.split("|") for x in flow.items(failures.get("handling",[])))
              if p=="HOLD" and (t,u) in calls and b in flow.items(failures.get("held",[]))}
    bad = {b["boxId"] for b in flow.items(d["labels"])}
    for _,_,k,u,b,deck,_,_,reason in events:
        if reason!="handedToHuman":
            continue
        if k=="Convey" and u=="E1":
            cargo = {a[4] for a in events if a[2]=="Collect" and a[5]==deck}
            if cargo & bad:
                proved |= cargo
        if k=="Recall":
            for call in flow.items(d["calls"]):
                if call["palletId"]==deck and call["outcome"]=="handedToHuman":
                    proved.update(flow.items(call["members"]))
    return len(staff & proved)


def measure(d,problem=""):
    a = dict(rank=0,test="",place="",atS=grid.CLOCK.limit,finishS=-1,quietS=0,startS=0,held=0,allowed=0,
             endPlace="warehouse",waitPlace="floor")
    def mark(level,test,place):
        return dict(a,rank=level,test=test,place=place)
    if problem:
        if problem=="rap:WarehouseStalled":
            return mark(3,"horizon","floor")
        return mark(4,"runtime-"+problem,"warehouse")
    c,p,r = d["checks"],d["progress"],d["report"]
    end = max(r["endS"],d.get("side",{}).get("endS",0))
    if end>r["endS"]:
        a["endPlace"]="oversize"
    if any(x.split("|",1)[1] for x in flow.items(p["belts"])):
        a["waitPlace"]="belt"
    ids = flow.items(d["ids"])
    terminal = Counter()
    staff,sent = set(),set()
    returned = set(flow.items(d["problemIds"]))
    retained = set(flow.items(r.get("changes",{}).get("kept",[])))
    for box,state,place,bad in zip(ids,flow.items(d["states"]),flow.items(d["where"]),flow.items(d["rejected"]),strict=True):
        if state=="Shipped":
            terminal[box]+=1
            sent.add(box)
        if state=="Returned" and (place=="RET" or place.startswith("Q") and box in returned):
            terminal[box]+=1
        if place=="HOLD":
            terminal[box]+=1
            if not bad:
                staff.add(box)
        if state=="Stored" and box in retained:
            terminal[box]+=1
    a.update(finishS=end,atS=end,startS=p["startS"],quietS=p["quietS"],held=len(staff),allowed=required(d,staff))
    checks = [(c["lost"] or len(ids)!=sum(o["boxes"] for o in flow.items(r["orders"])),"loss","ledger"),
              (c["duplicate"] or len(set(ids))!=len(ids),"duplicate","ledger"),(c["collisions"],"collision","arm"),
              (sent & {x["boxId"] for x in flow.items(d["requests"])},"recalledShipment","truck"),
              (sent & (set(flow.items(r.get("changes",{}).get("kept",[]))) |
                       set(flow.items(r.get("changes",{}).get("dropped",[])))),"withdrawnShipment","truck"),
              (c["traffic"],"trafficAudit","floor"),(c["island"],"islandAudit","transfer"),
              (c["issues"],"inventoryAudit","ledger"),
              (c["unstable"] or c["mismatches"] or c["replayed"]!=len(flow.items(d["calls"])) or
               any(x["issues"] or not x["same"] for x in flow.items(d["calls"])),"armAudit","arm"),
              (len(flow.items(d["requests"]))!=len(flow.matrix(d["choices"])),"requestCount","ledger"),
              (c["events"]!=len(flow.items(d["events"])) or r["events"]!=c["events"] or
               r["jobs"]!=len(flow.items(d["jobs"])),"eventCount","ledger"),
              (not any(p["flags"]) and Counter(ids)!=terminal,"terminalCustody","ledger")]
    for failed,k,loc in checks:
        if failed:
            return mark(4,k,loc)
    if any(p["flags"]):
        i = p["flags"].index(True)
        if i==2:
            a["atS"]=p["startS"]+3600
        return mark(3,("pending","horizon","quiet3600","moving3600")[i],a["waitPlace"] if i==2 else "floor")
    return mark(2,"excessHandoff","staff") if a["held"]>a["allowed"] else a


def trial(row):
    try:
        value = monitor.run(row)
        if value["problem"]=="limit":
            return dict(problem="rap:WarehouseStalled",reference={})
        ref = value["reference"]
        ref["progress"] = value["progress"]
        ref["inputSha"] = gate.stamp(dict(robots=row["robots"],slotCount=row["slotCount"],orders=row["orders"]),
                                     ref["plan"],row["ranks"],[])
        return dict(problem="",reference=ref)
    except Exception as exc:
        return dict(problem=type(exc).__name__+"/"+str(exc)[:240],reference={})


def replay(job):
    s,i = job
    try:
        sc.validate(s)
    except ValueError as exc:
        return dict(valid=False,rejection=str(exc))
    row = translate(s,i)
    return dict(valid=True,rejection="",baseline=trial(nominal(row)),challenge=trial(row))


def export(folder,workers=6):
    require(1<=workers<=12 and folder.resolve()==folder and not folder.exists(),"Fresh independent panel requested")
    folder.mkdir(parents=True)
    roster = sc.panels()
    pairs = [(roster[s][j],j+1) for j in range(60) for s in sc.SOURCES]
    counts = Counter()
    with ProcessPoolExecutor(workers) as pool:
        for tag,record in zip(sc.JOBS,pool.map(replay,pairs),strict=True):
            with (folder/(tag+".json")).open("xb") as f:
                f.write(sc.compact(record).encode("ascii"))
            if record["valid"]:
                for key in ("challenge","baseline"):
                    counts[key]+=1
                    if record[key]["problem"]:
                        print("exception",tag,key,record[key]["problem"])
            else:
                counts["rejected"]+=1
    print("Python panel",dict(counts))

def verify_tree(got,want,field):
    """Only unwrap MATLAB singleton dimensions. Booleans, counts and identifiers stay typed."""
    if isinstance(want,(tuple,list)):
        if len(want)==1 and (not isinstance(got,list) or isinstance(want[0],(list,tuple))
                             and (not got or not isinstance(got[0],list))):
            got = [got]
        require(isinstance(got,list) and len(want)==len(got),field+" width")
        for k,(x,y) in enumerate(zip(got,want,strict=True)):
            verify_tree(x,y,field+"["+str(k)+"]")
    elif isinstance(want,dict):
        require(isinstance(got,dict) and set(got)==set(want),field+" keys")
        for key in want:
            verify_tree(got[key],want[key],field+"."+key)
    else:
        require(flow.packing.same(got,want),field+" value")


def receipt(d):
    """No scheduler or optimizer. Rebuild accepted, returned and loaded custody from logged events."""
    normalized = flow.normalized(d)
    for field in ("ids","states","where","rejected","events","decks","jobs"):
        normalized[field] = flow.items(normalized[field])
    flow.replay(normalized,fixed=True,prior_withdrawals=True)


def match_record(d,expected):
    receipt(d)
    for field in ("plan","events","ids","labels","requests","choices","jobs","decks","stops","arrivals","tracks",
                  "inputSha","report","progress"):
        verify_tree(d[field],expected[field],field)
    require(flow.items(d.get("bargains",[]))==expected.get("bargains",[]),"Negotiation record")
    require(len(flow.items(d.get("bargainSeconds",[])))==len(expected.get("bargains",[])),"Negotiation count")
    require(("side" in d)==("side" in expected),"Oversize roster")
    if "side" in expected:
        audit_stall.compare_side(d["side"],expected["side"])
    arms = flow.items(d["calls"])
    require(len(arms)==len(expected["calls"]),"Arm calls")
    for k,(act,ref) in enumerate(zip(arms,expected["calls"],strict=True)):
        if ref["station"]==grid.ARM_COUNT:
            require(act["topDown"] is True and act["same"],"Heavy extraction")
            verify_tree({field:act[field] for field in ref},ref,"Heavy receipt")
        else:
            flow.step_match(act,ref,f"call {k}")
    proof = d["proof"]
    require(proof["home"]==monitor.reachable() and proof["requests"]==len(expected["requests"]) and
            proof["calls"]==len(arms) and proof["ticks"]==len({x.split("|")[1] for x in expected["events"]}) and
            proof["feed"]==sum("|Place|" in x for x in expected["events"]) and
            proof["input"]==sum(x.startswith("Store|") for x in expected["jobs"]) and
            proof["output"]==sum(x.split("|")[-2] in grid.RACK_OUT.values() for x in expected["jobs"]),"Premises")
    return len(expected["events"]),len(expected["jobs"])


def compare_record(s,got,control,statistics):
    require((got["valid"],got["rejection"])==(control["valid"],control["rejection"]),"Admission")
    if not got["valid"]:
        require(got["outcome"]=={},"Rejected execution")
        statistics["rejected"]+=1
        return
    data = got["outcome"]
    for field in ("challenge","baseline"):
        actual,oracle = data[field],control[field]
        problem = actual["problem"]
        check = measure(actual["data"],problem)
        require(actual["metrics"]==check,"Different observation")
        require(not problem or problem==oracle["problem"],"MATLAB "+field+" exception "+problem)
        require(not oracle["problem"] or problem,"Python "+field+" exception "+oracle["problem"])
        if problem:
            statistics["exceptions"]+=1
        else:
            ne,nj = match_record(actual["data"],oracle["reference"])
            statistics.update(events=ne,jobs=nj,compared=1)
    expected = grade(data["challenge"]["metrics"],data["baseline"]["metrics"],s)
    require(data["grade"]==expected,"Different severity or signature")
    statistics["valid"]+=1


def small(i):
    """Seeded auxiliary cases separate from every discovery arm."""
    require(1<=i<=1000,"Auxiliary index")
    u = flow.orders.seeded_order(64,202749500+i)
    s = sc.blank("rule",202749500+i)
    s.update(boxes=[1+u[0]%3,1+u[1]%3],gapS=1+u[2]%8,fleet=2+u[3]%6,
             supply=sc.POLICIES[i%3],why="Auxiliary single-family test.")
    t = 5+u[4]
    mode = i%11
    if mode==0:
        s["recalls"] = [[1,1,t]]
    elif mode==1:
        s["unreadable"] = [[2,1]]
    elif mode==2:
        s["stops"] = [[1,t,10+u[5]]]
    elif mode==3:
        s["failures"] = [dict(unit="U1",startS=t,lengthS=120)]
    elif mode==4:
        s["closures"] = [[1+u[5]%6,t,80]]
    elif mode==5:
        s["chargePct"] = 10+u[6]
    elif mode==6:
        s["urgent"] = [1]
    elif mode==7:
        s["changes"] = [dict(order=2,timeS=t,kind="due",value=300+u[7])]
    elif mode==8:
        s["heavy"] = [[2,1]]
    elif mode==9:
        s["oversize"] = [[t,-1]]
    return sc.validate(s)


def small_batch(folder,count,inputs_only):
    require(1<=count<=1000 and not folder.exists(),"Fresh auxiliary destination")
    folder.mkdir(parents=True)
    pairs = [(small(k),k) for k in range(1,count+1)]
    for s,i in pairs:
        with (folder/f"m{i:04d}.json").open("x",encoding="ascii",newline="\n") as f:
            f.write(sc.compact(s)+"\n")
    if inputs_only:
        return
    with ProcessPoolExecutor(6) as pool:
        for i,result in enumerate(pool.map(replay,pairs,chunksize=4),1):
            with (folder/f"control{i:04d}.json").open("x",encoding="ascii",newline="\n") as f:
                f.write(sc.compact(result)+"\n")
    print("Independent auxiliary cases",count)


def small_check(folder,logs,count):
    seen = set()
    stats = Counter()
    failed = []
    for path in logs:
        with path.open("rb") as src:
            for line in src:
                actual = json.loads(line)
                i = actual["attempt"]
                require(i not in seen and 1<=i<=count,"Auxiliary roster")
                seen.add(i)
                s = small(i)
                require(s==json.loads((folder/f"m{i:04d}.json").read_bytes()),"Changed auxiliary input")
                q = json.loads((folder/f"control{i:04d}.json").read_bytes())
                try:
                    compare_record(s,actual,q,stats)
                    level = actual["outcome"]["grade"]["level"]
                    stats[f"level{level}"]+=1
                    if level>=3:
                        failed.append((i,actual["outcome"]["grade"]["key"]))
                except Exception as ex:
                    failed.append((i,str(ex)))
    require(len(seen)==count,"Missing auxiliary warehouse")
    print("Auxiliary",dict(stats),"differences or serious issues",len(failed),failed[:40])
    require(not failed,"Inspect all auxiliary disagreements")


def fixture():
    a = sc.blank("rule",202749752)
    a.update(boxes=[1,2],gapS=6,fleet=2,why="Small transfer and alarm arithmetic.",chargePct=50,
             heavy=[[2,2]],recalls=[[1,1,11]],oversize=[[20,-1]])
    return (sc.compact(sc.validate(a))+"\n").encode("ascii")


def main():
    cli = argparse.ArgumentParser()
    choice = cli.add_mutually_exclusive_group()
    choice.add_argument("--export",type=Path)
    choice.add_argument("--small",type=Path)
    choice.add_argument("--compare",type=Path)
    cli.add_argument("--logs",nargs="+",type=Path)
    cli.add_argument("--count",type=int,default=1000)
    args = cli.parse_args()
    require(FIXTURE.read_bytes()==fixture(),"Hand fixture changed")
    if args.export:
        export(args.export.absolute())
    elif args.small:
        small_batch(args.small,args.count,False)
    elif args.compare:
        small_check(args.compare,args.logs,args.count)
    else:
        case = sc.decode(fixture())
        x = translate(case,1)
        require(x["battery"]["start"]==[23400]*2 and x["orders"][1]["boxes"][1][3]==20,"Physical projection")
        import weak_reductions as red
        proposals = sc.panels()
        cases = red.read_json(red.FIXTURE.read_bytes())["cases"]
        for case in cases:
            name = case["name"]
            index = int(name[-2:])
            s = proposals[name[:-2]][index-1]
            row = red.reduced_row(s,index,case["path"])
            found = red.timing(row,s)
            require(all(found.get(k)==case[k] for k in ("key","baseS","finishS")),"Reduced timing "+name)
        print("Weak-spot schema, hand projection and",len(cases),"reduced duration controls matched.")


if __name__=="__main__":
    main()
