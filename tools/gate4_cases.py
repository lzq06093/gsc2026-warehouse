"""Rank-only gate-four protocol and independent input generator."""
from copy import deepcopy
import hashlib
import math
import struct

from battery_model import Batteries, CAPACITY
import archived_prefix
import reference_faults as fault
import reference_oversize as wide
import reference_supply as supply
import reference_stall as monitor
from freeze_p1 import require

flow = fault.flow
grid = flow.sim
rng = flow.orders.seeded_order
clock = grid.CLOCK
MODES = ("fixed","oneway","twoway")
TUNING = ("rehearsal","practice")
DIVERT = ("practice","repeat")
SERIES = TUNING+("gate","repeat")
NAMES = tuple(f"a{i:02d}_{m}" for i in range(1,11) for m in MODES)+tuple(f"b{i:02d}" for i in range(1,21))
HEAVY = ((300,200,150,20),(310,210,145,21),(290,220,155,22))


def identity(name,series):
    require(name in NAMES and series in SERIES,"Unknown gate-four input")
    a = name.startswith("a")
    i = int(name[1:3])
    step,offset,n = (5,0,50) if series in TUNING else (8 if a else 4,120,80)
    ranks = [offset+(step*(i-1)+k)%n+1 for k in range(5)]
    prefix = (202720 if series in DIVERT else 202710)+int(not a)
    return a,i,ranks,prefix*10000+100*i


def dataset(source,series):
    if series in TUNING:
        return flow.dataset(source,"rehearsal")
    require(series in ("gate","repeat"),"Unknown evaluation")
    api = flow.local
    require(source.resolve()==source and source.stat().st_size==api.DATA_BYTES and
            api.file_digest(source)==api.DATA_SHA256,"Input integrity")
    if archived_prefix.enabled():
        rows = archived_prefix.selected(source,"gate4")
        roster = list(rows)
    else:
        rows = flow.json.loads(source.read_bytes())
        _,keys = flow.orders.select(rows,flow.orders.Rules())
        require(flow.orders.ids_digest(keys)==api.IDS_SHA256,"Split integrity")
        split = rng(len(keys),flow.orders.SEED)
        roster = [keys[split[50+k-1]-1] for k in range(121,201)]
    selected = {}
    for k,key in enumerate(roster,121):
        items = rows[key]["item_sequence"]
        selected[k] = tuple((*flow.orders.dimensions(b),b["weight/kg"])
                            for b in (items[str(j)] for j in range(1,len(items)+1)))
    return selected


def pipe(*parts):
    return "|".join(map(str,parts))


def box_name(j,b):
    return f"O{j:02d}-{b:03d}"


def stamp(inputs,plan,ordinal,script):
    # Physical data are hashed locally and never emitted in the public result.
    rows = [pipe("gate4",plan["seed"],inputs["robots"],inputs["slotCount"])]
    for rank,serial,o in zip(plan["ranks"],ordinal,inputs["orders"],strict=True):
        n = len(o["boxes"])
        rows.append(pipe("order",rank,serial,o["orderId"],o["knownS"],o["dueS"],o["class"],n))
        high = flow.orders.recall(n,0.03,100000+serial)[1]
        for k,(x,y,z,kg,t) in enumerate(o["boxes"],1):
            rows.append(pipe(k,x,y,z,struct.pack(">d",float(kg)).hex(),int(high[k-1]),t))
    return hashlib.sha256(("\n".join(rows+script)+"\n").encode("ascii")).hexdigest()


