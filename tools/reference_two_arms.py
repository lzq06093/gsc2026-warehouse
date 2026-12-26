"""Synthetic two-arm warehouse reference with explicit scans and supplied extraction replies."""
import argparse
from collections import Counter, deque
from heapq import heapify, heappop, heappush
import json
from pathlib import Path
import re

import reference_packing as geometry
import reference_recall_flow as legacy
import reference_traffic as traffic
import reference_warehouse as wh

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = tuple(ROOT/"tests"/"fixtures"/name for name in
                 ("two_arm_expected.json", "two_arm_more.json", "recall_flow_more.json"))
CLOCK = wh.CLOCK
INPUTS = (*legacy.INPUTS, "labels")
PRIORITY = legacy.PRIORITY


def settings():
    source = (ROOT/"src"/"+rap"/"warehouseMap.m").read_text(encoding="utf-8")
    values = dict(re.findall(r"map\.(armCount|feedCount)\s*=\s*(\d+);", source))
    values.update(re.findall(r"'(scanS|scanTries)',(\d+)", source))
    return tuple(int(values[k]) for k in ("armCount", "feedCount", "scanS", "scanTries"))


ARM_COUNT, FEED_COUNT, SCAN, TRIES = settings()
STATIONS = tuple(range(1, ARM_COUNT+1))
if tuple(wh.FEEDS) != STATIONS or any(len(f) != FEED_COUNT for f in wh.FEEDS.values()):
    raise ValueError("Reference traffic geometry differs from the warehouse map.")


class Deck:
    def __init__(self):
        self.stock = []
        self.hulls = []
        self.mass = 0

    def keep(self, dims, row):
        x, y, z, angle = row
        w, d, h, kg = dims[:4]
        if angle not in (0, 90):
            return False
        if angle:
            w, d = d, w
        if min(x, y, z) < 0 or x+w > geometry.DECK[0] or y+d > geometry.DECK[1]:
            return False
        body = (x, y, z, w, d, h)
        top = max((b[2]+b[5] for b in self.stock if geometry.contact_area(body, b)), default=0)
        if top != z or top+h > geometry.HEIGHT or self.mass+kg > geometry.WEIGHT:
            return False
        hull, _, ok, _ = geometry.support(self.stock, self.hulls, body)
        if ok:
            self.hulls.append(hull)
            self.stock.append(body)
            self.mass += kg
        return ok

    def put(self, dims):
        w, d, h, kg = dims[:4]
        for x, y, z, _, _, _, angle in geometry.candidates(self.stock, (w, d, h), (0, 90), self.mass, kg):
            if self.keep(dims, (x, y, z, angle)):
                return [x, y, z, angle]
        return None


def split(boxes, placed, rest):
    deck = Deck()
    for row in placed:
        if not deck.keep(boxes[row[0]-1], row[1:]):
            raise ValueError("Invalid stacked prefix")
    keep, missing = [], []
    for item in rest:
        if deck.keep(boxes[item[0]-1], item[1:]):
            keep.append(item)
        else:
            missing.append(item[0])
    more = []
    current = keep
    while missing:
        later = []
        for i in missing:
            spot = deck.put(boxes[i-1])
            if spot is None:
                later.append(i)
            else:
                current.append([i, *spot])
        if not later:
            break
        if more and not current:
            raise ValueError("Box cannot fit on an empty pallet")
        deck = Deck()
        current = []
        more.append(current)
        missing = later
    return keep, more


