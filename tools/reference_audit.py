"""Independent multi-pallet replay of recall episodes."""
from itertools import product, pairwise
import argparse
import json
import math
from pathlib import Path

import fixture_check
import reference_arm as arm
import reference_move as geom
import reference_safety as static
import reference_run as episodes

FILE = Path(__file__).resolve().parents[1]/"tests"/"fixtures"/"audit_expected.json"
SHELF = [(0, 0, 0), *episodes.TABLES]
EXTRA = (1000, -300, 0, 150, 150, 900)


def points(q, payload):
    bends = geom.ends(q)
    yield from bends
    tip = bends[-1]
    c, s = arm.trig(q[0]-90-q[5])
    for solid in geom.held_boxes(payload):
        for x, y, z in product(*zip(solid[:3], solid[3:])):
            yield tip[0]+c*x-s*y, tip[1]+s*x+c*y, tip[2]+z


def segment(a, b, yaw, load):
    if yaw is None:
        ratio = max(abs(x-y) for x, y in zip(a, b))/5
        def at(t):
            return [x*(1-t)+y*t for x, y in zip(a, b)]
    else:
        first, last = geom.ends(a)[-1], geom.ends(b)[-1]
        ratio = abs(last[2]-first[2])/20
        def at(t):
            return geom.posture((*first[:2], first[2]*(1-t)+last[2]*t), yaw)
    count = max(1, math.ceil(ratio-1e-9))
    while True:
        row = [a]+[at(i/count) for i in range(1, count)]+[b]
        samples = [tuple(points(q, load)) for q in row]
        if all(math.dist(p, r) <= 20+1e-6 for left, right in pairwise(samples)
               for p, r in zip(left, right, strict=True)):
            return row
        count *= 2


def clearance(q, load, obstacles):
    bends = geom.ends(q)
    yaw = q[0]-q[5]-90
    c, s = arm.trig(yaw)
    local = [geom.transform(p, bends[-1], c, s) for p in bends[:6]]
    boxes = [geom.limits(b) for b in obstacles]
    held = geom.held_boxes(load)
    r = geom.RADII
    outside = math.inf
    for i in range(7, 0, -1):
        envelope = geom.bounds(bends[i], bends[i+1])
        for b in boxes:
            if geom.bound(envelope, b) < outside+r[i]:
                outside = min(outside, geom.nearest_segment_box(bends[i], bends[i+1], b)-r[i])
    inside = min(geom.nearest_segment_box(local[i], local[i+1], b)-r[i]
                 for i in range(5) for b in held)
    self_gap = min(geom.nearest_segments(bends[i], bends[i+1], bends[j], bends[j+1])-r[i]-r[j]
                   for i, j in geom.PAIRS)
    return outside, inside, self_gap, geom.overlap(bends[-1], yaw, load, obstacles)


def faults(deck, store, masses):
    stacks = [list(deck.items()), [], []]
    for i, b in store.items():
        stacks[1 if b[0] >= 0 else 2].append((i, b))
    total = 0
    for boxes, base in zip(stacks, SHELF, strict=True):
        if not boxes:
            continue
        rows = tuple(tuple(b[k]-base[k] for k in range(3))+tuple(b[3:])+(masses[i],)
                     for i, b in boxes)
        outside = any(b[j] < 0 or b[j]+b[j+3] > limit for b in rows
                      for j, limit in enumerate((1200, 800, 1500)))
        overlap = any(all(min(a[k]+a[k+3], b[k]+b[k+3]) > max(a[k], b[k])
                          for k in range(3)) for i, a in enumerate(rows) for b in rows[:i])
        total += outside or overlap or not static.balanced(rows)
    return total


def tip_error(q, b):
    xyz = geom.ends(q)[-1]
    return any(abs(x-y) > 1e-6 for x, y in zip(xyz, geom.center(b)))


