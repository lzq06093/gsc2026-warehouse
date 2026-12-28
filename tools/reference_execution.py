"""Independent precedence graph and motion oracle for E7. Only the sealed S9 ZIP is used."""
from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from functools import lru_cache
import heapq
import io
import json
import math
from pathlib import Path
import re
import struct
from zipfile import ZipFile

from freeze_p1 import require
import reference_flow_gate as flow
import reference_islands as grid
from reference_pallet import uniform

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT/"tests"/"fixtures"/"warehouse_timing.json"
SOURCE = ROOT/"dist"/"T2_v35_S9_local_results.zip"
ARCHIVE = "bc76e096c3143b654ef3a43c08d458220f6c63fdb540452b39b5959096ae7313"
GATES = (2,5,17)
NAMES = ["s01","s02","s03","s04","g02","g05","g17"]
ROBOT = len(grid.HOMES)
ARMS = [prefix+str(i) for prefix,n in (("U",len(grid.DOORS)),("K",len(grid.ISLANDS)),
                                       ("A",len(grid.STATIONS))) for i in range(1,n+1)]
LAST = ROBOT+len(ARMS)
UNITS = LAST+2*len(grid.STATIONS)+1
FREQ = 20
DRIVE,TURN,IDLE,PICK,DROP,DOWN = range(1,7)
ACTION = dict(Unload=7,Shelve=8,Retrieve=9,Scan=10,Place=11,Sort=12,NewPallet=13,Convey=14,Load=15,Depart=16)
SPAN = {7:grid.HANDLE,8:grid.RACK,9:grid.RACK,10:grid.SCAN,11:grid.CLOCK.place,12:grid.CLOCK.place,
        13:grid.CLOCK.swap,14:grid.CLOCK.convey,15:grid.CLOCK.load,16:0}
STEP = [(1,0),(0,1),(-1,0),(0,-1)]
SOURCE_KEYS = ("events","jobs","tracks","decks","ids","where","states","report")
SOURCE_FIELDS = ("endS","orders")


def encoded(x):
    return (json.dumps(x,separators=(",",":"),ensure_ascii=True,allow_nan=False)+"\n").encode("ascii")


def saved():
    require(SOURCE.resolve()==SOURCE and SOURCE.is_file(),"Need the frozen S9 local result")
    raw = SOURCE.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==ARCHIVE,"Changed gate evidence")
    with ZipFile(io.BytesIO(raw)) as z:
        record = json.loads(z.read(next(f for f in z.namelist() if f.startswith("run-"))))
        require(record["computeVersion"]=="c3b1eaf4a9f9d47c8" and record["stage"]=="S9","S9 computation")
        inner = z.read(record["result_zip"])
    with ZipFile(io.BytesIO(inner)) as z:
        records = json.loads(z.read("summary.json"))["probes"]
    ans = {}
    for k in GATES:
        row = records[k-1]
        q = row["details"]
        require(row["status"]=="passed" and row["name"]==f"f{k:02d}" and q["index"]==k and q["matched"]
                and q["series"]=="gate" and all(q["data"]["conditions"]),"Unverified source history")
        d = {name:q["data"][name] for name in SOURCE_KEYS}
        d["report"] = {name:d["report"][name] for name in SOURCE_FIELDS}
        ans[f"g{k:02d}"] = d
    return ans


def stage_inputs(code):
    folder = code/"warehouse-input"
    require(folder.resolve()==folder and not folder.exists(),"Fresh warehouse history folder required")
    folder.mkdir()
    signatures = {}
    for name,data in saved().items():
        text = encoded(data)
        with (folder/(name+".json")).open("xb") as out:
            out.write(text)
        signatures[name] = hashlib.sha256(text).hexdigest()
    return signatures


