"""Independent integer second clock and assignment guard for island robots."""
from reference_islands import CLOCK, HOMES, STOPS, at, distances

CAPACITY = 13 * 3600
RATE = 16


class Batteries:
    def __init__(self, config, fleet):
        if not isinstance(config,dict) or config.keys()-{"start","low","high","floor","together"}:
            raise ValueError("rap:WarehouseInput")
        self.units = tuple(fleet.paths)
        size = len(self.units)
        self.low = config.get("low",CAPACITY//5)
        self.high = config.get("high",CAPACITY*4//5)
        self.floor = config.get("floor",CAPACITY//10)
        self.slots = config.get("together",max(1,size//3))
        q = config.get("start",[CAPACITY]*size)
        if (not isinstance(q,list) or len(q)!=size or
                any(type(x)!=int for x in [*q,self.low,self.high,self.floor,self.slots]) or
                not 0<self.floor<self.low<self.high<=CAPACITY or not 1<=self.slots<=size or
                not all(0<=v<=CAPACITY for v in q)):
            raise ValueError("rap:WarehouseInput")
        if 0 in q:
            raise ValueError("rap:BatteryEmpty")
        self.charge = dict(zip(self.units,q))
        self.minimum = self.charge.copy()
        self.seconds = dict.fromkeys(self.units,0)
        self.sessions = dict.fromkeys(self.units,0)
        self.noticed = set()
        self.active = set()
        self.plugged = set()
        self.holds = []
        self.ready = []
        self.denials = []
        self.now = 0

    def advance(self,fleet,until,push):
        """Run to the next external event or the earliest internal observation."""
        gone = fleet.fault.retired if fleet.fault else set()
        while self.now < until:
            self.now += 1
            boundary = False
            for r,path in fleet.paths.items():
                if r in gone:
                    continue
                home = at(path,self.now)==HOMES[r]
                before = self.charge[r]
                if home and at(path,self.now-1)==HOMES[r] and r not in fleet.failed:
                    if before<CAPACITY:
                        self.seconds[r] += 1
                        self.sessions[r] += r not in self.plugged
                        self.plugged.add(r)
                    else:
                        self.plugged.discard(r)
                    self.charge[r] = min(CAPACITY,before+RATE)
                    if self.charge[r]>self.low:
                        self.noticed.discard(r)
                    if r in self.active and self.charge[r]>=self.high:
                        push(self.now,"ChargeReady",r)
                        boundary = True
                else:
                    self.plugged.discard(r)
                    self.charge[r] -= 1
                    v = self.charge[r]
                    if v<=0:
                        raise ValueError("rap:BatteryEmpty")
                    self.minimum[r] = min(v,self.minimum[r])
                    if not home and v<=self.low and r not in self.noticed:
                        push(self.now,"LowBattery",r)
                        self.noticed.add(r)
                        boundary = True
                    elif v<=self.floor and r not in self.active:
                        push(self.now,"ReserveCheck",r)
                        boundary = True
            if boundary:
                return

    def engage(self,r,reason):
        self.holds.append(f"{self.now}|R{r}|{reason}")
        self.active.add(r)

    def update(self,fleet,idle):
        gone = fleet.fault.retired if fleet.fault else set()
        for r in sorted(self.active):
            if r in gone or self.charge[r]>=self.high:
                reason = "retired" if r in gone else "ready"
                self.ready.append(f"{self.now}|R{r}|{reason}")
                self.active.remove(r)
        for r in sorted(set(self.units)-self.active-gone,key=lambda j:(self.charge[j],j)):
            if self.charge[r]<=self.floor:
                self.engage(r,"floor")
            elif r in idle and r in self.noticed and len(self.active)<self.slots:
                self.engage(r,"low")

    def admissible(self,fleet,r,start,end):
        cost = (distances(at(fleet.paths[r],self.now))[start]+distances(start)[end]+
                distances(end)[HOMES[r]]+CLOCK.pick+CLOCK.drop)
        if 2*(self.charge[r]-cost)>=self.floor:
            return True
        self.denials.append(f"{self.now}|R{r}|{start[0]}|{start[1]}|{end[0]}|{end[1]}")
        self.engage(r,"reserve")
        return False

    def report(self):
        return dict(last=list(self.charge.values()),minimum=list(self.minimum.values()),
                    seconds=list(self.seconds.values()),sessions=list(self.sessions.values()),
                    holds=self.holds,ready=self.ready,denials=self.denials)
