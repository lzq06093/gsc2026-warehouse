"""Independent, read-only projection of recorded two-arm warehouse histories."""
import argparse
import base64
import gzip
import reference_islands as islands
from bisect import bisect_right
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from reference_two_arms import CLOCK, SCAN, STATIONS, encode, traffic, wh


FIX = Path(__file__).resolve().parents[1]/"tests"/"fixtures"
GROUPS = {
    "scene_expected": ("single-box-mismatch-then-asked", "problem-pallet-full-while-taking-out",
                       "two-new-pallets", "truck-while-second-part-returns"),
    "scene_more": ("problem-pallet-full-at-scan", "mix-277", "mix-1282", "busy-warehouse"),
}


def positions(start, encoded, times):
    """Advance only over route segments that precede a sample."""
    x, y = start
    steps = {"E": (1, 0), "W": (-1, 0), "N": (0, 1), "S": (0, -1), ".": (0, 0)}
    moves = iter(re.findall(r"(\d+)([EWNS.])", encoded))
    moved = left = dx = dy = 0
    for at in times:
        while moved < at:
            if not left:
                segment = next(moves, None)
                if segment is None:
                    break
                left = int(segment[0])
                dx, dy = steps[segment[1]]
            n = min(left, at-moved)
            x += n*dx
            y += n*dy
            moved += n
            left -= n
        yield x, y


def reconstruct(case):
    times = case["times"]
    if any(type(t) is not int or not 0 <= t <= case["report"]["endS"] for t in times) or any(
            a >= b for a, b in zip(times, times[1:])):
        raise ValueError("rap:SceneInput")
    ids = [f"{o['orderId']}-{i:03}" for o in case["orders"] for i in range(1, len(o["boxes"])+1)]
    island = case.get("layout") == "islands"
    stations = islands.STATIONS if island else STATIONS
    homes = islands.HOMES if island else traffic.HOMES
    if island:
        service_spans = handlers(case)
        queues = {k: [] for k in (*islands.DOORS, *islands.RACK_IN.values(), *islands.RACK_OUT.values())}
    tracks = [positions(homes[i], s, times) for i, s in enumerate(case["tracks"], 1)]
    moves = defaultdict(list)
    changes = defaultdict(list)
    leaving = defaultdict(list)
    intervals = {j: [] for j in stations}
    scanned = {}
    calls = iter(case["arm"])
    for row in case["events"]:
        _, t, kind, actor, box, pid, _, place, outcome = row.split("|")
        t = int(t)
        moves[t].append((kind, actor, box, pid, place, outcome))
        if kind not in ("Scan", "Sort", "Place", "Fetch", "NewPallet", "Recall"):
            continue
        arm = int(actor[1:])
        action = kind.lower()
        if kind == "Scan":
            start = t-SCAN
            scanned[actor, box] = t
        elif kind in ("Sort", "Place"):
            start = scanned[actor, box]
        elif kind == "Fetch":
            start = t-CLOCK.convey
            leaving[start].append(pid)
        elif kind == "NewPallet":
            start = t-CLOCK.swap
            action = "swap"
        else:
            call = next(calls)
            if (call["station"], call["palletId"]) != (arm, pid):
                raise ValueError("Arm history disagrees with the recall")
            start, action = call["timeS"], "take"
        intervals[arm].append((start, t, action, box, pid))
    starts = {j: [s[0] for s in ranges] for j, ranges in intervals.items()}
    for t, pid, why, _, layout in case["decks"]:
        if why in ("extra", "closed"):
            changes[t].append((pid, why, layout))
    moments = iter(sorted(set(moves) | set(changes) | set(leaving)))
    now = next(moments, None)
    where = dict.fromkeys(ids, "")
    deck, held, load, failed = {}, {}, {}, set()
    problem = {j: [f"Q{j}-P01", 0] for j in stations}
    docked = 0
    scenes = []
    for t in times:
        while now is not None and now <= t:
            for kind, actor, box, pid, place, outcome in moves[now]:
                if island and kind in ("Pick", "Drop", "Unload", "Shelve", "Retrieve"):
                    old = where[box]
                    if old in queues:
                        if queues[old].pop(0) != box:
                            raise ValueError("Invalid belt sequence")
                    if place in queues:
                        queues[place].append(box)
                    where[box] = place
                if kind in ("Pick", "Drop", "BoxArrival", "Sort", "Return", "Place"):
                    where[box] = place
                if kind == "Pick":
                    load[actor] = box
                elif kind == "Drop":
                    del load[actor]
                elif kind == "RobotFailure":
                    failed.add(actor)
                elif kind == "RobotRecovery":
                    failed.remove(actor)
                elif kind in ("Sort", "Return"):
                    j = int(actor[1:])
                    old, count = problem[j]
                    problem[j] = [place, 1+count if old == place else 1]
                elif kind in ("Place", "Recall", "Fetch"):
                    if outcome == "empty":
                        del deck[pid]
                    elif outcome == "handedToHuman":
                        deck[pid] = "HOLD"
                        held[pid] = sum(p == pid for p in where.values())
                        for b in where:
                            if where[b] == pid:
                                where[b] = "HOLD"
                    else:
                        deck[pid] = "MOVE" if outcome == "closed" else actor
                elif kind in ("Convey", "Load"):
                    deck[pid] = place
                elif kind == "TruckReady":
                    docked = 1
                elif kind == "Depart":
                    docked = 0
                    sent = {p for p in deck if deck[p] == "TRUCK"}
                    for b in where:
                        if where[b] in sent:
                            where[b] = None
                    for p in sent:
                        del deck[p]
            for pid, why, layout in changes[now]:
                deck[pid] = "MOVE"
                if why == "extra":
                    for index, *_ in layout:
                        where[f"{pid.rsplit('-P', 1)[0]}-{index:03}"] = pid
            for pid in leaving[now]:
                deck[pid] = "MOVE"
            now = next(moments, None)
        robots = []
        for r, track in enumerate(tracks, 1):
            robot = f"R{r}"
            robots.append([*next(track), load.get(robot, ""), int(robot in failed)])
        arms = []
        for j in stations:
            ix = bisect_right(starts[j], t)-1
            spans = intervals[j]
            arms.append(list(spans[ix][2:]) if ix >= 0 and t < spans[ix][1] else ["idle", "", ""])
        occupancy = Counter(where.values())
        pallets = [[p, deck[p], held.get(p, occupancy[p])] for p in sorted(deck)]
        if island:
            counts = island_counts(occupancy, deck)
        else:
            counts = [0]*10
            for place, amount in occupancy.items():
                if place is None:
                    index = 9
                elif place in deck:
                    index = 5
                elif place in wh.PORTS:
                    index = 1
                elif place in wh.RACKS:
                    index = 2
                elif place.startswith("F"):
                    index = 4
                elif place.startswith("Q"):
                    index = 6
                elif re.fullmatch(r"R\d+", place):
                    index = 3
                else:
                    index = {"": 0, "RET": 7, "HOLD": 8}[place]
                counts[index] += amount
        pending = [b for b, at, _, _, end, _ in case["requests"] if at <= t and (end is None or t < end)]
        scenes.append(dict(timeS=t, robots=robots, arms=arms, pallets=pallets, problem=list(problem.values()),
                           truck=docked, pending=pending, counts=counts, boxes=[[b, p] for b, p in where.items() if p]))
        if island:
            extras(scenes[-1], service_spans, queues)
    return dict(name=case["name"], scenes=scenes)


