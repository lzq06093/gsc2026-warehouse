"""Independent grid traffic reference for synthetic warehouse and jam cases."""
from __future__ import annotations

import argparse
from heapq import heapify
from itertools import groupby, permutations
import json
from pathlib import Path

import reference_warehouse as wh

FIXTURE = wh.FIXTURE.with_name("traffic_expected.json")
LIMIT = 600
SERVICE = wh.CLOCK.drop
HOMES = {r: (17+r, 1) for r in range(1, 6)}
PARK = {(c, r) for c in range(1, 18) for r in (2, 3, 12, 13)}
DIRECTIONS = {(1, 0): "E", (-1, 0): "W", (0, 1): "N", (0, -1): "S", (0, 0): "."}
# Each row has two unused bits. Shifts cannot wrap at an aisle boundary.
BIT = {(x, y): 1 << (24*y+x) for x, y in wh.AISLES}
CELL = {v: k for k, v in BIT.items()}
NEAR = {p: [q for dx, dy in DIRECTIONS if (q := (p[0]+dx, p[1]+dy)) in BIT] for p in BIT}
FLOOR = sum(BIT[p] for p in wh.AISLES-set(HOMES.values()))
PARK_BITS = sum(BIT[p] for p in PARK)


def expand(s, mask):
    # The same operator propagates reachable cells forward or backward.
    s &= mask
    return (s | s << 1 | s >> 1 | s << 24 | s >> 24) & mask


def at(track, t):
    return track[min(t, len(track)-1)]


def reservations(robot, tracks, t):
    """Step masks for [t+k,t+k+1], followed by the terminal vertex."""
    base = FLOOR | BIT[HOMES[robot]]
    others = [p for j, p in tracks.items() if j != robot]
    tail = min(LIMIT, max([0]+[len(p)-1-t for p in others]))
    blocked = [0]*(tail+1)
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


def suffix(mask, target, tail):
    """Feasible states that can reach a final cell and wait through the horizon."""
    wave = target & mask[-1]
    states = [wave]*(LIMIT+1)
    for k in range(LIMIT-1, -1, -1):
        prev = expand(wave, mask[k])
        if k >= tail and prev == wave:
            # Once the environment is static, identical layers form a fixed point.
            states[tail:k+1] = [wave]*(k-tail+1)
            for i in range(tail-1, -1, -1):
                wave = expand(wave, mask[i])
                states[i] = wave
            break
        states[k] = wave = prev
    return states


def choose_services(start, goals, free, viable):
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
            before = expand(before, free[k])
        if after & last & viable[k+SERVICE] and all(last & f for f in free[k:k+SERVICE]):
            if len(goals) == 1:
                return [k]
            # Keep this earliest drop fixed. Intersect the reverse wave with
            # all reachable pickup completions, retaining the earliest one.
            back = last
            for j in range(k, SERVICE-1, -1):
                if pickup[j] and back & first:
                    chosen = j-SERVICE
                back = expand(back, free[j-1])
            return [chosen, k]
        after = expand(after, free[k])
    return None


def leg(origin, k, free, dest, end=None):
    """Reconstruct only after the arrival second and final cell are fixed."""
    layers = [BIT[origin]]
    if end is None:
        # A safe arrival must allow waiting on every remaining interval.
        safe = [dest & free[-1]]*(LIMIT+1)
        for j in range(LIMIT-1, k-1, -1):
            safe[j] = safe[j+1] & free[j]
        end = k
        while not (layers[-1] & safe[end]):
            layers.append(expand(layers[-1], free[end]))
            end += 1
        choices = layers[-1] & safe[end]
        dest = CELL[choices & -choices]
    else:
        for j in range(k, end):
            layers.append(expand(layers[-1], free[j]))
    out = [dest]
    for j in range(end-1, k-1, -1):
        valid = layers[j-k] & free[j]
        out.append(next(p for p in NEAR[out[-1]] if BIT[p] & valid))
    return out[::-1]


