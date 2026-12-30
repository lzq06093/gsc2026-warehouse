"""Offline island-warehouse oracle. Only inputs and explicit extraction answers are read."""
import argparse
from collections import Counter, deque
from functools import lru_cache
from heapq import heapify, heappop, heappush
from itertools import permutations
import json
from pathlib import Path

import reference_recall_flow as legacy
import reference_warehouse as wh
from reference_traffic import LIMIT, SERVICE, DIRECTIONS, at, adopt, encode
from reference_two_arms import CLOCK, Deck, PRIORITY, split, encode as json_bytes


FIXTURES = tuple(wh.FIXTURE.with_name(f"islands_{key}.json") for key in ("expected", "more"))
INPUTS = ("name", "robots", "slotCount", "stops", "recalls", "labels", "orders", "pallets", "arm")
ARM_COUNT, FEED_COUNT, SCAN, TRIES = 3, 6, 2, 3
STATIONS = range(1, ARM_COUNT+1)
HANDLE, RACK, CAPACITY = 18, 42, 2
ISLANDS = range(1, 9)
DOORS = ("B1", "B2")
RACK_IN = {k: f"K{k}-IN" for k in ISLANDS}
RACK_OUT = {k: f"K{k}-OUT" for k in ISLANDS}
SLOTS = {f"K{k}-{col:02}-{z}": k for col in range(1, 12) for z in range(1, 6) for k in ISLANDS}
FEEDS = {j: [f"F{j}-{p+1}" for p in range(FEED_COUNT)] for j in STATIONS}
STOPS = {"B1": (6, 1), "B2": (17, 1), "RET": (2, 14)}
for j, lane in FEEDS.items():
    STOPS.update({name: (3+(j-1)*FEED_COUNT+i, 14) for i, name in enumerate(lane)})