def synthetic(k):
    require(type(k) is int and 1<=k<=4,"Synthetic case index")
    numbers = [(1,),(2,3),(4,4,4),(6,6,6,6)][k-1]
    n = sum(numbers)
    order = flow.orders.seeded_order(n,20274840+k)
    schedule = [grid.CLOCK.arrival_gap*v for v in order]
    known = (0,0,240,0)[k-1]
    source,orders = {},[]
    start = 0
    for j,count in enumerate(numbers,1):
        source[j] = ((400,300,200,5),)*count
        orders.append(dict(orderId=f"O{j:02d}",knownS=known,dueS=grid.CLOCK.first_due+grid.CLOCK.truck*(j-1),
                           boxes=[[*dims,schedule[start+i]] for i,dims in enumerate(source[j])]))
        start += count
    data = dict(name="E7",robots=ROBOT,slotCount=len(grid.SLOTS),orders=orders,pallets=[],arm=[],stops=[],
                labels=[["O03-003","mismatch"]] if k==4 else [],recalls=[])
    plan = dict(ranks=list(source),desired=[],knownS=known)
    x = flow.build(source,k,"rehearsal",prepared=(data,plan),fixed=[])
    dest = {}
    for event in x["events"]:
        _,t,kind,who,b,p,owner,target,note = event.split("|")
        if kind in ("Place","Sort") or kind=="Drop" and target=="RET":
            dest[b] = target
    x["where"] = [dest[b] for b in x["ids"]]
    x["states"] = ["Shipped" if place.startswith("O") else "Returned" for place in x["where"]]
    return {name:x[name] for name in SOURCE_KEYS}


