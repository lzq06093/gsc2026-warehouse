"""Independent synthetic warehouse recall reference with prescribed arm replies."""
import argparse
from collections import Counter, deque
from heapq import heapify, heappop, heappush
import json
from pathlib import Path

import reference_packing as geometry
import reference_traffic as traffic
import reference_warehouse as wh

FIXTURE = wh.FIXTURE.with_name("recall_flow_expected.json")
CLOCK = wh.CLOCK
PRIORITY = {"RobotFailure": 1, "RobotRecovery": 2, "BoxArrival": 3, "RecallRequest": 4, "OrderArrival": 5}
INPUTS = ("name", "robots", "slotCount", "stops", "recalls", "orders", "pallets", "arm")


def refit(boxes, placed, rest):
    stock, hulls, result, retry = [], [], [], []
    load = 0

    def retain(row):
        nonlocal load
        i, x, y, z, angle = row
        w, d, h, mass = boxes[i-1][:4]
        if angle:
            w, d = d, w
        candidate = (x, y, z, w, d, h)
        highest = max((b[2]+b[5] for b in stock if geometry.contact_area(candidate, b)), default=0)
        if z != highest or z+h > geometry.HEIGHT or load+mass > geometry.WEIGHT:
            return False
        poly, _, stable, _ = geometry.support(stock, hulls, candidate)
        if stable:
            stock.append(candidate)
            hulls.append(poly)
            load += mass
        return stable

    for row in placed:
        if not retain(row):
            raise ValueError("Invalid prefix")
    for row in rest:
        (result if retain(row) else retry).append(row)
    for i, *_ in retry:
        w, d, h, mass = boxes[i-1][:4]
        for x, y, z, _, _, _, angle in geometry.candidates(stock, (w, d, h), (0, 90), load, mass):
            row = [i, x, y, z, angle]
            if retain(row):
                result.append(row)
                break
        else:
            return None
    return result


def events_text(events):
    return ["|".join(map(str, [*row[:-1], "" if row[-1] == "done" else row[-1]])) for row in events]


