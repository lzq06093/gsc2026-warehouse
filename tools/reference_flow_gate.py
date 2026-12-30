"""Independent gate-three reconstruction. Default mode uses synthetic records only."""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
import json
import math
from pathlib import Path
import time

import archived_prefix
import reference_islands as sim
import reference_orders as orders
import recall_report as packing
import reference_run as motion
import run_local as local

SERIES = "gate"
FLOW_RELEASE = "v35"
FIXTURE = orders.FIXTURES/"flow_gate.json"
PLACES = ("expected", "inbound", "rack", "robot", "feed", "deck", "sealed")
STOCK = {1, 5, 6, 8, 12, 13, 15, 18, 20}


def targets(s):
    if s < 3:
        return ()
    if s <= 16:
        return (PLACES[(s-3) % 7],)*(1 if s < 10 else 3)
    return ("rack", "robot", "feed") if s < 19 else ("deck", "sealed")


def rank_list(s, series):
    if series not in ("rehearsal", "gate", "repeat") or not 1 <= s <= 20:
        raise ValueError("Unknown series or scenario")
    if series == "rehearsal":
        return [(5*(s-1)+j) % 50+1 for j in range(5)]
    return [(3*(s-1)+j) % 60+1+60*(series == "repeat") for j in range(5)]


def inputs(source, s, series):
    ranks = rank_list(s, series)
    removed = []
    count = sum(len(source[k]) for k in ranks)
    while count > 400:
        k = ranks.pop()
        count -= len(source[k])
        removed.insert(0, k)
    seed = (20271000 if series == "repeat" else 20270000)+10*s
    known = sim.CLOCK.truck*math.ceil((count*10+sim.CLOCK.truck)/sim.CLOCK.truck) if s in STOCK else 0
    rows, schedule, prior = {}, [], 0
    for j, rank in enumerate(ranks, 1):
        items = source[rank]
        name = f"O{j:02d}"
        sequence = orders.seeded_order(len(items), seed+200+j)
        boxes = [list(b)+[0] for b in items]
        for slot, order in enumerate(sequence, 1):
            boxes[order-1][-1] = (prior+slot)*10
        for i, b in enumerate(boxes, 1):
            rows[f"{name}-{i:03d}"] = b
        schedule.append(dict(orderId=name, knownS=known, dueS=known+5400+(j-1)*1800, boxes=boxes))
        prior += len(boxes)
    stops, labels = [], []
    if s in (17, 18):
        for j, r in enumerate(orders.seeded_order(len(sim.HOMES), seed+400)[:3], 1):
            stops.append([r, known+600*j, 60*(j+1)])
    if s >= 19:
        ids = list(rows)
        for i in orders.seeded_order(count, seed+500):
            box = ids[i-1]
            if not sim.intake(rows[box]):
                labels.append([box, ("unreadable", "mismatch")[len(labels) % 2]])
                if len(labels) == 4:
                    break
    case = dict(name=f"f{s:02d}", robots=len(sim.HOMES), slotCount=len(sim.SLOTS), orders=schedule,
                stops=stops, labels=labels, arm=[], pallets=[], recalls=[])
    return case, dict(index=s, series=series, knownS=known, stock=s in STOCK, ranks=ranks,
                      removed=removed, seed=seed, desired=list(targets(s)))


def dataset(path, series):
    """Reuse only the fixed eligibility and split procedure, then select allowed ranks."""
    if series not in ("gate", "repeat", "rehearsal"):
        raise ValueError("Unknown data prefix")
    start, count, rank = {"rehearsal": (0, 50, 1), "gate": (50, 60, 1), "repeat": (110, 60, 61)}[series]
    if archived_prefix.enabled():
        records = archived_prefix.selected(path,series)
        keys = list(records)
    else:
        if path.resolve() != path or path.stat().st_size != local.DATA_BYTES:
            raise ValueError("Missing input or wrong size")
        raw = path.read_bytes()
        if local.sha(raw) != local.DATA_SHA256:
            raise ValueError("Unverified input")
        records = json.loads(raw)
        _, ids = orders.select(records, orders.Rules())
        if orders.ids_digest(ids) != local.IDS_SHA256:
            raise ValueError("Unverified split")
        order = orders.seeded_order(len(ids), orders.SEED)
        keys = [ids[pos-1] for pos in order[start:start+count]]
    selected = {}
    for i, key in enumerate(keys, rank):
        boxes = records[key]["item_sequence"]
        selected[i] = tuple((*orders.dimensions(boxes[str(k)]), boxes[str(k)]["weight/kg"])
                            for k in range(1, len(boxes)+1))
    return selected