def plan(robot, tracks, t, goals):
    free, tail = reservations(robot, tracks, t)
    start = at(tracks[robot], t)
    for target in (BIT[HOMES[robot]], PARK_BITS):
        viable = suffix(free, target, tail)
        times = choose_services(BIT[start], goals, free, viable)
        if times is None:
            continue
        path = [start]
        for dest, when in zip(goals, times, strict=True):
            path.extend(leg(path[-1], len(path)-1, free, dest, when)[1:])
            path.extend([dest]*SERVICE)
        path.extend(leg(path[-1], len(path)-1, free, target)[1:])
        return path, [t+i+SERVICE for i in times]
    return None


def adopt(tracks, r, t, path):
    old = tracks[r]
    if len(old) < t:
        old.extend([old[-1]]*(t-len(old)))
    old[t:] = path


def settle(tracks, t, pending):
    order = sorted(pending, key=lambda r: (not pending[r], r))
    done = {}
    while order:
        unresolved = []
        for r in order:
            result = plan(r, tracks, t, pending[r])
            if result is None:
                unresolved.append(r)
            else:
                path, done[r] = result
                adopt(tracks, r, t, path)
        if len(unresolved) == len(order):
            for r in unresolved:
                if len(tracks[r])-1 > t or tracks[r][-1] == HOMES[r]:
                    continue
                result = plan(r, tracks, t, [])
                if result and len(result[0]) > 1:
                    adopt(tracks, r, t, result[0])
                    break
            else:
                break
        order = unresolved
    return done


def encode(track):
    symbols = (DIRECTIONS[x-a, y-b] for (a, b), (x, y) in zip(track, track[1:]))
    return "".join(f"{sum(1 for _ in run)}{direction}" for direction, run in groupby(symbols))


def jam(data):
    paths = {i: [tuple(p)] for i, p in enumerate(data["start"], 1)}
    goals = {i: [tuple(p)] for i, p in enumerate(data["goal"], 1)}
    times = settle(paths, 0, goals)
    return dict(name=data["name"], start=data["start"], goal=data["goal"],
                doneS=[times.get(i, [None])[0] for i in paths],
                tracks=[encode(p) for p in paths.values()])


def examples():
    # Prior fixture inputs are synthetic. Only names and input records are reused.
    for spec in wh.inputs():
        yield dict(name=spec["name"]+"-traffic", robots=spec["robots"], slotCount=spec["slotCount"],
                   stops=[], source=spec["name"], orders=spec["orders"])
    yield {"name":"stops","robots":4,"slotCount":320,"stops":[[1,60,90],[2,75,40],[1,400,30],[4,95,300],[3,700,1]],"orders":[{"orderId":"K5A","dueS":5400,"knownS":0,"boxes":[[320,220,270,10.5,90],
           [360,250,140,11,20],
           [540,310,160,4.25,10],
           [340,300,150,3,40],
           [370,240,100,7.5,60],
           [400,200,130,7.5,70],
           [450,400,140,3.75,80],
           [570,340,180,10.75,170],
           [390,390,240,3,140],
           [370,180,190,11,110],
           [410,200,260,9.5,130],
           [420,210,280,7.5,150],
           [350,240,210,2,180],
           [270,310,250,6.75,100],
           [350,300,180,7,50],
           [570,390,150,4.5,120],
           [360,270,280,4,160],
           [590,310,100,4.5,30]]},{"orderId":"K5B","dueS":7200,"knownS":0,"boxes":[[370,190,200,6.5,650],
           [500,210,250,3.25,620],
           [560,340,160,9.5,790],
           [530,360,230,3.5,660],
           [510,250,240,5.5,800],
           [540,250,170,1.5,680],
           [250,310,230,9.75,690],
           [410,320,140,9.25,610],
           [570,180,300,8.25,720],
           [480,390,210,2.25,760],
           [390,300,160,9.75,710],
           [310,370,140,2.75,810],
           [430,340,290,8,700],
           [290,220,160,3.5,630],
           [580,200,240,9,740],
           [450,340,250,7.25,750],
           [500,300,120,6.25,820],
           [400,340,200,10,640],
           [580,290,260,2.25,730],
           [460,210,300,7.25,770],
           [430,300,240,3,780],
           [300,300,170,1.75,670]]}]}

