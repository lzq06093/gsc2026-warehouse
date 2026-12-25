"""Offline event oracle. All boxes in the built-in examples are synthetic."""
from __future__ import annotations

import argparse
from collections import Counter, deque
from functools import lru_cache
from heapq import heappop, heappush
import json
import math
from pathlib import Path
from types import SimpleNamespace

import reference_move as motion
from reference_orders import seeded_order
import reference_packing as packing

FIXTURE = Path(__file__).resolve().parents[1]/"tests"/"fixtures"/"warehouse_expected.json"
CLOCK = SimpleNamespace(cell=1, pick=8, drop=8, place=18, swap=30, convey=60, load=60,
                        truck=1800, window=600, limit=86400, first_due=5400, arrival_gap=10)
REASONS = ("invalid", "size", "weight", "armLoad")
COLUMNS = (3, 4, 7, 8, 11, 12, 15, 16, 19, 20)
AISLES = {(c, r) for c in range(1, 23) for r in range(1, 15)
          if c not in COLUMNS or not 4 <= r <= 11}
PORTS = ("IN-1", "IN-2")
STOPS = {"IN-1": (6, 1), "IN-2": (14, 1), "HOLD": (21, 14), "RET": (2, 14)}
FEEDS = {lane: [f"F{lane}-{k}" for k in range(1, 7)] for lane in (1, 2)}
for lane, feed in FEEDS.items():
    for k, name in enumerate(feed, 1):
        STOPS[name] = (8*lane-4+k, 14)


@lru_cache(maxsize=None)
def distances(origin):
    if origin not in AISLES:
        raise ValueError("Blocked origin")
    queue = deque([origin])
    steps = {origin: 0}
    while queue:
        c, r = queue.popleft()
        for cell in ((c+1, r), (c-1, r), (c, r+1), (c, r-1)):
            if cell in AISLES and cell not in steps:
                queue.append(cell)
                steps[cell] = steps[c, r]+1
    return steps


RACKS = {}
for col in COLUMNS:
    for row in range(4, 12):
        for level in range(1, 5):
            name = f"S{col:02}-{row:02}-{level}"
            STOPS[name] = (col-1 if col % 2 else col+1, row)
            RACKS[name] = ((col+1)//4, 1300 if level == 1 else 450,
                           distances((11, 14))[STOPS[name]], (level-2) % 4)
BLOCKS = sorted(range(1, 6), key=lambda g: (min(r[2] for r in RACKS.values() if r[0] == g), g))
SLOTS = sorted(RACKS, key=lambda s: (*RACKS[s][2:], s))
NUMBER = {s: i for i, s in enumerate(RACKS, 1)}


def reason(row):
    x, y, z, mass = row[:4]
    if not all(type(u) in (int, float) and math.isfinite(u) and u > 0 for u in row[:4]):
        return "invalid"
    if max(x, y) > 800 or min(x, y) > 580 or z > 1300:
        return "size"
    if mass > 250:
        return "weight"
    return "armLoad" if motion.margin(mass, z) < -1e-6 else ""


def decks(key, boxes, given):
    good = [i for i, item in enumerate(boxes, 1) if not reason(item)]
    if given is not None:
        plans = sorted((d for d in given if d["palletId"].rsplit("-P", 1)[0] == key),
                       key=lambda d: d["palletId"])
        if sorted(i for d in plans for i in d["boxes"]) != good:
            raise ValueError("Given pallets must cover all accepted boxes exactly once.")
        return plans
    if not good:
        return []
    values = tuple(tuple(item[:4]) for item in boxes)
    order = sorted(good, key=lambda i: (-values[i-1][0]*values[i-1][1], -values[i-1][2], f"{i:03}"))
    plan, _ = packing.place_order(values, tuple(order))
    return [dict(palletId=f"{key}-P{j:02}", boxes=[int(s.rsplit("-", 1)[1]) for s in deck["boxIds"]])
            for j, deck in enumerate(plan["pallets"], 1)]