def simulate(inputs,plan,ordinals,requests,carrier,powered):
    source = {k:tuple(tuple(b[:4]) for b in o["boxes"]) for k,o in zip(plan["ranks"],inputs["orders"],strict=True)}
    choices = [[2,2,b,t,t+1,t,1,1] for b,t in requests]
    changes = bool(inputs["changes"])
    priority = fault.edit.Ranking if changes else fault.edit.policies(inputs["orders"])
    script = deepcopy(inputs)
    script["outages"] = [dict(e,lengthS=math.inf if e["lengthS"]<0 else e["lengthS"]) for e in inputs["outages"]]
    has_fault = script["closures"] or script["outages"]
    return flow.build(source,plan["index"],plan["series"],prepared=(script,plan),fixed=choices,shuffle=ordinals,
                      zone=fault.cart.ranking.heavy.Zone,priority=priority,
                      cart=fault.cart.road.Carrier if carrier else None,edits=fault.edit.Changes,
                      fault=fault.faults.Failures if has_fault else None,battery=Batteries if powered else None)


def target(reference,number,seed):
    """Midpoint of an occupied interval, or the initial physical scan cluster."""
    spans = []
    first = {}
    if number==2:
        for record in reference["jobs"]:
            _,robot,b,_,_,_,_,_,lo,hi,_,_ = record.split("|")
            if int(hi)-int(lo)>=4:
                spans.append((b,int(lo),int(hi),"R"+robot))
    else:
        for line in reference["events"]:
            _,stamp,kind,unit,b,p,_,_,result = line.split("|")
            t = int(stamp)
            if number==5 and unit=="A2" and kind=="Place":
                if p in first:
                    spans.append((b,t-clock.place,t,unit))
                first[p] = t
            if number==19 and kind=="Scan" and result=="stack":
                if not spans or t<=spans[0][1]+3*clock.load:
                    spans.append((b,t,t,unit))
    require(bool(spans),"Missing baseline interval")
    if number==19:
        require(len(spans)>=2,"Missing scan cluster")
        keys = rng(len(spans),seed+17)[:2]
        return spans[0][1],[spans[k-1][0] for k in keys]
    spans.sort()
    j = rng(len(spans),seed+17)[0]
    b,a,z,unit = spans[j-1]
    return (a+z)//2,[unit,b,a,z,j,len(spans)]


