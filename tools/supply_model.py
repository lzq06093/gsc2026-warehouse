"""Small deterministic window auctions over a read-only transportation snapshot."""
from itertools import permutations
from functools import lru_cache

import reference_islands as grid
import reference_packing as geom

WINDOW = 6
PER_BOX = grid.SCAN+grid.CLOCK.place
METHODS = ("fixed","oneway","twoway")


def bodies(layout,items):
    out = []
    for slot,x,y,z,angle in layout:
        l,w,h = items[slot-1][:3]
        if angle:
            l,w = w,l
        out.append((x,y,z,l,w,h))
    return tuple(out)


@lru_cache(maxsize=8192)
def stable(profile):
    polygons = []
    for i,row in enumerate(profile):
        polygon,_,ok,_ = geom.support(profile[:i],polygons,row)
        if not ok or any(geom.contact_area(row,v)>0 and v[2]+v[5]>row[2] for v in profile[:i]):
            raise ValueError("Unstable or obstructed insertion")
        polygons.append(polygon)
    return True


@lru_cache(maxsize=4096)
def orders(profile):
    # Earlier, fixed support is already present. Every overlapping lower
    # footprint must precede the upper one, including non-contact blockers.
    deps = {(i,j) for i,a in enumerate(profile) for j,b in enumerate(profile)
            if a[2]<b[2] and geom.contact_area(a,b)>0}
    return tuple(p for p in permutations(range(len(profile))) if all(p.index(i)<p.index(j) for i,j in deps))


def charge(start,order,eta,distance):
    end = start
    for i in order:
        end = max(end,eta[i])+PER_BOX
    return 10*end+distance


def estimate(t,order,rows):
    eta = [t]*len(order)
    travel = 0
    series = {}
    for idx in order:
        delay,hops,rack = rows[idx]
        travel += hops
        if rack:
            series[rack] = series.get(rack,0)+1
            delay += grid.RACK*series[rack]
        eta[idx] += delay
    return eta,travel


def predict(snapshot,order):
    """Consume immutable service and queue facts in precedence order."""
    now,assets,arms,queued,window,offers,committed = snapshot
    fleet = list(assets)
    release = dict(arms)
    exits = {k:[now]*grid.CAPACITY for k in grid.ISLANDS}
    eta = {}
    distance = committed
    for b in (*queued,*(window[i] for i in order)):
        if b in eta:
            continue
        origin,goal,ready,rack,output,booked,picked = offers[b]
        if rack:
            ready = max(ready,release[rack],exits[rack][0])+grid.RACK
            release[rack] = ready
        if output:
            ready = max(ready,exits[output][-1])
        if booked>=0:
            eta[b] = booked
        else:
            arrival,j = min((max(ready,free)+grid.distances(at)[origin],j)
                            for j,(free,at) in enumerate(fleet))
            hops = grid.distances(origin)[goal]
            distance += grid.distances(fleet[j][1])[origin]+hops
            picked = arrival+grid.CLOCK.pick
            eta[b] = picked+hops+grid.CLOCK.drop
            fleet[j] = (eta[b],goal)
        if output:
            exits[output].pop(0)
            exits[output].append(max(ready,picked))
    return [eta[b] for b in window],distance


def decide(method,start,profile,local,snapshot):
    now,_,_,_,window,_,_ = snapshot
    possibilities = orders(profile)
    initial = tuple(range(len(window)))
    if not possibilities or possibilities[0]!=initial:
        raise ValueError("Original order infeasible")
    first = {}
    for order in possibilities:
        eta,travel = estimate(now,order,local)
        first[order] = charge(start,order,eta,travel)
    if method=="oneway":
        best = min(first,key=lambda p:(first[p],p))
        return best,0,first[initial],first[best],[]
    ranking = sorted(first,key=lambda p:(first[p],p))
    replies = {}
    queries = []
    previous = None
    for turn in range(1,4):
        fresh = [p for p in ranking[:8] if p not in replies]
        if initial not in replies and initial not in fresh:
            fresh.append(initial)
        if not fresh:
            break
        for order in fresh:
            eta,dist = predict(snapshot,order)
            score = charge(start,order,eta,dist)
            replies[order] = (score,eta,dist)
            queries.append((turn,order,score,eta,dist))
        best = min(replies,key=lambda p:(replies[p][0],p))
        value,eta,dist = replies[best]
        if previous is not None and value>=previous:
            break
        previous = value
        ranking = sorted(possibilities,key=lambda p:(charge(start,p,eta,dist),p))
    return best,queries[-1][0],replies[initial][0],replies[best][0],queries