def handlers(case):
    """Derive service spans and sources from recorded completions."""
    spans = []
    prior_slot = {}
    for line in case["events"]:
        _, finish, kind, arm, box, _, _, place, result = line.split("|")
        if kind not in ("Unload", "Shelve", "Retrieve"):
            continue
        if kind == "Unload":
            action, source, duration = "unload", "", islands.HANDLE
        elif kind == "Shelve":
            prior_slot[box] = place
            action, source, duration = "shelve", place, islands.RACK
        elif result == "passed":
            action, source, duration = "pass", arm+"-IN", islands.RACK
        else:
            action, source, duration = "retrieve", prior_slot.pop(box), islands.RACK
        spans.append((int(finish)-duration, int(finish), arm, action, box, source))
    return spans


def island_counts(occupancy, deck):
    counts = [0]*13
    fixed = {"": 0, None: 12, "RET": 10, "HOLD": 11}
    for address, qty in occupancy.items():
        if address in fixed:
            index = fixed[address]
        elif address in deck:
            index = 8
        elif address in wh.PORTS:
            index = 1
        elif address in islands.DOORS:
            index = 2
        elif address in islands.RACK_IN.values():
            index = 4
        elif address in islands.SLOTS:
            index = 5
        elif address in islands.RACK_OUT.values():
            index = 6
        else:
            index = {"R": 3, "F": 7, "Q": 9}[address[0]]
        counts[index] += qty
    return counts