def build(name,series,source):
    a,i,ranks,seed = identity(name,series)
    count = sum(len(source[k]) for k in ranks)
    removed = []
    while count>400:
        k = ranks.pop()
        removed.insert(0,k)
        count -= len(source[k])
    require(len(ranks)>=1,"No eligible demand")
    base_count = len(ranks)
    stock = a and i%2==1
    mode = name[4:] if a else ("twoway" if i==20 else "fixed")
    b = 0 if a else i
    extra = b in (17,20)
    if extra:
        ranks.append(0)
    ordinals = [v+(0 if series in TUNING else 50) if v else 9000+b for v in ranks]
    notice = clock.truck*math.ceil((count*clock.arrival_gap+clock.truck)/clock.truck)
    known = notice if stock else 0
    plan = dict(index=i,series=series,knownS=known,ranks=ranks,removed=removed,seed=seed,stock=stock,desired=[])
    inputs = dict(name=name,orders=[],robots=len(grid.HOMES),slotCount=len(grid.SLOTS),stops=[],labels=[],
                  recalls=[],arm=[],pallets=[],supply=mode,changes=[],outages=[],closures=[],battery={})
    script = []
    def tag(*row):
        script.append(pipe(*row))
    group = rng(base_count,seed+18)
    urgent = group[-1] if b in (12,13,20) else 0
    ids = []
    times = []
    owner = []
    for j,k in enumerate(ranks,1):
        rows = HEAVY if not k else source[k]
        base = len(ids)
        arrival = [0]*len(rows)
        for slot,idx in enumerate(rng(len(rows),seed+j),1):
            arrival[idx-1] = (base+slot)*clock.arrival_gap
        t = notice if b==12 and j==urgent else known
        kind = "urgent" if j==urgent else "normal"
        due = t+clock.first_due+(j-1)*clock.truck
        inputs["orders"].append(fault.cart.order(j,kind,arrival,t,rows,due))
        times.extend(arrival)
        owner.extend([j]*len(rows))
        ids.extend(box_name(j,n+1) for n in range(len(rows)))
    nodes = rng(inputs["robots"],seed+12)
    pieces = rng(len(ids),seed+11)
    doors = rng(len(grid.ISLANDS),seed+16)
    ticks = rng(clock.window,seed+15)
    t = clock.load+ticks[0]%(clock.window//2)
    y1,y2 = [grid.STOPS[grid.RACK_IN[1]][1]+j-1 for j in rng(4,seed+22)[:2]]
    west,east = [grid.STOPS[k][0] for k in grid.DOORS]
    carrier = b in (13,20)
    powered = b in (11,20)
    manifest = []
    requests = []
    labels = []
    def fail(u,at,d):
        inputs["outages"].append(fault.fail(u,at,d))
        tag("fail",u,at,d)
    def closure(x,y,at,d):
        inputs["closures"].append(fault.close(at,d,(x,y)))
        tag("closed",x,y,at,d)
    def stop(robot,at,span):
        inputs["stops"].append([robot,at,span])
        tag("stop",robot,at,span)
    def ask(k,at):
        requests.append((k,at))
    if a and i>=6:
        for q in (1,2):
            stop(nodes[q-1],known+q*clock.window,(q+1)*clock.load)
            ask(pieces[q-1],known+q*clock.truck//2)
    if b in (2,5,19):
        plain = simulate(inputs,plan,ordinals,[],False,False)
        anchor,span = target(plain,b,seed)
        tag("witness",anchor,*span)
    if b==1:
        for k in range(3):
            fail("R"+str(nodes[k]),t+k*clock.window,clock.load*2)
    elif b in (2,5):
        fail(span[0],anchor,clock.truck//2 if b==2 else clock.truck)
    elif b==3:
        for k in range(2):
            fail("R"+str(nodes[k]),t+ticks[k+1]%clock.load,-1)
    elif b in (4,6,7,8):
        fail({4:"A1",6:"K3",7:"K5",8:"U1"}[b],t,clock.window//2 if b in (4,6) else clock.truck)
    elif b==9:
        closure(east,y1,t,clock.truck//2)
    elif b==10:
        closure(east,y1,t,clock.window)
        closure(west,y2,t+clock.load,clock.truck//2)
        fail("R"+str(nodes[0]),t+2*clock.load,clock.window//2)
    if powered:
        level = CAPACITY*3//10
        inputs["battery"] = dict(start=[level]*inputs["robots"])
        tag("energy",level)
    if carrier:
        tag("express",urgent)
    if b in (14,20):
        require(len(group)>=4+(b==20),"Exception script requires four distinct editable orders")
        j = group[2]
        n = rng(len(inputs["orders"][j-1]["boxes"]),seed+19)[0]
        edits = [fault.edit.change(t,"due",clock.first_due+ticks[1],group[0]),
                 fault.edit.change(t+clock.load,"class","timed",group[1]),
                 fault.edit.change(t+2*clock.load,"drop",[n],j),
                 fault.edit.change(t+3*clock.load,"cancel",[],group[3])]
        inputs["changes"] = edits
        for x in edits:
            val = x["value"]
            tag("edit",x["timeS"],x["orderId"],x["kind"],",".join(val) if isinstance(val,list) else val)
    if b==15:
        at = min(clock.truck//2,clock.arrival_gap*len(ids)//2)+ticks[1]%clock.load
        # Interleave older, recent and future receipts without peeking at outcomes.
        bands = [[k for k in pieces if int(times[k-1]>at)+int(times[k-1]>at-2*clock.load)==z] for z in range(3)]
        while len(requests)<10 and any(bands):
            for band in bands:
                if band and len(requests)<10:
                    ask(band.pop(0),at)
        require(len(requests)==10,"Need ten requests")
    if b==16:
        labels = [ids[k-1] for k in pieces[:5]]
        for k in range(2):
            ask(pieces[5+k],t+clock.load*k)
    if extra:
        heavy = rng(len(HEAVY),seed+20)[0]
        ask(count+heavy,count*clock.arrival_gap+ticks[5]%clock.load+clock.arrival_gap)
    if b in (18,20):
        recalled = rng(4,seed+21)[0]
        for j in range(1,5):
            arrival = ticks[j]%clock.load+clock.load*j
            recall = arrival+clock.load if j==recalled else None
            manifest.append(wide.item(j,arrival,0,clock.first_due,recall))
            tag("side",j,arrival,recall or 0)
    if b==19:
        labels = span
        start = anchor+4*clock.load
        fail("R"+str(nodes[0]),start+ticks[1]%clock.load,clock.load*2)
        fail("K"+str(doors[0]),start+ticks[2]%clock.load,clock.load*2)
        pool = [k for k in pieces if ids[k-1] not in labels]
        moments = sorted(start+ticks[q]%clock.load for q in (3,4,5))
        for j in range(3):
            ask(pool[j],moments[j])
    if b==20:
        fail("R"+str(nodes[0]),t,2*clock.load)
        fail("K"+str(doors[0]),t+clock.load,clock.window//2)
        fail("A1",t+2*clock.load,clock.window//2)
        fail("U1",t+3*clock.load,2*clock.load)
        closure(west,y2,t+clock.load,clock.window//2)
        stop(nodes[1],t+clock.window,2*clock.load)
        pool = [k for k in pieces if owner[k-1] in group[:2]]
        require(len(pool)>=4,"Insufficient ordinary exception inputs")
        labels = [ids[k-1] for k in pool[:2]]
        ask(pool[2],t+clock.load)
        ask(pool[3],t+2*clock.load)
    for x in labels:
        inputs["labels"].append([x,"unreadable"])
        tag("label",x,"unreadable")
    requests.sort(key=lambda x:x[1])
    for k,at in requests:
        tag("ask",ids[k-1],at)
    plan["desired"] = ["inbound"]*len(requests)
    return inputs,plan,ordinals,requests,carrier,powered,script,manifest


class RecordedJourney(wide.Journey):
    """Keep the interruption and the end of braking as separate binary64 observations."""
    def brake(self,clock):
        elapsed = clock-self.start
        rise = min(self.ramp,elapsed)
        full = max(0,elapsed-self.ramp)
        fall = max(0,elapsed-(self.duration-self.ramp))
        # Integrate the rising triangle, plateau and trailing speed deficit.
        progress = rise**2/2 + full*self.ramp - fall**2/2
        braking = min(rise,self.duration-elapsed)
        area = self.ramp*(self.duration-self.ramp)
        gain = tuple((end-start)/area for start,end in zip(self.origin,self.target,strict=True))
        entry = tuple(start+c*progress for start,c in zip(self.origin,gain,strict=True))
        halt = tuple(x+c*(braking**2/2) for x,c in zip(entry,gain,strict=True))
        seconds = math.ceil(braking-1e-10)
        return [clock,clock+seconds,*entry,*halt,self.load,2,braking,seconds],halt


def compute(name,series,source,twice=True):
    data,plan,ordinals,asked,carrier,powered,script,wide_items = build(name,series,source)
    def one():
        trace = simulate(data,plan,ordinals,asked,carrier,powered)
        if wide_items or series in DIVERT and any(
                x.split("|")[2]=="BoxArrival" and x.split("|")[-1] in {"size","weight","bigArm"}
                for x in trace["events"]):
            profile = RecordedJourney if series in DIVERT else wide.Journey
            trace["side"] = wide.collect(dict(orders=data["orders"],events=trace["events"]),
                                         wide_items,journey=profile)
        return trace
    result = one()
    if twice and name.startswith("a"):
        require(flow.json.dumps(result,allow_nan=False)==flow.json.dumps(one(),allow_nan=False),"Reference nondeterminism")
    if name.startswith("a") and plan["index"]<=5:
        result["fair"] = supply.witness([o["boxes"] for o in data["orders"]],ordinals,result["decks"])
    result.update(script=script,inputSha=stamp(data,plan,ordinals,script),method=data["supply"])
    return result