def replay(rows, history, final, extra=()):
    deck = {i: tuple(b[:6]) for i, b in enumerate(rows, 1)}
    masses = {i: b[6] for i, b in enumerate(rows, 1)}
    store, returned = {}, set()
    last = geom.posture(geom.HOME, 0)
    samples = collisions = unstable = mismatches = 0
    minima = [math.inf]*3
    penetration = [-math.inf]*2
    def inspect(path, yaw, payload, obstacles):
        nonlocal last, mismatches, samples, minima
        mismatches += max(abs(x-y) for x, y in zip(last, path[0])) > 1e-9
        last = path[-1]
        hit = False
        for a, b in pairwise(path):
            for q in segment(a, b, yaw, payload):
                samples += 1
                x, y, z, d = clearance(q, payload, obstacles)
                minima = list(map(min, minima, (x, y, z)))
                line = int(yaw is not None)
                penetration[line] = max(penetration[line], d)
                hit |= x < 11 or y < 22 or z < 22 or d > (1e-6 if line else -11)
        return hit

    decks, current, away = {1: deck}, 1, None
    home = last
    for index, (move, plan) in enumerate(history):
        kind = move["kind"]
        if kind == "NewPallet":
            mismatches += move["pid"] != len(decks)+1 or away is not None
        else:
            mismatches += move["pid"] != current
        if kind in ("NewPallet", "Close"):
            mismatches += max(abs(x-y) for x, y in zip(last, home)) > 1e-9
            if kind == "NewPallet":
                if any(m["pid"] == current for m, _ in history[index+1:]):
                    away = (current, deck.copy())
                current = move["pid"]
                decks[current] = deck = {}
            elif away:
                current, frozen = away
                deck = decks[current]
                mismatches += deck != frozen
                away = None
            continue
        if kind == "Home":
            obs = geom.FIXED+list(extra)+list(deck.values())+list(store.values())
            hit = False
            for path in plan["legs"][:-1]:
                hit |= inspect(path, last[0]-90-last[5], (), obs)
            collisions += inspect(plan["legs"][-1], None, (), obs) or hit
            continue
        if not move["box"]:
            continue
        i = move["box"]
        src, dst = move["source"], move["dest"]
        prior = (store if i in store else deck).pop(i)
        mismatches += prior != src
        unstable += faults(deck, store, masses)
        others = geom.FIXED+list(extra)+list(deck.values())+list(store.values())
        start, finish = plan["yawDeg"]
        load = src[3:] if start % 180 == 0 else (src[4], src[3], src[5])
        sides = load if finish % 180 == 0 else (load[1], load[0], load[2])
        mismatches += sides != dst[3:] or abs((finish-start)/90-round((finish-start)/90)) > 1e-9
        mismatches += tip_error(plan["legs"][1][-1], src)
        mismatches += tip_error(plan["legs"][4][-1], dst)
        collision = False
        for k, path in enumerate(plan["legs"]):
            joint = k in (0, 3)
            yaw = None if joint else (start if k < 3 else finish)
            obstacles = others+([src] if k < 2 else [dst] if k == 5 else [])
            collision |= inspect(path, yaw, load if 2 <= k <= 4 else (), obstacles)
        collisions += collision
        if move["kind"] == "Extract":
            returned.add(i)
            mismatches += (dst[0]+dst[3]/2, dst[1]+dst[4]/2, dst[2]) != geom.RETURN
        elif move["kind"] == "PlaceBack":
            deck[i] = dst
        else:
            store[i] = dst
        unstable += faults(deck, store, masses)
    expected = final["decks"]
    mismatches += set(decks) != set(expected) or final["active"] != current
    for i in masses:
        owners = [(p, d[i]) for p, d in decks.items() if i in d]
        mismatches += len(owners)+(i in store)+(i in returned) != 1
        mismatches += (owners != [(p, d[i]) for p, d in expected.items() if i in d]
                       or store.get(i) != final["store"].get(i) or (i in returned) != (i in final["returned"]))
    if not final["handed"]:
        mismatches += len(final["requested"]-returned)
    return dict(poses=samples, collisions=collisions, unstable=unstable, mismatches=mismatches,
                linkMm=minima[0], linkHeldMm=minima[1], linkLinkMm=minima[2],
                carryMm=penetration[0], verticalMm=penetration[1])


def example(label):
    args = dict(zip("ABCDEFGHIJKLMNOPQR".replace("O", ""), [*episodes.cases(), *episodes.extra_cases()],
                    strict=True))[label]
    history, final = [], {}
    result, _ = episodes.run(*args, trace=history, snapshot=final)
    result["name"] = label
    result["audit"] = {k: v if math.isfinite(v) else None
                       for k, v in replay(args[0], history, final).items()}
    return result


LABELS = "ABCDEFGHIJKLMNPQR"
CONTROLS = "KLMNPQ"
NEW = FILE.with_name("new_pallet_expected.json")


def control_source(examples):
    """Keep the stage self-contained. It cannot depend on the S1 test tree."""
    lines = ["function ref = control(index)", "% Generated by reference_audit.py from synthetic geometry.",
             "switch index"]
    for i, name in enumerate(CONTROLS, 1):
        case = examples[name]
        lines += [f"    case {i}", "        data = [ ..."]
        text = json.dumps(case, separators=(",", ":"), allow_nan=False)
        lines += ["            '"+text[k:k+100]+"' ..." for k in range(0, len(text), 100)]
        lines += ["            ];"]
    return "\n".join(lines+["end", "ref = jsondecode(data);", "end", ""])


def example_set():
    """Recompute all 17 cases, including the six control projections, without writing files."""
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=8) as pool:
        results = dict(zip(LABELS, pool.map(example, LABELS), strict=True))
    data = (json.dumps(results, separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")
    assert len(data) <= 128*1024
    return results, data


def generate_examples():
    results, data = example_set()
    NEW.write_bytes(data)
    probe = FILE.parents[2]/"src"/"+rap"/"probeS7.m"
    before, cut, _ = probe.read_text(encoding="ascii").partition("function ref = control(index)")
    assert cut
    probe.write_text(before+control_source(results), encoding="ascii", newline="\n")


def boundary():
    plan, _ = geom.plan((0, 0, 200, 600, 400, 200), (1200, -450, 0, 600, 400, 200), 8,
                        [(0, 0, 0, 600, 400, 200), (650, 0, 0, 300, 400, 230)],
                        geom.posture(geom.HOME, 0))
    return {k: plan[k] for k in ("route", "flangeZMm", "heldMm", "linkMm", "endDeg")}


def fixture():
    result = {"boundary": boundary()}
    for label, args in zip("ABCDEFGHIJ", episodes.cases(), strict=True):
        if label in "ADEGI":
            history, final = [], {}
            episodes.run(*args, trace=history, snapshot=final)
            result[label] = replay(args[0], history, final)
            if label == "A":
                result["obstacle"] = replay(args[0], history, final, [EXTRA])
    return result


def expected_bytes():
    return (json.dumps(fixture(), indent=2, allow_nan=False)+"\n").encode("ascii")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--examples", action="store_true")
    args = cli.parse_args()
    if args.examples:
        generate_examples()
        raise SystemExit
    content = expected_bytes()
    print(content.decode())
    if args.write:
        FILE.write_bytes(content)
    else:
        fixture_check.check(FILE.name, FILE.read_bytes(), content)
