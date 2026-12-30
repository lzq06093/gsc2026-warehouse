"""Independent integral-time routing and collection for one two-by-two carrier."""
from collections import deque
from functools import lru_cache
import reference_islands as grid

DOCK = (18,2)
OUT = (21,12)
STEP = 2
ESCALATE = 120
ARM = "U2"
ID = "E1"


@lru_cache(maxsize=None)
def area(p):
    x,y = p
    return frozenset((x+u,y+v) for u in range(2) for v in range(2))


def cells():
    for x in range(16, OUT[0]+1):
        for y in range(DOCK[1], OUT[1]+1):
            if area((x,y)) <= grid.CELLS:
                yield x,y


def links(p):
    x,y = p
    for q in NODES:
        if abs(q[0]-x)+abs(q[1]-y)!=1:
            continue
        dx,dy = q[0]-x,q[1]-y
        if all((a,b) in grid.NEAR[a+dx,b+dy] for a,b in area(p)):
            yield q


NODES = tuple(cells())
NEXT = {p: tuple(links(p)) for p in NODES}
PARK = sum(grid.BIT[p] for p in grid.PARK if p[0]<19)


def coverage():
    result = []
    for p,q in [(DOCK,OUT),(OUT,DOCK)]:
        depth = {p:0}
        todo = deque([p])
        while todo:
            x = todo.popleft()
            for y in NEXT[x]:
                if y not in depth:
                    todo.append(y)
                    depth[y] = depth[x]+1
        result.append(depth[q])
        for home in grid.HOMES.values():
            usable = grid.CELLS-area(p)-(set(grid.HOMES.values())-{home})
            for reverse in (True,False):
                seen = {home}
                todo = [home]
                while todo:
                    now = todo.pop()
                    neighbors = grid.NEAR[now] if reverse else (v for v in usable if now in grid.NEAR[v])
                    for x in neighbors:
                        if x in usable and x not in seen:
                            seen.add(x)
                            todo.append(x)
                if not set(grid.STOPS.values()) <= seen:
                    raise ValueError("Isolated ordinary service point")
    farthest = max(((18000+x-17500)**2+(1450+y-500)**2)**0.5 for x in (-600,600) for y in (-400,400))
    return *result, farthest


@lru_cache(maxsize=None)
def mask(p):
    return sum(grid.BIT[x] for x in area(p))


def route(start, dest, now, tracks, closed=frozenset()):
    """Earliest safe arrival. Minimize step count then trace back by predecessor."""
    horizon = min(grid.LIMIT, max([0]+[len(p)-1-now for p in tracks.values()])+STEP*len(NODES))
    busy = [{grid.at(p,now+t+i) for p in tracks.values() for i in (0,1)} for t in range(horizon+1)]
    last = max((j for j,v in enumerate(busy) if v & area(dest)),default=-1)
    if last >= horizon:
        return None
    costs = [{start:0}]+[{} for _ in busy]
    for t in range(horizon+1):
        if dest in costs[t] and t>last:
            node = dest
            path = []
            while t:
                if costs[t-1].get(node)==costs[t][node] and not busy[t-1] & area(node):
                    t -= 1
                    continue
                prev = next(a for a in NODES if node in NEXT[a] and not (area(node)-area(a)) & closed
                            and costs[t-STEP].get(a)==costs[t][node]-1
                            and not (busy[t-STEP]|busy[t-1]) & (area(a)|area(node)))
                t -= STEP
                path.append((now+t,node))
                node = prev
            return path[::-1]
        for p,n in costs[t].items():
            if busy[t] & area(p):
                continue
            costs[t+1][p] = min(n,costs[t+1].get(p,n))
            if t+STEP<=horizon:
                both = busy[t]|busy[t+1]
                for q in NEXT[p]:
                    if not (area(q)-area(p)) & closed and not both & (area(p)|area(q)):
                        costs[t+STEP][q] = min(n+1,costs[t+STEP].get(q,n+1))
    return None