def windows(run, known):
    """Create box timelines, then coalesce adjacent observations in a category."""
    ids = [f"{o['orderId']}-{j+1:03d}" for o in run["orders"] for j in range(len(o["boxes"]))]
    timelines = {b: [(0, 1)] for b in ids}
    decks = defaultdict(set)
    scans = set()
    events = []
    for row in run["events"]:
        _, t, kind, actor, b, p, _, target, result = row.split("|")
        events.append((int(t), 0, kind, b, p, target, result))
    for t, pid, why, _, layout in run["decks"]:
        if why in ("extra", "closed"):
            group = [pid.rsplit("-P", 1)[0]+f"-{i:03d}" for i, *_ in layout]
            events.append((t, 1, why, "", pid, group, ""))
    for t, _, kind, b, p, target, outcome in sorted(events, key=lambda x: x[:2]):
        if kind == "BoxArrival":
            timelines[b].append((t, 2 if outcome == "accepted" else 0))
        if kind == "Pick":
            timelines[b].append((t, 4))
        if kind == "Drop":
            timelines[b].append((t, 5 if target in sim.FEEDS.get(int(target[1]), []) else 0)
                                if target.startswith("F") else (t, 0))
        if kind == "Scan" and b not in scans:
            timelines[b].append((t-sim.SCAN, 0))
            scans.add(b)
        if kind == "Shelve":
            timelines[b].append((t, 3))
        if kind == "Retrieve":
            timelines[b].append((t, 0))
        if kind == "Place":
            timelines[b].append((t, 6))
            decks[p].add(b)
        if kind == "Return":
            decks[p].discard(b)
            timelines[b].append((t, 0))
        if kind == "extra":
            for group in decks.values():
                group.difference_update(target)
            decks[p].update(target)
        if kind in ("Load", "Fetch", "closed", "extra") or outcome in ("closed", "handedToHuman") and p:
            phase = 6 if kind == "Fetch" else 0 if kind == "Load" or outcome == "handedToHuman" else 7
            for key in decks[p]:
                timelines[key].append((t, phase))
    out = []
    for i, key in enumerate(ids, 1):
        intervals = []
        for t, phase in timelines[key]+[(run["report"]["endS"], 0)]:
            if intervals and intervals[-1][0] == t:
                intervals.pop()
            if not intervals or intervals[-1][1] != phase:
                intervals.append((t, phase))
        for (a, loc), (b, _) in zip(intervals, intervals[1:]):
            a = max(known, a)
            if loc and b-a >= 4:
                out.append([i, loc, a, b])
    return out