def graph(data):
    """Each row is actor, operation, old start and end in seconds, cell, heading and event index."""
    instructions = defaultdict(list)
    events = [s.split("|") for s in data["events"]]
    service,pauses = defaultdict(dict),{}
    end = data["report"]["endS"]
    conveyors = [0]*(UNITS-LAST-1)
    for event,(_,t,k,u,b,p,_,place,result) in enumerate(events,1):
        t = int(t)
        if k in ("Pick","Drop"):
            delta = grid.CLOCK.pick if k=="Pick" else grid.CLOCK.drop
            service[int(u[1:])][t-delta] = (t,PICK if k=="Pick" else DROP,event)
        elif k=="RobotFailure":
            pauses[u] = t
        elif k=="RobotRecovery":
            service[int(u[1:])][pauses.pop(u)] = (t,DOWN,event)
        elif k in ACTION:
            code = ACTION[k]
            start = t-SPAN[code]
            if k=="Convey":
                j = next(i for i,c in enumerate(conveyors) if c<=start)
                conveyors[j] = t
                actor = LAST+1+j
            elif k in ("Load","Depart"):
                actor = UNITS
            else:
                actor = 1+ROBOT+ARMS.index(u)
            instructions[actor].append((code,start,t,0,0,0,event))
        else:
            require(k in ("BoxArrival","OrderArrival","TruckReady","RecallRequest"),"Unknown warehouse operation")
    require(not pauses and len(data["tracks"])==ROBOT,"Incomplete vehicle records")
    for r,text in enumerate(data["tracks"],1):
        x,y = grid.HOMES[r]
        heading = clock = 0
        stream = instructions[r]
        stamps = service[r]
        raw = re.findall(r"([1-9][0-9]*)([ENWS.])",text)
        require("".join(a+b for a,b in raw)==text,"Malformed movement trace")
        for count,direction in raw:
            until = clock+int(count)
            if direction==".":
                for t in sorted(t for t in stamps if clock<=t<until):
                    stop,action,ev = stamps[t]
                    require(clock<=t<stop<=until,"Service during travel")
                    if t>clock:
                        stream.append((IDLE,clock,t,x,y,heading,0))
                    stream.append((action,t,stop,x,y,heading,ev))
                    clock = stop
                if clock<until:
                    stream.append((IDLE,clock,until,x,y,heading,0))
                clock = until
            else:
                turn = ("ENWS".index(direction)-heading)%4
                for _ in range(1 if turn==3 else turn):
                    heading += -1 if turn==3 else 1
                    stream.append((TURN,clock,clock,x,y,heading,0))
                dx,dy = STEP[heading%4]
                while clock<until:
                    before = x,y
                    x,y = x+dx,y+dy
                    require((x,y) in grid.CELLS and before in grid.NEAR[x,y],"Wrong aisle direction")
                    stream.append((DRIVE,clock,clock+1,x,y,heading,0))
                    clock += 1
        require(clock==end and sum(q[0] in (PICK,DROP,DOWN) for q in stream)==len(stamps),"Motion length or dwell")
    segments = [[i,*r] for i in range(1,UNITS+1) for r in instructions[i]]
    edges = set()
    def link(a,b,tag):
        if a and a!=b:
            require(segments[a-1][3]<=segments[b-1][2],f"Precedence {a} {b} type {tag} would reverse source time")
            edges.add((a,b,tag))
    event_row = {}
    departures = defaultdict(list)
    for n,(a,k,start,t,x,y,h,e) in enumerate(segments,1):
        if n>1 and segments[n-2][0]==a:
            link(n-1,n,1)
        if e:
            require(e not in event_row,"Repeated action")
            event_row[e] = n
        if k==DRIVE:
            dx,dy = STEP[h%4]
            departures[x-dx,y-dy].append((t,n))
    # Sweep a complete source cell timeline rather than looking at runtime decisions.
    for n,(a,k,start,t,x,y,h,e) in enumerate(segments,1):
        if k==DRIVE:
            _,before = max(((end,j) for end,j in departures[x,y] if end<=start),default=(0,0))
            if before and segments[before-1][0]!=a:
                link(before,n,2)
    place,previous,deck = {},{},{}
    put,take = defaultdict(list),defaultdict(list)
    ready = defaultdict(dict)
    conveyed = defaultdict(list)
    for i,(_,t,kind,u,b,p,_,dest,note) in enumerate(events,1):
        if kind=="BoxArrival":
            place[b] = dest
        if i not in event_row:
            continue
        n = event_row[i]
        t0 = segments[n-1][2]
        if b:
            link(previous.get(b),n,3)
            previous[b] = n
            owner = b.split("-")[0]
            if kind=="Unload":
                ready[owner][u] = n
            if kind in ("Retrieve","Pick","Scan") and t0>=next(
                    v["releaseS"] for v in data["report"]["orders"] if v["orderId"]==owner):
                for j in ready[owner].values():
                    if segments[j-1][3]<=t0:
                        link(j,n,7)
        if p and kind in ("Place","Convey","Load"):
            link(deck.get(p),n,6)
            deck[p] = n
            if kind=="Convey":
                conveyed[p.split("-")[0]].append(n)
            elif kind=="Load":
                for j in conveyed[p.split("-")[0]]:
                    if segments[j-1][3]<=t0:
                        link(j,n,6)
        # Two-place ports obey FIFO. A scan leaves the feed occupied until physical removal.
        if kind in ("Pick","Shelve","Retrieve","Place","Sort"):
            take[place[b]].append((n,b))
        if kind in ("Unload","Drop","Retrieve","Shelve") and dest!="RET":
            put[dest].append((n,b))
        if kind in ("Unload","Pick","Drop","Shelve","Retrieve","Sort","Place"):
            place[b] = dest
    require(set(put)==set(take),"Unbalanced physical address")
    for key,arrivals in put.items():
        leaves = take[key]
        require([b for _,b in arrivals]==[b for _,b in leaves],"FIFO receipt order")
        cap = grid.CAPACITY if key in (*grid.DOORS,*grid.RACK_IN.values(),*grid.RACK_OUT.values()) else 1
        for i,(n,_) in enumerate(arrivals):
            if i:
                link(arrivals[i-1][0],n,4)
                link(leaves[i-1][0],leaves[i][0],4)
            if i>=cap:
                link(leaves[i-cap][0],n,5)
    require([place[k] for k in data["ids"]]==data["where"],"Final custody")
    return segments,sorted(edges)