def jams():
    yield dict(name="ring", start=[[5,6],[6,6],[6,7],[5,7]], goal=[[6,6],[6,7],[5,7],[5,6]])
    yield dict(name="head-on", start=[[5,5],[6,5],[5,8],[6,8]], goal=[[5,8],[6,8],[5,5],[6,5]])
    yield dict(name="doors", start=[[22,2],[21,2],[20,2],[19,2],[18,2]], goal=[[14,1],[7,14],[6,1],[21,14],[14,8]])
    yield dict(name="jam01", start=[[18,8],[1,8],[10,2],[9,13]], goal=[[1,8],[10,2],[9,13],[18,8]])
    yield dict(name="jam02", start=[[2,13],[2,14],[1,14]], goal=[[2,14],[1,14],[2,13]])
    yield dict(name="jam03", start=[[16,3],[14,8],[2,1],[21,14],[16,12]], goal=[[1,4],[1,1],[8,12],[13,2],[15,2]])
    yield dict(name="jam04", start=[[10,8],[10,9],[10,7]], goal=[[13,1],[20,3],[5,2]])
    yield dict(name="jam05", start=[[10,7],[9,7],[10,8],[10,6]], goal=[[9,7],[10,8],[10,6],[10,7]])
    yield dict(name="jam06", start=[[13,4],[18,3],[22,2]], goal=[[18,3],[22,2],[13,4]])
    yield dict(name="jam07", start=[[18,6],[18,5],[17,6],[17,7]], goal=[[18,5],[17,6],[17,7],[18,6]])
    yield dict(name="jam08", start=[[13,6],[17,1],[15,12],[5,14],[19,2]], goal=[[6,13],[17,8],[10,6],[22,4],[11,14]])
    yield dict(name="jam09", start=[[9,10],[10,9],[9,9],[10,8],[10,10]], goal=[[10,9],[9,9],[10,8],[10,10],[9,10]])
    yield dict(name="jam10", start=[[21,2],[22,2],[22,3],[21,3]], goal=[[1,2],[18,11],[22,4],[14,11]])
    yield dict(name="jam11", start=[[21,2],[22,2],[22,3],[21,3]], goal=[[2,12],[2,7],[21,11],[18,6]])
    yield dict(name="jam12", start=[[10,8],[10,7],[9,8],[9,7]], goal=[[10,7],[9,8],[9,7],[10,8]])
    yield dict(name="jam13", start=[[6,9],[12,1],[1,7],[1,5],[18,7]], goal=[[12,1],[1,7],[1,5],[18,7],[6,9]])
    yield dict(name="jam14", start=[[5,11],[6,10],[6,9],[6,11],[5,9]], goal=[[21,5],[1,3],[1,7],[21,8],[5,2]])
    yield dict(name="jam15", start=[[5,9],[6,8],[5,8],[6,9],[6,7]], goal=[[20,2],[10,2],[6,8],[1,12],[21,2]])
    yield dict(name="jam16", start=[[9,8],[10,8],[10,10]], goal=[[10,8],[10,10],[9,8]])
    yield dict(name="jam17", start=[[21,2],[22,2],[20,3],[20,2],[18,3]], goal=[[21,8],[21,8],[14,7],[14,8],[9,11]])