def simulate(data):
    case = {k: data[k] for k in INPUTS}
    if not case["recalls"]:
        old = dict(case, pallets=[dict(palletId=p["palletId"], boxes=[r[0] for r in p["boxes"]])
                                  for p in case["pallets"]])
        result = traffic.simulate(old)
        return dict(case, events=events_text(result["events"]), jobs=result["jobs"], tracks=result["tracks"],
                    decks=[], requests=[], report=result["report"])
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
    stand = arm = placing = None
    counts = dict(earlyRuns=0, finalRuns=0, failedRuns=0, armS=0, extraPallets=0, cancelledPallets=0,
                  cancelledLoads=0)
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
        if not loc:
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

    def handle():
        for b, request in requests.items():
            if b in processed or not pending(b) or b not in locations:
                continue
            p = next((p for p in active(who[b]) if b in members(p, plans[p])), None)
            if not p:
                returning.add(b)
            elif locations[b] == p or placing == b:
                if p in loading:
                    calendar[:] = [x for x in calendar if x[3:] != ("Load", p)]
                    heapify(calendar)
                    loading.remove(p)
                    counts["cancelledLoads"] += 1
            elif arm and arm[0] in ("early", "after") and arm[1] == p:
                continue
            else:
                n = stacked[p]+int(placing in members(p, plans[p]))
                prefix = plans[p][:n]
                rest = [a for a in plans[p][n:] if ids[who[b]][a[0]-1] != b]
                fitted = refit(spec[who[b]]["boxes"], prefix, rest)
                if fitted is None:
                    request[5] = True
                else:
                    change(p, "removed", prefix+fitted, stacked[p])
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
        while len(lanes) < 2:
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
            lanes[waiting.popleft()] = min({1, 2}-set(lanes.values()))

    def close(p):
        nonlocal arm, stand
        sealed.add(p)
        closed[owner(p)] = now
        stand = None
        arm = ("swap", p)
        push(now+CLOCK.swap, "NewPallet")
        push(now+CLOCK.convey, "Convey", p)

    def full(p):
        nonlocal stand
        del lanes[p]
        if wanted(p):
            stand = p
            return "done"
        close(p)
        return "closed"

    def start(p, want, early):
        nonlocal arm
        answer = next((a for a in case["arm"] if a["timeS"] == now and a["palletId"] == p
                       and a["want"] == want), None)
        if answer is None:
            raise ValueError(f"No reply at {now} for {p} {want}")
        next_rows = []
        if early:
            feasible = answer["ok"] and len(answer["decks"]) == 1
            if feasible:
                next_rows = refit(spec[owner(p)]["boxes"], answer["decks"][0], plans[p][stacked[p]:])
                spaces = wh.FEEDS[lanes[p]]
                feasible = next_rows is not None and (not next_rows or any(s not in reserved for s in spaces)
                           or members(p, next_rows)[0] in [reserved.get(s) for s in spaces])
            if not feasible:
                for b in want:
                    requests[b][5] = True
                return False
        arm = ("early" if early else "after", p, answer, next_rows)
        counts["earlyRuns" if early else "finalRuns"] += 1
        counts["armS"] += answer["takesS"]
        for b, elapsed in answer["back"]:
            push(now+elapsed, "Return", (p, b))
        push(now+answer["takesS"], "Recall", p)
        return True

    def decide_arm():
        nonlocal arm, placing
        while True:
            fill()
            if arm:
                return
            if stand:
                start(stand, wanted(stand), False)
                return
            p = next(iter(lanes), None)
            if p and stacked[p]:
                ids_now = [b for b in wanted(p) if not requests[b][5]]
                if ids_now and start(p, ids_now, True):
                    return
                if stacked[p] == len(plans[p]):
                    if full(p) == "closed":
                        change(p, "closed", plans[p], stacked[p])
                    continue
            else:
                for b in requests:
                    target = locations.get(b)
                    if pending(b) and target in outbound-loading:
                        outbound.remove(target)
                        arm = ("fetch", target)
                        push(now+CLOCK.convey, "Fetch", target)
                        return
            if p:
                b = members(p, plans[p])[stacked[p]]
                if locations[b] in wh.FEEDS[lanes[p]]:
                    arm = ("place", p)
                    placing = b
                    push(now+CLOCK.place, "Place", (p, b))
            return

    def finish_arm(p):
        nonlocal arm, stand
        mode, _, reply, next_rows = arm
        arm = stand = None
        if not reply["ok"]:
            human.add(p)
            counts["failedRuns"] += 1
            for b in members(p, plans[p]):
                if locations[b] == p:
                    locations[b] = "HOLD"
                    if pending(b):
                        finish(b, "HandedToHuman")
            arm = ("swap", p)
            push(now+CLOCK.swap, "NewPallet")
            return "handedToHuman"
        rebuilt = reply["decks"][0]
        change(p, mode, rebuilt+next_rows, len(rebuilt))
        if mode == "early":
            return "done" if next_rows else full(p)
        k = owner(p)
        for extra in reply["decks"][1:]:
            serial = max(int(x.rsplit("-P", 1)[1]) for x in plans if owner(x) == k)+1
            new = f"{k}-P{serial:02}"
            counts["extraPallets"] += 1
            change(new, "extra", extra, len(extra))
            for b in members(new, extra):
                locations[b] = new
            sealed.add(new)
            closed[k] = now
            push(now+CLOCK.convey, "Convey", new)
        if not rebuilt:
            cancel(p)
            return "empty"
        if wanted(p):
            stand = p
            return "done"
        close(p)
        return "closed"

    def transport():
        candidates = [("Return", b, None) for b in requests
                      if b in returning and pending(b) and b not in carried]
        for p, lane in lanes.items():
            future = plans[p][stacked[p]:]
            if arm and arm[:2] == ("early", p):
                future = arm[3]
            occupied = [reserved.get(s) for s in wh.FEEDS[lane]]
            space = occupied.count(None)
            for b in members(p, future[:6]):
                if b in occupied:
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
            elif kind == "Place":
                p, b = arg
                placing = arm = None
                del reserved[locations[b]]
                locations[b] = place = p
                stacked[p] += 1
                if stacked[p] == len(plans[p]):
                    outcome = full(p)
            elif kind == "NewPallet":
                arm = None
            elif kind == "Fetch":
                p, place = arg, "CELL"
                stand = p
                sealed.remove(p)
                arm = None
            elif kind == "Return":
                p, b = arg
                locations[b] = place = "RET"
                finish(b, "Completed")
            elif kind == "Recall":
                p = arg
                outcome = finish_arm(p)
            elif kind == "Convey":
                p, place = arg, "OUT"
                outbound.add(p)
            elif kind == "TruckReady":
                n = 0
                for k in priority:
                    group = active(k)
                    if not group or not outbound.issuperset(group) or any(wanted(pid) for pid in group):
                        continue
                    limit = CLOCK.window//CLOCK.load
                    if n and n+len(group)>limit:
                        break
                    for pid in group[:limit]:
                        n += 1
                        loading.add(pid)
                        push(now+n*CLOCK.load, "Load", pid)
                push(now+CLOCK.window, "Depart")
            elif kind == "Load":
                p, place = arg, "TRUCK"
                outbound.remove(p)
                loading.remove(p)
                loaded.add(p)
            elif kind == "Depart":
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
        decide_arm()
        transport()
    reports = []
    for k, group in ids.items():
        due = spec[k]["dueS"]
        reports.append(dict(orderId=k, state="Shipped" if k in shipped else "Empty", boxes=len(group),
                            held=sum(bool(reason[b]) for b in group), returned=sum(locations[b]=="RET" for b in group),
                            withHuman=sum(locations[b]=="HOLD" and not reason[b] for b in group),
                            shipped=sum(locations[b] in sent for b in group),
                            pallets=sum(owner(p)==k and p not in cancelled for p in plans), departures=departures[k],
                            releaseS=released[k], closedS=closed.get(k), shippedS=shipped.get(k), dueS=due,
                            lateS=max(0, shipped[k]-due) if k in shipped else None))
    report = dict(orders=reports, endS=now, events=len(events), jobs=len(jobs), peakStored=high_stock,
                  peakInbound=high_in, directSupply=sum(j[0]=="Supply" and j[8] in wh.PORTS for j in jobs),
                  handoffs={r: sum(v==r for v in reason.values()) for r in wh.REASONS})
    out = fleet.finish(case, dict(case, events=events_text(events), jobs=jobs, decks=history,
                                  requests=list(requests.values()), report=report))
    report["recalls"] = dict(accepted=len(requests), completed=sum(r[3]=="Completed" for r in requests.values()),
                             handedToHuman=sum(r[3]=="HandedToHuman" for r in requests.values()), **counts)
    return out


def process(data):
    if isinstance(data, list):
        return [process(c) for c in data]
    if "cases" in data or "refits" in data or "arms" in data:
        return dict(schema=data.get("schema", "warehouse-recalls/1"),
                    cases=[simulate(c) for c in data.get("cases", [])],
                    refits=[process(c) for c in data.get("refits", [])], arms=data.get("arms", []))
    if "rest" in data:
        return dict(data, result=refit(data["boxes"], data["placed"], data["rest"]))
    return simulate(data)