def check_dag(nodes,edges):
    delta = Counter()
    right = defaultdict(list)
    for a,b,_ in edges:
        require(1<=a<=len(nodes) and 1<=b<=len(nodes) and a!=b,"Invalid graph endpoint")
        right[a].append(b)
        delta[b]+=1
    ready = [i for i in range(1,len(nodes)+1) if not delta[i]]
    seen = 0
    while ready:
        node = ready.pop()
        seen+=1
        for nxt in right[node]:
            delta[nxt]-=1
            if not delta[nxt]:
                ready.append(nxt)
    require(seen==len(nodes),"Precedence cycle")

def digest(matrix):
    return hashlib.sha256("".join(flow.pipe(row)+"\n" for row in matrix).encode("ascii")).hexdigest()


@lru_cache(maxsize=None)
def profile(length,slow_ticks):
    """Trapezoidal integration in mm/s samples. Exact integer area sets the horizon."""
    upper = []
    for i in range(1,2001):
        cap = min(1500,750+40*max(i-slow_ticks,0)) if slow_ticks else 1500
        upper.append(min(40*i,cap))
        if i*1500<length*1000*FREQ:
            continue
        speeds = [0]+[min(v,40*j) for j,v in zip(range(i-1,-1,-1),upper)]
        area = sum(speeds)
        if area>=length*1000*FREQ:
            integral = 0
            fraction = []
            for a,b in zip(speeds,speeds[1:]):
                integral+=a+b
                fraction.append(integral/(2*area))
            require(fraction[-1]==1,"Travel endpoint")
            return tuple(fraction)+(1.,)*20
    raise ValueError("Travel outside island map")


def execute(nodes,edges,slow):
    """Release at event boundaries. Never use the sample loop of the block diagram."""
    check_dag(nodes,edges)
    requirements = defaultdict(set)
    for a,b,_ in edges:
        if nodes[a-1][0]!=nodes[b-1][0]:
            requirements[b].add(a)
    by_actor = defaultdict(list)
    for j,node in enumerate(nodes,1):
        by_actor[node[0]].append(j)
    done = set()
    queue,rolling = [],{}
    actor_pos = Counter()
    grants = [None]*len(nodes)
    now = 0
    limit_end = None
    left = len(nodes)
    while left:
        while queue and queue[0][0]==now:
            _,a = heapq.heappop(queue)
            lo,hi = rolling.pop(a)
            done.update(range(lo,hi+1))
            left-=hi-lo+1
            actor_pos[a]+=hi-lo+1
        if not left:
            break
        next_time = math.inf
        for a,stream in by_actor.items():
            at = actor_pos[a]
            if at==len(stream) or a in rolling:
                continue
            lo = hi = stream[at]
            _,op,start,t,x,y,h,_ = nodes[lo-1]
            release = max(0,t*FREQ-1) if op==16 else start*FREQ
            if now<release:
                next_time = min(next_time,release)
                continue
            if not requirements[lo]<=done:
                continue
            if op==TURN and any(((u-x)**2+(v-y)**2)<=1
                     for j,_ in rolling.values() for _,s,_,_,u,v,_,_ in [nodes[j-1]] if s==TURN):
                continue
            if op==DRIVE:
                for later in stream[at+1:]:
                    ahead = nodes[later-1]
                    if ahead[1]!=DRIVE or ahead[6]!=h or not requirements[later]<=done:
                        break
                    hi = later
                if slow and a==1 and limit_end is None:
                    limit_end = now+60*FREQ
                nslow = max(0,limit_end-now) if a==1 and limit_end else 0
                span = len(profile(hi-lo+1,nslow))
            elif op==TURN:
                span = 2*FREQ
            elif op in (IDLE,16):
                span = max(1,t*FREQ-now)
            else:
                span = (t-start)*FREQ
                if slow and a==ROBOT+1:
                    span = (span*13+9)//10
            require(span>0,"Empty action")
            rolling[a] = lo,hi
            heapq.heappush(queue,(now+span,a))
            for i in range(lo,hi+1):
                grants[i-1] = (lo,hi,now,now+span)
        wake = min(next_time,queue[0][0] if queue else math.inf)
        require(now<wake<math.inf,"No schedulable work")
        now = wake
    for a,b,tag in edges:
        if grants[a-1]==grants[b-1]:
            require(tag==1 and a+1==b and nodes[a-1][1]==nodes[b-1][1]==DRIVE,"Invalid shared grant")
        else:
            require(grants[a-1][3]<=grants[b-1][2],"Premature start")
    return grants