def final_approach(anchor,now,tracks,closed):
    """Earliest two-step handoff from a clear intermediate visit, including the return."""
    span = min(grid.LIMIT,max([0]+[len(line)-1-now for line in tracks.values()])+STEP*len(NODES))
    candidates = []
    for via in NEXT[anchor]:
        if anchor not in NEXT[via] or closed & (area(anchor)^area(via)):
            continue
        cells = area(via)|area(anchor)
        clear = 0
        for tick in range(now,now+span+1):
            if any(grid.at(line,tick) in cells for line in tracks.values()):
                clear = 0
            else:
                clear += 1
            if clear==2*STEP+1:
                candidates.append((tick,via))
                break
    if candidates:
        end,via = min(candidates)
        return [(end-2*STEP,via),(end-STEP,anchor)]
    return None


class Carrier:
    parking, arm, id, step = PARK, ARM, ID, STEP

    def __init__(self,spec,ids,who,rows):
        self.ids,self.who,self.rows = ids,who,rows
        self.tentative = {k for k in spec if spec[k].get("class")=="urgent"}
        self.selected = set()
        self.current = self.pid = self.lift = None
        self.collected = set()
        self.rejects = set()
        self.reads = {}
        self.retained = set()
        self.aborted = 0
        self.deck = grid.Deck()
        self.mode = "dock"
        self.fault = None
        self.target = None
        self.track = []
        self.cycles = []
        self.claims = []
        self.left = None
        self.retries = self.resets = 0
        self.escalated = False
        self.delivering = set()
        self.complete = set()

    def blocks(self,t,horizon):
        result = []
        here = DOCK
        for s,p in self.track:
            if s>=t+horizon+1:
                break
            if s+STEP>t:
                result += [mask(here)]*max(0,s-t-len(result))
                result += [mask(here)|mask(p)]*(s+STEP-max(t,s))
            here = p
        return (result+[mask(here)]*(horizon+1-len(result)))[:horizon+1]

    def urgent(self,k):
        return k in self.tentative or k in self.selected

    def reset(self,now,calendar,push,tracks):
        if self.mode in ("CartGo","CartBack") and self.track[-1][0]>=now:
            calendar[:] = [e for e in calendar if e[3]!=self.mode]
            self.track = [(s,p) for s,p in self.track if s<now]
            self.mode = "route"
            if self.track and self.track[-1][0]+STEP>now:
                self.mode = "pause"
                push(now+1,"CartRetry")
        if self.force(now):
            self.resets += 1
            self.escalated = True
            self.book(now,tracks,push)

    def force(self,now):
        return self.mode=="route" and self.left is not None and now-self.left>=ESCALATE and not self.escalated

    def book(self,now,tracks,push):
        p = self.track[-1][1] if self.track else DOCK
        goal = OUT if self.target=="CartGo" else DOCK
        closed = set()
        if self.fault:
            closed = self.fault.closed
            tracks = {j:v for j,v in tracks.items() if j not in self.fault.retired}
        path = route(p,goal,now,tracks,closed)
        if path==[] and self.track and p==goal:
            path = final_approach(goal,now,tracks,closed)
        if not path:
            if self.left is None:
                self.left = now
            self.retries += 1
            self.mode = "pause"
            push(now+1,"CartRetry")
        else:
            self.mode = self.target
            self.left = None
            self.escalated = False
            self.track.extend(path)
            push(path[-1][0]+STEP,self.mode,self.pid or "")

    def arrival(self,kind,now,push):
        if kind=="CartGo":
            self.mode = "swap"
            push(now+grid.CLOCK.swap,"CartSwap",self.pid)
            return "E-OUT"
        if kind=="CartSwap":
            self.delivering.add(self.pid)
            push(now+grid.CLOCK.convey,"Convey",self.pid)
            self.pid = None
            self.deck = grid.Deck()
            self.mode,self.target = "route","CartBack"
            return "E-OUT"
        if kind=="CartBack":
            self.mode = "dock"
            if self.current in self.complete:
                self.current = None
            return "E-DOCK"
        self.mode = "route"
        return ""

    def undo_lift(self,b):
        assert self.lift[0]==b
        self.deck.stock.pop()
        self.deck.hulls.pop()
        self.deck.mass -= self.rows[b][3]
        self.aborted += 1
        self.lift = None
        if not self.deck.stock:
            self.pid = None

    def finish_lift(self,b,plans,change):
        pending,row = self.lift
        assert b==pending
        self.lift = None
        self.collected.add(b)
        layout = plans.get(self.pid,[])+[row]
        change(self.pid,"collect",layout,len(layout))
        return self.pid

    def choose(self,now,priority,known,released,requests,locations,reason,worker,plans,sealed,closed,
               doors,tracks,push,queues,labels):
        if self.mode=="route":
            self.book(now,tracks,push)
        if self.mode!="dock" or self.lift or self.fault and ARM in self.fault.stopped:
            return
        while True:
            if not self.current:
                self.current = next((k for k in priority if k in known and k not in released
                                     and self.urgent(k) and k not in self.selected),None)
                if not self.current:
                    return
                self.selected.add(self.current)
                self.claims.append(f"{now}|{self.current}")
            k = self.current
            rest = {b for b in self.ids[k] if b not in self.collected and b not in requests and b not in self.retained
                    and b not in self.rejects and not (b in locations and reason[b])}
            if not rest:
                self.complete.add(k)
                released.setdefault(k,now)
                if self.pid is None:
                    self.current = None
                    continue
            else:
                candidates = [b for b in queues[grid.wh.PORTS[-1]] if b in rest]
                if not candidates or ARM in worker:
                    return
                for b in candidates:
                    mass = self.deck.mass
                    pos = self.deck.put(self.rows[b])
                    if pos is None:
                        continue
                    if b in labels:
                        # The first fitting item owns the scanner. Release the
                        # trial geometry without allocating a pallet number.
                        self.deck.mass = mass
                        self.deck.stock.pop()
                        self.deck.hulls.pop()
                        self.lift = b, None
                        worker[ARM] = ("Scan", b)
                        doors[grid.DOORS[-1]]["busyS"] += grid.SCAN
                        push(now+grid.SCAN, "Scan", (ARM, "", b))
                        return
                    if not self.pid:
                        number = 1+sum(x.rsplit("-P",1)[0]==k for x in plans)
                        self.pid = f"{k}-P{number:02d}"
                    self.lift = b,[self.ids[k].index(b)+1,*pos]
                    worker[ARM] = ("Collect",b)
                    doors[grid.DOORS[-1]]["busyS"] += grid.SCAN+grid.HANDLE
                    push(now+grid.SCAN+grid.HANDLE,"Collect",b)
                    return
            if not self.pid:
                raise ValueError("No admissible position on empty carrier")
            sealed.add(self.pid)
            closed[k] = now
            self.cycles.append(f"{now}|{self.pid}|{int(bool(rest))}")
            self.mode,self.target = "route","CartGo"
            self.book(now,tracks,push)
            return

    def read(self, b, error, recalled):
        if self.lift != (b, None) or b in self.rejects:
            raise ValueError("Unscheduled intake scan")
        self.lift = None
        self.reads[b] = self.reads.get(b, 0) + 1
        if recalled:
            return "recall"
        if b in self.retained:
            return "kept"
        if self.reads[b] < grid.TRIES:
            return "again"
        self.rejects.add(b)
        return error

    def report(self,doors):
        return dict(claims=self.claims, cycles=self.cycles, moves=[f"{t}|{x}|{y}" for t,(x,y) in self.track],
                    retries=self.retries, forced=self.resets, collected=len(self.collected),
                    scanS=grid.SCAN*(sum(self.reads.values())+self.aborted+len(self.collected)+sum(d["unloaded"] for d in doors.values())))