def simulate(data, *, fleet=None):
    orders, robots, capacity = data["orders"], data["robots"], data["slotCount"]
    if type(robots) is not int or not 1 <= robots <= 5 or type(capacity) is not int or not 0 <= capacity <= 320:
        raise ValueError("rap:WarehouseInput")
    spec = {o["orderId"]: o for o in orders}
    if not orders or len(spec) != len(orders):
        raise ValueError("rap:WarehouseInput")
    times = [t for o in orders for t in [o["knownS"], o["dueS"], *(b[4] for b in o["boxes"])]]
    if any(type(t) not in (int, float) or not math.isfinite(t) or t < 0 or int(t) != t for t in times):
        raise ValueError("rap:WarehouseInput")
    rank = sorted(spec, key=lambda o: (spec[o]["dueS"], o))
    ids = {k: [f"{k}-{i:03}" for i in range(1, len(o["boxes"])+1)] for k, o in spec.items()}
    owner = {b: k for k in ids for b in ids[k]}
    rows = {b: row for k, o in spec.items() for b, row in zip(ids[k], o["boxes"], strict=True)}
    why = {b: reason(r) for b, r in rows.items()}
    arrivals = sorted(rows, key=lambda b: rows[b][4])
    locations = {}
    idle = {i: (17+i, 1) for i in range(1, robots+1)}
    carried, reserved = {}, {}
    busy = [0]*robots
    runs, events, jobs, pallets = [], [], [], []
    arrival_ids = set()
    known, released, closed, shipped = set(), {}, {}, {}
    member, remaining, waiting = {}, {}, deque()
    lanes = {}
    outbound, truck = set(), []
    arm = False
    number = high_in = high_stock = 0
    slots = [s for s in SLOTS if NUMBER[s] <= capacity]

    def push(at, kind, item=""):
        nonlocal number
        number += 1
        priority = {"RobotFailure": 1, "RobotRecovery": 2, "BoxArrival": 3, "OrderArrival": 4}.get(kind, 0)
        heappush(runs, (at, priority, number, kind, item))

    def choose(b):
        group = {}
        for s in slots:
            block, height = RACKS[s][:2]
            if s not in reserved and rows[b][2] <= height:
                group.setdefault(block, s)
        if not group:
            return None
        occupied = {g: set() for g in BLOCKS}
        for s, other in reserved.items():
            if s in RACKS:
                occupied[RACKS[s][0]].add(owner[other])
        options = [g for g in BLOCKS if g in group]
        for g in options:
            if owner[b] in occupied[g]:
                return group[g]
        free = [g for g in options if not occupied[g]] or options
        earlier = sum(o in known and o not in released for o in rank[:rank.index(owner[b])])
        return group[free[min(earlier, len(free)-1)]]

    def dispatch():
        nonlocal arm
        while len(lanes) < len(FEEDS):
            if not waiting:
                k = next((o for o in rank if o in known and o not in released
                          and all(b in arrival_ids for b in ids[o])), None)
                if k is None:
                    break
                released[k] = now
                plans = decks(k, spec[k]["boxes"], data.get("pallets"))
                if len(plans) > CLOCK.window//CLOCK.load:
                    raise ValueError("rap:TruckCapacity")
                member[k] = []
                for deck in plans:
                    pid = deck["palletId"]
                    member[k].append(pid)
                    remaining[pid] = [ids[k][i-1] for i in deck["boxes"]]
                    waiting.append(pid)
                    pallets.append(deck)
                if not plans:
                    continue
            lanes[waiting.popleft()] = min(set(FEEDS)-set(lanes.values()))

        if lanes and not arm:
            p = next(iter(lanes))
            first = remaining[p][0]
            if locations[first] in FEEDS[lanes[p]]:
                arm = True
                push(now+CLOCK.place, "Place", (p, first))

        if not idle:
            return
        candidates = []
        for p, lane in lanes.items():
            for b in remaining[p][:6]:
                source = locations[b]
                if source in PORTS or source in RACKS:
                    candidates.append(("Supply", b, lane))
        incoming = [b for b in arrivals if locations.get(b) in PORTS]
        candidates.extend(("Reject", b, None) for b in incoming if why[b])
        candidates.extend(("Store", b, None) for b in incoming if not why[b] and owner[b] not in released)
        if fleet is not None:
            fleet.assign(now, candidates, idle, carried, reserved, locations, choose, jobs, push)
            return
        for kind, b, lane in candidates:
            if not idle:
                break
            if b in carried:
                continue
            if kind == "Supply":
                dest = next(s for s in FEEDS[lane] if s not in reserved)
            elif kind == "Store":
                dest = choose(b)
                if not dest:
                    continue
            else:
                dest = "HOLD"
            if dest != "HOLD":
                reserved[dest] = b
            source = locations[b]
            start, end = STOPS[source], STOPS[dest]
            dist = distances(start)
            robot = min(idle, key=lambda j: (dist[idle[j]], j))
            pick = now+dist[idle.pop(robot)]*CLOCK.cell+CLOCK.pick
            drop = pick+dist[end]*CLOCK.cell+CLOCK.drop
            job = [kind, robot, b, list(start), list(end), now, pick, drop, source, dest]
            jobs.append(job)
            carried[b] = job
            busy[robot-1] += drop-now
            push(pick, "Pick", b)

    for o in orders:
        push(o["knownS"], "OrderArrival", o["orderId"])
    for b in arrivals:
        push(rows[b][4], "BoxArrival", b)
    push(CLOCK.truck-CLOCK.window, "TruckReady")
    if fleet is not None:
        fleet.schedule(push)
    while runs:
        now = runs[0][0]
        if now > CLOCK.limit:
            raise ValueError("rap:WarehouseStalled")
        while runs and runs[0][0] == now:
            _, _, serial, kind, arg = heappop(runs)
            rid = box = pid = order = location = ""
            outcome = "done"
            if kind == "OrderArrival":
                order = arg
                known.add(order)
            elif kind == "BoxArrival":
                box, order = arg, owner[arg]
                arrival_ids.add(box)
                waiting_at = Counter(locations.values())
                locations[box] = location = min(PORTS, key=waiting_at.__getitem__)
                outcome = why[box] or "accepted"
            elif kind in ("RobotFailure", "RobotRecovery"):
                rid = f"R{arg}"
                fleet.status(kind, arg)
            elif kind in ("Pick", "Drop"):
                box = arg
                job = carried[box]
                rid = f"R{job[1]}"
                if kind == "Pick":
                    if job[8] in RACKS:
                        del reserved[job[8]]
                    locations[box] = location = rid
                    if job[7] is not None:
                        push(job[7], "Drop", box)
                else:
                    locations[box] = location = job[9]
                    idle[job[1]] = STOPS[location]
                    del carried[box]
                    if location == "HOLD":
                        outcome = why[box]
            elif kind == "Place":
                pid, box = arg
                del reserved[locations[box]]
                locations[box] = location = pid
                if remaining[pid].pop(0) != box:
                    raise ValueError("Place sequence changed.")
                if remaining[pid]:
                    arm = False
                else:
                    del lanes[pid]
                    outcome = "closed"
                    push(now+CLOCK.swap, "NewPallet")
                    push(now+CLOCK.convey, "Convey", pid)
                    if not any(remaining[j] for j in member[owner[box]]):
                        closed[owner[box]] = now
            elif kind == "NewPallet":
                arm = False
            elif kind == "Convey":
                pid, location = arg, "OUT"
                outbound.add(pid)
            elif kind == "TruckReady":
                n = 0
                for k in rank:
                    if k not in shipped and member.get(k) and outbound.issuperset(member[k]):
                        if n+len(member[k]) > CLOCK.window//CLOCK.load:
                            break
                        truck.append(k)
                        for p in member[k]:
                            n += 1
                            push(now+n*CLOCK.load, "Load", p)
                push(now+CLOCK.window, "Depart")
            elif kind == "Load":
                pid, location = arg, "TRUCK"
                outbound.remove(pid)
            elif kind == "Depart":
                for k in truck:
                    shipped[k] = now
                truck.clear()
                if any(k not in shipped and member.get(k) != [] for k in spec):
                    push(now+CLOCK.truck-CLOCK.window, "TruckReady")
            events.append([serial, now, kind, rid, box, pid, order, location, outcome])
            high_in = max(high_in, sum(loc in PORTS for loc in locations.values()))
            high_stock = max(high_stock, sum(loc in RACKS for loc in locations.values()))
        if fleet is not None:
            fleet.update(now, runs, carried, push)
        dispatch()
    reports = [dict(orderId=k, boxes=len(ids[k]), held=sum(bool(why[b]) for b in ids[k]),
                    pallets=len(member[k]), releaseS=released[k], closedS=closed.get(k), shippedS=shipped.get(k),
                    dueS=o["dueS"], lateS=max(0, shipped[k]-o["dueS"]) if k in shipped else None)
               for k, o in spec.items()]
    totals = dict(orders=reports, endS=now, events=len(events), jobs=len(jobs), busyS=busy, peakStored=high_stock,
                  peakInbound=high_in, directSupply=sum(j[0] == "Supply" and j[8] in PORTS for j in jobs),
                  handoffs={r: sum(value == r for value in why.values()) for r in REASONS})
    return dict(name=data["name"], robots=robots, slotCount=capacity, orders=orders, pallets=pallets,
                events=events, jobs=jobs, report=totals)