def offsets(seed):
    require(type(seed) in (int,float) and seed==int(seed),"Integral position seed")
    u = list(uniform(ROBOT*2,int(seed)))
    return [(.01*r*math.cos(2*math.pi*t),.01*r*math.sin(2*math.pi*t)) for r,t in zip(u[::2],u[1::2])]


def motion(nodes,grants,seed,slow):
    """Produce consecutive samples. Each row contains x,y and unwrapped heading in quarter turns."""
    actual = offsets(seed)
    ref = [[x-.5,y-.5,0.] for x,y in grid.HOMES.values()]
    position = [[x+u,y+v] for (x,y,_),(u,v) in zip(ref,actual)]
    schedule = defaultdict(list)
    initial = None
    for n,(row,g) in enumerate(zip(nodes,grants,strict=True),1):
        r,op,*_ = row
        lo,hi,a,b = g
        if n!=lo or op not in (DRIVE,TURN):
            continue
        u,v,angle = nodes[hi-1][4:7]
        if op==DRIVE:
            if r==1 and slow and initial is None:
                initial = a
            lag = max(initial+60*FREQ-a,0) if r==1 and initial is not None else 0
            points = profile(hi-lo+1,lag)
        else:
            points = tuple(i/(b-a) for i in range(1,b-a+1))
        require(len(points)==b-a,"Sample horizon")
        schedule[a].append((r-1,(u-.5,v-.5,float(angle)),points))
    active = {}
    alpha = -math.expm1(-1/(FREQ*.1))
    for tick in range(max(g[3] for g in grants)+1):
        if tick:
            for r,target,points in schedule.get(tick-1,()):
                active[r] = (tuple(ref[r]),target,iter(points))
            for r,(a,b,steps) in list(active.items()):
                f = next(steps,None)
                if f is None:
                    del active[r]
                else:
                    ref[r] = [(1-f)*x+f*y for x,y in zip(a,b)]
            for r,(u,v) in enumerate(actual):
                position[r][0]+=alpha*(ref[r][0]+u-position[r][0])
                position[r][1]+=alpha*(ref[r][1]+v-position[r][1])
        yield tuple(z for r,p in enumerate(position) for z in (*p,ref[r][2]))


def fixture():
    digests = []
    for k in range(1,5):
        data = synthetic(k)
        nodes,edges = graph(data)
        digests.append(dict(scenario=k,segments=len(nodes),precedences=len(edges),
                            nodeSha=digest(nodes),edgeSha=digest(edges),
                            eventSha=hashlib.sha256(("\n".join(data["events"])+"\n").encode()).hexdigest(),
                            grants=[digest(execute(nodes,edges,slow)) for slow in (False,True)]))
    return encoded(dict(kind="synthetic",cases=digests,profiles=[
        [n,t,len(profile(n,t)),profile(n,t)[19]] for n,t in [(1,0),(2,0),(3,1200),(8,40)]]))


def captures():
    return {**{name:synthetic(i) for i,name in enumerate(NAMES[:4],1)},**saved()}


def matrix(x):
    if not x:
        return []
    return x if isinstance(x[0],list) else [x]


