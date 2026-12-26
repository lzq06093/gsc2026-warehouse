"""Independent heavy-cell policy and synthetic/offline warehouse controls."""
from __future__ import annotations

import argparse
import copy
import json
import math
from pathlib import Path

import reference_flow_gate as flow
import reference_islands as sim
import reference_run as run
from reference_orders import seeded_order

FIXTURE = flow.FIXTURE.with_name("heavy.json")
ARM = max(sim.STATIONS)
DOOR = sim.wh.PORTS[-1]


def margins(box):
    long = max(box[:2])
    w = box[3]
    return 47.5-8-w, 195.7-9.81*((0.4+long/2000)*w+2.4)


def classify(box):
    reason = sim.intake(box)
    if reason != "armLoad":
        return reason, False
    if min(margins(box)) < -1e-6:
        return "bigArm", False
    return "", True


def boarding(line, j, is_heavy):
    eligible = [p for p in line if not is_heavy(p)]
    if j == ARM:
        preferred = [p for p in line if is_heavy(p)]
        if preferred:
            return preferred[0]
    return eligible[0] if eligible else None


def top_down(boxes, layout, want):
    """Work with local item numbers, avoiding station motor planning."""
    poses = {}
    for i, x, y, z, rot in layout:
        length, width, height, weight = boxes[i-1][:4]
        if rot:
            length, width = width, length
        poses[i] = (x, y, z, length, width, height, weight, rot)
    if not want or len(set(want)) != len(want) or not set(want) <= set(poses):
        raise ValueError("Missing or duplicate target")
    lifted = set(want)
    for i in want:
        lifted.update(run.above(poses, i))
    sequence = sorted(lifted, key=lambda i: (-(poses[i][2]+poses[i][5]), *poses[i][:2], i))
    decks = [{i: row for i, row in poses.items() if i not in lifted}]
    moves, returned, held, elapsed = [], [], [], 0

    def record(kind, i, number, row):
        moves.append(dict(kind=kind, item=next(j for j, r in enumerate(layout, 1) if r[0] == i), pallet=number, xyzMm=row[:3], rotationDeg=row[7], elapsedS=elapsed))

    for i in sequence:
        elapsed += sim.CLOCK.place
        record("Extract" if i in want else "Buffer", i, 1, poses[i])
        if i in want:
            returned.append((i, elapsed))
        else:
            held.append(i)
    for i in reversed(held):
        length, width, height, weight = boxes[i-1][:4]
        for number in range(1, len(decks)+2):
            if number > len(decks):
                decks.append({})
                elapsed += sim.CLOCK.swap
            deck = decks[number-1]
            old = (poses[i][:6], poses[i][7]) if number == 1 else None
            here = next(run.spots([a[:6] for a in deck.values()], (length, width, height), (0, 90),
                                  sum(a[6] for a in deck.values()), weight, old), None)
            if here:
                elapsed += sim.CLOCK.place
                deck[i] = (*here[:6], weight, here[6])
                record("PlaceBack", i, number, deck[i])
                break
            if not deck:
                raise ValueError("No stable placement on an empty pallet")
    final = [[[i, *pose[:3], pose[7]] for i, pose in deck.items()] for deck in decks]
    return True, elapsed, returned, final, moves, []


class Zone:
    """Separate classification, support and priority decisions from the legacy event engine."""

    def __init__(self, rows, who):
        accepted = {b: classify(row) for b, row in rows.items()}
        self.reason = {b: entry[0] for b, entry in accepted.items()}
        self.boxes = {b for b, entry in accepted.items() if entry[1]}
        self.orders = {who[b] for b in self.boxes}
        self.log = []
        self.regular = 0

    @staticmethod
    def extractor(j):
        return top_down if j == ARM else flow.arm_result

    def lane(self, queue, station, order):
        return boarding(queue, station, lambda p: order(p) in self.orders)

    def charge(self, station, owner, duration):
        if station == ARM and owner not in self.orders:
            self.regular += duration

    def describe(self, names):
        return dict(admissions=self.log, ordinaryS=self.regular,
                    boxes=sorted(self.boxes), heavyOrders=[name in self.orders for name in names])



def patterned(s, pattern):
    ranks = flow.rank_list(s, "gate")
    return {rank: ((300, 200, 150, 22 if pattern & (1 << j) else 3), (300, 200, 150, 3))
            for j, rank in enumerate(ranks)}


def synthetic(source, s, n):
    ref = flow.build(source, s, "gate", zone=Zone)
    return dict(index=n, boxes=[source[k] for k in ref["plan"]["ranks"]], reference=ref)


def fixture():
    cases = [synthetic(patterned(s, pat), s, i) for i, (s, pat) in enumerate(
        [(1, 1), (2, 1), (8, 1), (9, 7), (19, 7), (20, 0), (18, 7)], 1)]
    return sim.json_bytes(dict(schema="heavy/1", cases=cases))