def case_inputs():
    # Synthetic case records from the review specification.
    return json.loads(r'''[
{"name":"small-206","robots":5,"slotCount":40,"stops":[[2,67,181],[5,98,11],[4,521,241],[2,623,167]],"recalls":[["X01-002",570],["X01-001",771],["X01-001",954]],"orders":[{"orderId":"X01","dueS":5400,"knownS":0,"boxes":[[300,200,200,5,540],[300,400,200,2,281]]}],"pallets":[{"palletId":"X01-P01","boxes":[[2,0,0,0,0],[1,300,0,0,0]]}],"arm":[{"timeS":831,"palletId":"X01-P01","want":["X01-001"],"ok":true,"takesS":18,"back":[["X01-001",18]],"decks":[[]]}]},
{"name":"small-3068","robots":3,"slotCount":320,"stops":[],"recalls":[["X01-001",183],["X01-002",428],["X02-001",556],["X01-004",568]],"orders":[{"orderId":"X01","dueS":1800,"knownS":0,"boxes":[[400,300,460,5,513],[600,400,250,5,397],[300,200,200,8,394],[400,400,460,8,465],[600,200,250,2,32],[600,400,460,8,3],[300,400,150,8,109]]},{"orderId":"X02","dueS":7200,"knownS":0,"boxes":[[300,300,250,5,221]]}],"pallets":[{"palletId":"X02-P01","boxes":[[1,0,0,0,0]]},{"palletId":"X01-P01","boxes":[[6,0,0,0,0],[4,0,400,0,0],[5,600,0,0,0],[7,400,400,0,0],[3,600,200,0,0]]}],"arm":[{"timeS":579,"palletId":"X01-P01","want":["X01-004"],"ok":true,"takesS":18,"back":[["X01-004",18]],"decks":[[[6,0,0,0,0],[5,600,0,0,0],[7,400,400,0,0]]]},{"timeS":705,"palletId":"X02-P01","want":["X02-001"],"ok":true,"takesS":18,"back":[["X02-001",18]],"decks":[[]]}]},
{"name":"small-475","robots":2,"slotCount":40,"stops":[],"recalls":[["X01-001",201]],"orders":[{"orderId":"X01","dueS":10800,"knownS":0,"boxes":[[600,300,150,5,151]]}],"pallets":[{"palletId":"X01-P01","boxes":[[1,0,0,0,0]]}],"arm":[{"timeS":211,"palletId":"X01-P01","want":["X01-001"],"ok":false,"takesS":18,"back":[],"decks":[]}]},
{"name":"small-1465","robots":5,"slotCount":60,"stops":[],"recalls":[["X01-003",773]],"orders":[{"orderId":"X01","dueS":9000,"knownS":0,"boxes":[[400,400,460,2,539],[300,300,460,8,714],[600,400,150,2,217]]}],"pallets":[{"palletId":"X01-P01","boxes":[[3,0,0,0,0],[1,0,400,0,0],[2,600,0,0,0]]}],"arm":[{"timeS":774,"palletId":"X01-P01","want":["X01-003"],"ok":false,"takesS":18,"back":[],"decks":[]},{"timeS":810,"palletId":"X01-P01","want":["X01-003"],"ok":true,"takesS":18,"back":[["X01-003",18]],"decks":[[[1,0,400,0,0],[2,600,0,0,0]]]}]},
{"name":"small-3029","robots":2,"slotCount":60,"stops":[[1,139,258],[1,635,240],[1,894,121]],"recalls":[["X01-001",260]],"orders":[{"orderId":"X01","dueS":5400,"knownS":260,"boxes":[[600,300,150,5,134],[600,200,150,2,589],[400,200,460,8,2]]}],"pallets":[{"palletId":"X01-P01","boxes":[[2,0,0,0,0],[3,0,200,0,0]]}],"arm":[]},
{"name":"small-734","robots":2,"slotCount":60,"stops":[[1,306,395],[1,1191,388]],"recalls":[["X02-004",178],["X02-007",285],["X02-001",571],["X02-002",689],["X01-004",734],["X01-002",1014],["X01-001",1182],["X01-005",1217],["X01-003",1929]],"orders":[{"orderId":"X01","dueS":10800,"knownS":0,"boxes":[[600,400,200,5,740],[300,400,150,2,101],[600,400,460,5,670],[400,300,250,5,344],[400,400,250,2,353]]},{"orderId":"X02","dueS":10800,"knownS":0,"boxes":[[600,300,150,21,873],[600,400,150,21,167],[600,400,200,5,573],[400,400,460,8,674],[400,300,150,5,260],[300,400,460,21,191],[300,300,250,8,789]]}],"pallets":[{"palletId":"X02-P01","boxes":[[3,0,0,0,0],[5,0,400,0,0]]},{"palletId":"X01-P01","boxes":[[3,0,0,0,0],[1,0,400,0,0],[5,600,0,0,0],[2,600,400,0,0]]}],"arm":[{"timeS":1074,"palletId":"X01-P01","want":["X01-002"],"ok":false,"takesS":18,"back":[],"decks":[]}]},
{"name":"small-1288","robots":3,"slotCount":320,"stops":[[2,85,34],[2,120,245],[3,207,192],[1,311,23],[3,704,296],[3,1398,315]],"recalls":[["X01-001",887],["X01-002",1198],["X01-007",1208],["X01-004",3403],["X01-005",3535],["X01-008",4597]],"orders":[{"orderId":"X01","dueS":5400,"knownS":0,"boxes":[[400,300,250,5,15],[400,400,250,2,224],[600,200,150,5,849],[600,200,150,5,26],[400,400,150,8,352],[300,400,200,5,485],[400,300,200,2,720],[600,200,200,5,349]]}],"pallets":[{"palletId":"X01-P01","boxes":[[2,0,0,0,0],[5,0,400,0,0],[1,400,0,0,0],[6,400,300,0,0],[7,800,0,0,0],[8,0,0,250,0],[3,0,200,250,0],[4,0,200,400,0]]}],"arm":[{"timeS":1035,"palletId":"X01-P01","want":["X01-001"],"ok":true,"takesS":156,"back":[["X01-001",72]],"decks":[[[2,0,0,0,0],[5,0,400,0,0],[6,400,300,0,0],[7,800,0,0,0]],[[8,0,0,0,0],[3,0,200,0,0],[4,0,400,0,0]]]},{"timeS":1311,"palletId":"X01-P01","want":["X01-002","X01-007"],"ok":true,"takesS":36,"back":[["X01-002",18],["X01-007",36]],"decks":[[[5,0,400,0,0],[6,400,300,0,0]]]}]},
{"name":"small-4107","robots":5,"slotCount":40,"stops":[],"recalls":[["X01-001",123],["X02-001",1003],["X02-004",1071],["X02-010",1311]],"orders":[{"orderId":"X01","dueS":3600,"knownS":0,"boxes":[[400,300,150,8,101]]},{"orderId":"X02","dueS":1800,"knownS":0,"boxes":[[300,300,250,8,642],[400,300,460,21,665],[600,400,150,2,274],[300,300,460,2,187],[300,400,200,5,206],[600,400,150,2,360],[400,400,460,8,114],[400,200,250,2,309],[400,400,200,2,693],[300,400,250,2,649]]}],"pallets":[{"palletId":"X01-P01","boxes":[[1,0,0,0,0]]},{"palletId":"X02-P01","boxes":[[3,0,0,0,0],[6,0,400,0,0],[7,600,0,0,0]]},{"palletId":"X02-P02","boxes":[[9,0,0,0,0],[10,0,400,0,0],[5,400,0,0,0]]},{"palletId":"X02-P03","boxes":[[4,0,0,0,0],[1,0,300,0,0],[8,300,0,0,0]]}],"arm":[{"timeS":1070,"palletId":"X02-P03","want":["X02-001"],"ok":true,"takesS":18,"back":[["X02-001",18]],"decks":[[[4,0,0,0,0],[8,300,0,0,0]]]},{"timeS":1088,"palletId":"X02-P03","want":["X02-004"],"ok":true,"takesS":18,"back":[["X02-004",18]],"decks":[[[8,300,0,0,0]]]},{"timeS":1371,"palletId":"X02-P02","want":["X02-010"],"ok":true,"takesS":18,"back":[["X02-010",18]],"decks":[[[9,0,0,0,0],[5,400,0,0,0]]]}]},
{"name":"dense-5066","robots":4,"slotCount":320,"stops":[],"recalls":[["D01-007",375],["D01-005",421],["D01-001",468],["D01-006",492]],"orders":[{"orderId":"D01","dueS":5400,"knownS":0,"boxes":[[300,400,200,5,147],[600,400,200,5,99],[600,200,150,8,190],[600,400,200,2,103],[300,400,200,8,120],[600,200,150,5,178],[600,400,300,5,80],[600,400,300,8,163],[600,400,200,5,139],[600,400,200,8,51]]}],"pallets":[{"palletId":"D01-P01","boxes":[[7,0,0,0,0],[8,0,400,0,0],[2,600,0,0,0],[4,600,400,0,0],[9,600,0,200,0],[10,600,400,200,0],[1,0,0,300,0],[5,300,0,300,0],[3,0,400,300,0],[6,0,600,300,0]]}],"arm":[{"timeS":383,"palletId":"D01-P01","want":["D01-007"],"ok":true,"takesS":90,"back":[["D01-007",54]],"decks":[[[8,0,400,0,0],[2,600,0,0,0],[4,600,400,0,0],[9,600,0,200,0],[10,600,400,200,0],[3,0,400,300,0],[1,0,0,0,0],[5,300,0,0,0]]]},{"timeS":473,"palletId":"D01-P01","want":["D01-005","D01-001"],"ok":true,"takesS":36,"back":[["D01-005",18],["D01-001",36]],"decks":[[[8,0,400,0,0],[2,600,0,0,0],[4,600,400,0,0],[9,600,0,200,0],[10,600,400,200,0],[3,0,400,300,0]]]}]},
{"name":"jam-298","robots":4,"slotCount":40,"stops":[[1,705,696]],"recalls":[["J01-002",879],["J01-006",971],["J01-001",973]],"orders":[{"orderId":"J01","dueS":5400,"knownS":0,"boxes":[[400,400,250,8,18],[600,300,200,8,70],[600,200,200,5,782],[600,300,200,5,684],[400,400,250,5,3],[400,400,250,8,12],[400,400,250,8,21],[600,300,200,8,614],[600,200,200,2,67],[400,400,250,5,199],[600,200,200,2,17],[400,400,250,5,1]]}],"pallets":[{"palletId":"J01-P01","boxes":[[2,0,0,0,0],[4,0,300,0,0],[8,600,0,0,0],[1,600,300,0,0],[5,0,0,200,0],[6,600,300,250,0],[7,0,0,450,0],[10,600,300,500,0],[12,0,0,700,0],[3,0,600,0,0],[9,0,400,200,0],[11,400,0,200,0]]}],"arm":[{"timeS":879,"palletId":"J01-P01","want":["J01-002"],"ok":true,"takesS":18,"back":[["J01-002",18]],"decks":[[]]}]},
{"name":"dense-1021","robots":4,"slotCount":320,"stops":[],"recalls":[["D01-001",300],["D01-017",391],["D01-016",495]],"orders":[{"orderId":"D01","dueS":5400,"knownS":0,"boxes":[[600,300,300,8,2],[400,400,300,8,121],[600,300,300,5,25],[400,400,300,5,96],[400,200,150,5,115],[400,200,150,2,5],[400,400,300,5,138],[400,300,200,2,13],[400,300,200,5,71],[600,300,300,2,42],[400,400,150,8,128],[400,200,150,2,119],[400,200,150,8,24],[400,300,200,5,148],[400,400,150,5,172],[300,400,200,2,18],[600,300,300,5,52],[300,400,200,8,131]]}],"pallets":[{"palletId":"D01-P01","boxes":[[1,0,0,0,0],[3,0,300,0,0],[10,600,0,0,0],[17,600,300,0,0],[2,0,0,300,0],[4,400,0,300,0],[7,800,0,300,0],[11,0,0,600,0],[15,400,0,600,0],[8,800,0,600,0],[9,0,0,750,0],[14,400,0,750,0],[16,800,0,800,90],[18,0,0,950,90],[5,0,600,0,0],[6,400,600,0,0],[12,800,600,0,0],[13,0,600,150,0]]}],"arm":[{"timeS":304,"palletId":"D01-P01","want":["D01-001"],"ok":true,"takesS":54,"back":[["D01-001",36]],"decks":[[[3,0,300,0,0],[10,600,0,0,0],[17,600,300,0,0],[2,600,0,300,0]]]},{"timeS":391,"palletId":"D01-P01","want":["D01-017"],"ok":true,"takesS":54,"back":[["D01-017",36]],"decks":[[[3,0,300,0,0],[10,600,0,0,0],[5,0,600,0,0],[2,600,300,0,0]]]},{"timeS":680,"palletId":"D01-P01","want":["D01-017"],"ok":true,"takesS":126,"back":[["D01-017",72]],"decks":[[[3,0,300,0,0],[10,600,0,0,0],[5,0,600,0,0],[6,400,600,0,0],[12,800,600,0,0],[13,0,600,150,0],[4,0,300,300,0],[7,0,300,600,0],[8,0,0,0,0],[9,0,0,200,0],[14,0,0,400,0],[18,0,0,600,90],[2,0,300,900,0],[11,0,300,1200,0],[15,0,300,1350,0]]]}]},
{"name":"small-1285","robots":4,"slotCount":320,"stops":[],"recalls":[["X01-001",237],["X01-006",888],["X01-004",923],["X02-002",984],["X01-007",1131]],"orders":[{"orderId":"X01","dueS":3600,"knownS":0,"boxes":[[600,400,200,2,218],[400,300,200,8,232],[600,200,250,5,860],[400,400,150,2,407],[600,400,460,8,678],[600,300,200,5,590],[300,400,250,2,801]]},{"orderId":"X02","dueS":7200,"knownS":0,"boxes":[[300,200,460,5,807],[400,400,250,8,831],[300,300,200,2,791]]}],"pallets":[{"palletId":"X02-P01","boxes":[[2,0,0,0,0],[3,0,400,0,0],[1,400,0,0,0]]},{"palletId":"X01-P01","boxes":[[5,0,0,0,0],[6,0,400,0,0],[4,600,0,0,0],[3,600,400,0,0],[7,600,0,150,0],[2,0,400,200,0]]}],"arm":[{"timeS":1124,"palletId":"X02-P01","want":["X02-002"],"ok":true,"takesS":18,"back":[["X02-002",18]],"decks":[[[3,0,400,0,0],[1,400,0,0,0]]]},{"timeS":1232,"palletId":"X01-P01","want":["X01-007"],"ok":true,"takesS":18,"back":[["X01-007",18]],"decks":[[[5,0,0,0,0],[3,600,400,0,0],[2,0,400,0,0]]]}]},
{"name":"renumber_queue","robots":3,"slotCount":320,"stops":[],"recalls":[["H01-011",135],["H01-007",437],["H01-001",437]],"orders":[{"orderId":"H01","dueS":5400,"knownS":0,"boxes":[[400,300,200,5,5],[400,300,200,5,13],[400,300,200,5,21],[400,300,200,5,29],[400,300,200,5,37],[400,300,200,5,45],[400,300,200,5,53],[400,300,200,5,61],[400,300,200,5,69],[400,300,200,5,77],[400,300,200,5,85]]}],"pallets":[{"palletId":"H01-P01","boxes":[[1,0,0,0,0],[2,0,300,0,0],[3,400,0,0,0],[4,400,300,0,0],[5,800,0,0,0]]},{"palletId":"H01-P02","boxes":[[6,0,0,0,0],[7,0,300,0,0],[8,400,0,0,0],[9,400,300,0,0],[10,800,0,0,0]]},{"palletId":"H01-P03","boxes":[[11,0,0,0,0]]}],"arm":[{"timeS":497,"palletId":"H01-P02","want":["H01-007"],"ok":true,"takesS":48,"back":[["H01-007",18]],"decks":[[[6,0,0,0,0],[8,400,0,0,0]],[[9,0,0,0,0],[10,0,300,0,0]]]},{"timeS":635,"palletId":"H01-P01","want":["H01-001"],"ok":true,"takesS":48,"back":[["H01-001",18]],"decks":[[[2,0,300,0,0],[3,400,0,0,0]],[[4,0,0,0,0],[5,0,300,0,0]]]}]},
{"name":"parked","robots":4,"slotCount":320,"stops":[[3,31,280],[2,104,302],[1,127,130]],"recalls":[],"orders":[{"orderId":"H01","dueS":5400,"knownS":0,"boxes":[[400,300,200,5,5],[400,300,200,21,17],[400,300,200,21,29],[400,300,200,21,41],[400,300,200,21,53],[400,300,200,21,65]]}],"pallets":[{"palletId":"H01-P01","boxes":[[1,0,0,0,0]]}],"arm":[]},
{"name":"small-5160","robots":3,"slotCount":40,"stops":[],"recalls":[["X01-004",99],["X02-001",310],["X01-008",703],["X01-001",1518],["X01-001",2013],["X02-005",2984]],"orders":[{"orderId":"X01","dueS":3600,"knownS":0,"boxes":[[600,300,200,5,886],[600,300,250,2,745],[300,400,460,2,269],[400,300,460,5,654],[400,300,150,2,121],[400,300,200,21,597],[400,300,200,5,318],[300,200,250,2,680],[600,300,250,2,234],[300,300,150,8,335]]},{"orderId":"X02","dueS":5400,"knownS":0,"boxes":[[300,400,250,8,333],[400,200,460,5,698],[600,300,200,2,780],[400,300,200,5,823],[400,300,150,5,443]]}],"pallets":[{"palletId":"X02-P01","boxes":[[3,0,0,0,0],[4,0,300,0,0],[5,600,0,0,0],[2,0,600,0,0]]},{"palletId":"X01-P01","boxes":[[2,0,0,0,0],[9,0,300,0,0],[1,600,0,0,0],[3,600,300,0,0],[7,900,300,0,90],[5,600,0,200,0],[10,900,300,200,0]]}],"arm":[]},
{"name":"small-3615","robots":3,"slotCount":40,"stops":[],"recalls":[["X01-004",1256]],"orders":[{"orderId":"X01","dueS":5400,"knownS":0,"boxes":[[400,300,200,5,815],[400,300,460,8,857],[600,300,250,5,66],[400,200,200,2,880],[600,200,150,2,289],[400,300,150,2,836]]}],"pallets":[{"palletId":"X01-P01","boxes":[[3,0,0,0,0],[2,0,300,0,0],[1,600,0,0,0],[5,0,600,0,0],[6,400,300,0,0],[4,1000,0,0,90]]}],"arm":[{"timeS":1316,"palletId":"X01-P01","want":["X01-004"],"ok":false,"takesS":18,"back":[],"decks":[]}]},
{"name":"small-1944","robots":3,"slotCount":40,"stops":[[3,528,198],[2,677,186],[3,968,181],[2,1343,8]],"recalls":[["X01-008",4],["X01-003",71],["X01-004",294],["X01-001",394],["X01-001",494],["X01-006",667],["X01-002",741],["X01-005",818]],"orders":[{"orderId":"X01","dueS":5400,"knownS":0,"boxes":[[400,400,200,2,102],[600,400,200,2,372],[600,300,200,8,806],[400,400,250,5,400],[600,400,150,5,303],[300,200,200,8,313],[400,200,460,8,394],[600,200,200,8,226]]}],"pallets":[{"palletId":"X01-P01","boxes":[[2,0,0,0,0],[5,0,400,0,0],[7,600,0,0,0],[6,600,200,0,0]]}],"arm":[{"timeS":727,"palletId":"X01-P01","want":["X01-006"],"ok":false,"takesS":18,"back":[],"decks":[]}]},
{"name":"dense-906","robots":3,"slotCount":320,"stops":[],"recalls":[["D01-001",327],["D01-006",372],["D01-004",382]],"orders":[{"orderId":"D01","dueS":5400,"knownS":0,"boxes":[[600,300,250,5,41],[600,300,150,8,10],[600,300,250,5,119],[400,400,300,5,180],[400,300,300,2,137],[600,300,150,2,164],[400,400,300,8,151],[600,300,150,2,13],[600,300,150,8,191],[400,400,300,5,76]]}],"pallets":[{"palletId":"D01-P01","boxes":[[1,0,0,0,0],[3,0,300,0,0],[2,600,0,0,0],[6,600,300,0,0],[8,600,0,150,0],[9,600,300,150,0],[4,0,0,250,0],[7,600,0,300,0],[10,0,0,550,0],[5,600,0,600,0]]}],"arm":[{"timeS":336,"palletId":"D01-P01","want":["D01-001"],"ok":true,"takesS":18,"back":[["D01-001",18]],"decks":[[[3,0,300,0,0],[2,600,0,0,0],[6,600,300,0,0],[8,600,0,150,0],[9,600,300,150,0]]]},{"timeS":372,"palletId":"D01-P01","want":["D01-006"],"ok":true,"takesS":90,"back":[["D01-006",54]],"decks":[[[1,0,0,0,0],[3,0,300,0,0],[2,600,0,0,0],[8,600,0,150,0],[4,0,0,250,0],[9,600,300,0,0],[7,0,0,550,0]]]},{"timeS":462,"palletId":"D01-P01","want":["D01-004"],"ok":true,"takesS":54,"back":[["D01-004",36]],"decks":[[[1,0,0,0,0],[3,0,300,0,0],[2,600,0,0,0],[8,600,0,150,0],[9,600,300,0,0],[7,0,0,250,0]]]},{"timeS":552,"palletId":"D01-P01","want":["D01-001"],"ok":true,"takesS":120,"back":[["D01-001",54]],"decks":[[[3,0,300,0,0],[2,600,0,0,0],[8,600,0,150,0],[9,600,300,0,0],[5,600,300,150,0]],[[7,0,0,0,0],[10,0,400,0,0]]]}]},
{"name":"small-3061","robots":4,"slotCount":60,"stops":[[3,346,252],[2,403,298],[4,432,237],[4,1087,38],[2,1094,347],[2,1950,140]],"recalls":[["X01-009",1013],["X01-002",1097]],"orders":[{"orderId":"X01","dueS":9000,"knownS":0,"boxes":[[600,300,250,5,41],[400,300,200,5,523],[300,200,200,8,627],[400,400,200,5,593],[600,300,200,2,455],[300,400,150,8,74],[300,200,250,21,134],[300,200,250,5,468],[400,400,460,8,343],[400,300,150,2,864]]}],"pallets":[{"palletId":"X01-P01","boxes":[[1,0,0,0,0],[5,0,300,0,0],[9,600,0,0,0]]},{"palletId":"X01-P02","boxes":[[4,0,0,0,0],[2,0,400,0,0],[6,400,0,0,0]]},{"palletId":"X01-P03","boxes":[[10,0,0,0,0],[8,0,300,0,0],[3,400,0,0,0]]}],"arm":[{"timeS":1134,"palletId":"X01-P01","want":["X01-009"],"ok":true,"takesS":18,"back":[["X01-009",18]],"decks":[[[1,0,0,0,0],[5,0,300,0,0]]]},{"timeS":1242,"palletId":"X01-P02","want":["X01-002"],"ok":true,"takesS":18,"back":[["X01-002",18]],"decks":[[[4,0,0,0,0],[6,400,0,0,0]]]}]},
{"name":"small-1415","robots":5,"slotCount":60,"stops":[],"recalls":[["X01-002",676],["X01-001",1007],["X01-007",1007],["X01-006",1038],["X01-004",1047]],"orders":[{"orderId":"X01","dueS":5400,"knownS":0,"boxes":[[400,200,200,8,801],[400,200,200,2,595],[600,400,200,2,110],[400,200,200,8,232],[400,400,460,2,743],[300,200,460,5,406],[400,200,460,5,291],[600,200,250,2,203],[300,400,250,2,544]]},{"orderId":"X02","dueS":9000,"knownS":0,"boxes":[[400,200,460,2,497],[300,200,460,5,258],[300,300,250,21,687]]}],"pallets":[{"palletId":"X02-P01","boxes":[[1,0,0,0,0],[2,0,200,0,0]]},{"palletId":"X01-P01","boxes":[[3,0,0,0,0],[5,0,400,0,0],[8,600,0,0,0],[9,400,400,0,0],[7,600,200,0,0],[1,700,400,0,0]]},{"palletId":"X01-P02","boxes":[[4,0,0,0,0],[6,0,200,0,0]]}],"arm":[{"timeS":1107,"palletId":"X01-P01","want":["X01-001","X01-007"],"ok":true,"takesS":36,"back":[["X01-001",18],["X01-007",36]],"decks":[[[3,0,0,0,0],[5,0,400,0,0],[8,600,0,0,0],[9,400,400,0,0]]]},{"timeS":1233,"palletId":"X01-P02","want":["X01-006","X01-004"],"ok":false,"takesS":36,"back":[["X01-006",18]],"decks":[]}]},
{"name":"small-5197","robots":3,"slotCount":320,"stops":[[1,235,281],[2,581,90],[1,607,110],[3,660,391],[2,881,103],[2,1474,296],[3,1639,185],[3,2497,283]],"recalls":[["X01-002",550],["X01-005",1094],["X01-001",1164]],"orders":[{"orderId":"X01","dueS":7200,"knownS":0,"boxes":[[600,200,250,8,31],[400,200,250,8,531],[400,400,250,8,565],[600,300,460,5,666],[600,200,250,5,785],[300,300,150,2,679],[400,400,460,5,289]]},{"orderId":"X02","dueS":3600,"knownS":0,"boxes":[[400,200,200,5,782],[600,400,460,8,581],[300,300,150,5,628],[400,200,150,5,359],[300,300,460,8,770],[600,400,200,5,895]]}],"pallets":[{"palletId":"X01-P01","boxes":[[4,0,0,0,0],[7,0,300,0,0],[3,600,0,0,0]]},{"palletId":"X01-P02","boxes":[[1,0,0,0,0],[5,0,200,0,0],[6,0,400,0,0]]},{"palletId":"X02-P01","boxes":[[2,0,0,0,0],[6,0,400,0,0],[5,600,0,0,0],[3,600,300,0,0],[1,900,0,0,90],[4,600,600,0,0]]}],"arm":[{"timeS":1280,"palletId":"X01-P02","want":["X01-005","X01-001"],"ok":true,"takesS":36,"back":[["X01-005",18],["X01-001",36]],"decks":[[[6,0,400,0,0]]]}]}
]''')