def terminal(d):
    pos = dict()
    sealed = set()
    on_deck = defaultdict(list)
    assigned = {}
    load = set()
    shipped = set()
    for row in d["decks"]:
        t,name,why,cut,*boxes = row.split("|")
        assigned[name] = [b.split(",")[0] for b in boxes]
    for row in d["events"]:
        serial,t,kind,actor,b,p,o,target,outcome = row.split("|")
        if kind in ("BoxArrival","Unload","Shelve","Retrieve","Pick","Drop","Place","Sort"):
            pos[b] = target
        if kind=="Place":
            require(p not in sealed,"Late pallet change")
            on_deck[p].append(b)
            if outcome=="closed":
                sealed.add(p)
        if kind=="Load":
            require(p in sealed and p not in load and p not in shipped,"Invalid loading")
            load.add(p)
        if kind=="Depart":
            shipped.update(load)
            load.clear()
    require(assigned==on_deck and shipped==sealed==set(assigned),"Pallet membership or manifest")
    states = ["Shipped" if pos[b] in shipped else "Returned" for b in d["ids"]]
    require(states==d["states"] and [pos[b] for b in d["ids"]]==d["where"],"Carton destinations")
    raw = "\n".join(flow.pipe(r) for r in zip(d["ids"],states,d["where"],strict=True))
    return hashlib.sha256(raw.encode()).hexdigest(),len(assigned)


def confirm(d,q,ordinal):
    """Verify every node, arc, handoff and permission against an independent clock."""
    nodes,edges = graph(d)
    check_dag(nodes,edges)
    require(q["proof"]==[True,True] and q["segments"]==len(nodes) and q["links"]==len(edges)
            and q["nodeSha"]==digest(nodes) and q["edgeSha"]==digest(edges),"Precedence evidence")
    require(q["seed"]==20274800+ordinal and q["name"]==NAMES[ordinal-1] and q["matched"] is True
            and q["label"]==("synthetic" if ordinal<=4 else "archived S9"),"Execution input identity")
    require(q["eventSha"]==hashlib.sha256(("\n".join(d["events"])+"\n").encode()).hexdigest(),"Source event hash")
    where,decks = terminal(d)
    event_rows = {n[7]:j for j,n in enumerate(nodes) if n[7]}
    r = Counter(a[0] for a in nodes)
    arms = [r[j] for j in range(ROBOT+1,LAST+1)]
    require(len(q["variants"])==2 and q["diagram"]==dict(systems=11,blocks=48,signals=46),"Missing system")
    for slow,x in enumerate(q["variants"]):
        grants = execute(nodes,edges,bool(slow))
        require(x["slow"] is bool(slow) and x["grantSha"]==digest(grants),"Completion or permission error")
        count = max(item[-1] for item in grants)
        require(x["samples"]==count+1 and abs(x["activeEndS"]-count/FREQ)<1e-9 and
                x["lightEndS"]==d["report"]["endS"] and
                abs(x["longer"]-(x["activeEndS"]/x["lightEndS"]-1))<1e-12,"End time")
        require(x["discreteMatch"] is True and 0<=x["errorM"]<=1e-9 and 0<=x["maxSettlingM"]<=1e-5 and
                x["simS"]>0 and x["loopS"]>0 and x["closest"][3]>0,"Inconsistent simulation")
        require(x["whereSha"]==where and x["cartons"]==len(d["ids"]) and x["decks"]==decks and
                x["armActions"]==arms,"Carton, pallet or arm totals")
        straights = sum(row[1]==DRIVE and grants[j][0]==j+1 for j,row in enumerate(nodes))
        require(x["straights"]==straights and x["coasting"]==sum(n[1]==DRIVE for n in nodes)-straights,
                "Straight grant count")
        require(len(matrix(x["orders"]))==len(d["report"]["orders"]),"Order roster")
        for o,(a,b,c) in zip(d["report"]["orders"],matrix(x["orders"]),strict=True):
            seal = max(grants[event_rows[i]][3] for i,line in enumerate(d["events"],1)
                       if line.endswith("|closed") and line.split("|")[5].startswith(o["orderId"]+"-"))
            require(a==o["closedS"] and abs(b-seal/FREQ)<=1e-9 and abs(c-(b/a-1))<=1e-12,"Sealing time")
        close = matrix(x["close"])
        require(len(close)==x["under100"] and all(0<v[3]<100 and len(v)==10 for v in close),"Near sample list")
        require([v[:3] for v in close]==sorted(v[:3] for v in close) and
                len({tuple(v[:3]) for v in close})==len(close),"Reordered or repeated near samples")
        yield nodes,grants,x


