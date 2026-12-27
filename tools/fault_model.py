"""Independent outage clock, service connectivity and reservation checks."""
from collections import Counter, deque
import math

import express_route as road
import reference_islands as sim

RESCUE = 600
HELP = 60
REASONS = dict(R="robot",U="intake",K="rack",A="outbound",E="cart")
UNITS = [f"{code}{k}" for code, values in
         (("R",sim.HOMES),("U",range(1,len(sim.DOORS)+1)),("K",sim.ISLANDS),("A",sim.STATIONS),("E",[1]))
         for k in values]


def require(ok,detail):
    if not ok:
        raise ValueError(detail)


def approach(target):
    """A test robot reaches the future failure cell with a legal unloaded prefix."""
    robot = next((k for k,p in sim.HOMES.items() if p==target),1)
    start = sim.HOMES[robot]
    viable = sim.CELLS-(set(sim.HOMES.values())-{start})
    queue = deque([[start]])
    seen = {start}
    while queue:
        path = queue.popleft()
        if path[-1]==target:
            return robot,path
        for p in sorted(viable-seen):
            if path[-1] in sim.NEAR[p]:
                seen.add(p)
                queue.append(path+[p])
    raise ValueError("Failure site inaccessible")


def validate(cells,cart):
    points = set(sim.STOPS.values()) | set(sim.HOMES.values())
    if cart:
        points |= road.area(road.DOCK)|road.area(road.OUT)
    require(cells<=sim.CELLS and cells.isdisjoint(points),"Protected or invalid closure")
    service = set(sim.STOPS.values())
    walk = sim.CELLS-cells-set(sim.HOMES.values())
    for reverse in (False,True):
        pending = [next(iter(service))]
        seen = set(pending)
        while pending:
            h = pending.pop()
            neighbors = sim.NEAR[h] if reverse else (x for x in walk if h in sim.NEAR[x])
            for q in neighbors:
                if q in walk and q not in seen:
                    seen.add(q)
                    pending.append(q)
        require(service<=seen,"Disconnected service point")
        for h in sim.HOMES.values():
            require(any((x in sim.NEAR[h] if reverse else h in sim.NEAR[x]) for x in seen),"Disconnected home")
    if cart:
        for start,goal in [(road.DOCK,road.OUT),(road.OUT,road.DOCK)]:
            require(road.route(start,goal,0,{},cells) is not None,"Disconnected carrier")


class Failures:
    def __init__(self,data,zone,vehicle):
        self.outages = data.get("outages",[])
        self.restrictions = data.get("closures",[])
        units = [u for u in UNITS if (not u.startswith("R") or int(u[1:])<=data["robots"])
                 and (vehicle or u!="E1")]
        self.names = units
        self.stopped = {}
        self.removed = set()
        self.retired = set()
        self.cart_gone = False
        self.lock = {}
        self.closed = set()
        self.mask = 0
        self.rescued = set()
        self.calls = Counter()
        self.work = []
        self.reassign = []
        self.manual = set()
        self.frozen = {}
        self.direct = []
        self.downtime = Counter()
        self.delays = []
        self.front = []
        self.acted = set()
        self.start = {}
        self.help = HELP
        self.delay = RESCUE
        self.prune = []
        self.reserved = set()
        self.claimed = set()
        self.rack_busy = set()
        lost = set()
        ends = {}
        for row in sorted(self.outages,key=lambda d:d["startS"]):
            u,t,d = row["unit"],row["startS"],row["lengthS"]
            require(u in units and type(t)==int and t>=0 and
                    (d==math.inf or type(d)==int and d>0) and ends.get(u,0)<=t,"Outage input")
            require(not any(u==f"R{r}" for r,*_ in data["stops"]),"Duplicate stop mechanism")
            ends[u] = t+d
            if d==math.inf or u.startswith('R') and d>RESCUE:
                lost.add(u)
        for k in "RUA":
            require(any(u not in lost and u.startswith(k) for u in units),"Whole group lost")
        if zone and zone.orders:
            require(not {"A3","U2","K8"} & lost,"Heavy handling lost")
        for a in self.restrictions:
            require(type(a["startS"])==int and a["startS"]>=0 and type(a["lengthS"])==int
                    and a["lengthS"]>0 and a["cells"] and all(len(c)==2 and all(type(z)==int for z in c)
                    for c in a["cells"]),"Closure input")
        for t in {i["startS"] for i in self.restrictions}:
            validate({tuple(c) for i in self.restrictions if i["startS"]<=t<i["startS"]+i["lengthS"]
                      for c in i["cells"]},bool(vehicle))

    @staticmethod
    def approach(target):
        return approach(tuple(target))

    def schedule(self,push):
        for d in self.outages:
            push(d["startS"],"RobotFailure",d["unit"])
            if math.isfinite(d["lengthS"]):
                push(d["startS"]+d["lengthS"],"RobotRecovery",d["unit"])
        for j,e in enumerate(self.restrictions,1):
            push(e["startS"],"AisleClosure",j)
            push(e["startS"]+e["lengthS"],"AisleReopening",j)

    def cart_off(self):
        return self.cart_gone or "E1" in self.stopped

    def closure(self,kind,index):
        if kind=="AisleClosure":
            self.lock[index] = self.restrictions[index-1]["cells"]
        else:
            del self.lock[index]
        self.closed = {tuple(c) for area in self.lock.values() for c in area}
        self.mask = sum(sim.BIT[c] for c in self.closed)

    def fail(self,t,u,item,push):
        if u in self.removed:
            return False
        self.stopped[u] = t
        push(t+RESCUE,"Rescue",u)
        if item:
            self.delays.append([t,u,item,None])
        return True

    def restart(self,t,item):
        if item:
            for d in self.delays:
                if d[3] is None and d[2]==item:
                    d[3] = t-d[0]

    def repair(self,t,u):
        if u in self.removed:
            return False
        self.rescued.discard(u)
        self.downtime[u] += t-self.stopped.pop(u)
        return True

    def rescue(self,t,u):
        require(t-self.stopped[u]==RESCUE and u not in self.rescued,"Early call")
        self.rescued.add(u)
        reason = REASONS[u[0]]
        self.calls[reason] += 1
        if reason in ("robot","cart"):
            self.removed.add(u)
            self.downtime[u] += t-self.stopped.pop(u)
        if reason=="robot":
            self.retired.add(int(u[1:]))
        if reason=="cart":
            self.cart_gone = True
        return reason

    def assist(self,t,u,box,target):
        self.work.append(f"{t}|{u}|{box}|{target}")
        self.restart(t,box)

    def summary(self,t):
        delay = [f"{at}|{u}|{box}|{v if v is not None else -1}" for at,u,box,v in self.delays]
        down = [f"{u}|{self.downtime[u]+(t-self.stopped[u] if u in self.stopped else 0)}" for u in self.names]
        return dict(calls={k:self.calls[k] for k in REASONS.values()},manualMoves=len(self.work),
                    handling=self.work,held=sorted(self.manual),downtime=down,restart=delay,
                    reassignments=self.reassign,retired=sorted(self.removed))