def random_case(n):
    rng = iter(seeded_order(300, 20273600+n))
    s = (1, 2, 8, 9)[next(rng) % 4]
    heavy = set(seeded_order(5, 20275600+n)[:(n-1) % 6])
    source = {}
    for j, rank in enumerate(flow.rank_list(s, "gate"), 1):
        length = 260+10*(next(rng) % 13)
        height = 110+10*(next(rng) % 10)
        lo, hi = 0., 25.
        for _ in range(50):
            pivot = (lo+hi)/2
            if sim.wh.motion.margin(pivot, height) >= -1e-6:
                lo = pivot
            else:
                hi = pivot
        fork = (195.7/9.81-2.4)/(.4+length/2000)
        if j in heavy:
            mass = [hi+.001, (hi+fork)/2, fork-.001][next(rng) % 3]
        else:
            mass = [lo-.001, fork+.001, 39.501, 5][next(rng) % 4]
        test = (length, 210, height, round(mass, 6))
        assert classify(test)[1] == (j in heavy)
        boxes = [test, (260, 200, 120, 3), (200, 170, 140, 2)]
        source[rank] = tuple(boxes[k-1] for k in seeded_order(3, 20277600+10*n+j))
    return synthetic(source, s, n)


def batch(path):
    from concurrent.futures import ProcessPoolExecutor
    counts = [0]*6
    with path.open("x", encoding="ascii", newline="\n") as dest, ProcessPoolExecutor(6) as pool:
        for case in pool.map(random_case, range(1, 1009), chunksize=4):
            print(json.dumps(case, separators=(",", ":"), allow_nan=False), file=dest)
            counts[len(case["reference"]["report"]["heavyZone"]["boxes"])] += 1
    print(f"Synthetic cases={sum(counts)}, distribution by heavy count={counts}")


def check(raw, expected, *, fixed=False):
    d = flow.normalized(raw)
    why = flow.difference(d, expected)
    flow.require(not why, f"Independent flow mismatch: {why}")
    if "heavyZone" in d["report"]:
        zone = dict(d["report"]["heavyZone"])
        for key in ("admissions", "boxes", "heavyOrders"):
            zone[key] = flow.items(zone[key])
        d["report"]["heavyZone"] = zone
        flow.require(0 <= zone["ordinaryS"] <= d["report"]["arms"][ARM-1]["busyS"], "bad utilization")
    for k in expected["report"]:
        flow.require(flow.packing.same(d["report"][k], expected["report"][k]), f"report {k}")
    flow.require(d["report"].keys() == expected["report"].keys(), "report keys")
    flow.require(len(d["calls"]) == len(expected["calls"]), "extraction count")
    for i, (a,b) in enumerate(zip(d["calls"], expected["calls"], strict=True)):
        if b["station"] == ARM and "heavyZone" in expected["report"]:
            flow.require(a["topDown"] is True and a["outcome"] == "ready" and a["same"], "extraction status")
            for key in b:
                got = flow.items(a[key]) if key in ("wanted", "members", "steps") else a[key]
                flow.require(flow.packing.same(got, b[key]), f"top-down extraction {i} differs at {key}")
        else:
            flow.step_match(a, b, f"call {i}")
    flow.replay(d, fixed=fixed)
    flow.require(flow.packing.same(d["conditions"], flow.conditions(d, True)), "independent verdict")
    return d


def compare_random(source, paths):
    raw = {row["index"]: row["reference"] for row in map(json.loads, source.read_bytes().splitlines())}
    flow.require(sorted(raw) == list(range(1, 1009)), "Missing synthetic input")
    counts = dict(warehouses=0, events=0, trips=0, replays=0, topDown=0, heavyBoxes=0, rejects=0)
    for path in paths:
        with path.open("rb") as stream:
            for row in map(json.loads, stream):
                d = check(row["data"], raw.pop(row["index"]))
                flow.require(all(d["conditions"]), f"Check {row['index']} failed")
                counts["warehouses"] += 1
                counts["events"] += len(d["events"])
                counts["trips"] += len(d["jobs"])
                counts["replays"] += len(d["calls"])
                counts["topDown"] += sum(x["station"] == ARM for x in d["calls"])
                counts["heavyBoxes"] += len(d["report"]["heavyZone"]["boxes"])
                counts["rejects"] += d["report"]["handoffs"]["bigArm"]
    flow.require(not raw, "Missing synthetic result")
    print(json.dumps(counts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--random", type=Path)
    modes.add_argument("--compare", nargs="+", type=Path)
    args = parser.parse_args()
    if args.random:
        batch(args.random)
    elif args.compare:
        compare_random(args.compare[0], args.compare[1:])
    else:
        flow.require(FIXTURE.read_bytes() == fixture(), "Heavy-zone fixture differs")
        print("Seven heavy-zone controls reproduced.")


if __name__ == "__main__":
    main()
