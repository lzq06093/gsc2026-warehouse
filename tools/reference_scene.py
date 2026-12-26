"""Independent, read-only projection of recorded two-arm warehouse histories."""
import argparse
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
    tracks = [positions(traffic.HOMES[i], s, times) for i, s in enumerate(case["tracks"], 1)]
    moves = defaultdict(list)
    changes = defaultdict(list)
    leaving = defaultdict(list)
    intervals = {j: [] for j in STATIONS}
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
    problem = {j: [f"Q{j}-P01", 0] for j in STATIONS}
    docked = 0
    scenes = []
    for t in times:
        while now is not None and now <= t:
            for kind, actor, box, pid, place, outcome in moves[now]:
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
        for j in STATIONS:
            ix = bisect_right(starts[j], t)-1
            spans = intervals[j]
            arms.append(list(spans[ix][2:]) if ix >= 0 and t < spans[ix][1] else ["idle", "", ""])
        occupancy = Counter(where.values())
        pallets = [[p, deck[p], held.get(p, occupancy[p])] for p in sorted(deck)]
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
    return dict(name=case["name"], scenes=scenes)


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
    args = cli.parse_args(argv)
    if args.input or args.output:
        if args.write or not (args.input and args.output):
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


if __name__ == "__main__":
    main()