def extras(scene, spans, queues):
    doors = [["idle", ""] for _ in islands.DOORS]
    racks = [["idle", "", ""] for _ in islands.ISLANDS]
    for start, finish, arm, action, box, slot in spans:
        if start <= scene["timeS"] < finish:
            j = int(arm[1:])-1
            if action == "unload":
                doors[j] = [action, box]
            else:
                racks[j] = [action, box, slot]
    scene.update(doors=doors, racks=racks, belts=[[name, *line] for name, line in queues.items()])


def sample_times(case, cap=80, exact=False):
    events = sorted({int(row.split("|")[1]) for row in case["events"]})
    pool = sorted(set(events) | {(a+b)//2 for a, b in zip(events, events[1:])})
    if exact and len(pool) < cap:
        pool = range(case["report"]["endS"]+1)
    if len(pool) <= cap:
        return list(pool)
    return [pool[j*(len(pool)-1)//(cap-1)] for j in range(cap)]


def island_lines(cases, cap=80, exact=False):
    for case in cases:
        times = sample_times(case, cap, exact)
        yield encode([case["name"], times])
        for s in reconstruct(dict(case, times=times, layout="islands"))["scenes"]:
            yield encode(s)


def island_controls():
    # Lossless storage of every projected field, including all empty belts.
    for j, names in enumerate((("islands_expected",), ("islands_more", "island_film")), 1):
        cases = [x for name in names for x in json.loads((FIX/(name+".json")).read_bytes())["cases"]]
        path = FIX/f"island_scenes_{j}.json"
        raw = b"".join(island_lines(cases))
        yield path, cases, raw


def pack(raw):
    payload = base64.b64encode(gzip.compress(raw, compresslevel=9, mtime=0)).decode("ascii")
    return encode(dict(schema="island-scenes/1", encoding="gzip+base64", data=payload))


def unpack(record):
    obj = json.loads(record)
    if obj["schema"] != "island-scenes/1" or obj["encoding"] != "gzip+base64":
        raise ValueError("Unexpected scene format")
    return gzip.decompress(base64.b64decode(obj["data"], validate=True))


def external(files, output):
    all_cases = [x for path in files for x in json.loads(path.read_bytes())["cases"]]
    subset = all_cases[:996:5]
    assert len(subset) == 200
    with output.open("xb") as f:
        f.writelines(island_lines(subset, 20, True))
    print(output.name, "200 warehouses, 4000 samples")


def process(data):
    return dict(schema="scene/1", cases=[reconstruct(c) for c in data["cases"]])


def controls():
    by_name = {c["name"]: c for name in ("two_arm_expected", "two_arm_more", "scene_film")
               for c in json.loads((FIX/(name+".json")).read_bytes())["cases"]}
    for output, names in GROUPS.items():
        records = []
        for name in names:
            case = by_name[name]
            times = sorted({int(e.split("|")[1]) for e in case["events"]})
            if name == "busy-warehouse":
                samples = [0, 300, 900, 1338, 1500, 1799, 1800, 2400, 3600]
            else:
                if name == "mix-1282":
                    times = times[::2]
                samples = sorted({max(t-delta, 0) for t in times for delta in (0, 1)})
            records.append(dict(case, times=samples))
        yield FIX/(output+".json"), dict(cases=records)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", type=Path)
    cli.add_argument("--output", type=Path)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--external", type=Path, nargs=2)
    cli.add_argument("--write-islands", action="store_true")
    args = cli.parse_args(argv)
    if args.external:
        if not args.output or args.write or args.write_islands or args.input:
            cli.error("External mode needs two paths and one fresh output file.")
        external(args.external, args.output)
        return
    if args.input or args.output:
        if args.write or args.write_islands or not (args.input and args.output):
            cli.error("Supply both paths without --write.")
        args.output.write_bytes(encode(process(json.loads(args.input.read_text(encoding="utf-8-sig")))))
        return
    for path, sample in controls():
        result = process(sample)
        raw = encode(result)
        if len(raw) > 131072:
            raise ValueError("Oversize fixture")
        if args.write:
            path.write_bytes(raw)
        elif raw != path.read_bytes():
            raise ValueError(f"Scene comparison failed for {path.name}")
        print(path.name, len(result["cases"]), "warehouses,", sum(len(c["scenes"]) for c in result["cases"]), "scenes")

    for path, cases, raw in island_controls():
        if args.write_islands:
            content = pack(raw)
            if len(content) > 131072:
                raise ValueError("Oversize fixture")
            path.write_bytes(content)
        if raw != unpack(path.read_bytes()):
            raise ValueError(f"Scene comparison failed for {path.name}")
        print(path.name, len(cases), "warehouses,", raw.count(b"\n")-len(cases), "scenes")


if __name__ == "__main__":
    main()