def corners(x,y,h):
    c,s = math.cos(h),math.sin(h)
    return [(x+a*c-b*s,y+a*s+b*c) for a,b in ((-.4,-.29),(.4,-.29),(.4,.29),(-.4,.29))]


def polygon_gap(a,b):
    """Separate using the four face normals, then project each vertex onto the four segments."""
    gap = math.inf
    separate = False
    for s,t in ((a,b),(b,a)):
        for i,(x,y) in enumerate(s):
            u,v = s[i-1][0]-x,s[i-1][1]-y
            den = u*u+v*v
            if all(u*(q-y)-v*(p-x)>0 for p,q in t):
                separate = True
            for p,q in t:
                f = min(1.,max(0.,(u*(p-x)+v*(q-y))/den))
                gap = min(gap,(p-x-u*f)**2+(q-y-v*f)**2)
    return math.sqrt(gap) if separate else 0.


@lru_cache(maxsize=2048)
def gap(x,y,h,X,Y,H):
    a,b = h/(math.pi*.5),H/(math.pi*.5)
    if abs(a-round(a))<1e-12 and abs(b-round(b))<1e-12:
        half = [.4,.29]
        return math.hypot(max(0,abs(X-x)-half[round(a)%2]-half[round(b)%2]),
                          max(0,abs(Y-y)-half[1-round(a)%2]-half[1-round(b)%2]))
    return polygon_gap(corners(x,y,h),corners(X,Y,H))