def encode(t,lane,pid,window,answer):
    chosen,turns,j0,j,queries = answer
    def perm(p):
        return "".join(str(i+1) for i in p)
    fields = [t,lane,pid,",".join(window),turns,len(queries),j0,j,perm(chosen)]
    fields.extend(",".join(map(str,[turn,perm(p),v,d,*eta])) for turn,p,v,eta,d in queries)
    return "|".join(map(str,fields))


def observe(time,lane,window,sequence,held,locations,queue,carried,workers,calendar,fleet,power,source,prior_claims):
    """Read only pending completions, vehicle commitments and current cargo.
    No future outage, order, demand or route decision is visible.
    """
    to = grid.STOPS
    rep = {j:to[names[0]] for j,names in grid.FEEDS.items()}
    k_in = {v:k for k,v in grid.RACK_IN.items()}
    k_out = {v:k for k,v in grid.RACK_OUT.items()}
    slots = grid.SLOTS
    deadline = time+grid.CLOCK.limit
    arm = {k:time for k in grid.ISLANDS}
    retrieving = {}
    for t,_,_,op,data in calendar:
        if op in ("Shelve","Retrieve","ManualRack","ManualStore"):
            k = int(data[0][1:])
            arm[k] = t
            if op in ("Retrieve","ManualRack"):
                retrieving[k] = data[1]
    for k in grid.ISLANDS:
        if fleet.fault and f"K{k}" in fleet.fault.stopped and k not in retrieving:
            arm[k] = deadline
    bot = []
    committed = 0
    appointments = {}
    for r,path in fleet.paths.items():
        coord = grid.at(path,time)
        current = next((job for job in carried.values() if job[1]==r),None)
        when = time
        if current:
            _,_,b,pick,end,_,a,d,_,_ = current
            if fleet.delay and r in fleet.delay.waiting:
                if a is not None and a>time:
                    a = time
                else:
                    d = time
            when = d if d is not None else deadline
            appointments[b] = (a if a is not None else deadline,when,current[9])
            coord = tuple(end)
            committed += sum(x!=y for x,y in zip(path[time:when],path[time+1:when+1]))
        if r in fleet.failed:
            when = deadline
        elif power and r in power.active:
            origin = grid.HOMES[r]
            when += grid.distances(coord)[origin]+max(0,(power.high-power.charge[r]+15)//16)
            coord = origin
        bot.append((when,coord))
    prior = []
    destination = {}
    for j,line in sorted(sequence.items()):
        for b in line:
            if b in prior_claims.values():
                destination[b] = rep[j]
                if j!=lane:
                    prior.append(b)
    for b in window:
        destination[b] = rep[lane]
    prefix = []
    for k in grid.ISLANDS:
        prefix.extend(queue[grid.RACK_OUT[k]])
        if k in retrieving:
            prefix.append(retrieving[k])
    # Physical FIFO occupants are ahead of new retrievals. Carry a preceding
    # intake box only when its next transfer is already known.
    for belt in grid.DOORS:
        for b in queue[belt]:
            if b in destination and b in appointments:
                prefix.append(b)
    ahead = tuple(dict.fromkeys(prefix+prior))
    facts = {}
    local = {}
    for b in (*ahead,*window):
        target = destination.get(b)
        if target is None:
            feed = next((s for s,value in held.items() if value==b),"RET")
            target = to[feed]
        place = locations.get(b,"")
        on_robot = place.startswith("R")
        staged = place.startswith("F")
        waiting = k_out.get(place,0)
        rack = slots.get(place,k_in.get(place,0))
        eta = time
        source_cell = target
        firm = pick = -1
        if waiting or place in grid.DOORS:
            source_cell = to[place]
        elif rack:
            source_cell = to[grid.RACK_OUT[rack]]
        elif staged:
            firm = time
        elif on_robot:
            source_cell = grid.at(fleet.paths[int(place[1:])],time)
        else:
            door = int(place[-1]) if place else 1
            source_cell = to[grid.DOORS[door-1]]
            eta = max(time,source[b][4])+grid.HANDLE
        # One-way sees physical positions only. Retrieval in progress retains
        # the first service slot if its item is inside this window.
        hops = grid.distances(source_cell)[target]
        delay = 0 if staged else eta-time+hops+grid.CLOCK.drop+(0 if on_robot else grid.CLOCK.pick)
        serial = rack
        if rack and retrieving.get(rack) in window:
            delay += grid.RACK
            if retrieving[rack]==b:
                serial = 0
        local[b] = (delay,hops,serial)
        if b in appointments:
            pick,firm,stop = appointments[b]
            if stop in k_in:
                rack = k_in[stop]
                eta,firm = firm,-1
                source_cell = to[grid.RACK_OUT[rack]]
        if rack and retrieving.get(rack)==b:
            eta = arm[rack]
            waiting,rack = rack,0
        elif rack:
            waiting = rack
        facts[b] = (source_cell,target,eta,rack,waiting,firm,pick)
    return tuple(local[b] for b in window),(time,tuple(bot),tuple(arm.items()),ahead,window,facts,committed)


class Supply:
    def __init__(self,method):
        if method not in METHODS:
            raise ValueError("rap:WarehouseInput")
        self.mode = method
        self.trace = []
        self.last = {}

    def adjust(self,time,lanes,plans,stacked,arms,members,spec,history,held,locations,queue,carried,
               workers,calendar,fleet,power,source,change):
        for lane in grid.STATIONS:
            pid = next((p for p,x in lanes.items() if x==lane),None)
            if not pid:
                self.last.pop(lane,None)
                continue
            done = stacked[pid]
            version = sum(p==pid and tag=="removed" for _,p,tag,*_ in history)
            key = (pid,done,version)
            if key==self.last.get(lane):
                continue
            self.last[lane] = key
            lock = arms[lane]
            skip = int(bool(lock and lock[0] in ("Scan","Place") and lock[1]==pid and
                            lock[2] in members(pid,plans[pid][done:done+1])))
            first = done+skip
            deck = plans[pid]
            if first>=len(deck):
                continue
            window = tuple(members(pid,deck[first:first+WINDOW]))
            current = time
            for t,_,_,op,arg in calendar:
                if op in ("Scan","Place","Recall","Return","Fetch","Sort","NewPallet") and arg[0]==lane:
                    current = max(current,t+(grid.CLOCK.place if op=="Scan" else 0))
            group = {j:members(p,plans[p][stacked[p]:]) for p,j in lanes.items()}
            local,state = observe(time,lane,window,group,held,locations,queue,carried,workers,calendar,fleet,power,source,self.held)
            shapes = bodies(deck,spec[pid.rsplit("-P",1)[0]]["boxes"])
            stable(shapes)
            answer = decide(self.mode,current,shapes[first:first+WINDOW],local,state)
            self.trace.append(encode(time,lane,pid,window,answer))
            seq = answer[0]
            if seq!=tuple(range(len(window))):
                new = deck[:first]+[deck[first+i] for i in seq]+deck[first+WINDOW:]
                stable(bodies(new,spec[pid.rsplit("-P",1)[0]]["boxes"]))
                change(pid,"supply",new,done)