def scheduled(name, robots, capacity, seed, groups):
    deadlines = seeded_order(len(groups), seed)
    orders = []
    for i, (oid, boxes) in enumerate(groups, 1):
        arrivals = seeded_order(len(boxes), seed+i)
        for j, n in enumerate(arrivals, 1):
            boxes[n-1].append(CLOCK.window*(i-1)+j*CLOCK.arrival_gap)
        orders.append(dict(orderId=oid, dueS=CLOCK.first_due+CLOCK.truck*deadlines.index(i), knownS=0, boxes=boxes))
    return dict(name=name, robots=robots, slotCount=capacity, orders=orders)


def inputs():
    # Only the synthetic dimensions, weights and manual schedules are supplied.
    yield dict(name="small", robots=1, slotCount=320, orders=[
        dict(orderId="K1A", dueS=3600, knownS=0, boxes=
            [[600, 400, 300, 8, 10],
             [400, 300, 200, 5, 20],
             [600, 400, 300, 9.5, 30],
             [400, 300, 200, 4.5, 40],
             [300, 200, 150, 2, 50],
             [600, 400, 250, 7, 60]]),
    ])
    yield dict(name="rejected", robots=2, slotCount=320, orders=[
        dict(orderId="K2A", dueS=7200, knownS=0, boxes=
            [[600, 400, 300, 8, 5],
             [500, 400, 1200, 12, 5],
             [400, 300, 451, 5, 15],
             [850, 300, 200, 6, 15],
             [600, 400, 300, 9, 25],
             [400, 300, 450, 5, 35],
             [300, 300, 200, 3, 45]]),
        dict(orderId="K2B", dueS=5400, knownS=40, boxes=
            [[600, 400, 300, 8, 30],
             [400, 300, 200, 21, 50],
             [400, 300, 200, 4.5, 70],
             [500, 300, 250, 6, 90],
             [600, 400, 300, 7, 300]]),
        dict(orderId="K2C", dueS=1800, knownS=0, boxes=
            [[700, 600, 200, 5, 20],
             [400, 300, 1301, 6, 60]]),
    ])
    yield scheduled("shelves", 3, 8, 20270127, [
        ("K3A", [[550, 400, 180, 5.5],
                  [370, 200, 120, 5],
                  [590, 280, 180, 6.75],
                  [500, 230, 170, 4.75],
                  [560, 200, 300, 10],
                  [300, 370, 230, 7.5],
                  [280, 390, 240, 6.5],
                  [250, 380, 250, 5],
                  [330, 370, 200, 10.75],
                  [390, 400, 260, 3.25],
                  [310, 300, 190, 1.5],
                  [580, 200, 150, 8.25],
                  [340, 260, 270, 1.75],
                  [360, 380, 100, 8],
                  [340, 290, 280, 10],
                  [510, 200, 190, 8],
                  [540, 290, 100, 6.75],
                  [350, 260, 150, 8.5],
                  [470, 340, 110, 9.25],
                  [400, 230, 160, 8.75]]),
        ("K3B", [[600, 200, 200, 6.25],
                  [280, 300, 200, 11],
                  [320, 270, 180, 9.75],
                  [300, 270, 240, 8.25],
                  [430, 340, 130, 10.25],
                  [260, 270, 160, 8.5],
                  [600, 350, 130, 1],
                  [280, 290, 160, 5.5],
                  [310, 190, 270, 7.75],
                  [510, 320, 100, 3.75],
                  [470, 180, 290, 4],
                  [390, 300, 160, 6.25],
                  [490, 200, 210, 1.5],
                  [360, 200, 120, 5.5],
                  [390, 220, 240, 10.5],
                  [550, 210, 170, 10.5],
                  [480, 260, 100, 8.75],
                  [350, 270, 270, 8.25],
                  [380, 310, 190, 4.25],
                  [570, 220, 200, 10]]),
    ])
    yield scheduled("busy", 5, 320, 20270128, [
        ("K4A", [[280, 250, 130, 8.5],
                  [300, 250, 230, 6],
                  [440, 190, 140, 2.5],
                  [500, 200, 210, 4.25],
                  [350, 350, 100, 3.75],
                  [530, 190, 280, 10.5],
                  [580, 320, 290, 1.75],
                  [390, 260, 270, 4],
                  [310, 350, 290, 9.5],
                  [530, 290, 200, 11],
                  [570, 240, 220, 4],
                  [350, 180, 210, 4.75],
                  [580, 240, 200, 7],
                  [550, 280, 120, 4.75],
                  [290, 360, 110, 11],
                  [330, 190, 290, 8.75],
                  [590, 200, 240, 2.5],
                  [330, 270, 280, 8.75],
                  [460, 400, 260, 9.5],
                  [490, 280, 290, 2],
                  [560, 290, 210, 8.5],
                  [440, 330, 160, 10.75],
                  [390, 340, 290, 9.75],
                  [400, 250, 210, 2.5],
                  [440, 400, 190, 3.5],
                  [500, 330, 180, 7.5],
                  [410, 180, 150, 2.75],
                  [580, 320, 270, 1.5],
                  [280, 320, 170, 5],
                  [310, 210, 140, 4.75],
                  [440, 350, 280, 7.75],
                  [410, 260, 270, 1.5],
                  [360, 380, 110, 8.25],
                  [320, 200, 170, 9.5],
                  [460, 390, 300, 3.25],
                  [320, 180, 170, 1.25],
                  [590, 260, 250, 6.25],
                  [250, 310, 300, 2.25],
                  [590, 180, 210, 5.5],
                  [310, 210, 150, 10.75],
                  [340, 230, 100, 9.75],
                  [430, 330, 300, 1.5],
                  [480, 400, 280, 2.75],
                  [560, 380, 140, 6.25]]),
        ("K4B", [[540, 280, 180, 4],
                  [460, 260, 160, 7.5],
                  [570, 320, 270, 3],
                  [290, 310, 300, 7.75],
                  [500, 380, 280, 7],
                  [460, 310, 230, 3.5],
                  [290, 210, 140, 7.75],
                  [370, 220, 190, 8.75],
                  [570, 300, 200, 3.75],
                  [420, 280, 120, 2.5],
                  [290, 330, 150, 7.5],
                  [260, 340, 270, 1],
                  [250, 380, 300, 3.75],
                  [410, 340, 250, 1.25],
                  [440, 390, 250, 2.75],
                  [560, 350, 230, 9.5],
                  [500, 360, 220, 6],
                  [450, 350, 170, 1],
                  [410, 180, 290, 8],
                  [260, 310, 150, 9],
                  [490, 190, 170, 9.5],
                  [510, 350, 110, 9],
                  [600, 260, 160, 10.75],
                  [330, 220, 260, 8.75],
                  [370, 180, 250, 9.75],
                  [530, 330, 160, 2.25],
                  [490, 230, 160, 8.5],
                  [420, 250, 190, 8.25],
                  [580, 310, 110, 8.75],
                  [490, 320, 280, 4.25],
                  [310, 270, 180, 9.25],
                  [340, 400, 110, 2.75],
                  [320, 290, 240, 7.5],
                  [600, 350, 250, 7.25],
                  [390, 310, 140, 5.75],
                  [290, 400, 240, 11]]),
        ("K4C", [[410, 310, 250, 1.5],
                  [570, 190, 270, 8.75],
                  [250, 330, 120, 5],
                  [360, 230, 180, 10.25],
                  [560, 350, 290, 9.5],
                  [530, 390, 250, 7],
                  [520, 390, 290, 9.5],
                  [310, 320, 300, 4.75],
                  [550, 180, 230, 4.25],
                  [270, 360, 220, 9.5],
                  [450, 400, 120, 9],
                  [410, 360, 300, 5.5],
                  [560, 290, 170, 7.5],
                  [310, 290, 160, 4.25],
                  [490, 230, 120, 8.5],
                  [280, 250, 110, 6.25],
                  [560, 190, 110, 8],
                  [340, 210, 250, 7.75],
                  [270, 210, 170, 7.75],
                  [470, 300, 260, 8.5],
                  [530, 390, 300, 9.75],
                  [250, 400, 260, 7.25],
                  [320, 270, 300, 10],
                  [490, 180, 240, 5.5],
                  [370, 390, 170, 6],
                  [320, 350, 250, 2.5],
                  [460, 200, 130, 7.5],
                  [540, 320, 160, 3.5],
                  [330, 200, 270, 10],
                  [390, 180, 140, 10.5],
                  [390, 260, 260, 11],
                  [580, 220, 160, 6.25],
                  [300, 210, 120, 5],
                  [340, 200, 130, 3.75],
                  [360, 340, 160, 5.75],
                  [280, 280, 120, 3.5],
                  [310, 180, 270, 3.75],
                  [390, 190, 190, 1.25],
                  [320, 190, 200, 11],
                  [430, 300, 220, 3.25]]),
    ])


def check_log(case):
    """Rebuild events from the inputs and prescribed deck order alone."""
    expected = simulate(case)
    if case["events"] != expected["events"]:
        raise ValueError("Warehouse log differs from its replay.")


def process(data):
    if isinstance(data, list):
        return [simulate(c) for c in data]
    if "cases" in data:
        return dict(schema=data.get("schema", "warehouse-cases/1"), cases=process(data["cases"]))
    return simulate(data)


def expected_bytes():
    result = process(dict(schema="warehouse-cases/1", cases=list(inputs())))
    return (json.dumps(result, ensure_ascii=True, allow_nan=False, separators=(",", ":"))+"\n").encode("ascii")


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
    data = expected_bytes()
    if args.write:
        FIXTURE.write_bytes(data)
    elif data != FIXTURE.read_bytes():
        raise ValueError("Generated warehouse fixture differs.")
    for case in json.loads(data)["cases"]:
        r = case["report"]
        print(case["name"], "events", r["events"], "jobs", r["jobs"], "endS", r["endS"])
    print("Reproduced four synthetic warehouse cases.")


if __name__ == "__main__":
    main()