class Fleet:
    """Own the scheduled paths. Warehouse events continue to own stock."""

    def __init__(self, robots, stops):
        self.paths = {r: [HOMES[r]] for r in range(1, robots+1)}
        self.stops = stops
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
        if self.changed:
            self.reroutes += 1
            self.changed = False
            keep = set()
            for r, path in self.paths.items():
                job = active.get(r)
                until = t
                if job:
                    unpicked = job[6] is None or job[6] > t
                    end = job[6] if unpicked else job[7]
                    if r not in self.failed and end is not None and end-SERVICE <= t:
                        until = end
                        keep.add(job[2])
                    if unpicked and until == t:
                        job[6] = None
                    if unpicked or until == t:
                        job[7] = None
                adopt(self.paths, r, t, [at(path, t)]*(until-t+1))
            calendar[:] = [e for e in calendar if e[3] not in ("Pick", "Drop") or e[4] in keep]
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
        for r, times in settle(self.paths, t, pending).items():
            if times:
                job = active[r]
                job[8-len(times):8] = times
                push(times[0], "Pick" if len(times) == 2 else "Drop", job[2])

    def assign(self, t, candidates, idle, carried, reserved, locations, choose, jobs, push):
        skipped = set()
        while available := sorted(set(idle)-self.failed):
            batch = []
            for kind, box, lane in candidates:
                if box in carried or box in skipped:
                    continue
                if kind == "Supply":
                    dest = next(s for s in wh.FEEDS[lane] if s not in reserved)
                elif kind == "Store":
                    dest = choose(box)
                    if not dest:
                        continue
                else:
                    dest = "RET" if kind == "Return" else "HOLD"
                if dest not in ("RET", "HOLD"):
                    reserved[dest] = box
                batch.append((kind, box, dest))
                if len(batch) == len(available):
                    break
            if not batch:
                return
            distance = [wh.distances(wh.STOPS[locations[b]]) for _, b, _ in batch]
            cost = [{r: layer[at(self.paths[r], t)] for r in available} for layer in distance]
            assignment = min(permutations(available, len(batch)),
                             key=lambda order: sum(row[r] for row, r in zip(cost, order)))
            cancelled = False
            for r, (kind, b, dest) in zip(assignment, batch, strict=True):
                origin = locations[b]
                start, end = wh.STOPS[origin], wh.STOPS[dest]
                result = plan(r, self.paths, t, [start, end])
                if result is None:
                    if dest not in ("RET", "HOLD"):
                        del reserved[dest]
                    skipped.add(b)
                    cancelled = True
                    continue
                path, times = result
                adopt(self.paths, r, t, path)
                del idle[r]
                job = [kind, r, b, list(start), list(end), t, *times, origin, dest]
                jobs.append(job)
                carried[b] = job
                push(times[0], "Pick", b)
            if not cancelled:
                return

    def finish(self, data, output):
        report = output["report"]
        report["busyS"] = [0]*len(self.paths)
        extra = 0
        for _, r, _, start, end, assigned, pick, dropped, _, _ in output["jobs"]:
            origin = at(self.paths[r], assigned)
            dist = wh.distances(tuple(start))
            report["busyS"][r-1] += dropped-assigned
            extra += dropped-assigned-dist[origin]-dist[tuple(end)]-wh.CLOCK.pick-wh.CLOCK.drop
        tracks = []
        moves = []
        length = report["endS"]+1
        for path in self.paths.values():
            p = path[:length]+[path[-1]]*max(0, length-len(path))
            tracks.append(encode(p))
            moves.append(sum(a != b for a, b in zip(p, p[1:])))
        report.update(extraS=extra, reroutes=self.reroutes, moves=moves)
        output.update(stops=self.stops, tracks=tracks)
        if "source" in data:
            output["source"] = data["source"]
            del output["orders"], output["pallets"]
        return output


def simulate(data):
    if "source" in data and "orders" not in data:
        spec = next(a for a in wh.inputs() if a["name"] == data["source"])
        data = dict(data, orders=spec["orders"])
    fleet = Fleet(data["robots"], data["stops"])
    return fleet.finish(data, wh.simulate(data, fleet=fleet))


def process(data):
    if isinstance(data, list):
        return [process(d) for d in data]
    if "cases" in data or "jams" in data:
        return dict(schema=data.get("schema", "traffic-cases/1"),
                    cases=[simulate(c) for c in data.get("cases", [])],
                    jams=[jam(c) for c in data.get("jams", [])])
    return jam(data) if "start" in data else simulate(data)


def expected_bytes():
    result = process(dict(cases=examples(), jams=jams()))
    return (json.dumps(result, allow_nan=False, separators=(",", ":"))+"\n").encode("ascii")


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", type=Path)
    cli.add_argument("--output", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args(argv)
    if args.input or args.output:
        if not args.input or not args.output or args.write:
            cli.error("Use --input and --output together without --write.")
        out = process(json.loads(args.input.read_text(encoding="utf-8-sig")))
        args.output.write_text(json.dumps(out, allow_nan=False, separators=(",", ":"))+"\n",
                               encoding="utf-8", newline="\n")
        return
    raw = expected_bytes()
    if args.write:
        FIXTURE.write_bytes(raw)
    elif raw != FIXTURE.read_bytes():
        raise ValueError("Traffic reference differs from fixture.")
    records = json.loads(raw)
    for case in records["cases"]:
        print(case["name"], *(f"{k}={case['report'][k]}" for k in ("events", "jobs", "extraS", "reroutes")))
    print("Reproduced five warehouses and twenty traffic jams.")


if __name__ == "__main__":
    main()