def refit_inputs():
    # Synthetic refit records from the review specification.
    return json.loads(r'''[
{"name":"overhang","boxes":[[400,400,400,5],[500,400,200,5],[100,400,150,5]],"placed":[[1,0,0,0,0],[2,0,0,400,0]],"rest":[[3,400,0,0,0]]},
{"name":"kept","boxes":[[400,400,200,5],[400,400,200,5],[400,400,200,5]],"placed":[[1,0,0,0,0]],"rest":[[2,0,0,200,0],[3,400,0,0,0]]},
{"name":"gap","boxes":[[400,400,200,5],[400,400,200,5],[400,400,200,5],[600,400,300,5]],"placed":[[1,0,0,0,0]],"rest":[[3,400,0,200,0],[4,600,400,0,0]]},
{"name":"full","boxes":[[1200,800,1400,5],[400,400,200,5]],"placed":[[1,0,0,0,0]],"rest":[[2,0,0,1400,0]]},
{"name":"heavy","boxes":[[1200,800,200,998],[400,400,200,5]],"placed":[[1,0,0,0,0]],"rest":[[2,0,0,200,0]]},
{"name":"case01","boxes":[[300,400,200,8],[600,300,250,2],[300,400,200,2],[600,300,250,2],[300,400,200,2],[600,300,250,5],[300,400,200,5],[600,300,250,5],[600,300,250,2],[300,400,200,8],[300,400,200,8],[400,400,150,8],[400,400,150,8],[400,400,150,2],[400,400,150,2],[300,400,200,5]],"placed":[[4,0,300,0,0],[6,600,0,0,0],[8,600,300,0,0],[12,600,0,250,0],[13,600,0,400,0],[14,600,0,550,0]],"rest":[[15,600,0,700,0],[1,0,300,250,90],[3,0,300,450,90],[7,0,300,650,90],[11,0,300,850,90],[16,600,0,850,0],[5,0,0,250,90],[10,0,0,450,90]]},
{"name":"case02","boxes":[[600,200,250,5],[300,200,250,5],[600,200,250,8],[600,400,200,5],[600,200,150,5],[600,200,250,2],[600,400,200,2],[600,400,200,2],[600,400,200,8],[600,200,150,5],[600,400,200,2],[600,200,250,2],[600,200,150,5],[600,200,150,5],[600,200,250,8],[600,200,250,5],[600,200,250,8],[600,400,200,5],[300,200,250,5],[300,200,250,2],[600,400,200,5],[600,400,200,2],[600,200,250,5]],"placed":[[7,0,400,0,0],[8,600,0,0,0],[9,600,400,0,0],[18,0,400,200,0],[21,600,0,200,0],[22,600,400,200,0],[11,0,0,0,0],[6,0,400,400,0],[12,0,600,400,0]],"rest":[[15,600,0,400,0],[16,600,200,400,0],[17,600,400,400,0],[23,600,600,400,0],[13,0,400,650,0],[14,0,600,650,0],[2,600,0,650,0],[19,600,200,650,0],[20,900,0,650,0],[3,0,200,200,0],[5,0,0,450,0],[10,0,200,450,0]]},
{"name":"case03","boxes":[[400,200,300,8],[300,400,200,2],[400,200,150,8],[400,200,300,8],[400,200,150,5],[600,400,200,2],[300,400,200,5],[400,200,300,8],[300,400,200,2],[400,200,150,2],[300,400,200,5],[300,400,200,2],[400,200,150,2],[600,400,200,2],[300,400,200,8],[400,200,150,5],[400,200,300,2],[600,400,200,5],[600,400,200,5],[400,200,150,2],[300,400,200,2],[400,200,150,5]],"placed":[[6,0,0,0,0],[18,600,0,0,0],[19,600,400,0,0],[2,0,0,200,0],[11,600,0,200,0],[9,0,400,0,0],[15,900,0,200,0],[21,600,400,200,0],[1,900,400,200,90]],"rest":[[16,800,0,400,0],[22,800,200,400,0],[4,300,0,200,90],[3,0,0,400,90],[10,600,0,400,90],[17,300,400,0,90],[13,300,400,300,90],[20,0,400,350,90],[8,600,400,400,90]]},
{"name":"case04","boxes":[[600,300,250,2],[300,400,150,2],[400,300,250,8],[400,300,250,8],[400,300,250,5],[600,300,250,5],[300,400,150,5],[600,300,250,8],[400,300,250,2],[400,300,250,2],[400,300,250,8],[400,300,250,8],[300,400,150,2],[600,300,250,8],[600,300,250,5],[400,300,250,2],[600,300,250,2],[300,400,150,2],[300,400,150,5],[300,400,150,5],[600,300,250,5]],"placed":[[6,0,300,0,0],[8,600,0,0,0],[14,600,300,0,0],[17,0,300,250,0],[21,600,0,250,0],[3,600,300,250,0]],"rest":[[5,0,300,500,0],[10,400,300,500,0],[11,800,0,500,0],[16,0,300,750,0],[4,0,0,250,0],[9,0,0,500,0],[12,0,0,750,0],[2,400,300,750,90],[7,800,0,750,90],[13,400,300,900,90],[18,800,0,900,90],[19,0,0,1000,0],[20,400,300,1050,90]]},
{"name":"case05","boxes":[[600,400,250,2],[600,400,250,8],[400,400,150,2],[400,300,200,5],[400,300,200,5],[400,400,150,2],[300,400,150,2],[400,400,150,5],[600,400,250,8],[300,400,150,8],[600,400,200,2],[600,400,200,5],[400,300,200,5],[300,400,150,5],[400,300,200,2],[600,400,250,8],[600,400,250,8],[600,400,250,5],[400,300,200,5],[400,400,150,2],[300,400,150,2],[600,400,250,2],[300,400,150,5]],"placed":[[1,0,0,0,0],[2,0,400,0,0],[9,600,0,0,0],[16,600,400,0,0],[17,0,0,250,0],[18,0,400,250,0],[11,600,400,250,0],[12,600,400,450,0],[3,0,0,500,0],[6,0,400,500,0],[8,600,0,250,0],[4,0,0,650,0],[5,0,300,650,0],[7,0,0,850,0],[23,0,0,1000,0]],"rest":[[20,600,0,400,0],[13,600,0,550,0],[19,600,0,750,0],[10,600,400,850,90],[14,600,0,950,90],[21,600,400,1000,90]]}
]''')