HOMES = {r: (7+r, 1) for r in range(1, 8)}
PARK = {(x, 2) for x in (*range(1, 5), *range(19, 23))}
PARK |= {(x, 12) for x in (*range(1, 5), *range(8, 16), *range(19, 23))}
CELLS = {(x, y) for x in range(1, 23) for y in range(1, 15)}-{(x, 1) for x in (4, 5, 18, 19)}
for k in ISLANDS:
    x, y = (1, 8, 12, 19)[(k-1) % 4], 4+4*((k-1)//4)
    CELLS -= {(x+i, y+j) for i in range(4) for j in range(4)}
    access = x+4 if k % 2 else x-1
    STOPS[RACK_IN[k]] = access, y+1
    STOPS[RACK_OUT[k]] = access, y+2

# Distinct directed arcs for forward reachability and backward viability.
BIT = {(x, y): 1 << (24*y+x) for x, y in CELLS}
CELL = {v: k for k, v in BIT.items()}
FLOOR = sum(BIT[p] for p in CELLS-set(HOMES.values()))
PARK_BITS = sum(BIT[p] for p in PARK)
NORTH = sum(BIT[x, y] for x in (5, 16) for y in range(3, 12))
SOUTH = sum(BIT[x, y] for x in (7, 18) for y in range(4, 13))


def expand(s, mask, exit_only=0):
    s &= mask
    return mask & ~(exit_only & ~s) & (s | s << 1 | s >> 1 | (s & ~NORTH) << 24 | (s & ~SOUTH) >> 24)


def reverse(s, mask, exit_only=0):
    s &= mask
    entered = s & ~exit_only
    return mask & (s | entered << 1 | entered >> 1 | (entered >> 24 & ~NORTH) | (entered << 24 & ~SOUTH))


NEAR = {p: [q for dx, dy in DIRECTIONS if (q := (p[0]+dx, p[1]+dy)) in BIT
            and BIT[q] & reverse(BIT[p], -1)] for p in CELLS}


@lru_cache(maxsize=None)
def distances(start):
    found = {}
    wave = BIT[start]
    free = sum(BIT.values())
    depth = 0
    while wave:
        layer = wave
        while layer:
            flag = layer & -layer
            found[CELL[flag]] = depth
            layer ^= flag
        new = expand(wave, free) & ~wave
        free ^= wave
        wave = new
        depth += 1
    return found


def intake(row):
    if wh.reason(row) == "invalid":
        return "invalid"
    if max(row[:2]) > 670 or min(row[:2]) > 480 or row[2] > 430:
        return "size"
    return wh.reason(row)


def heavy(row):
    kg = row[3]
    m = kg+1.7
    z = (kg*(200+max(row[:2])/2)+170)/m
    h = row[2]
    pad = min(200, h-20)
    f = .03*min(300, min(row[:2])-20)*pad
    return h < 100 or min(.5*f-2*kg*11.61,
                          (f*pad/2-kg*(11.61*max(row[:2])+1.8*h))/1000,
                          .95*min(20, 24-z/50)-m) < -1e-6


def reservations(robot, tracks, t, cart=None, fault=None):
    """Step masks for [t+k,t+k+1], followed by the terminal vertex."""
    base = FLOOR | BIT[HOMES[robot]]
    others = [p for j, p in tracks.items() if j != robot and not (fault and j in fault.retired)]
    if fault:
        base &= ~fault.mask | BIT[at(tracks[robot],t)]
        if fault.cart_gone:
            cart = None
    tail = min(LIMIT, max([0]+[len(p)-1-t for p in others]))
    if cart and cart.track:
        tail = min(LIMIT,max(tail,cart.track[-1][0]+cart.step-t))
    blocked = cart.blocks(t,tail) if cart else [0]*(tail+1)
    for path in others:
        end = min(tail, max(0, len(path)-1-t))
        prev = BIT[at(path, t)]
        for k in range(end):
            cell = BIT[path[t+k+1]]
            blocked[k] |= prev | cell
            prev = cell
        for k in range(end, tail+1):
            blocked[k] |= prev
    free = [base & ~b for b in blocked]
    return free+[free[-1]]*(LIMIT-tail), tail


def suffix(mask, target, tail, exit_only=0):
    """Feasible states that can reach a final cell and wait through the horizon."""
    wave = target & mask[-1]
    states = [wave]*(LIMIT+1)
    for k in range(LIMIT-1, -1, -1):
        prev = reverse(wave, mask[k], exit_only)
        if k >= tail and prev == wave:
            # Once the environment is static, identical layers form a fixed point.
            states[tail:k+1] = [wave]*(k-tail+1)
            for i in range(tail-1, -1, -1):
                wave = reverse(wave, mask[i], exit_only)
                states[i] = wave
            break
        states[k] = wave = prev
    return states


def choose_services(start, goals, free, viable, exit_only=0):
    if not goals:
        return [] if start & viable[0] else None
    first, last = BIT[goals[0]], BIT[goals[-1]]
    before = start
    after = 0 if len(goals) == 2 else start
    pickup = [False]*(LIMIT+1)
    for k in range(LIMIT-SERVICE):
        if len(goals) == 2:
            if before & first and all(first & f for f in free[k:k+SERVICE]):
                pickup[k+SERVICE] = True
            if pickup[k]:
                after |= first
            before = expand(before, free[k], exit_only)
        if after & last & viable[k+SERVICE] and all(last & f for f in free[k:k+SERVICE]):
            if len(goals) == 1:
                return [k]
            # Keep this earliest drop fixed. Intersect the reverse wave with
            # all reachable pickup completions, retaining the earliest one.
            back = last
            for j in range(k, SERVICE-1, -1):
                if pickup[j] and back & first:
                    chosen = j-SERVICE
                back = reverse(back, free[j-1], exit_only)
            return [chosen, k]
        after = expand(after, free[k], exit_only)
    return None


def leg(origin, k, free, dest, end=None, exit_only=0):
    """Reconstruct only after the arrival second and final cell are fixed."""
    layers = [BIT[origin]]
    if end is None:
        # A safe arrival must allow waiting on every remaining interval.
        safe = [dest & free[-1]]*(LIMIT+1)
        for j in range(LIMIT-1, k-1, -1):
            safe[j] = safe[j+1] & free[j]
        end = k
        while not (layers[-1] & safe[end]):
            layers.append(expand(layers[-1], free[end], exit_only))
            end += 1
        choices = layers[-1] & safe[end]
        dest = CELL[choices & -choices]
    else:
        for j in range(k, end):
            layers.append(expand(layers[-1], free[j], exit_only))
    out = [dest]
    for j in range(end-1, k-1, -1):
        valid = layers[j-k] & free[j]
        if BIT[out[-1]] & exit_only:
            valid &= BIT[out[-1]]
        out.append(next(p for p in NEAR[out[-1]] if BIT[p] & valid))
    return out[::-1]


def plan(robot, tracks, t, goals, cart=None, fault=None):
    free, tail = reservations(robot, tracks, t, cart,fault)
    closed = fault.mask if fault else 0
    start = at(tracks[robot], t)
    for target in (BIT[HOMES[robot]], (cart.parking if cart else PARK_BITS) & ~closed):
        viable = suffix(free, target, tail,closed)
        times = choose_services(BIT[start], goals, free, viable,closed)
        if times is None:
            continue
        path = [start]
        for dest, when in zip(goals, times, strict=True):
            path.extend(leg(path[-1], len(path)-1, free, dest, when, closed)[1:])
            path.extend([dest]*SERVICE)
        path.extend(leg(path[-1], len(path)-1, free, target, exit_only=closed)[1:])
        return path, [t+i+SERVICE for i in times]
    return None


def settle(tracks, t, pending, cart=None, fault=None):
    order = sorted(pending, key=lambda r: (not pending[r], r))
    done = {}
    while order:
        unresolved = []
        for r in order:
            result = plan(r, tracks, t, pending[r],cart,fault)
            if result is None:
                unresolved.append(r)
            else:
                path, done[r] = result
                adopt(tracks, r, t, path)
        if len(unresolved) == len(order):
            for r in unresolved:
                if len(tracks[r])-1 > t or tracks[r][-1] == HOMES[r]:
                    continue
                result = plan(r, tracks, t, [],cart,fault)
                if result and len(result[0]) > 1:
                    adopt(tracks, r, t, result[0])
                    break
            else:
                break
        order = unresolved
    return done


def feed_prefix(plan,stacked,width):
    """The service queue exposes only the physical lane prefix."""
    return plan[stacked:stacked+width]


class Fleet:
    """Own the scheduled paths. Warehouse events continue to own stock."""

    def __init__(self, robots, stops):
        self.paths = {r: [HOMES[r]] for r in range(1, robots+1)}
        self.stops = stops
        self.cart = None
        self.delay = None
        self.fault = None
        self.failed = set()
        self.changed = False
        self.reroutes = 0
        if not isinstance(stops, list) or any(
                not isinstance(row, list) or len(row) != 3 or any(type(x) is not int for x in row)
                or row[0] not in self.paths or row[1] < 0 or row[2] < 1 for row in stops):
            raise ValueError("rap:WarehouseInput")

    def schedule(self, push):
        last = {}
        for r, t, duration in sorted(self.stops, key=lambda a: (a[1], a[0])):
            if last.get(r, -1) >= t:
                raise ValueError("rap:WarehouseInput")
            last[r] = t+duration
            push(t, "RobotFailure", r)
            push(t+duration, "RobotRecovery", r)

    def status(self, kind, r):
        if kind == "RobotFailure":
            self.failed.add(r)
        else:
            self.failed.remove(r)
        self.changed = True

    def update(self, t, calendar, carried, push):
        active = {job[1]: job for job in carried.values()}
        if self.cart and self.cart.force(t):
            self.changed = True
        if self.changed:
            self.reroutes += 1
            self.changed = False
            keep = set()
            for r, path in self.paths.items():
                if self.delay and r in self.failed:
                    self.delay.waiting.discard(r)
                job = active.get(r)
                until = t
                if job:
                    unpicked = job[6] is None or job[6] > t
                    end = job[6] if unpicked else job[7]
                    if r not in self.failed and end is not None and (end-SERVICE <= t or
                            self.delay and r in self.delay.waiting):
                        until = end
                        keep.add(job[2])
                    if unpicked and until == t:
                        job[6] = None
                    if unpicked or until == t:
                        job[7] = None
                adopt(self.paths, r, t, [at(path, t)]*(until-t+1))
            calendar[:] = [e for e in calendar if e[3] not in ("Pick", "Drop") or e[4] in keep]
            if self.cart and not (self.fault and self.fault.cart_off()):
                self.cart.reset(t,calendar,push,self.paths)
            heapify(calendar)
        pending = {}
        for r, path in self.paths.items():
            if r in self.failed:
                continue
            if r in active:
                job = active[r]
                if job[6] is None:
                    pending[r] = [tuple(job[3]), tuple(job[4])]
                elif job[6] <= t and job[7] is None:
                    pending[r] = [tuple(job[4])]
            elif len(path)-1 <= t and path[-1] != HOMES[r]:
                pending[r] = []
        for r, times in settle(self.paths, t, pending, self.cart,self.fault).items():
            if times:
                job = active[r]
                job[8-len(times):8] = times
                push(times[0], "Pick" if len(times) == 2 else "Drop", job[2])

    def finish(self, data, output):
        report = output["report"]
        report["busyS"] = [0]*len(self.paths)
        extra = 0
        for _, r, _, start, end, assigned, pick, dropped, _, _ in output["jobs"]:
            origin = at(self.paths[r], assigned)
            dist = distances(origin)[tuple(start)]+distances(tuple(start))[tuple(end)]
            report["busyS"][r-1] += dropped-assigned
            extra += dropped-assigned-dist-wh.CLOCK.pick-wh.CLOCK.drop
        tracks = []
        moves = []
        length = report["endS"]+1
        for path in self.paths.values():
            p = path[:length]+[path[-1]]*max(0, length-len(path))
            tracks.append(encode(p))
            moves.append(sum(a != b for a, b in zip(p, p[1:])))
        report.update(extraS=extra, reroutes=self.reroutes, moves=moves)
        output.update(stops=self.stops, tracks=tracks)
        return output


def simulate(data, *, planner=None, extractor=None, zone_factory=None, service=None, priority_factory=None, cart_factory=None, edits_factory=None, fault_factory=None, battery_factory=None):
    case = {k: data[k] for k in INPUTS}
    robots, capacity = case["robots"], case["slotCount"]
    if not 1 <= robots <= len(HOMES) or not 0 <= capacity <= len(SLOTS):
        raise ValueError("rap:WarehouseInput")
    supply = None
    if data.get("supply","fixed")!="fixed":
        from supply_model import Supply
        supply = Supply(data["supply"])
    fleet = Fleet(robots, case["stops"])
    rack_seconds = data.get("pilotRackS",RACK)
    if "pilotRackS" in data and (supply or type(rack_seconds) is not int or
                                 rack_seconds not in (30,36,RACK,48,54,60)):
        raise ValueError("rap:WarehouseInput")
    lane_limit = data.get("feedLimit",FEED_COUNT)
    if type(lane_limit) is not int or not 2<=lane_limit<=FEED_COUNT:
        raise ValueError("rap:WarehouseInput")
    lane_sites = {station:sites[:lane_limit] for station,sites in FEEDS.items()}
    spec = {o["orderId"]: o for o in case["orders"]}
    ranking = priority_factory(spec) if priority_factory else None
    priority = sorted(spec, key=ranking.order if ranking else lambda key: (spec[key]["dueS"],key))
    ids = {k: [f"{k}-{j+1:03}" for j in range(len(o["boxes"]))] for k, o in spec.items()}
    who = {b: k for k in ids for b in ids[k]}
    rows = {b: row for k in ids for b, row in zip(ids[k], spec[k]["boxes"], strict=True)}
    if "jitter" in data:
        from service_delays import ServiceDelays
        sampler = ServiceDelays(data["jitter"],rows)
        if data["jitter"]["maxS"]:
            fleet.delay = sampler
    zone = zone_factory(rows, who) if zone_factory else None
    cart = fleet.cart = cart_factory(spec,ids,who,rows) if cart_factory else None
    edits = edits_factory(data["changes"],spec,ids) if edits_factory and data.get("changes") else None
    retained = edits.retained if edits else set()
    removed = edits.dropped if edits else set()
    fault = fleet.fault = fault_factory(data,zone,cart) if fault_factory else None
    power = battery_factory(data['battery'],fleet) if battery_factory else None
    down = fault.stopped if fault else {}
    manual = fault.manual if fault else set()
    if cart:
        cart.retained = retained
        cart.fault = fault
    if cart and not zone:
        raise ValueError("Heavy zone required")
    reason = zone.reason if zone else {b: intake(rows[b]) for b in rows}
    arrivals = sorted(rows, key=lambda b: rows[b][4])
    known, released, closed, shipped = set(), {}, {}, {}
    departures = Counter()
    locations, reserved, carried = {}, {}, {}
    idle = {r: HOMES[r] for r in range(1, robots+1)}
    events, jobs, calendar, history = [], [], [], []
    serial = high_in = high_stock = 0
    requests, processed, returning = {}, set(), set()
    # Preserve dispatch order across physical exceptions and external work.
    return_order = {}
    waiting, lanes, plans, stacked = deque(), {}, {}, {}
    cancelled, human, sealed, outbound, loading, loaded, sent = (set() for _ in range(7))
    labels = dict(case["labels"])
    if len(labels) != len(case["labels"]) or any(b not in who or value not in ("mismatch", "unreadable")
                                                 for b, value in case["labels"]):
        raise ValueError("rap:WarehouseInput")
    arms = {j: None for j in STATIONS}
    usage = {j: dict(placed=0, scans=0, setAside=0, busyS=0) for j in STATIONS}
    bad_scans, chosen, attempts = {}, {}, Counter()
    q_decks = {j: Deck() for j in arms}
    q_numbers = {j: 1 for j in arms}
    problems, calls = [], []
    handled, aboard = set(), set()
    depart = None
    counts = dict(earlyRuns=0, finalRuns=0, failedRuns=0, armS=0, extraPallets=0, cancelledPallets=0,
                  cancelledLoads=0, splitPallets=0, boarded=0)
    slots = list(SLOTS)[:capacity]
    bins = {k: [s for s in slots if SLOTS[s] == k] for k in ISLANDS}
    accepted = {b for b in rows if not reason[b]}
    strong = {b for b in accepted if heavy(rows[b])}
    if zone:
        strong |= zone.boxes
    ordinary_limit = len(bins[8])-len(strong)
    if len(accepted) > capacity or ordinary_limit < 0:
        raise ValueError("rap:WarehouseInput")
    doors = {d: dict(unloaded=0, busyS=0) for d in DOORS}
    racks = {k: dict(shelved=0, retrieved=0, passed=0, busyS=0) for k in ISLANDS}
    queues = {s: deque() for s in (*wh.PORTS, *DOORS, *RACK_IN.values(), *RACK_OUT.values())}
    worker = {}
    inventory = {}
    assigned_bin = {}
    age = {b: n for n, b in enumerate(arrivals)}

    def push(t, kind, arg=""):
        nonlocal serial
        serial += 1
        weight = {"OrderChange":4.5,"AisleClosure":1.5,"AisleReopening":2.5,"LowBattery":2.75}.get(kind,PRIORITY.get(kind,0))
        heappush(calendar,(t,weight,serial,kind,arg))
        if fault and fault.delays:
            if kind in ("Pick","Drop","Collect","CartGo","CartSwap","CartBack"):
                fault.restart(now,arg)
            elif kind in ("Unload","Shelve","Retrieve","ManualRack","ManualStore"):
                fault.restart(now,arg[1])
            elif kind in ("Scan","Place","Fetch","Sort","Recall"):
                fault.restart(now,arg[2] or arg[1])

    def allocate(b):
        if fault and b in fault.reserved:
            return RACK_IN[SLOTS[assigned_bin[b]]]
        possible = []
        for k in ([8] if b in strong else ISLANDS):
            if f"K{k}" in down and not (b in strong and f"K{k}" in fault.rescued):
                continue
            stock = [inventory[s] for s in bins[k] if s in inventory]
            if len(stock) == len(bins[k]) or sum(locations[x] not in SLOTS for x in stock) >= CAPACITY:
                continue
            if k == 8 and b not in strong and sum(x not in strong for x in stock) >= ordinary_limit:
                continue
            cost = distances(STOPS[locations[b]])[STOPS[RACK_IN[k]]]
            possible.append((sum(who[x] == who[b] for x in stock), len(stock), cost, k))
        if not possible:
            return None
        k = min(possible)[-1]
        slot = next(s for s in bins[k] if s not in inventory)
        inventory[slot] = b
        assigned_bin[b] = slot
        return RACK_IN[k]

    diverted = set()

    def restock(b):
        for j, entry in enumerate(calendar):
            if entry[3]=="Retrieve" and entry[4][1]==b:
                actor = entry[4][0]
                worker[actor] = ("Shelve",b)
                diverted.add(b)
                calendar[j] = (*entry[:3],"Shelve",(actor,b,assigned_bin[b]))
                return
        raise ValueError("No active bypass")

    def release_bin(b):
        del inventory[assigned_bin.pop(b)]

    def owner(p):
        return p.rsplit("-P", 1)[0]

    def members(p, layout):
        return [ids[owner(p)][a[0]-1] for a in layout]

    def active(k):
        return [p for p in plans if owner(p) == k and p not in cancelled | human | sent]

    def pending(b):
        return b in requests and requests[b][4] is None

    def wanted(p):
        return [b for b in requests if pending(b) and locations.get(b) == p]

    def finish(b, state):
        requests[b][3:5] = [state, now]

    def receive(b):
        loc = locations.get(b, "")
        if b in requests:
            if edits and requests[b][2]=="dropped":
                requests[b][1:3] = [now,"returning"]
                if requests[b][4] is not None:
                    requests[b][4] = now
                edits.recalled.append(b)
                return "accepted"
            return "duplicate"
        if edits:
            edits.recalled.append(b)
        if b in chosen:
            stage = "problem"
        elif not loc:
            stage = "expected"
        elif reason[b]:
            stage = "rejected"
        elif loc == "HOLD":
            stage = "withHuman"
        elif loc in loaded | sent | loading | sealed:
            stage = ("shipped" if loc in sent else "loaded" if loc in loaded else
                     "loading" if loc in loading else "closed")
        elif loc in plans:
            stage = "stacking"
        elif b in carried and loc.startswith("R"):
            stage = "storing" if carried[b][0] == "Store" else "supplying"
        else:
            if loc in wh.PORTS or loc in DOORS:
                stage = "inbound"
            elif loc in RACK_IN.values():
                stage = "storing"
            elif loc in RACK_OUT.values():
                stage = "supplying"
            else:
                stage = "stored" if loc in SLOTS else "staged"
        requests[b] = [b, now, stage, "Requested", None, False]
        if stage == "problem" and locations[b] == chosen[b][1]:
            finish(b, "Completed")
        if stage in ("rejected", "withHuman", "loaded", "shipped"):
            finish(b, "HandedToHuman")
            return "handedToHuman"
        return "accepted"

    def change(p, why, layout, built):
        plans[p] = layout
        stacked[p] = built
        history.append([now, p, why, built, layout])

    def cancel(p):
        counts["cancelledPallets"] += 1
        cancelled.add(p)
        lanes.pop(p, None)
        if p in waiting:
            waiting.remove(p)
        change(p, "cancelled", [], 0)

    def create(p, why, layout):
        k = owner(p)
        number = 1+max(int(x.rsplit("-P", 1)[1]) for x in plans if owner(x)==k)
        new = f"{k}-P{number:02}"
        change(new, why, layout, 0 if why=="split" else len(layout))
        return new

    def handle():
        if fault:
            prune_manual()
        ordered = [bad_scans[r] for r in sorted(bad_scans)]
        ordered.extend(b for b in requests if pending(b))
        bad_scans.clear()
        if edits:
            ordered.extend(edits.prune)
            edits.prune.clear()
        for b in ordered:
            keep = b in retained and b not in requests
            if b in processed or b not in locations or (cart and cart.lift and b==cart.lift[0]):
                continue
            p = next((p for p in active(who[b]) if b in members(p, plans[p])), None)
            operation = arms[lanes[p]] if p in lanes else None
            fixed = operation and operation[0] in ("Scan", "Place") and operation[1] == p
            if not p:
                if not keep:
                    returning.add(b)
            elif locations[b] == p or (fixed and operation[0] == "Place" and operation[2] == b):
                if p in loading:
                    calendar[:] = [x for x in calendar if x[3:] != ("Load", p)]
                    heapify(calendar)
                    loading.remove(p)
                    counts["cancelledLoads"] += 1
            else:
                # An earlier request may already have removed the item being scanned.
                freeze = fixed and operation[2] != b and operation[2] in members(p, plans[p])
                n = stacked[p]+int(bool(freeze))
                prefix = plans[p][:n]
                rest = [a for a in plans[p][n:] if ids[who[b]][a[0]-1] != b]
                fitted, more = split(spec[who[b]]["boxes"], prefix, rest)
                change(p, "removed", prefix+fitted, stacked[p])
                waiting.extendleft(reversed([create(p, "split", part) for part in more]))
                counts["splitPallets"] += len(more)
                if not keep:
                    returning.add(b)
                if not plans[p]:
                    cancel(p)
            if not keep:
                processed.add(b)
        for b, job in sorted(carried.items(), key=lambda item: item[1][1]):
            if b not in returning or job[0] not in ("Store", "Supply"):
                continue
            if job[7] is not None and (job[7]-CLOCK.drop <= now or (job[6] is not None and job[6]<=now and
                    fleet.delay and job[1] in fleet.delay.waiting)):
                continue
            if job[0] == "Store":
                release_bin(b)
            else:
                del reserved[job[9]]
            job[0], job[4], job[9] = "Return", list(STOPS["RET"]), "RET"
            fleet.changed = True
        if supply:
            supply.held = reserved.copy()
        fleet.update(now, calendar, carried, push)
        if cart and not (fault and fault.cart_off()):
            cart.choose(now,priority,known,released,requests,locations,reason,worker,plans,sealed,closed,
                        doors,fleet.paths,push,queues,labels)
        for s, b in list(reserved.items()):
            if locations[b] == s or b in carried and carried[b][9] == s:
                continue
            if fault and b in fault.claimed:
                if b not in returning and any(s in lane_sites[j] and b in members(p,feed_prefix(plans[p],stacked[p],lane_limit))
                                              for p,j in lanes.items()):
                    continue
                fault.claimed.remove(b)
            if not outbound_box(b) or b in returning:
                del reserved[s]

    def outbound_box(b):
        return locations[b] in RACK_OUT.values() or ("Retrieve", b) in worker.values() or ("ManualRack",b) in worker.values()

    def release(k):
        released[k] = now
        good = {b for b in ids[k] if b in locations and not reason[b] and b not in returning and b not in retained
                and b not in manual and not (cart and b in cart.collected)}
        items = sorted((p for p in case["pallets"] if owner(p["palletId"]) == k), key=lambda p: p["palletId"])
        if planner is not None:
            items = planner(k, tuple(i for i, b in enumerate(ids[k], 1) if b in good))
        available = [b for item in items for b in members(item["palletId"], item["boxes"])]
        if sorted(good) != sorted(available):
            raise ValueError(f"Supplied pallets do not cover released boxes of {k}")
        for item in items:
            p = item["palletId"]
            if p in plans:
                p = f"{k}-P{1+sum(owner(x)==k for x in plans):02d}"
            plans[p] = item["boxes"]
            stacked[p] = 0
            if planner is not None:
                history.append([now, p, "plan", 0, plans[p]])
            waiting.append(p)

    def fill():
        candidates = [j for j in STATIONS if f"A{j}" not in down and j not in lanes.values()]
        if fault and fault.front:
            waiting_order = [p for p in fault.front if p in waiting]+[p for p in waiting if p not in fault.front]
            waiting.clear()
            waiting.extend(waiting_order)
        if ranking:
            for j in candidates:
                target = next((p for p in waiting if not zone or j==ARM_COUNT or owner(p) not in zone.orders), None)
                if target is None:
                    continue
                waiting.remove(target)
                lanes[target] = j
                ranking.arrivals.append(f"{now}|{j}|{target}")
                if zone:
                    zone.log.append(ranking.arrivals[-1])
            return
        for j in candidates:
            while True:
                target = zone.lane(waiting, j, owner) if zone else (waiting[0] if waiting else None)
                if target is not None:
                    waiting.remove(target)
                    lanes[target] = j
                    if zone:
                        zone.log.append(f"{now}|{j}|{target}")
                    break
                k = next((k for k in priority if k in known and k not in released and
                          all(b in requests or b in locations and locations[b] not in wh.PORTS for b in ids[k])), None)
                if k is None:
                    break
                release(k)

    def book(j, kind, delay, pid="", box="", swap_for=""):
        if zone:
            zone.charge(j, who[box] if box else owner(pid or swap_for), delay)
        if service is not None:
            service(j, who[box] if box else owner(pid or swap_for), delay)
        usage[j]["busyS"] += delay
        if fault:
            fault.start[j] = now
        arms[j] = (kind, pid, box)
        push(now+delay, kind, (j, pid, box))

    def occupied():
        return any(a and a[0] in ("Stand", "Fetch", "Recall") for a in arms.values())

    def full(j, p):
        lanes.pop(p, None)
        arms[j] = None
        if wanted(p) and not occupied():
            arms[j] = ("Stand", p)
            handled.add(p)
            return "done"
        sealed.add(p)
        closed[owner(p)] = now
        book(j, "NewPallet", CLOCK.swap, swap_for=p)
        push(now+CLOCK.convey, "Convey", p)
        return "closed"

    def reserve(j, b, why):
        position = q_decks[j].put(rows[b])
        swap = 0
        if position is None:
            q_numbers[j] += 1
            q_decks[j] = Deck()
            position = q_decks[j].put(rows[b])
            if position is None:
                raise ValueError("No space on an empty problem pallet")
            swap = CLOCK.swap
        chosen[b] = (why, f"Q{j}-P{q_numbers[j]:02}", position)
        return swap

    def take(j, p):
        want = wanted(p)
        a = next((r for r in data["arm"] if r["timeS"] == now and r["palletId"] == p and r["want"] == want), None)
        if extractor is not None:
            a = extractor(now, j, p, want, plans[p])
        if a is None:
            raise ValueError(f"No reply at {now} for {p} {want}")
        calls.append(dict(a, station=j))
        counts["finalRuns"] += 1
        counts["armS"] += a["takesS"]
        delay = 0
        for b, elapsed in a["back"]:
            delay += reserve(j, b, "dropped" if b in removed else "recall")
            push(now+elapsed+delay, "Return", (j, p, b))
        book(j, "Recall", a["takesS"]+delay, p)
        arms[j] = ("Recall", p, a)

    def resolve_full_pair():
        # Only two completely occupied, mutually dependent windows qualify.
        pairs = []
        for deck,lane in lanes.items():
            if stacked[deck] or arms[lane] or f"A{lane}" in down:
                continue
            sites = lane_sites[lane]
            held = [reserved.get(p) for p in sites]
            if all(b and locations[b]==s and b not in returning and b not in carried
                   for b,s in zip(held,sites)):
                need = members(deck,feed_prefix(plans[deck],0,lane_limit))
                pairs.append((lane,deck,set(held),set(need)))
        for left,p,stock,need in sorted(pairs):
            for right,q,other,target in sorted(pairs):
                if left>=right or need!=other or target!=stock:
                    continue
                if zone and ((owner(p) in zone.orders and right!=ARM_COUNT) or
                             (owner(q) in zone.orders and left!=ARM_COUNT)):
                    continue
                lanes[p],lanes[q] = right,left
                for lane,item in ((left,q),(right,p)):
                    receipt = f"{now}|{lane}|{item}"
                    if ranking:
                        ranking.arrivals.append(receipt)
                    if zone:
                        zone.log.append(receipt)
                return

    def decide_arms():
        while True:
            fill()
            if fault and len(lanes)>1:
                resolve_full_pair()
            if supply:
                supply.adjust(now,lanes,plans,stacked,arms,members,spec,history,reserved,locations,queues,
                              carried,worker,calendar,fleet,power,rows,change)
            repeat = False
            for j in arms:
                if f"A{j}" in down:
                    continue
                if arms[j]:
                    if arms[j][0] == "Stand":
                        take(j, arms[j][1])
                    continue
                p = next((pid for pid in lanes if lanes[pid] == j), None)
                if p and stacked[p] == len(plans[p]):
                    if full(j, p) == "closed":
                        change(p, "closed", plans[p], stacked[p])
                    repeat = True
                    continue
                feeds = lane_sites[j]
                loose = next((reserved[s] for s in feeds if s in reserved and reserved[s] in returning
                              and reserved[s] not in carried and locations[reserved[s]] == s), None)
                if loose:
                    book(j, "Scan", SCAN, "", loose)
                    continue
                if (not p or not stacked[p]) and not occupied():
                    target = next((locations[b] for b in requests if pending(b) and
                                   locations.get(b) in outbound-loading and
                                   (not zone or j == ARM_COUNT or
                                    zone.boxes.isdisjoint(members(locations[b], plans[locations[b]])))), None)
                    if target:
                        outbound.remove(target)
                        handled.add(target)
                        book(j, "Fetch", CLOCK.convey, target)
                        continue
                if p:
                    b = members(p, plans[p])[stacked[p]]
                    if locations[b] in feeds and b not in carried:
                        book(j, "Scan", SCAN, p, b)
            if not repeat:
                return

    def finish_arm(j, p):
        reply = arms[j][2]
        arms[j] = None
        if not reply["ok"]:
            human.add(p)
            counts["failedRuns"] += 1
            for b in members(p, plans[p]):
                if locations[b] == p:
                    locations[b] = "HOLD"
                    if pending(b):
                        finish(b, "HandedToHuman")
            book(j, "NewPallet", CLOCK.swap, swap_for=p)
            return "handedToHuman"
        rebuilt = reply["decks"][0]
        change(p, "after", rebuilt, len(rebuilt))
        for extra in reply["decks"][1:]:
            new = create(p, "extra", extra)
            counts["extraPallets"] += 1
            for b in members(new, extra):
                locations[b] = new
            sealed.add(new)
            handled.add(new)
            closed[owner(p)] = now
            push(now+CLOCK.convey, "Convey", new)
        if not rebuilt:
            cancel(p)
            return "empty"
        return full(j, p)

    def eligible(pid):
        return pid in outbound and not wanted(pid)

    def board(pid, when):
        aboard.add(owner(pid))
        loading.add(pid)
        push(when, "Load", pid)

    def reserve_feeds():
        ready = []
        assigned = list(lanes.items())
        if ranking:
            assigned.sort(key=lambda pair: ranking.level[owner(pair[0])] != 1)
            ranking.check_reservations([owner(deck) for deck, _ in assigned])
        for p, lane in assigned:
            feeds = lane_sites[lane]
            held = 0
            for b in members(p, feed_prefix(plans[p],stacked[p],lane_limit)):
                spot = next((s for s in feeds if reserved.get(s) == b), None)
                if spot is None:
                    free = [s for s in feeds if s not in reserved]
                    if len(free) <= held:
                        continue
                    if b in carried and carried[b][0] == "Supply":
                        held += 1
                        continue
                    if outbound_box(b):
                        for s in list(reserved):
                            if reserved[s] == b:
                                del reserved[s]
                    spot = free[0]
                    reserved[spot] = b
                ready.append((b, spot))
        return ready

    def handlers(ready):
        for d, (port, belt) in enumerate(zip(wh.PORTS, DOORS, strict=True), 1):
            actor = f"U{d}"
            if actor in down:
                continue
            if actor not in worker and queues[port] and len(queues[belt]) < CAPACITY:
                b = next((x for x in sorted(queues[port],key=age.get)
                          if not cart or who[x]!=cart.current or x in requests or x in retained
                          or x in cart.rejects),None)
                if b is None:
                    continue
                if cart:
                    cart.tentative.discard(who[b])
                worker[actor] = ("Unload", b)
                duration = HANDLE+(SCAN if cart else 0)
                doors[belt]["busyS"] += duration
                push(now+duration, "Unload", (actor, b, belt))
        priority = [b for b in requests if b in returning and pending(b)]+[b for b, _ in ready]
        if ranking:
            priority.sort(key=lambda box: ranking.level[who[box]] != 1)
        for k in ISLANDS:
            actor = f"K{k}"
            if actor in worker:
                continue
            incoming = queues[RACK_IN[k]]
            first = incoming[0] if incoming else None
            out = RACK_OUT[k]
            b = None
            if len(queues[out]) < CAPACITY:
                b = next((x for x in priority if x == first or SLOTS.get(locations.get(x)) == k), None)
            if actor in down:
                if actor not in fault.rescued:
                    continue
                if b is not None:
                    action = "ManualRack"
                elif first and (first in retained or len(incoming)>=CAPACITY):
                    b = first
                    action = "ManualStore"
                    out = assigned_bin[b]
                else:
                    continue
                fault.rack_busy.add(actor)
                worker[actor] = (action,b)
                push(now+fault.help,action,(actor,b,out))
                continue
            if b is not None:
                action = "Retrieve"
            elif first:
                b = first
                out = assigned_bin[b]
                action = "Shelve"
            else:
                continue
            worker[actor] = (action, b)
            racks[k]["busyS"] += rack_seconds
            push(now+rack_seconds, action, (actor, b, out))

    def transport(ready):
        front = {queues[s][0] for s in (*DOORS, *RACK_OUT.values()) if queues[s]}
        ordered = requests
        if cart and cart.rejects:
            return_order.update(dict.fromkeys(requests))
            ordered = return_order
        candidates = [("Return", b, "RET") for b in ordered if b in returning and
                      (b in front or fault and locations[b].startswith("F") and
                       any(f"A{lane}" in fault.rescued and locations[b] in lane_sites[lane] for lane in STATIONS))]
        candidates += [("Supply", b, s) for b, s in ready if
                       not (fault and b in fault.reserved) and (b in front or
                       locations[b].startswith("F") and locations[b] != s)]
        listed = {b for _, b, _ in candidates}
        for s in RACK_OUT.values():
            if queues[s]:
                b = queues[s][0]
                if b not in listed and b not in carried:
                    candidates.append(("Supply", b, next(k for k, value in reserved.items() if value == b)))
        incoming = [queues[d][0] for d in DOORS if queues[d]]
        candidates += [("Store", b, None) for b in sorted(incoming, key=age.get)
                       if b not in returning and (b not in reserved.values() or fault and b in fault.reserved)]
        if ranking:
            candidates.sort(key=lambda task: not (task[0] == "Supply" and ranking.level[who[task[1]]] == 1))
        skipped = set()
        unavailable = power.active if power else set()
        while free := sorted(set(idle)-fleet.failed-unavailable):
            batch = []
            for kind, b, dest in candidates:
                if b in carried or b in skipped:
                    continue
                if kind == "Store":
                    dest = allocate(b)
                    if not dest:
                        continue
                batch.append((kind, b, dest))
                if len(batch) == len(free):
                    break
            if not batch:
                return
            costs = [{r: distances(at(fleet.paths[r], now))[STOPS[locations[b]]] for r in free}
                     for _, b, _ in batch]
            assignment = min(permutations(free, len(batch)),
                             key=lambda order: sum(row[r] for row, r in zip(costs, order)))
            if power and any(not power.admissible(fleet,r,STOPS[locations[b]],STOPS[dest])
                             for r,(_,b,dest) in zip(assignment,batch,strict=True)):
                for kind,b,_ in batch:
                    if kind=="Store" and not (fault and b in fault.reserved):
                        release_bin(b)
                continue
            retry = False
            for r, (kind, b, dest) in zip(assignment, batch, strict=True):
                origin = locations[b]
                start, end = STOPS[origin], STOPS[dest]
                result = plan(r, fleet.paths, now, [start, end],cart,fleet.fault)
                if result is None:
                    if kind == "Store" and not (fault and b in fault.reserved):
                        release_bin(b)
                    skipped.add(b)
                    retry = True
                    continue
                path, times = result
                if fault:
                    fault.reserved.discard(b)
                    fault.claimed.discard(b)
                adopt(fleet.paths, r, now, path)
                del idle[r]
                job = [kind, r, b, list(start), list(end), now, *times, origin, dest]
                jobs.append(job)
                carried[b] = job
                push(times[0], "Pick", b)
            if not retry:
                return

    def unschedule(test):
        popped = [e for e in calendar if test(e)]
        calendar[:] = [e for e in calendar if not test(e)]
        heapify(calendar)
        return sorted(popped)

    def remove_job(job,keep):
        box,r = job[2],job[1]
        jobs.remove(job)
        del carried[box]
        idle[r] = at(fleet.paths[r],now)
        unschedule(lambda e: e[3] in ("Pick","Drop") and e[4]==box)
        if keep:
            fault.reassign.append(f"{now}|R{r}|{box}|{job[0]}|{job[9]}")
            if job[0]=="Store":
                fault.reserved.add(box)
            elif job[0]=="Supply":
                fault.claimed.add(box)

    def abort_lift():
        if cart and cart.lift:
            if cart.lift[1] is None:
                unschedule(lambda e: e[3]=="Scan" and e[4][0]==cart.arm)
                cart.lift = None
            else:
                unschedule(lambda e:e[3]=="Collect")
                cart.undo_lift(cart.lift[0])
                cart.aborted -= 1
            del worker[cart.arm]

    def malfunction(u):
        code,j = u[0],int(u[1:])
        item = ""
        if u in fault.removed:
            return
        if u in fault.stopped:
            fault.downtime[u] += now-fault.stopped[u]
            fault.rescued.discard(u)
            fault.stopped[u] = now
            unschedule(lambda e:e[3:] == ("Rescue",u))
            push(now+fault.delay,"Rescue",u)
            return
        if code=="R":
            fleet.status("RobotFailure",j)
            job = next((work for work in carried.values() if work[1]==j),None)
            if job:
                item = job[2]
                picking = job[6] is not None and (job[6]-SERVICE<=now or fleet.delay and j in fleet.delay.waiting)
                if not picking and j not in fault.acted:
                    remove_job(job,True)
                else:
                    fault.acted.add(j)
        elif code in "UK":
            if u in worker and u not in fault.rack_busy:
                kind,item = worker[u]
                if kind in ("Collect", "Scan"):
                    abort_lift()
                else:
                    unschedule(lambda e:e[3]==kind and e[4][0]==u)
                    del worker[u]
        elif code=="A" and arms[j]:
            # A waiting stand holds a pallet only. It has no current box.
            op,p,*targets = arms[j]
            b = targets[0] if targets else None
            item = b if isinstance(b,str) and b else p
            if op!="Stand":
                remaining = unschedule(lambda e:e[3] in ("Place","Scan","Sort","Fetch","NewPallet","Return","Recall")
                                       and e[4][0]==j)
                if op in ("Scan","Place","NewPallet"):
                    if op=="Place" and pending(b) and locations[b] in lane_sites[j] and b not in returning:
                        # No physical placement survived the outage. The outstanding
                        # removal must participate in the next plan update.
                        processed.discard(b)
                    arms[j] = None
                else:
                    fault.frozen[u] = [(e[0]-fault.start[j],e[3],e[4]) for e in remaining]
        elif code=="E":
            # Before the first successful Collect, the proposed pallet id is
            # provisional. An interruption belongs to the carton under lift.
            item = cart.pid if cart.pid in plans else (cart.lift[0] if cart.lift else "")
            abort_lift()
            unschedule(lambda e:e[3] in ("CartGo","CartSwap","CartBack","CartRetry"))
            cart.track = [(s,p) for s,p in cart.track if s+cart.step<=now]
            if cart.mode in ("CartGo","CartBack","pause"):
                cart.mode = "route"
            fleet.changed = True
        fault.fail(now,u,item,push)

    def repair(u):
        if fault.stopped.get(u)==now or not fault.repair(now,u):
            return
        unschedule(lambda e:e[3]=="Rescue" and e[4]==u)
        j = int(u[1:])
        if u.startswith("R"):
            fleet.status("RobotRecovery",j)
        elif u.startswith("A") and u in fault.frozen:
            for delay,op,args in fault.frozen.pop(u):
                push(now+delay,op,args)
                fault.restart(now,args[2] or args[1])
            fault.start[j] = now
        elif u=="E1":
            fleet.changed = True
            if cart.mode=="swap":
                push(now+CLOCK.swap,"CartSwap",cart.pid)
                fault.restart(now,cart.pid)

    def hold(box,u):
        origin = locations[box]
        if origin in queues:
            queues[origin].remove(box)
        if box in assigned_bin:
            release_bin(box)
        for loc in list(reserved):
            if reserved[loc]==box:
                del reserved[loc]
        if pending(box):
            finish(box,"HandedToHuman")
        if box not in fault.manual:
            chosen.pop(box,None)
            locations[box] = "HOLD"
            fault.manual.add(box)
            fault.work.append(f"{now}|{u}|{box}|HOLD")
            fault.prune.append(box)

    def abandon(p,u):
        human.add(p)
        sealed.discard(p)
        outbound.discard(p)
        for box in members(p,plans[p]):
            if locations[box]==p:
                hold(box,u)

    def release_carrier(u):
        k = cart.current
        if cart.pid:
            abandon(cart.pid,u)
        cart.current = cart.pid = None
        cart.deck = Deck()
        cart.mode = "dock"
        if k and k not in cart.complete:
            cart.selected.discard(k)
            cart.tentative.discard(k)

    def split_lane(j,u):
        old = next((p for p,lane in lanes.items() if lane==j),None)
        if arms[j]:
            op,p,b = arms[j]
            fault.frozen.pop(u,None)
            if op=="Fetch":
                outbound.add(p)
            elif op in ("Recall","Stand"):
                abandon(p,u)
            elif op=="Sort":
                hold(b,u)
            arms[j] = None
            if op in ("Recall","Sort"):
                q_decks[j] = Deck()
                q_numbers[j] += 1
        if not old:
            return
        del lanes[old]
        n = stacked[old]
        if not n:
            waiting.appendleft(old)
            fault.front.insert(0,old)
            return
        prefix = plans[old][:n]
        rest = plans[old][n:]
        change(old,"faultSeal",prefix,n)
        sealed.add(old)
        closed[owner(old)] = now
        push(now+CLOCK.convey,"Convey",old)
        if rest:
            first,remaining = split(spec[owner(old)]["boxes"],[],rest)
            additions = [create(old,"split",part) for part in [first,*remaining] if part]
            waiting.extendleft(reversed(additions))
            fault.front[:0] = additions
            counts["splitPallets"] += len(additions)

    def rescue(u):
        why = fault.rescue(now,u)
        code,j = u[0],int(u[1:])
        if code=="R":
            fleet.changed = True
            job = next((a for a in carried.values() if a[1]==j),None)
            if job:
                remove_job(job,False)
                hold(job[2],u)
        elif code=="E":
            release_carrier(u)
            fleet.changed = True
        elif code=="U":
            if j==len(DOORS) and cart and cart.current and cart.mode=='dock':
                release_carrier(u)
            other = wh.PORTS[2-j]
            for b in list(queues[wh.PORTS[j-1]]):
                if zone and b in zone.boxes:
                    continue
                queues[wh.PORTS[j-1]].remove(b)
                locations[b] = other
                queues[other].append(b)
                fault.work.append(f"{now}|{u}|{b}|{other}")
        elif code=="A":
            split_lane(j,u)
        return why

    def prune_manual():
        for box in fault.prune:
            for p in active(who[box]):
                if box not in members(p,plans[p]):
                    continue
                n = stacked[p]
                hold_prefix = plans[p][:n]
                rest = [q for q in plans[p][n:] if ids[who[box]][q[0]-1]!=box]
                fitting,extra = split(spec[who[box]]["boxes"],hold_prefix,rest)
                change(p,"removed",hold_prefix+fitting,n)
                waiting.extendleft(reversed([create(p,"split",part) for part in extra]))
                counts["splitPallets"] += len(extra)
                if not plans[p]:
                    cancel(p)
                break
            returning.discard(box)
        fault.prune.clear()
        for b in list(fault.reserved):
            if b in returning:
                fault.reserved.remove(b)
                release_bin(b)

    for k, o in spec.items():
        push(o["knownS"], "OrderArrival", k)
    for b in arrivals:
        push(rows[b][4], "BoxArrival", b)
    push(CLOCK.truck-CLOCK.window, "TruckReady")
    fleet.schedule(push)
    previous = -1
    for b, t in case["recalls"]:
        if b not in who or type(t) is not int or t < max(previous, 0, spec[who[b]]["knownS"]):
            raise ValueError("rap:WarehouseInput")
        push(t, "RecallRequest", b)
        previous = t
    if edits:
        for revision in edits.inputs:
            push(revision["timeS"],"OrderChange",revision)
    if fault:
        fault.schedule(push)
        if data.get("approach"):
            robot,path = fault.approach(data["approach"])
            fleet.paths[robot] = path
    while calendar or power and power.active:
        if power:
            power.advance(fleet, min(calendar[0][0],CLOCK.limit) if calendar else CLOCK.limit,push)
            if not calendar:
                raise ValueError("rap:WarehouseStalled")
        now = calendar[0][0]
        if now > CLOCK.limit:
            raise ValueError("rap:WarehouseStalled")
        while calendar and calendar[0][0] == now:
            _, _, number, kind, arg = heappop(calendar)
            rid = b = p = order = place = ""
            outcome = "done"
            if kind in ("LowBattery","ChargeReady","ReserveCheck"):
                rid = f"R{arg}"
            elif kind in ("AisleClosure","AisleReopening"):
                place = f"Z{arg}"
                fault.closure(kind,arg)
                fleet.changed = True
            elif kind=="Rescue":
                if any(e[0]==now and e[3]=="RobotRecovery" and e[4]==arg for e in calendar):
                    continue
                rid = arg
                outcome = rescue(arg)
            elif kind in ("RobotFailure","RobotRecovery") and isinstance(arg,str):
                rid = arg
                if kind=="RobotFailure":
                    malfunction(arg)
                else:
                    repair(arg)
            elif kind == "OrderArrival":
                order = arg
                known.add(order)
            elif kind == "BoxArrival":
                b, order = arg, who[arg]
                q = Counter(locations.values())
                locations[b] = place = "HOLD" if reason[b] else min(wh.PORTS, key=q.__getitem__)
                if zone and (b in zone.boxes or cart and cart.urgent(order) and not reason[b]):
                    locations[b] = place = wh.PORTS[-1]
                if fault and not reason[b]:
                    required = zone and b in zone.boxes or cart and cart.current==order
                    if not required and "U2" in down and "U1" not in down:
                        place = wh.PORTS[0]
                        if cart:
                            cart.tentative.discard(order)
                    elif "U1" in down and "U2" not in down:
                        place = wh.PORTS[1]
                    if fault.cart_gone and not (zone and b in zone.boxes) and not down.keys() & {"U1","U2"}:
                        place = min(wh.PORTS,key=q.__getitem__)
                    locations[b] = place
                if not reason[b]:
                    queues[place].append(b)
                outcome = reason[b] or "accepted"
                if reason[b] and pending(b):
                    finish(b, "HandedToHuman")
            elif kind=="OrderChange":
                order = arg["orderId"]
                outcome = edits.edit(arg,ranking,cart,now,aboard,shipped,locations,worker,requests,reason,
                                     chosen,loaded,sent,carried,jobs,calendar,fleet,idle,released,restock)
                priority.sort(key=ranking.order)
            elif kind=="Collect" and arg in retained:
                kind,b,rid,place = "CartStay",arg,cart.id,locations[arg]
                cart.undo_lift(arg)
                del worker[cart.arm]
            elif kind=="Collect":
                b, rid = arg, cart.id
                queues[locations[b]].remove(b)
                del worker[cart.arm]
                p = locations[b] = place = cart.finish_lift(b,plans,change)
            elif kind in ("CartGo","CartSwap","CartBack","CartRetry"):
                rid, p = cart.id,arg
                place = cart.arrival(kind,now,push)
            elif kind in ("Unload", "Retrieve", "Shelve", "ManualRack", "ManualStore"):
                rid, b, place = arg
                del worker[rid]
                origin = locations[b]
                if origin in queues:
                    if (cart or fault) and kind=="Unload":
                        queues[origin].remove(b)
                    elif queues[origin].popleft() != b:
                        raise ValueError("Handler took a non-front box")
                if place in queues:
                    queues[place].append(b)
                locations[b] = place
                k = int(rid[1:])
                if kind in ("ManualRack","ManualStore"):
                    fault.rack_busy.remove(rid)
                    fault.assist(now,rid,b,place)
                    if kind=="ManualRack":
                        release_bin(b)
                    rid = "H"+rid
                elif kind == "Unload":
                    doors[place]["unloaded"] += 1
                elif kind == "Shelve":
                    if b in diverted:
                        outcome = "redirected"
                    racks[k]["shelved"] += 1
                else:
                    release_bin(b)
                    if origin == RACK_IN[k]:
                        outcome = "passed"
                    racks[k]["passed" if outcome == "passed" else "retrieved"] += 1
            elif kind in ("RobotFailure", "RobotRecovery"):
                rid = f"R{arg}"
                fleet.status(kind, arg)
            elif kind == "RecallRequest":
                b = arg
                place = locations.get(b, "")
                outcome = receive(b)
            elif kind in ("Pick", "Drop"):
                b = arg
                job = carried[b]
                rid = f"R{job[1]}"
                if fleet.delay and fleet.delay.overrun(fleet,job,kind,now,push):
                    kind = "ServiceWait"
                    place = locations[b]
                elif kind == "Pick":
                    if job[8] in queues:
                        if queues[job[8]].popleft() != b:
                            raise ValueError("Robot took a non-front box")
                    else:
                        del reserved[job[8]]
                    locations[b] = place = rid
                    if job[7] is not None:
                        push(job[7], "Drop", b)
                else:
                    locations[b] = place = job[9]
                    if place in queues:
                        queues[place].append(b)
                    idle[job[1]] = STOPS[place]
                    del carried[b]
                    if fault:
                        fault.acted.discard(job[1])
                    if place == "HOLD":
                        outcome = reason[b]
                    elif place == "RET":
                        if b in removed:
                            outcome = "dropped"
                        if b in requests:
                            finish(b, "Completed")
                        elif not cart or b not in cart.rejects:
                            raise ValueError("Unauthorized physical return")
            elif kind=="Scan" and cart and arg[0]==cart.arm:
                rid, p, b = arg
                place = locations[b]
                del worker[rid]
                outcome = cart.read(b, labels[b], b in requests)
                if b in cart.rejects:
                    # Divert from the inbound port without a public request.
                    chosen[b] = (outcome, "RET", [0,0,0,0])
                    problems.append([b, outcome, now, "", 0,0,0,0])
                    returning.add(b)
                    return_order.update(dict.fromkeys(requests))
                    return_order[b] = None
            elif kind in ("Scan", "Place", "Sort", "Return", "NewPallet", "Fetch", "Recall"):
                j, p, b = arg
                rid = f"A{j}"
                if kind == "Scan":
                    attempts[b] += 1
                    usage[j]["scans"] += 1
                    place = locations[b]
                    if pending(b):
                        outcome = "dropped" if b in removed else "recall"
                    elif b not in labels:
                        outcome = "stack"
                    elif attempts[b] < TRIES:
                        outcome = "again"
                    else:
                        outcome = labels[b]
                        bad_scans[j] = b
                    if outcome == "again":
                        book(j, "Scan", SCAN, p, b)
                    elif outcome == "stack":
                        book(j, "Place", CLOCK.place, p, b)
                    else:
                        book(j, "Sort", CLOCK.place+reserve(j, b, outcome), "", b)
                elif kind == "Place":
                    arms[j] = None
                    usage[j]["placed"] += 1
                    del reserved[locations[b]]
                    locations[b] = place = p
                    stacked[p] += 1
                    if stacked[p] == len(plans[p]):
                        outcome = full(j, p)
                elif kind in ("Sort", "Return"):
                    if fault and kind=="Return":
                        fault.start[j] = now
                    if kind == "Sort":
                        del reserved[locations[b]]
                        arms[j] = None
                    why, place, xyz = chosen[b]
                    if why=="dropped":
                        outcome = why
                    locations[b] = place
                    problems.append([b, why, now, place, *xyz])
                    usage[j]["setAside"] += 1
                    if pending(b):
                        finish(b, "Completed")
                elif kind == "NewPallet":
                    arms[j] = None
                elif kind == "Fetch":
                    place = f"CELL{j}"
                    sealed.remove(p)
                    arms[j] = ("Stand", p)
                else:
                    outcome = finish_arm(j, p)
            elif kind == "Convey":
                p, place = arg, "OUT"
                if cart and p in cart.delivering:
                    rid = cart.id
                    cart.delivering.remove(p)
                if cart and rid==cart.id and any(b in labels for b in members(p,plans[p])):
                    raise ValueError("Unverified cargo on express deck")
                outbound.add(p)
                k = owner(p)
                if (p in handled and (not cart or k not in cart.selected or k in cart.complete)
                        and depart is not None and now < depart and eligible(p)
                        and (k in aboard or len(active(k)) == 1) and len(loaded)+len(loading) < CLOCK.window//CLOCK.load):
                    end = max([now]+[x[0] for x in calendar if x[3] == "Load"])+CLOCK.load
                    if end < depart:
                        counts["boarded"] += 1
                        board(p, end)
            elif kind == "TruckReady":
                depart = now+CLOCK.window
                limit = CLOCK.window//CLOCK.load
                n = 0
                for k in priority:
                    group = active(k)
                    if cart and any(owner(p)==k for p in [*cart.delivering, *([cart.pid] if cart.pid else [])]):
                        continue
                    if k not in released or k in aboard or not all(
                            eligible(pid) or pid in handled or pid in sealed and wanted(pid) for pid in group):
                        continue
                    ready = [pid for pid in group if eligible(pid)]
                    if n and n+len(ready)>limit:
                        break
                    for pid in ready[:limit]:
                        n += 1
                        board(pid, now+n*CLOCK.load)
                push(depart, "Depart")
            elif kind == "Load":
                p, place = arg, "TRUCK"
                if not eligible(p):
                    raise ValueError("Attempt to load a recalled pallet")
                outbound.remove(p)
                loading.remove(p)
                loaded.add(p)
            elif kind == "Depart":
                depart = None
                aboard.clear()
                for k in set(map(owner, loaded)):
                    departures[k] += 1
                    shipped[k] = now
                sent.update(loaded)
                loaded.clear()
                if any((not edits or k not in edits.cancelled) and (k not in released or active(k))
                       for k in spec) or any(pending(b) for b in requests):
                    push(now+CLOCK.truck-CLOCK.window, "TruckReady")
            events.append([number, now, kind, rid, b, p, order, place, outcome])
            high_in = max(high_in, sum(s in wh.PORTS for s in locations.values()))
            high_stock = max(high_stock, sum(s in SLOTS for s in locations.values()))
        if power:
            power.update(fleet,idle)
        handle()
        if ranking:
            for k in priority:
                if k in known and k not in released and (not cart or k not in cart.selected) and all(
                        b in requests or b in retained or b in locations and locations[b] not in wh.PORTS for b in ids[k]):
                    release(k)
            ranking.evaluate(now, waiting, owner, plans, lanes, stacked)
            priority.sort(key=ranking.order)
        decide_arms()
        ready = reserve_feeds()
        handlers(ready)
        transport(ready)
        if "progress" in data:
            data["progress"](now,plans,stacked,lanes,queues,members,reserved,assigned_bin,worker,requests,
                             returning,locations,arms,fleet.paths,events,jobs)
        if edits:
            edits.cancelled.update(k for k in released if k not in shipped and not active(k))
    reports = []
    for k, group in ids.items():
        due = ranking.due[k] if edits else spec[k]["dueS"]
        status = "Shipped" if k in shipped else "Cancelled" if edits else "Empty"
        reports.append(dict(orderId=k, state=status, boxes=len(group),
                            held=sum(bool(reason[b]) for b in group), returned=sum((locations[b]=="RET" and b not in removed and b not in chosen)
                                         or b in chosen and chosen[b][0]=="recall" for b in group),
                            problems=sum(b in chosen and chosen[b][0] not in ("recall","dropped") for b in group),
                            withHuman=sum(locations[b]=="HOLD" and not reason[b] for b in group),
                            shipped=sum(locations[b] in sent for b in group),
                            pallets=sum(owner(p)==k and p not in cancelled for p in plans), departures=departures[k],
                            releaseS=released[k], closedS=closed.get(k), shippedS=shipped.get(k), dueS=due,
                            lateS=max(0, shipped[k]-due) if k in shipped else None))
    report = dict(orders=reports, endS=now, events=len(events), jobs=len(jobs), peakStored=high_stock,
                  peakInbound=high_in, directSupply=sum(j[0]=="Supply" and j[8] in DOORS for j in jobs),
                  handoffs={r: sum(v==r for v in reason.values()) for r in wh.REASONS})
    if edits:
        requests = {b:requests[b] for b in edits.recalled}
    out = fleet.finish(case, dict(case, events=legacy.events_text(events), jobs=jobs, decks=history,
                                  requests=list(requests.values()), report=report))
    report["recalls"] = dict(accepted=len(requests), completed=sum(r[3]=="Completed" for r in requests.values()),
                             handedToHuman=sum(r[3]=="HandedToHuman" for r in requests.values()), **counts)
    report["problems"] = {why: sum(r[1]==why for r in problems) for why in ("recall","unreadable","mismatch")}
    report["problems"]["pallets"] = len({r[3] for r in problems if r[3]})
    report["arms"] = list(usage.values())
    out.update(problems=problems, arm=calls)
    report["doorArms"] = list(doors.values())
    report["rackArms"] = list(racks.values())
    keys = ("orders", "endS", "events", "jobs", "busyS", "peakStored", "peakInbound", "directSupply",
            "handoffs", "extraS", "reroutes", "moves", "recalls", "problems", "arms", "doorArms", "rackArms")
    out["report"] = {key: report[key] for key in keys}
    if ranking:
        out["report"]["priority"] = ranking.report()
    if edits:
        out["report"]["changes"] = edits.report(locations,requests)
        out["report"]["problems"]["dropped"] = sum(why=="dropped" for _,why,*_ in problems)
    if cart:
        out["report"]["expressCart"] = cart.report(doors)
    if power:
        out["report"]["battery"] = power.report()
    if fault:
        out["report"]["faults"] = fault.summary(now)
    if zone:
        report["handoffs"]["bigArm"] = sum(v == "bigArm" for v in reason.values())
        out["report"]["heavyZone"] = zone.describe(spec)
    result = {key: out[key] for key in (*INPUTS, "events", "jobs", "tracks", "decks", "requests", "problems", "report")}
    if fleet.delay:
        result["delay"] = fleet.delay.receipts
    if supply:
        result["bargains"] = supply.trace
    return result


def process(data):
    if isinstance(data, list):
        return [simulate(c) for c in data]
    if "cases" not in data:
        return simulate(data)
    return dict(schema="islands/1", cases=[simulate(c) for c in data["cases"]])


def fixture_bytes(data):
    # The controls have one compact JSON object per line inside the cases array.
    rows = (json_bytes(case).rstrip(b"\n") for case in data["cases"])
    return b'{"schema":"islands/1","cases":[\n'+b",\n".join(rows)+b"\n]}\n"


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", type=Path)
    cli.add_argument("--output", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args(argv)
    if args.input or args.output:
        if not args.input or not args.output or args.write:
            cli.error("Supply both paths without --write.")
        args.output.write_bytes(json_bytes(process(json.loads(args.input.read_text(encoding="utf-8-sig")))))
        return
    for path in FIXTURES:
        data = json.loads(path.read_bytes())
        records = process(data)
        raw = fixture_bytes(records)
        if len(raw) > 131072:
            raise ValueError("Oversize fixture")
        if args.write:
            path.write_bytes(raw)
        elif raw != path.read_bytes():
            raise ValueError(f"Record mismatch in {path.name}")
        cases = records["cases"]
        print(path.name, len(cases), "warehouses,", sum(len(c["events"]) for c in cases), "events,",
              sum(len(c["jobs"]) for c in cases), "jobs")


if __name__ == "__main__":
    main()