def replay_pose(path,nodes,grants,record,seed):
    require(path.resolve()==path and path.is_file() and path.stat().st_size==record["samples"]*ROBOT*24,
            "Missing pose history")
    bits = path.read_bytes()
    require(hashlib.sha256(bits).hexdigest()==record["poseSha"],"Changed pose history")
    measured = struct.iter_unpack("<"+"ddd"*ROBOT,bits)
    expected = motion(nodes,grants,seed,record["slow"])
    reported = {tuple(r[:3]):r for r in matrix(record["close"])}
    nearest = record["closest"]
    hit = False
    best,err = math.inf,0.
    for tick,(frame,target) in enumerate(zip(measured,expected,strict=True)):
        for i in range(0,len(frame),3):
            delta = max(abs(frame[i]-target[i]),abs(frame[i+1]-target[i+1]),abs(frame[i+2]-target[i+2]*math.pi/2))
            require(math.isfinite(delta) and delta<=1e-9,"Independent pose or yaw mismatch")
            err = max(err,delta)
        # A hull fits inside a half-metre radius, so pairs outside this band
        # can neither improve the global minimum nor enter the reporting set.
        cutoff = (1.+max(best,.1))**2
        for i in range(0,len(frame),3):
            x,y,h = frame[i:i+3]
            for j in range(i+3,len(frame),3):
                X,Y,H = frame[j:j+3]
                if (X-x)**2+(Y-y)**2>cutoff:
                    continue
                distance = gap(x,y,h,X,Y,H)
                require(distance>0,"Intersecting rectangles")
                best = min(best,distance)
                key = (tick,i//3+1,j//3+1)
                if distance<.1 or key==tuple(nearest[:3]):
                    proof = [distance*1000,x,y,h,X,Y,H]
                    if distance<.1:
                        require(key in reported and max(abs(a-b) for a,b in zip(proof,reported.pop(key)[3:],strict=True))<1e-7,
                                "Missing or altered close pair")
                    if key==tuple(nearest[:3]):
                        require(max(abs(a-b) for a,b in zip(proof,nearest[3:],strict=True))<1e-7,"Minimum witness")
                        hit = True
    require(hit and not reported and abs(best*1000-nearest[3])<1e-7,"Minimum or near history")
    return err


def compare(folder):
    """Review standalone preflight records without accepting them as stage outputs."""
    sources = captures()
    paths = sorted(folder.glob("*.json"))
    require(paths,"No preflight records")
    for f in paths:
        key = f.stem
        record = json.loads(f.read_bytes())
        for nodes,grants,row in confirm(sources[key],record,NAMES.index(key)+1):
            err = replay_pose(folder/"samples"/(row["poseSha"]+".bin"),nodes,grants,row,record["seed"])
            print("checked",key,row["slow"],row["samples"],err,flush=True)


def miniature(n):
    u = flow.orders.seeded_order(16,202749000+n)
    counts = [1+j%3 for j in u[:2]]
    dims = (300+10*u[12],200+5*u[13],150+5*u[14],1+u[15]%5)
    source = {i:(dims,)*v for i,v in enumerate(counts,1)}
    idx = iter(u[4:])
    arrivals = [dict(orderId=f"O{i:02d}",knownS=t,dueS=grid.CLOCK.first_due+(i-1)*grid.CLOCK.truck,
                     boxes=[[*dims,6*next(idx)] for _ in source[i]])
                for i,t in enumerate([15*u[2],10*u[3]],1)]
    data = dict(name="E7 checks",robots=ROBOT,slotCount=len(grid.SLOTS),orders=arrivals,pallets=[],arm=[],
                stops=[],labels=[["O02-001","unreadable"]] if n%7==0 and counts[1]>1 else [],recalls=[])
    d = flow.build(source,n,"rehearsal",prepared=(data,dict(ranks=[1,2],desired=[],knownS=0)),fixed=[])
    where = {}
    for e in d["events"]:
        q = e.split("|")
        if q[2] in ("Place","Sort"):
            where[q[4]] = q[7]
    d["where"] = [where[k] for k in d["ids"]]
    return d


def verify_mini(x):
    n = x["index"]
    d = miniature(n)
    nodes,edges = graph(d)
    grants = execute(nodes,edges,n%2==0)
    require(x["events"]==len(d["events"]) and x["segments"]==len(nodes) and x["links"]==len(edges)
            and x["samples"]==max(g[3] for g in grants)+1 and x["nodeSha"]==digest(nodes)
            and x["edgeSha"]==digest(edges) and x["grantSha"]==digest(grants),f"Different mini schedule {n}")
    k = next(k for k,z in enumerate(nodes) if z[0]==1 and z[1]==DRIVE)
    a,b = grants[k][-2:]
    times = sorted({0,20,a,a+5,a+19,a+40,b-1,b,b+1,*range(20*FREQ,91*FREQ,10*FREQ)})
    require(x["times"]==times and len(x["poses"])==len(times),"Position sample indices")
    frames = dict(zip(times,x["poses"],strict=True))
    err = 0.
    for t,frame in enumerate(motion(nodes,grants,20274900+n,n%2==0)):
        if t in frames:
            err = max([err]+[abs(v*(math.pi/2 if i%3==2 else 1)-z)
                      for i,(v,z) in enumerate(zip(frame,frames.pop(t),strict=True))])
            if not frames:
                break
    require(not frames and err<=1e-9,f"Different mini motion {n}")
    return err


def random_check(files,limit):
    rows = [json.loads(x) for f in files for x in f.read_bytes().splitlines()]
    require(sorted(x["index"] for x in rows)==list(range(1,limit+1)),"Miniature roster")
    biggest = max(verify_mini(x) for x in rows)
    print("Seeded E7",len(rows),"maximum error",biggest,
          {k:sum(x[k] for x in rows) for k in ("segments","links","events","samples")},
          "pose samples",sum(len(x["times"]) for x in rows))


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--compare",type=Path)
    cli.add_argument("--random",type=Path,nargs="+")
    cli.add_argument("--limit",type=int,default=1000)
    args = cli.parse_args()
    require(FIXTURE.read_bytes()==fixture(),"Synthetic execution graphs or motion changed")
    print("Four synthetic floor schedules and eight grant tables matched.")
    if args.compare:
        compare(args.compare.resolve())
    if args.random:
        random_check(args.random,args.limit)


if __name__=="__main__":
    main()