def simulate(data):
    if "labels" not in data:
        return legacy.simulate(data)
    case = {k: data[k] for k in INPUTS}
    robots, capacity = case["robots"], case["slotCount"]
    fleet = traffic.Fleet(robots, case["stops"])
    spec = {o["orderId"]: o for o in case["orders"]}
    priority = sorted(spec, key=lambda key: (spec[key]["dueS"], key))
    ids = {k: [f"{k}-{j+1:03}" for j in range(len(o["boxes"]))] for k, o in spec.items()}
    who = {b: k for k in ids for b in ids[k]}
    rows = {b: row for k in ids for b, row in zip(ids[k], spec[k]["boxes"], strict=True)}
    reason = {b: wh.reason(rows[b]) for b in rows}
    arrivals = sorted(rows, key=lambda b: rows[b][4])
    known, released, closed, shipped = set(), {}, {}, {}
    departures = Counter()
    locations, reserved, carried = {}, {}, {}
    idle = {r: traffic.HOMES[r] for r in range(1, robots+1)}
    events, jobs, calendar, history = [], [], [], []
    serial = high_in = high_stock = 0
    requests, processed, returning = {}, set(), set()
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
    slots = [s for s in wh.SLOTS if wh.NUMBER[s] <= capacity]

    def push(t, kind, arg=""):
        nonlocal serial
        serial += 1
        heappush(calendar, (t, PRIORITY.get(kind, 0), serial, kind, arg))

    def choose(b):
        groups = {}
        for s in slots:
            block, h = wh.RACKS[s][:2]
            if s not in reserved and rows[b][2] <= h:
                groups.setdefault(block, s)
        if not groups:
            return None
        active = [(wh.RACKS[s][0], who[v]) for s, v in reserved.items() if s in wh.RACKS]
        eligible = [g for g in wh.BLOCKS if g in groups]
        same = [g for g in eligible if (g, who[b]) in active]
        if same:
            return groups[same[0]]
        free = [g for g in eligible if all(block != g for block, _ in active)] or eligible
        before = sum(k in known and k not in released for k in priority[:priority.index(who[b])])
        return groups[free[min(before, len(free)-1)]]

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
            return "duplicate"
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
            stage = "inbound" if loc in wh.PORTS else "stored" if loc in wh.RACKS else "staged"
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
        ordered = [bad_scans[r] for r in sorted(bad_scans)]
        ordered.extend(b for b in requests if pending(b))
        bad_scans.clear()
        for b in ordered:
            if b in processed or b not in locations:
                continue
            p = next((p for p in active(who[b]) if b in members(p, plans[p])), None)
            operation = arms[lanes[p]] if p in lanes else None
            fixed = operation and operation[0] in ("Scan", "Place") and operation[1] == p
            if not p:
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
                returning.add(b)
                if not plans[p]:
                    cancel(p)
            processed.add(b)
        for b, job in sorted(carried.items(), key=lambda item: item[1][1]):
            if b not in returning or job[0] not in ("Store", "Supply"):
                continue
            if job[7] is not None and job[7]-CLOCK.drop <= now:
                continue
            del reserved[job[9]]
            job[0], job[4], job[9] = "Return", list(wh.STOPS["RET"]), "RET"
            fleet.changed = True
        fleet.update(now, calendar, carried, push)

    def fill():
        while len(lanes) < ARM_COUNT:
            if not waiting:
                k = next((k for k in priority if k in known and k not in released and
                          all(b in locations or b in requests for b in ids[k])), None)
                if k is None:
                    return
                released[k] = now
                good = {b for b in ids[k] if b in locations and not reason[b] and b not in returning}
                items = sorted((p for p in case["pallets"] if owner(p["palletId"]) == k), key=lambda p: p["palletId"])
                available = [b for item in items for b in members(item["palletId"], item["boxes"])]
                if sorted(good) != sorted(available):
                    raise ValueError(f"Supplied pallets do not cover released boxes of {k}")
                for item in items:
                    p = item["palletId"]
                    plans[p] = item["boxes"]
                    stacked[p] = 0
                    waiting.append(p)
                if not waiting:
                    continue
            lanes[waiting.popleft()] = min(set(STATIONS)-set(lanes.values()))

    def book(j, kind, delay, pid="", box=""):
        usage[j]["busyS"] += delay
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
        book(j, "NewPallet", CLOCK.swap)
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
        if a is None:
            raise ValueError(f"No reply at {now} for {p} {want}")
        calls.append(dict(a, station=j))
        counts["finalRuns"] += 1
        counts["armS"] += a["takesS"]
        delay = 0
        for b, elapsed in a["back"]:
            delay += reserve(j, b, "recall")
            push(now+elapsed+delay, "Return", (j, p, b))
        book(j, "Recall", a["takesS"]+delay, p)
        arms[j] = ("Recall", p, a)

    def decide_arms():
        while True:
            fill()
            repeat = False
            for j in arms:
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
                feeds = wh.FEEDS[j]
                loose = next((reserved[s] for s in feeds if s in reserved and reserved[s] in returning
                              and reserved[s] not in carried and locations[reserved[s]] == s), None)
                if loose:
                    book(j, "Scan", SCAN, "", loose)
                    continue
                if (not p or not stacked[p]) and not occupied():
                    target = next((locations[b] for b in requests if pending(b) and
                                   locations.get(b) in outbound-loading), None)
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
            book(j, "NewPallet", CLOCK.swap)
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

    def transport():
        candidates = [("Return", b, None) for b in requests if b in returning and pending(b)
                      and b not in carried and (locations[b] in wh.PORTS or locations[b] in wh.RACKS)]
        for p, lane in lanes.items():
            future = plans[p][stacked[p]:]
            occupied_places = [reserved.get(s) for s in wh.FEEDS[lane]]
            space = occupied_places.count(None)
            for b in members(p, future[:FEED_COUNT]):
                if b in occupied_places:
                    continue
                if space > 0 and b not in carried:
                    candidates.append(("Supply", b, lane))
                space -= 1
        at_port = [b for b in arrivals if locations.get(b) in wh.PORTS]
        candidates.extend(("Reject", b, None) for b in at_port if reason[b])
        candidates.extend(("Store", b, None) for b in at_port if not reason[b] and
                          who[b] not in released and b not in returning)
        fleet.assign(now, candidates, idle, carried, reserved, locations, choose, jobs, push)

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
    while calendar:
        now = calendar[0][0]
        if now > CLOCK.limit:
            raise ValueError("rap:WarehouseStalled")
        while calendar and calendar[0][0] == now:
            _, _, number, kind, arg = heappop(calendar)
            rid = b = p = order = place = ""
            outcome = "done"
            if kind == "OrderArrival":
                order = arg
                known.add(order)
            elif kind == "BoxArrival":
                b, order = arg, who[arg]
                q = Counter(locations.values())
                locations[b] = place = min(wh.PORTS, key=q.__getitem__)
                outcome = reason[b] or "accepted"
                if reason[b] and pending(b):
                    finish(b, "HandedToHuman")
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
                if kind == "Pick":
                    reserved.pop(job[8], None)
                    locations[b] = place = rid
                    if job[7] is not None:
                        push(job[7], "Drop", b)
                else:
                    locations[b] = place = job[9]
                    idle[job[1]] = wh.STOPS[place]
                    del carried[b]
                    if place == "HOLD":
                        outcome = reason[b]
                    elif place == "RET":
                        finish(b, "Completed")
            elif kind in ("Scan", "Place", "Sort", "Return", "NewPallet", "Fetch", "Recall"):
                j, p, b = arg
                rid = f"A{j}"
                if kind == "Scan":
                    attempts[b] += 1
                    usage[j]["scans"] += 1
                    place = locations[b]
                    if pending(b):
                        outcome = "recall"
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
                    if kind == "Sort":
                        del reserved[locations[b]]
                        arms[j] = None
                    why, place, xyz = chosen[b]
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
                outbound.add(p)
                k = owner(p)
                if (p in handled and depart is not None and now < depart and eligible(p)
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
                if any(k not in released or active(k) for k in spec) or any(pending(b) for b in requests):
                    push(now+CLOCK.truck-CLOCK.window, "TruckReady")
            events.append([number, now, kind, rid, b, p, order, place, outcome])
            high_in = max(high_in, sum(s in wh.PORTS for s in locations.values()))
            high_stock = max(high_stock, sum(s in wh.RACKS for s in locations.values()))
        handle()
        decide_arms()
        transport()
    reports = []
    for k, group in ids.items():
        due = spec[k]["dueS"]
        reports.append(dict(orderId=k, state="Shipped" if k in shipped else "Empty", boxes=len(group),
                            held=sum(bool(reason[b]) for b in group), returned=sum(locations[b]=="RET" or b in chosen and chosen[b][0]=="recall" for b in group),
                            problems=sum(b in chosen and chosen[b][0]!="recall" for b in group),
                            withHuman=sum(locations[b]=="HOLD" and not reason[b] for b in group),
                            shipped=sum(locations[b] in sent for b in group),
                            pallets=sum(owner(p)==k and p not in cancelled for p in plans), departures=departures[k],
                            releaseS=released[k], closedS=closed.get(k), shippedS=shipped.get(k), dueS=due,
                            lateS=max(0, shipped[k]-due) if k in shipped else None))
    report = dict(orders=reports, endS=now, events=len(events), jobs=len(jobs), peakStored=high_stock,
                  peakInbound=high_in, directSupply=sum(j[0]=="Supply" and j[8] in wh.PORTS for j in jobs),
                  handoffs={r: sum(v==r for v in reason.values()) for r in wh.REASONS})
    out = fleet.finish(case, dict(case, events=legacy.events_text(events), jobs=jobs, decks=history,
                                  requests=list(requests.values()), report=report))
    report["recalls"] = dict(accepted=len(requests), completed=sum(r[3]=="Completed" for r in requests.values()),
                             handedToHuman=sum(r[3]=="HandedToHuman" for r in requests.values()), **counts)
    report["problems"] = {why: sum(r[1]==why for r in problems) for why in ("recall","unreadable","mismatch")}
    report["problems"]["pallets"] = len({r[3] for r in problems})
    report["arms"] = list(usage.values())
    out.update(problems=problems, arm=calls)
    return out


def process(data):
    if isinstance(data, list):
        return [process(row) for row in data]
    if "boxes" in data and "rest" in data:
        kept, more = split(data["boxes"], data["placed"], data["rest"])
        return dict(data, result=kept, more=more)
    if "cases" not in data and "splits" not in data:
        return simulate(data)
    out = dict(schema=data.get("schema", "two-arms/1"), cases=[simulate(c) for c in data.get("cases", [])])
    if "splits" in data:
        out["splits"] = process(data["splits"])
    return out


def inputs():
    # Only the starting plans, synthetic arrivals, requests, labels and arm
    # replies are inputs. The two control policies retain separate fixtures.
    return json.loads(r'''[
{"schema":"two-arms/1","cases":[
{"name":"mix-1905","robots":3,"slotCount":320,"stops":[[3,11,89],[2,318,76],[3,620,374],[3,1291,60]],"recalls":[["X01-001",221]],"labels":[],"orders":[{"orderId":"X01","dueS":1800,"knownS":0,"boxes":[[300,300,150,5,357]]}],"pallets":[],"arm":[]},
{"name":"mix-1705","robots":3,"slotCount":320,"stops":[[1,79,173],[2,333,13],[1,837,259]],"recalls":[],"labels":[],"orders":[{"orderId":"X01","dueS":7200,"knownS":0,"boxes":[[300,300,150,5,255],[300,400,460,8,831]]}],"pallets":[{"palletId":"X01-P01","boxes":[[2,0,0,0,0],[1,300,0,0,0]]}],"arm":[]},
{"name":"mix-90","robots":2,"slotCount":60,"stops":[[2,559,399]],"recalls":[["X01-002",516],["X01-002",910]],"labels":[],"orders":[{"orderId":"X01","dueS":7200,"knownS":0,"boxes":[[600,300,460,5,272],[400,300,250,8,148]]}],"pallets":[{"palletId":"X01-P01","boxes":[[1,0,0,0,0],[2,0,300,0,0]]}],"arm":[{"timeS":576,"palletId":"X01-P01","station":1,"want":["X01-002"],"ok":true,"takesS":18,"back":[["X01-002",18]],"decks":[[[1,0,0,0,0]]]}]},
{"name":"no-requests","robots":2,"slotCount":320,"stops":[],"recalls":[],"labels":[],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,6,5]]},{"orderId":"Y02","dueS":3700,"knownS":0,"boxes":[[400,300,250,6,8],[400,300,250,6,12]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y02-P01","boxes":[[1,0,0,0,0],[2,0,300,0,0]]}],"arm":[]},
{"name":"single-box-found-by-scan","robots":2,"slotCount":320,"stops":[],"recalls":[["Y01-001",48]],"labels":[],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,6,5]]},{"orderId":"Y02","dueS":3700,"knownS":0,"boxes":[[400,300,250,6,8],[400,300,250,6,12]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y02-P01","boxes":[[1,0,0,0,0],[2,0,300,0,0]]}],"arm":[]},
{"name":"single-box-unreadable","robots":2,"slotCount":320,"stops":[],"recalls":[],"labels":[["Y01-001","unreadable"]],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,6,5]]},{"orderId":"Y02","dueS":3700,"knownS":0,"boxes":[[400,300,250,6,8],[400,300,250,6,12]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y02-P01","boxes":[[1,0,0,0,0],[2,0,300,0,0]]}],"arm":[]},
{"name":"single-box-mismatch-then-asked","robots":2,"slotCount":320,"stops":[],"recalls":[["Y01-001",167]],"labels":[["Y01-001","mismatch"]],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,6,5]]},{"orderId":"Y02","dueS":3700,"knownS":0,"boxes":[[400,300,250,6,8],[400,300,250,6,12]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y02-P01","boxes":[[1,0,0,0,0],[2,0,300,0,0]]}],"arm":[]},
{"name":"one-recall-at-a-time","robots":3,"slotCount":320,"stops":[],"recalls":[["Y01-001",78],["Y02-001",143]],"labels":[],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,5,16]]},{"orderId":"Y02","dueS":3601,"knownS":0,"boxes":[[400,300,250,5,80]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y02-P01","boxes":[[1,0,0,0,0]]}],"arm":[{"timeS":198,"palletId":"Y01-P01","station":2,"want":["Y01-001"],"ok":true,"takesS":18,"back":[["Y01-001",18]],"decks":[[]]},{"timeS":276,"palletId":"Y02-P01","station":1,"want":["Y02-001"],"ok":true,"takesS":18,"back":[["Y02-001",18]],"decks":[[]]}]},
{"name":"single-box-asked-at-the-dock","robots":2,"slotCount":320,"stops":[],"recalls":[["Y01-001",167]],"labels":[],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,6,5]]},{"orderId":"Y02","dueS":3700,"knownS":0,"boxes":[[400,300,250,6,8],[400,300,250,6,12]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y02-P01","boxes":[[1,0,0,0,0],[2,0,300,0,0]]}],"arm":[{"timeS":227,"palletId":"Y01-P01","station":1,"want":["Y01-001"],"ok":true,"takesS":18,"back":[["Y01-001",18]],"decks":[[]]}]},
{"name":"problem-pallet-full-while-taking-out","robots":3,"slotCount":320,"stops":[],"recalls":[["Y01-003",571]],"labels":[["Y01-001","mismatch"]],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[800,580,1000,5,1],[800,580,460,5,10],[800,580,1000,5,26]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0],[2,0,0,1000,0]]},{"palletId":"Y01-P02","boxes":[[3,0,0,0,0]]}],"arm":[{"timeS":631,"palletId":"Y01-P02","station":1,"want":["Y01-003"],"ok":true,"takesS":18,"back":[["Y01-003",18]],"decks":[[]]}]},
{"name":"two-new-pallets","robots":3,"slotCount":320,"stops":[],"recalls":[["Y01-002",100]],"labels":[],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,580,300,5,14],[300,400,300,5,11],[600,580,600,5,10],[800,290,300,5,24],[800,580,900,5,21]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,400,0,90],[2,180,100,0,90],[3,580,220,0,0],[4,180,0,300,90],[5,400,220,600,0]]}],"arm":[]},
{"name":"truck-while-pallet-is-packed","robots":5,"slotCount":320,"stops":[],"recalls":[["Y01-002",1180]],"labels":[],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,5,1025],[400,300,250,5,1016],[400,300,250,5,1011],[400,300,250,5,1014],[400,300,250,5,1009]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y01-P02","boxes":[[2,0,0,0,0],[3,0,300,0,0],[4,400,0,0,0],[5,400,300,0,0]]}],"arm":[{"timeS":1218,"palletId":"Y01-P02","station":2,"want":["Y01-002"],"ok":true,"takesS":18,"back":[["Y01-002",18]],"decks":[[[3,0,300,0,0],[4,400,0,0,0],[5,400,300,0,0]]]}]},
{"name":"mix-612","robots":2,"slotCount":40,"stops":[[2,244,10],[2,626,150],[1,651,335]],"recalls":[["X01-001",1103],["X01-002",1103],["X01-004",1185]],"labels":[],"orders":[{"orderId":"X01","dueS":9000,"knownS":0,"boxes":[[300,300,250,2,24],[300,300,460,5,488],[300,200,200,2,897],[400,400,250,5,643]]}],"pallets":[{"palletId":"X01-P01","boxes":[[4,0,0,0,0],[2,0,400,0,0],[1,400,0,0,0],[3,300,400,0,0]]}],"arm":[{"timeS":1125,"palletId":"X01-P01","station":1,"want":["X01-001","X01-002"],"ok":true,"takesS":36,"back":[["X01-001",18],["X01-002",36]],"decks":[[[4,0,0,0,0],[3,300,400,0,0]]]},{"timeS":1281,"palletId":"X01-P01","station":1,"want":["X01-004"],"ok":true,"takesS":18,"back":[["X01-004",18]],"decks":[[[3,300,400,0,0]]]}]},
{"name":"mix-1125","robots":3,"slotCount":40,"stops":[[3,282,160],[2,429,206],[1,552,109],[1,698,12],[3,944,201],[1,1197,132],[2,1207,52],[2,1277,162]],"recalls":[],"labels":[],"orders":[{"orderId":"X01","dueS":7200,"knownS":0,"boxes":[[600,300,200,2,873],[600,400,460,2,459],[400,400,250,2,738],[600,400,460,21,77],[300,400,250,5,62],[600,300,250,8,107]]}],"pallets":[{"palletId":"X01-P01","boxes":[[2,0,0,0,0],[6,0,400,0,0],[1,600,0,0,0]]},{"palletId":"X01-P02","boxes":[[3,0,0,0,0],[5,0,400,0,0]]}],"arm":[]},
{"name":"truck-while-second-part-returns","robots":5,"slotCount":320,"stops":[],"recalls":[["Y01-002",1183]],"labels":[],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,5,987],[400,300,250,5,968],[400,300,250,5,972],[400,300,250,5,973],[400,300,250,5,987],[400,300,250,5,977]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y01-P02","boxes":[[2,0,0,0,0],[3,0,300,0,0],[4,400,0,0,0],[5,400,300,0,0],[6,800,0,0,0]]}],"arm":[{"timeS":1284,"palletId":"Y01-P02","station":1,"want":["Y01-002"],"ok":true,"takesS":48,"back":[["Y01-002",18]],"decks":[[[3,0,300,0,0],[4,400,0,0,0]],[[5,0,0,0,0],[6,0,300,0,0]]]}]},
{"name":"problem-pallet-full-at-scan","robots":3,"slotCount":320,"stops":[],"recalls":[["Y01-001",694],["Y01-003",694]],"labels":[["Y01-002","mismatch"],["Y01-004","unreadable"],["Y01-005","unreadable"]],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[800,580,1000,5,28],[800,580,1000,5,17],[800,580,1000,5,21],[800,580,460,5,28],[800,580,1000,5,12]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0],[4,0,0,1000,0]]},{"palletId":"Y01-P02","boxes":[[2,0,0,0,0]]},{"palletId":"Y01-P03","boxes":[[3,0,0,0,0]]},{"palletId":"Y01-P04","boxes":[[5,0,0,0,0]]}],"arm":[{"timeS":754,"palletId":"Y01-P01","station":1,"want":["Y01-001"],"ok":true,"takesS":18,"back":[["Y01-001",18]],"decks":[[]]},{"timeS":832,"palletId":"Y01-P03","station":1,"want":["Y01-003"],"ok":true,"takesS":18,"back":[["Y01-003",18]],"decks":[[]]}]},
{"name":"mix-1282","robots":4,"slotCount":60,"stops":[[4,240,355],[3,299,249],[1,517,151],[2,662,322],[1,913,171],[4,920,112],[3,950,293],[2,1621,30]],"recalls":[["X01-004",1066],["X01-003",1145],["X01-001",1150]],"labels":[["X01-001","mismatch"]],"orders":[{"orderId":"X01","dueS":3600,"knownS":0,"boxes":[[400,200,150,8,475],[600,400,460,5,106],[400,200,460,8,864],[300,300,150,8,584],[300,400,200,2,604]]}],"pallets":[{"palletId":"X01-P01","boxes":[[2,0,0,0,0],[5,0,400,0,0],[4,600,0,0,0],[3,300,400,0,0],[1,300,600,0,0]]}],"arm":[{"timeS":1168,"palletId":"X01-P01","station":1,"want":["X01-004","X01-003"],"ok":true,"takesS":36,"back":[["X01-004",18],["X01-003",36]],"decks":[[[2,0,0,0,0],[5,0,400,0,0]]]}]},
{"name":"mix-1536","robots":3,"slotCount":320,"stops":[],"recalls":[["X01-006",1039],["X01-001",1251],["X01-003",1260]],"labels":[],"orders":[{"orderId":"X01","dueS":5400,"knownS":0,"boxes":[[400,200,200,2,207],[400,300,250,5,91],[300,400,200,8,556],[400,300,200,8,639],[600,300,460,5,837],[400,300,460,8,271]]}],"pallets":[{"palletId":"X01-P01","boxes":[[5,0,0,0,0],[6,0,300,0,0],[2,600,0,0,0],[3,400,300,0,0],[4,700,300,0,0],[1,0,600,0,0]]}],"arm":[{"timeS":1119,"palletId":"X01-P01","station":1,"want":["X01-006"],"ok":true,"takesS":48,"back":[["X01-006",18]],"decks":[[[5,0,0,0,0],[2,600,0,0,0],[3,400,300,0,0]],[[4,0,0,0,0],[1,0,300,0,0]]]},{"timeS":1311,"palletId":"X01-P02","station":1,"want":["X01-001"],"ok":true,"takesS":18,"back":[["X01-001",18]],"decks":[[[4,0,0,0,0]]]},{"timeS":1389,"palletId":"X01-P01","station":2,"want":["X01-003"],"ok":true,"takesS":18,"back":[["X01-003",18]],"decks":[[[5,0,0,0,0],[2,600,0,0,0]]]}]},
{"name":"mix-277","robots":3,"slotCount":320,"stops":[[2,18,79],[3,54,174],[3,239,23],[1,338,321],[3,378,53]],"recalls":[["X01-002",892],["X01-006",912],["X01-001",925],["X01-003",942],["X01-005",951],["X01-004",1321]],"labels":[],"orders":[{"orderId":"X01","dueS":3600,"knownS":0,"boxes":[[300,300,200,5,596],[600,400,200,8,829],[400,200,150,5,493],[300,200,460,2,507],[600,200,150,8,201],[400,300,460,5,43]]}],"pallets":[{"palletId":"X01-P01","boxes":[[2,0,0,0,0],[6,0,400,0,0],[5,600,0,0,0]]},{"palletId":"X01-P02","boxes":[[1,0,0,0,0],[3,0,300,0,0],[4,300,0,0,0]]}],"arm":[{"timeS":931,"palletId":"X01-P01","station":1,"want":["X01-002","X01-006"],"ok":true,"takesS":36,"back":[["X01-002",18],["X01-006",36]],"decks":[[[5,600,0,0,0]]]},{"timeS":967,"palletId":"X01-P01","station":1,"want":["X01-005"],"ok":false,"takesS":18,"back":[],"decks":[]},{"timeS":1083,"palletId":"X01-P02","station":1,"want":["X01-001","X01-003"],"ok":true,"takesS":36,"back":[["X01-001",18],["X01-003",36]],"decks":[[[4,300,0,0,0]]]}]},
{"name":"mix-2196","robots":5,"slotCount":320,"stops":[],"recalls":[["X01-007",1109],["X01-004",1319]],"labels":[],"orders":[{"orderId":"X01","dueS":5400,"knownS":0,"boxes":[[300,300,200,21,650],[600,400,150,8,177],[400,400,460,2,394],[400,300,200,8,807],[600,200,200,8,800],[300,200,200,8,13],[300,400,460,5,606],[300,300,460,8,304],[600,400,150,8,230]]}],"pallets":[{"palletId":"X01-P01","boxes":[[2,0,0,0,0],[9,0,400,0,0],[3,600,0,0,0]]},{"palletId":"X01-P02","boxes":[[7,0,0,0,0],[4,300,0,0,0],[5,0,400,0,0]]},{"palletId":"X01-P03","boxes":[[8,0,0,0,0],[6,0,300,0,0]]}],"arm":[{"timeS":1169,"palletId":"X01-P02","station":1,"want":["X01-007"],"ok":true,"takesS":18,"back":[["X01-007",18]],"decks":[[[4,300,0,0,0],[5,0,400,0,0]]]},{"timeS":1379,"palletId":"X01-P02","station":1,"want":["X01-004"],"ok":true,"takesS":18,"back":[["X01-004",18]],"decks":[[[5,0,400,0,0]]]}]},
{"name":"robot-already-sent-to-the-lane","robots":5,"slotCount":320,"stops":[],"recalls":[["Y01-002",132],["Y02-002",146],["Y01-005",246],["Y01-006",252]],"labels":[],"orders":[{"orderId":"Y01","dueS":5400,"knownS":0,"boxes":[[800,290,200,6,34],[800,290,200,6,26],[800,580,1000,6,28],[800,290,200,5,35],[800,290,200,5,32],[800,580,900,5,45]]},{"orderId":"Y02","dueS":5401,"knownS":0,"boxes":[[800,290,200,6,33],[800,290,200,6,31],[800,580,900,6,38]]}],"pallets":[{"palletId":"Y02-P01","boxes":[[1,0,0,0,0],[2,0,290,0,0],[3,0,0,200,0]]},{"palletId":"Y01-P01","boxes":[[1,0,0,0,0],[2,0,290,0,0],[3,0,0,200,0]]},{"palletId":"Y01-P02","boxes":[[4,0,0,0,0],[5,0,290,0,0],[6,0,0,200,0]]}],"arm":[]},
{"name":"same-truck-just-missed","robots":3,"slotCount":320,"stops":[],"recalls":[["Y01-002",1177]],"labels":[],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,5,15],[400,300,250,5,12]]},{"orderId":"Y02","dueS":3601,"knownS":0,"boxes":[[400,300,250,5,23],[400,300,250,5,16],[400,300,250,5,30],[400,300,250,5,23],[400,300,250,5,17],[400,300,250,5,12],[400,300,250,5,24],[400,300,250,5,15],[400,300,250,5,24]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0],[2,0,300,0,0]]},{"palletId":"Y02-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y02-P02","boxes":[[2,0,0,0,0]]},{"palletId":"Y02-P03","boxes":[[3,0,0,0,0]]},{"palletId":"Y02-P04","boxes":[[4,0,0,0,0]]},{"palletId":"Y02-P05","boxes":[[5,0,0,0,0]]},{"palletId":"Y02-P06","boxes":[[6,0,0,0,0]]},{"palletId":"Y02-P07","boxes":[[7,0,0,0,0]]},{"palletId":"Y02-P08","boxes":[[8,0,0,0,0]]},{"palletId":"Y02-P09","boxes":[[9,0,0,0,0]]}],"arm":[{"timeS":1237,"palletId":"Y01-P01","station":1,"want":["Y01-002"],"ok":true,"takesS":18,"back":[["Y01-002",18]],"decks":[[[1,0,0,0,0]]]}]},
{"name":"same-truck-caught","robots":3,"slotCount":320,"stops":[],"recalls":[["Y01-009",1020],["Y01-008",1030],["Y01-010",1051]],"labels":[],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,5,18],[400,300,250,5,5],[400,300,250,5,12],[400,300,250,5,30],[400,300,250,5,20],[400,300,250,5,16],[400,300,250,5,21],[400,300,250,5,19],[400,300,250,5,3],[400,300,250,5,18],[400,300,250,5,8]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0],[2,0,300,0,0]]},{"palletId":"Y01-P02","boxes":[[3,0,0,0,0],[4,0,300,0,0]]},{"palletId":"Y01-P03","boxes":[[5,0,0,0,0],[6,0,300,0,0]]},{"palletId":"Y01-P04","boxes":[[7,0,0,0,0],[8,0,300,0,0]]},{"palletId":"Y01-P05","boxes":[[9,0,0,0,0],[10,0,300,0,0]]},{"palletId":"Y01-P06","boxes":[[11,0,0,0,0]]}],"arm":[{"timeS":1080,"palletId":"Y01-P05","station":1,"want":["Y01-009","Y01-010"],"ok":true,"takesS":36,"back":[["Y01-009",18],["Y01-010",36]],"decks":[[]]},{"timeS":1176,"palletId":"Y01-P04","station":1,"want":["Y01-008"],"ok":true,"takesS":18,"back":[["Y01-008",18]],"decks":[[[7,0,0,0,0]]]}]}
],"splits":[
{"name":"split-two","boxes":[[400,580,300,5],[300,400,300,5],[600,580,600,5],[800,290,300,5],[800,580,900,5]],"placed":[],"rest":[[1,0,400,0,90],[3,580,220,0,0],[4,180,0,300,90],[5,400,220,600,0]]},
{"name":"split-2","boxes":[[400,580,300,5],[800,580,900,5],[600,400,460,5],[400,580,300,5],[800,580,900,5],[400,800,300,5],[400,800,300,5]],"placed":[[1,0,220,0,0],[2,400,0,0,0]],"rest":[[4,0,220,300,0]]},
{"name":"split-3","boxes":[[300,400,300,5],[300,400,300,5],[400,800,300,5],[800,580,460,5],[600,400,460,5],[800,580,460,5],[800,290,300,5],[800,580,900,5]],"placed":[[1,0,0,0,0],[2,300,0,0,90]],"rest":[[4,120,0,300,90],[5,0,400,760,0],[7,800,0,0,90]]},
{"name":"split-4","boxes":[[400,800,300,5],[400,580,300,5],[400,580,300,5],[300,400,300,5],[600,580,600,5]],"placed":[[1,0,400,0,90]],"rest":[[2,220,0,0,90],[4,0,400,300,90],[5,600,120,300,0]]},
{"name":"split-5","boxes":[[800,290,300,5],[600,580,600,5],[400,580,300,5],[300,400,300,5],[800,580,460,5],[600,400,460,5]],"placed":[[1,400,0,0,0]],"rest":[[3,0,400,0,90],[5,0,0,300,90],[6,0,290,760,0]]},
{"name":"split-6","boxes":[[400,580,300,5],[600,400,460,5],[800,290,300,5],[800,580,900,5],[400,580,300,5],[600,400,460,5]],"placed":[[1,0,0,0,0]],"rest":[[2,800,200,0,90],[4,110,0,300,90],[5,800,220,460,0],[6,800,200,760,90]]},
{"name":"split-7","boxes":[[600,580,600,5],[800,290,300,5],[800,290,300,5],[400,580,300,5],[600,580,600,5],[800,290,300,5],[400,800,300,5]],"placed":[[1,600,220,0,0]],"rest":[[2,310,0,0,90],[3,310,0,300,90],[4,600,220,600,0],[7,310,0,900,0]]}
]},
{"schema":"two-arms/1","cases":[
{"name":"exactly-ten-pallets","robots":5,"slotCount":320,"stops":[],"recalls":[["Y01-003",1247]],"labels":[],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,5,1],[400,300,250,5,2],[400,300,250,5,11]]},{"orderId":"Y02","dueS":3601,"knownS":0,"boxes":[[400,300,250,5,15],[400,300,250,5,6],[400,300,250,5,23],[400,300,250,5,4],[400,300,250,5,24],[400,300,250,5,21],[400,300,250,5,29],[400,300,250,5,12]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0],[2,0,300,0,0]]},{"palletId":"Y01-P02","boxes":[[3,0,0,0,0]]},{"palletId":"Y02-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y02-P02","boxes":[[2,0,0,0,0]]},{"palletId":"Y02-P03","boxes":[[3,0,0,0,0]]},{"palletId":"Y02-P04","boxes":[[4,0,0,0,0]]},{"palletId":"Y02-P05","boxes":[[5,0,0,0,0]]},{"palletId":"Y02-P06","boxes":[[6,0,0,0,0]]},{"palletId":"Y02-P07","boxes":[[7,0,0,0,0]]},{"palletId":"Y02-P08","boxes":[[8,0,0,0,0]]}],"arm":[{"timeS":1307,"palletId":"Y01-P02","station":1,"want":["Y01-003"],"ok":true,"takesS":18,"back":[["Y01-003",18]],"decks":[[]]}]},
{"name":"order-with-eleven-pallets","robots":5,"slotCount":320,"stops":[],"recalls":[["Y01-012",190]],"labels":[],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,5,10],[400,300,250,5,19],[400,300,250,5,2],[400,300,250,5,1],[400,300,250,5,13],[400,300,250,5,14],[400,300,250,5,11],[400,300,250,5,8],[400,300,250,5,10],[400,300,250,5,18],[400,300,250,5,9],[400,300,250,5,9],[400,300,250,5,20],[400,300,250,5,3]]}],"pallets":[{"palletId":"Y01-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y01-P02","boxes":[[10,0,0,0,0],[11,0,300,0,0],[12,400,0,0,0],[13,400,300,0,0],[14,800,0,0,0]]},{"palletId":"Y01-P03","boxes":[[2,0,0,0,0]]},{"palletId":"Y01-P04","boxes":[[3,0,0,0,0]]},{"palletId":"Y01-P05","boxes":[[4,0,0,0,0]]},{"palletId":"Y01-P06","boxes":[[5,0,0,0,0]]},{"palletId":"Y01-P07","boxes":[[6,0,0,0,0]]},{"palletId":"Y01-P08","boxes":[[7,0,0,0,0]]},{"palletId":"Y01-P09","boxes":[[8,0,0,0,0]]},{"palletId":"Y01-P10","boxes":[[9,0,0,0,0]]}],"arm":[{"timeS":197,"palletId":"Y01-P02","station":2,"want":["Y01-012"],"ok":true,"takesS":48,"back":[["Y01-012",18]],"decks":[[[10,0,0,0,0],[11,0,300,0,0]],[[13,0,0,0,0],[14,0,300,0,0]]]}]},
{"name":"more-than-ten-pallets","robots":5,"slotCount":320,"stops":[],"recalls":[["Y02-001",1288]],"labels":[],"orders":[{"orderId":"Y01","dueS":3600,"knownS":0,"boxes":[[400,300,250,5,23],[400,300,250,5,9],[400,300,250,5,10]]},{"orderId":"Y02","dueS":3601,"knownS":0,"boxes":[[400,300,250,5,3],[400,300,250,5,16]]},{"orderId":"Y03","dueS":3602,"knownS":0,"boxes":[[400,300,250,5,9]]},{"orderId":"Y04","dueS":3603,"knownS":0,"boxes":[[400,300,250,5,11],[400,300,250,5,9],[400,300,250,5,12],[400,300,250,5,27],[400,300,250,5,27],[400,300,250,5,13]]}],"pallets":[{"palletId":"Y03-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y02-P01","boxes":[[1,0,0,0,0],[2,0,300,0,0]]},{"palletId":"Y01-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y01-P02","boxes":[[2,0,0,0,0]]},{"palletId":"Y01-P03","boxes":[[3,0,0,0,0]]},{"palletId":"Y04-P01","boxes":[[1,0,0,0,0]]},{"palletId":"Y04-P02","boxes":[[2,0,0,0,0]]},{"palletId":"Y04-P03","boxes":[[3,0,0,0,0]]},{"palletId":"Y04-P04","boxes":[[4,0,0,0,0]]},{"palletId":"Y04-P05","boxes":[[5,0,0,0,0]]},{"palletId":"Y04-P06","boxes":[[6,0,0,0,0]]}],"arm":[{"timeS":1348,"palletId":"Y02-P01","station":1,"want":["Y02-001"],"ok":true,"takesS":18,"back":[["Y02-001",18]],"decks":[[[2,0,300,0,0]]]}]},
{"name":"mix-921","robots":2,"slotCount":320,"stops":[[2,194,171],[1,338,29],[1,577,46],[2,829,152],[1,834,153]],"recalls":[["X02-004",493],["X01-005",790],["X01-003",1075],["X01-006",1079],["X02-009",1104],["X02-007",1270],["X02-010",1311]],"labels":[["X01-001","mismatch"],["X02-002","mismatch"]],"orders":[{"orderId":"X01","dueS":7200,"knownS":0,"boxes":[[600,200,150,2,664],[400,200,460,8,768],[400,400,460,2,587],[300,200,150,2,271],[600,400,250,5,223],[600,400,250,8,496]]},{"orderId":"X02","dueS":1800,"knownS":0,"boxes":[[400,300,200,5,420],[300,400,150,5,634],[300,200,150,21,326],[600,400,150,2,467],[400,400,150,8,528],[600,400,200,2,542],[300,300,250,5,109],[600,400,200,2,271],[600,300,250,2,817],[400,300,460,8,105]]}],"pallets":[{"palletId":"X01-P01","boxes":[[5,0,0,0,0],[6,0,400,0,0],[3,600,0,0,0]]},{"palletId":"X01-P02","boxes":[[1,0,0,0,0],[2,0,200,0,0],[4,0,400,0,0]]},{"palletId":"X02-P01","boxes":[[6,0,0,0,0],[8,0,400,0,0],[9,600,0,0,0]]},{"palletId":"X02-P02","boxes":[[5,0,0,0,0],[10,0,400,0,0],[1,400,0,0,0]]},{"palletId":"X02-P03","boxes":[[2,0,0,0,0],[7,300,0,0,0]]}],"arm":[{"timeS":1198,"palletId":"X01-P01","station":2,"want":["X01-003","X01-006"],"ok":true,"takesS":36,"back":[["X01-003",18],["X01-006",36]],"decks":[[]]},{"timeS":1373,"palletId":"X02-P03","station":1,"want":["X02-007"],"ok":true,"takesS":18,"back":[["X02-007",18]],"decks":[[]]},{"timeS":1451,"palletId":"X02-P02","station":1,"want":["X02-010"],"ok":true,"takesS":18,"back":[["X02-010",18]],"decks":[[[5,0,0,0,0],[1,400,0,0,0]]]}]}
]},
{"schema":"warehouse-recalls/1","cases":[
{"name":"small-20880","robots":4,"slotCount":60,"stops":[],"recalls":[["X01-001",146],["X01-001",408]],"orders":[{"orderId":"X01","dueS":5400,"knownS":0,"boxes":[[600,200,250,21,476]]}],"pallets":[],"arm":[]},
{"name":"big-20697","robots":5,"slotCount":320,"stops":[[4,179,241],[3,301,56],[1,483,51],[2,624,391],[4,729,130],[1,1174,25],[4,1413,229],[2,1440,259],[1,1614,138],[2,1965,68]],"recalls":[["X02-004",1258],["X01-021",2098]],"orders":[{"orderId":"X01","dueS":7200,"knownS":0,"boxes":[[600,300,250,8,899],[600,200,460,8,100],[600,300,200,5,450],[400,200,150,8,506],[600,400,460,2,26],[300,200,250,5,24],[300,300,460,5,862],[300,200,150,2,582],[400,300,150,2,147],[300,400,250,5,423],[300,300,460,5,437],[300,300,460,8,165],[300,400,460,8,250],[400,200,200,2,155],[400,300,150,2,314],[400,400,460,5,727],[600,300,460,2,71],[600,200,250,5,816],[300,200,460,8,485],[300,300,150,8,15],[400,400,200,2,550],[600,300,200,8,413]]},{"orderId":"X02","dueS":1800,"knownS":0,"boxes":[[600,200,200,8,481],[400,200,250,5,724],[400,200,460,8,820],[300,400,460,5,536],[300,400,460,8,650],[400,300,460,2,627],[400,200,200,5,602],[600,300,460,2,431],[400,300,460,5,861]]},{"orderId":"X03","dueS":5400,"knownS":0,"boxes":[[300,300,150,5,387],[300,400,200,8,283],[600,300,150,5,596],[600,200,460,2,805],[600,200,250,8,232],[300,300,200,2,304],[300,400,250,8,77],[400,400,200,2,519],[400,200,250,8,492],[600,200,460,8,628],[400,400,150,21,313]]},{"orderId":"X04","dueS":1800,"knownS":0,"boxes":[[600,300,460,2,699],[400,200,150,2,31],[600,200,460,2,284],[600,300,460,5,222],[400,200,250,5,659],[300,300,200,5,319],[300,300,150,5,41],[600,400,460,2,555],[400,400,250,2,417],[600,300,460,8,585],[400,200,460,2,796],[400,200,150,5,133],[600,300,150,2,150]]}],"pallets":[{"palletId":"X04-P01","boxes":[[8,0,0,0,0],[1,0,400,0,0],[4,600,0,0,0]]},{"palletId":"X04-P02","boxes":[[10,0,0,0,0],[13,0,300,0,0],[9,600,0,0,0]]},{"palletId":"X04-P03","boxes":[[3,0,0,0,0],[6,0,200,0,0],[7,0,500,0,0]]},{"palletId":"X04-P04","boxes":[[11,0,0,0,0],[5,0,200,0,0],[2,0,400,0,0]]},{"palletId":"X04-P05","boxes":[[12,0,0,0,0]]},{"palletId":"X02-P01","boxes":[[8,0,0,0,0],[4,0,300,0,0],[5,300,300,0,0]]},{"palletId":"X02-P02","boxes":[[6,0,0,0,0],[9,0,300,0,0],[1,400,0,0,0]]},{"palletId":"X02-P03","boxes":[[3,0,0,0,0],[2,0,200,0,0],[7,0,400,0,0]]},{"palletId":"X03-P01","boxes":[[3,0,0,0,0],[8,0,300,0,0],[4,600,0,0,0],[10,400,300,0,0],[5,400,500,0,0],[7,0,0,150,90],[2,0,300,200,0],[6,0,0,400,0],[1,0,300,400,0],[9,1000,200,0,90]]},{"palletId":"X01-P01","boxes":[[5,0,0,0,0],[17,0,400,0,0],[1,600,0,0,0],[3,600,300,0,0],[22,600,300,200,0],[16,0,0,460,0],[21,0,0,920,0],[2,600,600,0,0],[13,600,0,250,90],[10,600,300,400,90],[18,0,400,460,0],[9,600,300,650,0]]},{"palletId":"X01-P02","boxes":[[15,0,0,0,0],[7,0,300,0,0],[11,400,0,0,0],[12,300,300,0,0],[20,700,0,0,0],[14,0,600,0,0],[4,600,300,0,0],[19,400,600,0,0],[6,1000,0,0,90],[8,700,500,0,0]]}],"arm":[{"timeS":2322,"palletId":"X01-P01","want":["X01-021"],"ok":true,"takesS":48,"back":[["X01-021",18]],"decks":[[[5,0,0,0,0],[17,0,400,0,0],[1,600,0,0,0],[3,600,300,0,0],[22,600,300,200,0],[16,0,0,460,0],[2,600,600,0,0],[13,600,0,250,90],[10,600,300,400,90]],[[18,0,0,0,0],[9,0,200,0,0]]]}]},
{"name":"small-20468","robots":2,"slotCount":320,"stops":[],"recalls":[["X02-002",944],["X01-002",2260],["X01-001",2317]],"orders":[{"orderId":"X01","dueS":5400,"knownS":0,"boxes":[[600,300,200,2,443],[600,400,460,5,3]]},{"orderId":"X02","dueS":10800,"knownS":0,"boxes":[[300,200,250,5,725],[600,400,150,2,690]]}],"pallets":[{"palletId":"X01-P01","boxes":[[2,0,0,0,0],[1,0,400,0,0]]},{"palletId":"X02-P01","boxes":[[2,0,0,0,0],[1,0,400,0,0]]}],"arm":[{"timeS":1004,"palletId":"X02-P01","want":["X02-002"],"ok":true,"takesS":18,"back":[["X02-002",18]],"decks":[[[1,0,400,0,0]]]}]},
{"name":"big-20785","robots":2,"slotCount":320,"stops":[[2,239,66],[1,279,166]],"recalls":[["X02-015",38],["X02-013",712],["X02-009",874],["X01-001",1556],["X01-005",1579],["X01-009",3210]],"orders":[{"orderId":"X01","dueS":9000,"knownS":0,"boxes":[[300,400,250,2,375],[600,300,460,5,627],[600,300,250,2,792],[400,300,460,2,795],[600,400,250,8,20],[400,300,150,8,636],[400,400,460,5,607],[400,200,200,5,504],[600,200,250,2,877],[300,200,250,2,285],[300,200,460,2,436],[400,400,250,2,887],[400,300,200,2,891],[300,400,250,8,50],[300,300,460,2,520],[600,300,150,2,472],[300,400,150,5,795],[300,400,150,5,476]]},{"orderId":"X02","dueS":9000,"knownS":0,"boxes":[[400,200,460,5,140],[600,200,460,8,796],[400,200,460,8,784],[600,400,460,8,190],[600,400,150,8,220],[600,200,150,5,177],[600,300,460,2,353],[300,200,250,8,496],[400,200,250,5,755],[400,200,250,8,371],[600,400,460,5,734],[400,400,200,2,571],[400,300,200,5,612],[400,200,250,2,886],[400,400,250,8,23],[400,300,460,5,300],[400,200,250,5,670],[300,300,460,2,435],[300,400,460,5,721],[600,300,150,2,727],[400,200,250,5,885],[600,200,460,8,358]]}],"pallets":[{"palletId":"X02-P01","boxes":[[4,0,0,0,0],[11,0,400,0,0],[5,600,0,0,0],[7,600,400,0,0],[20,600,0,150,0],[12,0,0,460,0]]},{"palletId":"X02-P02","boxes":[[2,0,0,0,0],[16,0,200,0,0],[19,0,500,0,90],[22,400,200,0,0],[6,600,0,0,0],[18,400,400,0,0]]},{"palletId":"X02-P03","boxes":[[1,0,0,0,0],[3,0,200,0,0],[10,0,400,0,0],[14,400,0,0,0],[17,0,600,0,0],[21,400,200,0,0]]},{"palletId":"X02-P04","boxes":[[8,0,0,0,0]]},{"palletId":"X01-P01","boxes":[[5,0,0,0,0],[2,0,400,0,0],[3,600,0,0,0]]},{"palletId":"X01-P02","boxes":[[16,0,0,0,0],[7,0,300,0,0],[12,600,0,0,0]]},{"palletId":"X01-P03","boxes":[[4,0,0,0,0],[1,0,300,0,0],[9,400,0,0,0]]},{"palletId":"X01-P04","boxes":[[14,0,0,0,0],[13,300,0,0,0],[6,0,400,0,0]]},{"palletId":"X01-P05","boxes":[[17,0,0,0,0],[18,300,0,0,0],[15,0,400,0,0]]},{"palletId":"X01-P06","boxes":[[8,0,0,0,0],[11,0,200,0,0],[10,0,400,0,0]]}],"arm":[{"timeS":1660,"palletId":"X01-P01","want":["X01-005"],"ok":true,"takesS":18,"back":[["X01-005",18]],"decks":[[[2,0,400,0,0],[3,600,0,0,0]]]}]},
{"name":"big-20637","robots":4,"slotCount":40,"stops":[],"recalls":[["X02-013",49],["X01-021",222],["X04-009",427],["X01-003",432],["X04-010",474],["X04-003",634],["X03-009",756],["X02-010",897],["X03-006",928],["X02-014",956],["X03-014",1078],["X02-001",1150],["X03-005",1179],["X03-002",1190],["X01-006",1377],["X01-007",1379],["X03-007",1383],["X01-004",1496],["X01-013",1672],["X01-001",1679],["X01-018",3060],["X01-002",3112],["X03-008",3240],["X04-006",3241],["X04-001",3241]],"orders":[{"orderId":"X01","dueS":3600,"knownS":0,"boxes":[[600,400,150,8,307],[300,200,200,2,353],[600,400,150,5,371],[400,400,200,8,813],[300,200,460,2,151],[400,200,460,5,725],[400,200,460,5,215],[600,300,200,21,45],[600,200,150,8,417],[300,200,150,5,359],[400,300,200,8,560],[300,200,200,5,67],[300,200,200,8,397],[400,400,460,2,287],[400,300,250,2,85],[600,400,460,8,815],[600,400,460,8,390],[600,200,200,5,864],[400,200,250,2,774],[600,400,460,8,580],[600,300,150,5,75],[600,200,250,2,814]]},{"orderId":"X02","dueS":5400,"knownS":0,"boxes":[[300,200,200,5,753],[600,300,250,2,268],[300,300,460,21,272],[400,300,460,8,44],[300,300,200,8,585],[400,200,460,8,155],[300,300,460,8,579],[600,400,200,8,538],[300,400,200,2,135],[400,300,200,5,87],[600,200,200,21,86],[300,400,200,2,452],[600,200,150,8,6],[300,400,250,2,833]]},{"orderId":"X03","dueS":9000,"knownS":0,"boxes":[[600,200,150,2,639],[600,300,460,8,842],[300,200,200,2,821],[300,300,460,8,60],[600,300,460,8,795],[600,400,150,5,711],[400,300,460,8,233],[600,300,200,2,499],[400,400,150,8,733],[600,400,250,5,568],[300,200,250,21,582],[300,300,250,21,62],[400,400,200,2,603],[600,300,460,2,336]]},{"orderId":"X04","dueS":7200,"knownS":0,"boxes":[[400,400,250,8,871],[400,300,460,5,726],[300,300,250,8,563],[400,400,460,21,136],[600,400,150,8,48],[600,400,250,5,440],[400,400,460,8,670],[600,300,150,5,473],[300,400,250,21,405],[400,300,250,2,423],[600,400,200,2,685],[300,200,200,2,732]]}],"pallets":[{"palletId":"X02-P01","boxes":[[8,0,0,0,0],[2,0,400,0,0],[4,600,0,0,0],[14,600,300,0,0],[9,900,300,0,0],[10,0,0,200,0],[12,900,300,200,0],[7,0,400,250,0],[5,300,400,250,0],[6,400,0,200,90],[1,1000,0,0,90]]},{"palletId":"X03-P01","boxes":[[10,0,0,0,0],[6,0,400,0,0],[2,600,0,0,0],[5,600,300,0,0],[14,0,400,150,0],[8,0,0,250,0],[13,600,0,460,0],[7,0,0,450,0],[1,600,600,0,0],[4,0,400,610,0],[3,600,600,150,0]]},{"palletId":"X01-P01","boxes":[[16,0,0,0,0],[17,0,400,0,0],[20,600,0,0,0],[1,600,400,0,0],[14,600,400,150,0],[4,0,0,460,0],[15,0,400,460,0],[22,400,0,460,0],[11,600,400,610,0],[18,400,200,460,0],[9,0,200,660,0],[6,1000,400,150,90]]},{"palletId":"X01-P02","boxes":[[7,0,0,0,0],[19,0,200,0,0],[5,0,400,0,0],[2,400,0,0,0],[12,0,600,0,0],[13,400,200,0,0],[10,300,400,0,0]]},{"palletId":"X04-P01","boxes":[[6,0,0,0,0],[11,0,400,0,0],[5,600,0,0,0],[8,600,400,0,0],[7,600,0,150,0],[1,0,400,200,0],[2,600,400,150,0],[12,1000,0,150,90]]}],"arm":[{"timeS":969,"palletId":"X02-P01","want":["X02-014"],"ok":true,"takesS":48,"back":[["X02-014",18]],"decks":[[[8,0,0,0,0],[2,0,400,0,0]],[[4,0,0,0,0],[9,0,300,0,0]]]},{"timeS":1059,"palletId":"X02-P01","want":["X02-014"],"ok":true,"takesS":48,"back":[["X02-014",18]],"decks":[[[8,0,0,0,0],[2,0,400,0,0],[4,600,0,0,0],[9,900,300,0,0],[12,900,300,200,0],[7,0,400,250,0],[5,300,400,250,0]],[[6,0,0,0,0],[1,0,200,0,0]]]},{"timeS":1191,"palletId":"X03-P01","want":["X03-005","X03-002"],"ok":true,"takesS":36,"back":[["X03-005",18],["X03-002",36]],"decks":[[[10,0,0,0,0]]]},{"timeS":1425,"palletId":"X02-P02","want":["X02-001"],"ok":true,"takesS":18,"back":[["X02-001",18]],"decks":[[[6,0,0,0,0]]]},{"timeS":1533,"palletId":"X03-P01","want":["X03-007"],"ok":true,"takesS":48,"back":[["X03-007",18]],"decks":[[[10,0,0,0,0],[8,0,0,250,0],[1,600,600,0,0],[3,600,600,150,0]],[[4,0,0,0,0],[13,0,300,0,0]]]},{"timeS":1683,"palletId":"X01-P01","want":["X01-001"],"ok":true,"takesS":18,"back":[["X01-001",18]],"decks":[[[16,0,0,0,0],[17,0,400,0,0],[20,600,0,0,0]]]},{"timeS":3172,"palletId":"X01-P02","want":["X01-002"],"ok":true,"takesS":48,"back":[["X01-002",18]],"decks":[[[19,0,200,0,0],[5,0,400,0,0]],[[12,0,0,0,0],[10,0,200,0,0]]]},{"timeS":3310,"palletId":"X03-P01","want":["X03-008"],"ok":true,"takesS":18,"back":[["X03-008",18]],"decks":[[[10,0,0,0,0],[1,600,600,0,0],[3,600,600,150,0]]]},{"timeS":3418,"palletId":"X04-P01","want":["X04-006","X04-001"],"ok":true,"takesS":66,"back":[["X04-006",18],["X04-001",36]],"decks":[[[11,0,400,0,0],[5,600,0,0,0],[8,600,400,0,0],[7,600,0,150,0]],[[2,0,0,0,0],[12,0,300,0,0]]]}]}
]}
]''')


def encode(data):
    return (json.dumps(data, separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")


def supplemental_record(data):
    """Serialize the two added controls in the supplied schema's field order."""
    fields = ("name", "robots", "slotCount", "stops", "recalls", "labels", "orders", "pallets", "arm",
              "events", "jobs", "tracks", "decks", "requests", "problems", "report")
    report = ("orders", "endS", "events", "jobs", "busyS", "peakStored", "peakInbound", "directSupply",
              "handoffs", "extraS", "reroutes", "moves", "recalls", "problems", "arms")
    result = process(data)
    ordered = []
    for case in result["cases"]:
        if set(case) != set(fields) or set(case["report"]) != set(report):
            raise ValueError("Unexpected supplemental case or report fields")
        row = {key: case[key] for key in fields}
        row["report"] = {key: case["report"][key] for key in report}
        ordered.append(row)
    return dict(schema=result["schema"], cases=ordered)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", type=Path)
    cli.add_argument("--output", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args(argv)
    if args.input or args.output:
        if not args.input or not args.output or args.write:
            cli.error("Supply --input and --output together without --write.")
        args.output.write_bytes(encode(process(json.loads(args.input.read_text(encoding="utf-8-sig")))))
        return
    samples = list(zip(FIXTURES, inputs(), strict=True))
    for name in ("two_arm_gaps.json", "scene_film.json"):
        path = FIXTURES[0].with_name(name)
        stored = json.loads(path.read_bytes())
        source = [{key: c[key] for key in INPUTS} for c in stored["cases"]]
        samples.append((path, dict(schema=stored["schema"], cases=source)))
    for path, data in samples:
        records = process(data) if path in FIXTURES else supplemental_record(data)
        raw = encode(records)
        if len(raw) > 128*1024:
            raise ValueError("Oversize fixture")
        if args.write:
            path.write_bytes(raw)
        elif raw != path.read_bytes():
            raise ValueError(f"Different results for {path.name}")
        print(path.name, len(records["cases"]), "warehouses,", sum(len(c["events"]) for c in records["cases"]),
              "events,", len(records.get("splits", ())), "splits")


if __name__ == "__main__":
    main()