def choose(intervals, owners, wanted, previous, seed):
    code = PLACES.index(wanted)+1
    after = previous[-1][5] if previous else -1
    excluded = {r[2] for r in previous}
    for place in list(range(code, 8))+list(range(3, code)):
        valid = sorted((i, a, b) for i, p, a, b in intervals
                       if p == place and i not in excluded and b-a >= 4 and (a+b)//2 > after)
        if not valid:
            continue
        blocked = {owners[k-1] for _, p, k, *_ in previous if p == place}
        valid = [item for item in valid if owners[item[0]-1] not in blocked] or valid
        pick = orders.seeded_order(len(valid), seed)[0]
        i, a, b = valid[pick-1]
        return [code, place, i, a, b, (a+b)//2, len(valid), pick]
    raise ValueError("No qualifying later target")


@lru_cache(maxsize=128)
def choose_decks(raw, rank, members):
    # Probabilities come from the full original order, before filtering.
    if not members:
        return []
    n = len(raw)
    _, flags = orders.recall(n, .03, 100000+rank)
    low = .03*n/(n+19*sum(flags))
    boxes = [raw[i-1] for i in members]
    risks = [low*(20 if flags[i-1] else 1) for i in members]
    sizes = [(i, *raw[i-1][:3], flags[i-1]) for i in members]
    labels = local.gate_catalog()[0]
    layouts, scores, cache = {}, {}, {}
    for col in (0, 1, 2, 3, 4, 13, 14, 15, 16):
        theta, penalty = packing.SETTINGS[labels[col]]
        seq = packing.methods.loading(sizes, theta)
        if (seq, penalty) not in cache:
            cache[seq, penalty] = packing.pack(boxes, risks, seq, penalty)
        layout, cost = cache[seq, penalty]
        layouts[col] = layout
        scores[col] = (len(layout), Fraction(str(cost)))
    best = layouts[packing.chosen(scores)[1]]
    return [[[members[i-1], *box[:3], rot] for i, box, rot in deck] for deck in best]


def arm_result(boxes, layout, want):
    opening, rotations = [], {}
    indices = [row[0] for row in layout]
    for j, (i, x, y, z, rot) in enumerate(layout, 1):
        a, b, h, mass = boxes[i-1]
        if rot:
            a, b = b, a
        rotations[j] = rot
        opening.append((x, y, z, a, b, h, mass, rot))
    asked = [indices.index(i)+1 for i in want]
    trace, final = [], {}
    result, _ = motion.run(opening, asked, trace=trace, snapshot=final)
    actions = packing.projection({}, [], list(range(1, len(layout)+1)), result, trace)["steps"]
    elapsed, back = 0, []
    for step in actions:
        step.pop("linkMm")
        for key in ("fromMm", "toMm"):
            step[key] = step[key][:3]
        if step["kind"] in packing.KINDS[:5]:
            elapsed += sim.CLOCK.place
        if step["kind"] == "NewPallet":
            elapsed += sim.CLOCK.swap
        if step["kind"] == "Extract":
            back.append((indices[step["boxNumber"]-1], elapsed))
        if step["kind"] == "PlaceBack":
            rotations[step["boxNumber"]] = step["rotationDeg"]
    ok = not final["handed"] and sorted(i for i, _ in back) == sorted(want)
    decks = []
    if ok:
        for pallet in final["decks"].values():
            decks.append([[indices[i-1], *row[:3], rotations[i]] for i, row in pallet.items()])
    return ok, elapsed, back, decks, actions, result["final"]


def pipe(row):
    return "|".join(map(str, row))


def build(source, s, series, *, prepared=None, zone=None, fixed=None, shuffle=None, service=None, priority=None, cart=None, edits=None, fault=None, battery=None, allocator=choose_decks):
    data, plan = inputs(source, s, series) if prepared is None else prepared
    box_ids, owners, stock = [], [], {}
    for key, slot in zip(data["orders"], plan["ranks"]):
        name = key["orderId"]
        stock[name] = source[slot]
        for i in range(1, len(key["boxes"])+1):
            box_ids.append(f"{name}-{i:03d}")
            owners.append(name)

    def palletize(name, valid):
        pos = int(name[1:])-1
        ordinal = shuffle[pos] if shuffle else plan["ranks"][pos]+(0 if series == "rehearsal" else 50)
        decks = allocator(stock[name], ordinal, valid)
        return [dict(palletId=f"{name}-P{i:02d}", boxes=deck) for i, deck in enumerate(decks, 1)]

    def extract(t, j, pid, wanted, layout):
        name = pid.rsplit("-P", 1)[0]
        operator = zone.extractor(j) if zone else arm_result
        ok, delay, back, decks, actions, final = operator(stock[name], layout, [int(b[-3:]) for b in wanted])
        payload = [[f"{name}-{i:03d}", stamp] for i, stamp in back]
        proofs.append(dict(timeS=t, station=j, palletId=pid, wanted=wanted,
                           members=[f"{name}-{row[0]:03d}" for row in layout],
                           takesS=delay, steps=actions, finalDeg=final))
        return dict(timeS=t, palletId=pid, want=wanted, ok=ok, takesS=delay, back=payload, decks=decks)

    choices = []
    if fixed is not None:
        choices = fixed
        data["recalls"] = [[box_ids[c[2]-1], c[5]] for c in fixed]
    for q in range(len(choices), len(plan["desired"])+1):
        proofs = []
        run = sim.simulate(data, planner=palletize, extractor=extract, zone_factory=zone, service=service,
                           priority_factory=priority, cart_factory=cart, edits_factory=edits, fault_factory=fault,
                           battery_factory=battery)
        if q == len(plan["desired"]):
            break
        span = choose(windows(run, plan["knownS"]), owners, plan["desired"][q], choices, plan["seed"]+601+q)
        choices.append(span)
        data["recalls"].append([box_ids[span[2]-1], span[5]])
    jobs = [pipe([a, r, b, *x, *y, *tail]) for a, r, b, x, y, *tail in run["jobs"]]
    decks = []
    for at, pid, why, built, layout in run["decks"]:
        name = pid.rsplit("-P", 1)[0]
        content = [",".join([f"{name}-{i:03d}", *map(str, (x, y, z, angle))])
                   for i, x, y, z, angle in layout]
        decks.append(pipe([at, pid, why, built, *content]))
    trace = dict(bargains=run["bargains"]) if "bargains" in run else {}
    if "delay" in run:
        trace["delay"] = run["delay"]
    return dict(trace,plan=plan, choices=choices, ids=box_ids, arrivals=[b[4] for o in data["orders"] for b in o["boxes"]],
                stops=data["stops"], labels=[dict(boxId=b, problem=p) for b, p in data["labels"]],
                events=run["events"], jobs=jobs, tracks=run["tracks"], decks=decks, calls=proofs,
                requests=[dict(boxId=b, timeS=t, stage=place, state=mode, endedS=end, deferred=late)
                          for b, t, place, mode, end, late in run["requests"]], report=run["report"])

def task(item):
    source, s, series, folder = item
    start = time.perf_counter()
    d = build(source, s, series)
    p = folder/f"f{s:02d}.json"
    with p.open("x", encoding="ascii", newline="\n") as stream:
        json.dump(d, stream, separators=(",", ":"), allow_nan=False)
    return s, len(d["events"]), len(d["jobs"]), time.perf_counter()-start


def export(source, series, folder, workers=6):
    if not 1 <= workers <= 12 or folder.exists() or folder.resolve() != folder:
        raise ValueError("Use 1 to 12 workers and a fresh absolute destination.")
    folder.mkdir(parents=True)
    jobs = [({k: source[k] for k in rank_list(s, series)}, s, series, folder) for s in range(1, 21)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for s, events, trips, elapsed in pool.map(task, jobs):
            print(f"{series} {s:02d} events={events} jobs={trips} seconds={elapsed:.3f}", flush=True)



def small_row(index):
    # One fresh, seeded five-order island warehouse each time. No real inputs.
    s = 3+(index-1) % len(PLACES)
    rng = iter(orders.seeded_order(256, 20273500+index))
    ranks = rank_list(s, "gate")
    source = {k: tuple((200+10*(next(rng) % 15), 180+10*(next(rng) % 9),
                        100+10*(next(rng) % 6), 2+next(rng) % 5)
                       for _ in range(1+next(rng) % 3)) for k in ranks}
    return dict(index=index, boxes=[source[k] for k in ranks], reference=build(source, s, "gate"))


def small(path, count=1000):
    with path.open("x", encoding="ascii", newline="\n") as out, ProcessPoolExecutor(6) as pool:
        for row in pool.map(small_row, range(1, count+1), chunksize=4):
            print(json.dumps(row, separators=(",", ":"), allow_nan=False), file=out)
    print(f"Synthetic warehouses={count} seeds=20273501..{20273500+count}")

def items(x):
    # MATLAB serializes singleton struct and string arrays without brackets.
    return x if isinstance(x, list) else [x]


def matrix(x):
    return [x] if x and not isinstance(x[0], list) else x


def require(ok, why):
    if not ok:
        raise ValueError(why)


def normalized(raw):
    d = dict(raw)
    d["plan"] = dict(raw["plan"])
    for key in ("desired", "removed", "ranks"):
        d["plan"][key] = items(d["plan"][key])
    for key in ("requests", "calls", "labels", "problemIds", "orderStates"):
        d[key] = items(d[key])
    d["choices"] = matrix(d["choices"])
    d["report"] = dict(raw["report"], orders=items(raw["report"]["orders"]))
    return d


def step_match(actual, expected, label):
    """Allow rounding only for angles. A time, coordinate or route must be identical."""
    require(set(actual) == set(expected) | {"same", "issues", "audit", "outcome"}, f"{label} fields")
    for key, wanted in expected.items():
        if key == "steps":
            steps = items(actual[key])
            require(len(steps) == len(wanted), f"{label} step count")
            for j, (a, b) in enumerate(zip(steps, wanted, strict=True), 1):
                require(a.keys() == b.keys(), f"{label} step {j} keys")
                for field, value in b.items():
                    if field == "legs":
                        aa, bb = items(a[field]), items(value)
                        require(len(aa) == len(bb), f"{label} step {j} leg count")
                        for leg, ref in zip(aa, bb, strict=True):
                            require(leg.keys() == ref.keys() and all(packing.same(
                                leg[k], v, 1e-6 if k == "qDeg" else 0) for k, v in ref.items()),
                                f"{label} step {j} leg {ref['name']}")
                    else:
                        require(packing.same(a[field], value, 1e-6 if field == "yawDeg" else 0),
                                f"{label} step {j} {field}")
        else:
            value = items(actual[key]) if key in ("members", "wanted") else actual[key]
            require(packing.same(value, wanted, 1e-6 if key == "finalDeg" else 0), f"{label} {key}")
    state = "handedToHuman" if expected["steps"][-1]["kind"] == "Handover" else "ready"
    require(actual["outcome"] == state, f"{label} outcome")


def difference(d, ref):
    for key in ("plan", "ids", "events", "jobs", "decks", "tracks", "choices", "stops",
                "arrivals", "labels", "requests"):
        if not packing.same(d[key], ref[key]):
            return key
    return ""


def check_requests(d):
    """Audit the selection witness without choosing a route, box or deck."""
    ids, plan = d["ids"], d["plan"]
    seed = (20271000 if plan["series"] == "repeat" else 20270000)+10*plan["index"]
    require(local.number(plan["seed"]) and plan["seed"] == seed, "selection seed")
    found, last = set(), -1
    stages = ({"expected"}, {"inbound"}, {"stored"}, {"storing", "supplying"},
              {"staged"}, {"stacking"}, {"closed", "loading"})
    require(len(d["choices"]) == len(d["requests"]) == len(plan["desired"]), "request count")
    for i, (choice, receipt) in enumerate(zip(d["choices"], d["requests"], strict=True)):
        require(len(choice) == 8 and all(type(k) is int for k in choice), "choice fields")
        goal, place, box, a, b, t, n, j = choice
        require(goal == PLACES.index(plan["desired"][i])+1 and
                (goal <= place <= 7 or 3 <= place < goal), "fallback category")
        require(plan["knownS"] <= a and b-a >= 4 and last < t == (a+b)//2, "choice timing")
        require(1 <= box <= len(ids) and box not in found and 1 <= j <= n
                and j == orders.seeded_order(n, seed+601+i)[0], "choice ordinal")
        require(receipt["boxId"] == ids[box-1] and receipt["timeS"] == t
                and receipt["stage"] in stages[place-1], "request receipt")
        if place == 4:
            require(any(slot[2] == ids[box-1] and int(slot[8]) <= t < int(slot[9])
                        for slot in (job.split("|") for job in d["jobs"])), "robot residence")
        found.add(box)
        last = t


def problem_end(events,box,stamp,returned):
    """A label mismatch can finish sorting before an external request."""
    require(box in returned, "problem destination")
    target,done = returned[box]
    unit = f"U{len(sim.DOORS)}"
    reads = [row for row in (line.split("|") for line in events)
             if row[2]=="Scan" and row[3]==unit and row[4]==box]
    if reads and reads[-1][-1] in ("unreadable", "mismatch"):
        require(target=="RET", "problem destination")
        require(len(reads)==sim.TRIES and all(q[-1]=="again" for q in reads[:-1]), "express scan count")
        require(all(q[7]==sim.wh.PORTS[-1] and not q[5] for q in reads)
                and int(reads[-1][1])<=stamp and int(reads[-1][1])<done
                and any(q[2]=="Drop" and q[4]==box and q[7]==target and int(q[1])==done
                        for q in (line.split("|") for line in events)), "missing label evidence")
        return max(stamp, done)
    require(target.startswith("Q"), "problem destination")
    marked = False
    sorted_box = False
    for line in events:
        _,when,kind,actor,member,_,_,place,outcome = line.split("|")
        if member!=box:
            continue
        if kind=="Scan" and outcome in ("unreadable","mismatch") and int(when)<=stamp:
            marked = actor.startswith("A")
        if kind=="Sort" and int(when)==done and place==target and marked:
            sorted_box = True
    require(sorted_box,"missing label evidence")
    return max(stamp,done)


def withdrawal_end(d,req,returned):
    """A later public request can acknowledge an earlier, documented physical withdrawal."""
    box,at = req["boxId"],req["timeS"]
    target,done = returned[box]
    owner = box.rsplit("-",1)[0]
    changes = d["report"].get("changes",{})
    evidence = [row.split("|") for row in items(changes.get("records",[]))]
    claims = [int(t) for t,o,k,b,outcome in evidence if o==owner and b==box
              and k in ("cancel","drop") and outcome=="returned"]
    require(len(claims)==1 and claims[0]<=done<=at and claims[0]<at and
            box in items(changes.get("dropped",[])) and box not in items(changes.get("kept",[])),
            "withdrawal history")
    rows = [line.split("|") for line in d["events"]]
    edited = [i for i,(_,t,k,_,_,_,o,_,v) in enumerate(rows)
              if int(t)==claims[0] and k=="OrderChange" and o==owner and "returned" in v.split(",")]
    back = [i for i,(_,t,k,_,b,_,_,p,v) in enumerate(rows) if b==box and int(t)==done and p==target
            and (k in ("Return","Sort") or k=="Drop" and p=="RET") and v=="dropped"]
    received = [i for i,(_,t,k,_,b,_,_,p,v) in enumerate(rows)
                if k=="RecallRequest" and b==box and int(t)==at and p==target and v=="accepted"]
    require(len(back)==len(received)==1 and any(i<back[0] for i in edited) and back[0]<received[0],
            "withdrawal events")
    require(all(i==received[0] or row[4]!=box for i,row in enumerate(rows) if i>back[0]),
            "withdrawal custody")
    j = d["ids"].index(box)
    require(d["states"][j]=="Returned" and d["where"][j]==target,"withdrawal destination")
    return at


def replay(d, *, fixed=False, prior_withdrawals=False):
    """Check evidence without running a scheduler, a palletizer or a station."""
    c, r, ids = d["checks"], d["report"], d["ids"]
    if not fixed:
        check_requests(d)
    incoming, outbound, returned, times, loads, placed = {}, {}, {}, set(), set(), {}
    bad, queue, deliveries = set(), [], []
    door = set()
    for line in d["events"]:
        serial, clock, kind, actor, box, pid, _, place, result = line.split("|")
        if kind=="Scan" and actor==f"U{len(sim.DOORS)}" and result in ("unreadable","mismatch"):
            require("expressCart" in r and box not in door and box not in placed, "unexpected intake exception")
            door.add(box)
        t = int(clock)
        times.add(t)
        if kind == "BoxArrival":
            require(box in ids and box not in incoming, "duplicate or unknown arrival")
            incoming[box] = "" if result == "accepted" else result
        if kind == "RecallRequest":
            queue.append((box, t))
        if kind in ("Place","Collect"):
            placed[box] = pid
        if kind == "Load":
            require(pid not in loads, "duplicate pallet load")
            loads.add(pid)
        if kind in ("Sort", "Return") or kind == "Drop" and place == "RET":
            require(box not in returned, "second return")
            returned[box] = (place, t)
            if place.startswith("Q"):
                bad.add(box)
        if kind == "Depart":
            deliveries.extend(loads)
            loads.clear()
    for line in d["decks"]:
        time_s, pallet, reason, built, *members = line.split("|")
        if reason in ("after", "extra", "closed", "faultSeal"):
            for entry in members[:int(built)]:
                placed[entry.split(",")[0]] = pallet
    for box, pallet in placed.items():
        if pallet in deliveries and box not in returned:
            outbound[box] = pallet

    require(c["events"] == len(d["events"]) == r["events"] and r["jobs"] == len(d["jobs"])
            and c["ticks"] == len(times), "event clock totals")
    require([incoming.get(b) for b in ids] == d["rejected"], "intake flag")
    require(len(ids) == len(d["states"]) == len(d["where"]), "ledger length")
    require(queue == [(req["boxId"], req["timeS"]) for req in d["requests"]], "request ledger")
    for req in d["requests"]:
        if fixed and req["state"]=="Completed" and req["stage"]=="problem":
            require(problem_end(d["events"],req["boxId"],req["timeS"],returned)==req["endedS"],"return timing")
        elif (fixed and prior_withdrawals and req["state"]=="Completed" and req["stage"]=="returning"
              and req["boxId"] in returned and returned[req["boxId"]][1]<=req["timeS"]):
            require(withdrawal_end(d,req,returned)==req["endedS"],"return timing")
        elif req["state"] == "Completed":
            require(req["boxId"] in returned and returned[req["boxId"]][1] == req["endedS"], "return timing")
    require([o["state"] for o in r["orders"]] == d["orderStates"], "order state")
    require(len(d["choices"]) == len(d["plan"]["desired"]), "missing request")
    require(all(b not in placed and b in returned and returned[b][0]=="RET" for b in door), "express problem return")
    require(set(d["problemIds"]) == bad | door, "problem pallet inventory")
    for i, (b, state, p) in enumerate(zip(ids, d["states"], d["where"], strict=True)):
        if state == "Shipped":
            require(outbound.get(b) == p, f"unsubstantiated shipment {b}")
        if state == "Returned":
            require(b in returned and returned[b][0] == p, f"unsubstantiated return {b}")
        if state=="Stored":
            require(b in r["changes"]["kept"] and p in sim.SLOTS,f"unsubstantiated inventory {b}")
    counts = dict(poses=0, collisions=0, unstable=0, mismatches=0)
    for proof in d["calls"]:
        a = proof["audit"]
        require(type(proof["same"]) is bool and all(type(a[k]) is int and a[k]>=0 for k in counts),
                "invalid station replay")
        if proof.get("topDown") is True:
            require(a["poses"] == 0 and a["replayedSteps"] == len(items(proof["steps"])), "top-down audit")
            for key in counts:
                counts[key] += a[key]
            counts["mismatches"] += int(not proof["same"])
            continue
        moves = sum(t["kind"] in packing.KINDS[:5] for t in items(proof["steps"]))
        require(a["poses"] >= 12*moves, "missing station poses")
        if moves:
            require(all(local.number(a[k]) for k in packing.GAPS), "missing station distances")
            collision = (a["linkMm"] < 11 or min(a["linkHeldMm"], a["linkLinkMm"]) < 22
                         or a["carryMm"] > -11 or a["verticalMm"] > 1e-6)
            require(collision == bool(a["collisions"]), "clearance and collision count disagree")
        for key in counts:
            counts[key] += a[key]
        counts["mismatches"] += int(not proof["same"])
    require(all(c[k] == v for k, v in counts.items()), "station replay totals")
    require(c["replayed"] == len(d["calls"]) == r["recalls"]["earlyRuns"]+r["recalls"]["finalRuns"],
            "missing station replay")


def conditions(d, matched):
    c, r, ids = d["checks"], d["report"], d["ids"]
    requested = {q["boxId"] for q in d["requests"]}
    shipped, held, delivered = set(), set(), set()
    for b, state, place, reason in zip(ids, d["states"], d["where"], d["rejected"], strict=True):
        if state == "Shipped":
            shipped.add(b)
        if place == "HOLD" and reason:
            held.add(b)
        if state == "Returned" and (place == "RET" or (place.startswith("Q") and b in d["problemIds"])):
            delivered.add(b)
    changes = r.get("changes",{})
    kept = {b for b,state in zip(ids,d["states"]) if state=="Stored" and b in changes.get("kept",[])}
    accounted = requested | {b for b,p in zip(ids,d["where"],strict=True)
                             if "expressCart" in r and p=="RET" and b in d["problemIds"]}
    complete = c["queueEmpty"] and all(o["state"] == "Shipped" or
        (o["state"]=="Cancelled" and not o["shipped"] and o["orderId"] in changes.get("cancelled",[]))
        or o["state"] == "Empty"
        and sum(b.startswith(o["orderId"]+"-") for b in accounted) == o["boxes"] for o in r["orders"])
    unique = (c["lost"] == c["duplicate"] == 0 and len(ids) == sum(o["boxes"] for o in r["orders"])
              == len(set(ids)) == len(shipped | held | delivered | kept) == len(shipped)+len(held)+len(delivered)+len(kept)
              and len(kept)==changes.get("keptCount",0) and shipped.isdisjoint(changes.get("dropped",[]))
              and len(d["problemIds"]) == len(set(d["problemIds"])) and set(d["problemIds"]) <= delivered)
    safe = (not any(c[k] for k in ("traffic", "island", "issues", "collisions", "unstable", "mismatches"))
            and c["replayed"] == len(d["calls"]) and all(not x["issues"] and x["same"] for x in d["calls"]))
    no_human = not any(o["withHuman"] for o in r["orders"])
    recalled = (no_human and not r["recalls"]["handedToHuman"] and len(requested) == len(d["choices"])
                and all(q["state"] == "Completed" and q["boxId"] in delivered and q["boxId"] not in shipped
                        and q["boxId"] == ids[pick[2]-1] and q["timeS"] == pick[5] and local.number(q["endedS"])
                        for q, pick in zip(d["requests"], d["choices"])))
    ordinary = d["plan"]["index"] > 2 or (no_human and shipped | held == set(ids))
    return [complete, unique, safe, recalled, ordinary, matched]


def compare(raw, ref, rehearsal=False):
    d = normalized(raw)
    label = "f%02d" % ref["plan"]["index"]
    field = difference(d, ref)
    require(not field, f"{label} {field} differs")
    require(packing.same(d["report"], ref["report"]), f"{label} report differs")
    require(len(d["calls"]) == len(ref["calls"]), f"{label} call count")
    for i, (a, b) in enumerate(zip(d["calls"], ref["calls"], strict=True), 1):
        step_match(a, b, f"{label} call {i}")
    replay(d)
    require(packing.same(d["conditions"], conditions(d, not rehearsal)), f"{label} condition evidence")
    return conditions(d, True)


def check_rehearsal(folder, expected):
    totals = [0]*4
    for i in range(1, 21):
        name = f"f{i:02d}.json"
        ref = json.loads((expected/name).read_bytes())
        d = json.loads((folder/name).read_bytes())
        checks = compare(d, ref, rehearsal=True)
        require(ref["plan"]["index"] == i and ref["plan"]["series"] == "rehearsal", "rehearsal identity")
        require(all(checks), f"Rehearsal {i} failed {checks}")
        totals = [a+b for a, b in zip(totals, [len(d["events"]), len(d["jobs"]), len(d["calls"]), d["checks"]["poses"]])]
        print(f"rehearsal {i:02d} all six checks pass, seconds={d['seconds']:.3f}")
    print("rehearsal events=%d trips=%d calls=%d poses=%d" % tuple(totals))


def check_small(source, outputs):
    expected = {row["index"]: row["reference"] for row in map(json.loads, source.read_bytes().splitlines())}
    require(set(expected) == set(range(1, 1001)), "synthetic index set")
    events = trips = calls = poses = 0
    for path in outputs:
        with path.open("rb") as stream:
            for row in map(json.loads, stream):
                d = row["data"]
                require(all(compare(d, expected.pop(row["index"]))), f"small case {row['index']}")
                events += len(d["events"])
                trips += len(d["jobs"])
                calls += len(d["calls"])
                poses += d["checks"]["poses"]
    require(not expected, "missing small cases")
    print(f"Synthetic matches=1000 events={events} trips={trips} calls={calls} poses={poses}")


def fixture():
    source = {i: ((300, 200, 150, 3),)*2 for i in range(1, 61)}
    cases = [build(source, s, "gate") for s in (1, 3, 8, 17, 19)]
    return sim.json_bytes(dict(schema="flow-gate/1", cases=cases))

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rehearsal", type=Path)
    mode.add_argument("--synthetic-batch", type=Path)
    mode.add_argument("--small", type=Path)
    mode.add_argument("--check-rehearsal", type=Path, nargs=2, metavar=("MATLAB", "PYTHON"))
    mode.add_argument("--check-small", type=Path, nargs="+")
    mode.add_argument("--bundle", type=Path)
    args = parser.parse_args(argv)
    if args.rehearsal:
        export(dataset(local.ROOT/"data"/"raw"/local.DATA_NAME, "rehearsal"), "rehearsal",
               args.rehearsal.absolute())
    elif args.synthetic_batch:
        folder = args.synthetic_batch.absolute()
        source = {i: ((300, 200, 150, 3),)*4 for i in range(1, 61)}
        export(source, SERIES, folder/"out"/"flow-reference")
        (folder/"synthetic.txt").write_text("Synthetic controls only.\n", encoding="ascii")
    elif args.small:
        small(args.small)
    elif args.check_small:
        check_small(args.check_small[0], args.check_small[1:])
    elif args.check_rehearsal:
        check_rehearsal(*args.check_rehearsal)
    elif args.bundle:
        import flow_report
        flow_report.rebuild(args.bundle)
    else:
        require(fixture() == FIXTURE.read_bytes(), "Synthetic flow fixture mismatch")
        print("Gate 3 synthetic controls match (5 scenarios).")


if __name__ == "__main__":
    main()