def arm_inputs():
    # Synthetic arm records from the review specification.
    return json.loads(r'''[
{"name":"one","boxes":[[510,350,250,2],[510,350,250,2],[510,350,250,2],[510,350,250,2],[480,250,170,2.5],[510,350,250,2],[480,250,170,2.5],[510,350,250,2],[480,250,170,2.5],[480,250,170,2.5]],"placed":[[1,0,0,0,0],[2,0,350,0,0],[3,510,0,0,0],[4,510,350,0,0],[6,0,0,250,0],[8,0,350,250,0],[5,510,0,250,0],[7,510,250,250,0],[9,510,500,250,0],[10,510,0,420,0]],"want":[4],"ok":true,"takesS":126,"back":[[4,72]],"decks":[[[1,0,0,0,0],[2,0,350,0,0],[3,510,0,0,0],[6,0,0,250,0],[8,0,350,250,0],[5,510,0,250,0],[10,540,350,0,0],[7,510,350,170,0],[9,510,350,340,0]]]},
{"name":"several","boxes":[[580,250,240,1],[500,330,260,3],[500,330,260,3],[500,330,260,3],[270,230,150,1],[400,380,300,6],[500,330,260,3],[530,150,240,1],[580,250,240,1]],"placed":[[2,0,0,0,0],[3,0,330,0,0],[4,500,0,0,0],[7,500,330,0,0],[6,0,0,260,0],[1,0,380,260,0],[9,400,0,260,0],[8,1000,0,0,90],[5,580,250,260,0]],"want":[2,4,5],"ok":true,"takesS":126,"back":[[5,18],[4,54],[2,90]],"decks":[[[3,0,330,0,0],[7,500,330,0,0],[1,0,380,260,0],[8,1000,0,0,90],[6,580,260,260,90],[9,0,0,0,0]]]},
{"name":"two","boxes":[[330,290,250,7.5],[470,300,280,1],[470,300,280,1],[330,290,250,7.5],[330,290,250,7.5],[470,300,280,1],[470,300,280,1]],"placed":[[2,0,0,0,0],[3,0,300,0,0],[6,470,0,0,0],[7,470,300,0,0],[1,0,0,280,0],[4,0,290,280,0],[5,330,0,280,0]],"want":[2,7],"ok":true,"takesS":144,"back":[[7,18],[2,90]],"decks":[[[3,0,300,0,0],[6,470,0,0,0],[1,0,0,0,0],[4,470,300,0,0],[5,800,300,0,0]]]}
]''')


def inputs():
    return dict(cases=case_inputs(), refits=refit_inputs(), arms=arm_inputs())


def expected_bytes():
    result = process(inputs())
    return (json.dumps(result, separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", type=Path)
    cli.add_argument("--output", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args(argv)
    if args.input or args.output:
        if not args.input or not args.output or args.write:
            cli.error("Supply --input and --output together without --write.")
        data = process(json.loads(args.input.read_text(encoding="utf-8-sig")))
        args.output.write_text(json.dumps(data, allow_nan=False, separators=(",", ":"))+"\n",
                               encoding="utf-8", newline="\n")
        return
    buf = expected_bytes()
    if args.write:
        FIXTURE.write_bytes(buf)
    elif buf != FIXTURE.read_bytes():
        raise ValueError("Recall flow fixture differs.")
    result = json.loads(buf)
    print("Reproduced", len(result["cases"]), "warehouses,", sum(len(c["events"]) for c in result["cases"]),
          "events and", len(result["refits"]), "refits. Arm controls retained for MATLAB.")


if __name__ == "__main__":
    main()
