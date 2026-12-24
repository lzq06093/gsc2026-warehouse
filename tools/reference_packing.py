"""Independent exact geometry reference for P1 T3. Inputs are synthetic millimetres."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
import re

from reference_orders import seeded_order

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = ROOT / "tests" / "fixtures" / "packing_expected.json"


def config_numbers():
    source = (ROOT / "src" / "+rap" / "config.m").read_text(encoding="utf-8")
    values = dict(re.findall(r"(?m)^c\.(\w+)\s*=\s*([^;]+);", source))
    deck = tuple(int(n) for n in values["palletSizeMm"].strip("[]").split())
    return (deck, int(values["maxHeightMm"]), int(values["maxWeightKg"]),
            F(values["minSupportRatio"]), F(values["toleranceMm"]))


DECK, HEIGHT, WEIGHT, MINIMUM, TOL = config_numbers()


def rectangle(box):
    x, y, _, w, d, _ = box
    return ((x, y), (x+w, y), (x+w, y+d), (x, y+d))


def edges(points):
    return zip(points, points[1:] + points[:1])


def turn(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def squared(a, b):
    return (a[0]-b[0])**2 + (a[1]-b[1])**2


def inside(p, polygon, margin=F(0)):
    if len(polygon) < 3:
        return False
    for a, b in edges(polygon):
        cross = turn(a, b, p)
        if cross < 0 or cross**2 < margin**2 * squared(a, b):
            return False
    return True


def intersections(polygon, base):
    """Enumerate contained vertices and all pairwise segment intersections."""
    if not polygon:
        return set()
    points = {p for p in polygon if inside(p, base)}
    points.update(p for p in base if inside(p, polygon))
    for a, b in edges(polygon):
        for c, d in edges(base):
            one, two = turn(c, d, a), turn(c, d, b)
            # Collinear intersections are already covered by endpoint inclusion.
            if one == two or one*two > 0 or turn(a, b, c)*turn(a, b, d) > 0:
                continue
            t = F(one, one-two)
            points.add(tuple(x + t*(y-x) for x, y in zip(a, b)))
    return points


def wrap(points):
    """Jarvis march with a farthest-point tie break. All turns are exact."""
    unique = []
    for p in sorted(points):
        if all(squared(p, q) > TOL**2 for q in unique):
            unique.append(p)
    if len(unique) < 3:
        return ()
    hull = []
    at = unique[0]
    while True:
        hull.append(at)
        nxt = next(x for x in unique if x != at)
        for q in unique:
            orientation = turn(at, nxt, q)
            if orientation < 0 or (orientation == 0 and squared(at, q) > squared(at, nxt)):
                nxt = q
        if nxt == hull[0]:
            break
        at = nxt
    return tuple(hull) if len(hull) >= 3 else ()


def contact_area(a, b):
    area = 1
    for i in (0, 1):
        span = min(a[i]+a[i+3], b[i]+b[i+3])-max(a[i], b[i])
        if span <= TOL:
            return 0
        area *= span
    return area


@dataclass(frozen=True)
class SupportRules:
    top_only: bool = False
    direct_only: bool = False
    center: bool = True
    ratio: bool = True
    minimum: F = MINIMUM
    strict: bool = False


def support(placed, inherited, box, rules=SupportRules()):
    base = rectangle(box)
    center = (box[0]+F(box[3], 2), box[1]+F(box[4], 2))
    if abs(box[2]) <= TOL:
        return base, F(1), True, True
    points = set()
    direct = False
    area = 0
    for lower, poly in zip(placed, inherited, strict=True):
        if abs(lower[2]+lower[5]-box[2]) > TOL:
            continue
        overlap = contact_area(box, lower)
        if overlap:
            area += overlap
            direct |= inside(center, rectangle(lower))
            points.update(intersections(rectangle(lower) if rules.top_only else poly, base))
    hull = wrap(points)
    ratio = F(area, box[3]*box[4])
    covered = ratio > rules.minimum if rules.strict else ratio >= rules.minimum
    stable = direct if rules.direct_only else inside(center, hull, TOL)
    ok = (covered or not rules.ratio) and (stable or not rules.center)
    return hull, ratio, ok, stable


def clear_of_edges(box, polygon):
    p = (box[0]+F(box[3], 2), box[1]+F(box[4], 2))
    return all(turn(a, b, p)**2 >= F(1, 100)**2 * squared(a, b) for a, b in edges(polygon))


@lru_cache(maxsize=None)
def prefix_polygons(placed):
    inherited = []
    for i, box in enumerate(placed):
        poly, _, ok, _ = support(placed[:i], inherited, box)
        if not ok or not clear_of_edges(box, poly):
            raise ValueError("Unstable or ambiguous support fixture prefix")
        inherited.append(poly)
    return tuple(inherited)


def support_inputs():
    draws = iter(seeded_order(2048, 20261226))

    def pick(low, high):
        return low + next(draws) % (high-low+1)

    # Offset, rotate or reflect a complete stack. Dimensions remain integral.
    def transform(boxes):
        flip = pick(0, 1)
        max_x = max(b[0]+b[3] for b in boxes)
        max_y = max(b[1]+b[4] for b in boxes)
        swap = max_x <= DECK[1] and pick(0, 1)
        x0 = pick(0, DECK[0]-(max_y if swap else max_x))
        y0 = pick(0, DECK[1]-(max_x if swap else max_y))
        out = []
        for x, y, z, w, d, h in boxes:
            if flip:
                x = max_x-x-w
            if swap:
                x, y, w, d = y, x, d, w
            out.append((x+x0, y+y0, z, w, d, h))
        return tuple(out)

    for i in range(12):
        h, t = pick(60, 170), pick(70, 190)
        lower = [(0, 0, 0, 800, 400, h), (0, 0, h, 1000, 400, t)]
        for x, y, w in ((pick(50, 500), 320, 250),
                        (pick(60, 450), 321+i, 300),
                        (pick(705, 760), pick(5, 250), 300),
                        (pick(770, 794), pick(5, 250), 300)):
            yield transform(lower + [(x, y, h+t, w, 100, pick(40, 150))])
        # Bridge a gap. No supporting box lies directly below the center.
        a, b = pick(55, 115), pick(40, 110)
        bridge = [(x, 0, z, 200, 200, height) for z, height in ((0, a), (a, b))
                  for x in (0, 300)]
        yield transform(bridge + [(0, 0, a+b, 500, 200, pick(70, 130))])

    for i in range(30):
        # An L-shaped pair transmits a diagonal boundary through a full cap.
        break_x = pick(280, 465)
        a, b = pick(45, 130), pick(60, 135)
        stack = [(0, 0, 0, 800, 400, a), (break_x, 400, 0, 800-break_x, 200, a),
                 (0, 0, a, 800, 600, b)]
        z = a+b
        if i % 2:
            stack.append((0, 0, z, 800, 600, 80))
            z += 80
        x, y = pick(0, 60), pick(285, 410)
        target = (x, y, z, pick(160, 300), 600-y, pick(40, 120))
        yield transform(stack + [target])


def support_cases():
    cases = []
    for stack in support_inputs():
        placed, box = stack[:-1], stack[-1]
        polygons = prefix_polygons(placed)
        poly, ratio, ok, stable = support(placed, polygons, box)
        if not clear_of_edges(box, poly):
            continue
        cases.append((placed, box, poly, ratio, ok, stable))
    return cases


@dataclass(frozen=True)
class CandidateRules:
    omit_x: int = -1
    omit_y: int = -1
    lowest: bool = False
    skip_quarter_turn: bool = False
    height: int = HEIGHT
    weight: bool = True
    x_first: bool = False
    angle_key: bool = True


def coordinates(placed, axis, extent, omitted):
    starts = {b[axis] for b in placed}
    ends = {b[axis]+b[axis+3] for b in placed}
    limit = DECK[axis]-extent
    sources = ({0}, starts, ends, {x-extent for x in starts}, {x-extent for x in ends}, {limit})
    return sorted({x for i, values in enumerate(sources) if i != omitted
                   for x in values if 0 <= x <= limit})


def candidates(placed, size, angles, load, weight, rules=CandidateRules()):
    """Drop a box independently at each point. Scan all physical contacts there."""
    rows = []
    if rules.weight and load+weight > WEIGHT:
        return rows
    for angle in angles:
        if angle and (rules.skip_quarter_turn or (size[0] == size[1] and 0 in angles)):
            continue
        w, d = size[1::-1] if angle else size[:2]
        xs = coordinates(placed, 0, w, rules.omit_x)
        ys = coordinates(placed, 1, d, rules.omit_y)
        for x, y in product(xs, ys):
            footprint = (x, y, 0, w, d, size[2])
            contacts = [(b[2]+b[5], area) for b in placed if (area := contact_area(b, footprint))]
            z = (min if rules.lowest else max)((top for top, _ in contacts), default=0)
            if z + size[2] > rules.height:
                continue
            if contacts:
                area = sum(a for top, a in contacts if abs(top-z) <= TOL)
                if F(area, w*d) < MINIMUM:
                    continue
            rows.append((x, y, z, w, d, size[2], angle))

    def key(row):
        x, y, z, _, _, h, angle = row
        position = (x, x+y) if rules.x_first else (x+y, x)
        return (z+h, z, *position, angle if rules.angle_key else 0)

    return sorted(rows, key=key)


def candidate_inputs():
    both = (90, 0)
    one = ((0, 0, 0, 600, 400, 200),)
    yield (), (300, 200, 150), both, 0, 4
    yield (), (400, 400, 100), (90,), 0, 1
    yield (), (801, 1201, 70), both, 0, 5
    for size in ((600, 400, 200), (400, 400, 200), (300, 200, 150), (500, 300, 250)):
        yield one, size, both, 10, 5
    for load in (995, 996):
        yield one, (500, 300, 250), both, load, 5
    for h in (1300, 1301):
        yield ((0, 0, 0, *DECK, h),), (500, 300, 200), both, 10, 5
    yield ((0, 0, 0, *DECK, 90), (0, 0, 90, 600, 400, 130)), (320, 290, 130), both, 40, 12
    yield ((420, 320, 0, 210, 180, 250),), (140, 130, 80), both, 25, 10
    yield ((0, 0, 0, 800, 400, 200),), (1000, 400, 150), (0,), 25, 10
    draws = iter(seeded_order(1024, 20261227))
    for count in range(1, 13):
        placed = []
        for slot in seeded_order(12, 20261300 + count)[:count]:
            y, x = divmod(slot-1, 4)
            placed.append((300*x + next(draws)%45, 260*y + next(draws)%45, 0,
                           180 + next(draws)%65, 135 + next(draws)%65, 100 + next(draws)%4*40))
        yield tuple(placed), (210+next(draws)%110, 150+next(draws)%90, 100), both, 7*count, 9


def coverage(cases):
    counts = Counter()
    for placed, box, poly, ratio, ok, stable in cases:
        assert ok == (stable and ratio >= MINIMUM)
        counts["pass" if ok else "both" if not stable and ratio < MINIMUM
               else "area" if stable else "center"] += 1
        if any(a[0] != b[0] and a[1] != b[1] for a, b in edges(poly)):
            counts["diagonal"] += 1
    return dict(counts)


def expected_bytes():
    support_rows = []
    for placed, box, polygon, ratio, ok, _ in support_cases():
        support_rows.append(dict(placed=placed, box=box, polygon=polygon, ratio=ratio, ok=ok))
    candidate_rows = []
    for args in candidate_inputs():
        placed, size, rotations, load, weight = args
        candidate_rows.append(dict(placed=placed, sizeMm=size, rotationsDeg=rotations,
                                   loadKg=load, weightKg=weight, expected=candidates(*args)))
    # Convert rational values only at the JSON boundary.
    def number(value):
        return int(value) if value.denominator == 1 else float(value)
    def lines(rows):
        return ",\n".join("    "+json.dumps(row, default=number, separators=(",", ":")) for row in rows)
    return ('{\n  "support": [\n' + lines(support_rows) + '\n  ],\n  "candidates": [\n'
            + lines(candidate_rows) + '\n  ]\n}\n').encode("ascii")


PLANS = EXPECTED.with_name("plans_expected.json")
CODES = "record boxes pallets sequence rotation outside height weight overlap support balance order totals".split()
WRONG_PLACEMENTS = ("stop", "no_center", "second", "no_load", "reverse_rest")
ORDER_ID = "SYN"


def box_id(i):
    return f"{ORDER_ID}-{i:03d}"


def pallet_id(p):
    return f"{ORDER_ID}-P{p:02d}"


def describe(boxes, groups):
    """Construct section 6.5 records from groups of (index, x, y, z, angle)."""
    placements, pallets = [], []
    for p, group in enumerate(groups, 1):
        ids = []
        total = top = 0
        for j, (index, x, y, z, angle) in enumerate(group, 1):
            ids.append(box_id(index))
            placements.append(dict(boxId=ids[-1], palletId=pallet_id(p), sequence=j,
                                   xyzMm=[x, y, z], rotationDeg=angle))
            total += boxes[index-1][3]
            top = max(top, z+boxes[index-1][2])
        pallets.append(dict(palletId=pallet_id(p), orderId=ORDER_ID, state="Closed",
                            boxIds=ids, totalWeightKg=total, topMm=top))
    return dict(placements=placements, pallets=pallets)


def order_inputs():
    """Shuffle both the dimensions and the mapping from arrival to box index."""
    draws = iter(seeded_order(2048, 20261228))

    def build(rows):
        sequence = seeded_order(len(rows), 20261229+next(draws))
        boxes = [None]*len(rows)
        for i, row in zip(sequence, rows, strict=True):
            boxes[i-1] = row
        return tuple(boxes), tuple(sequence)

    yield build([(100+next(draws) % 500, 350, 90, 5)])
    for _ in range(5):
        # The fourth arrival must bypass an unstable overhang.
        yield build([(x, y, h+next(draws) % 35, 4+next(draws) % 6)
                     for x, y, h in ((900, 700, 200), (1100, 500, 100),
                                     (700, 600, 200), (600, 400, 100))])
    for n in (4, 5, 6, 7):
        yield build([(1200, 800, 970+next(draws) % 80, 10),
                     (1200, 800, 990+next(draws) % 50, 15),
                     (500, 300, 250, 5)] +
                    [(600, 400, 550+next(draws) % 120, 40) for _ in range(n-3)])
    for n in (5, 9, 12, 20, 40):
        yield build([(100*(2+next(draws) % 5), 100*(2+next(draws) % 4),
                      50*(2+next(draws) % 5), 165+next(draws) % 120 if n < 12 else 10+next(draws) % 36)
                     for _ in range(n)])


@lru_cache(maxsize=512)
def drop_options(placed, size, load, weight):
    return candidates(placed, size, (0, 90), load, weight)


@lru_cache(maxsize=128)
def place_order(boxes, sequence, wrong=""):
    groups = []
    skipped = 0
    while sequence:
        rest, group, stack, inherited = [], [], [], []
        load = 0
        for k, i in enumerate(sequence):
            size, weight = boxes[i-1][:3], boxes[i-1][3]
            rows = drop_options(tuple(stack), size, load, weight)
            needed = 2 if wrong == "second" and len(rows) > 1 else 1
            choice = None
            for row in rows:
                poly, _, valid, _ = support(stack, inherited, row[:6])
                if not valid and wrong != "no_center":
                    skipped += 1
                    continue
                choice = (row, poly)
                needed -= 1
                if not needed:
                    break
            if choice is None:
                if wrong == "stop":
                    rest.extend(sequence[k:])
                    break
                rest.append(i)
                continue
            row, poly = choice
            stack.append(row[:6])
            inherited.append(poly)
            group.append((i, *row[:3], row[6]))
            if wrong != "no_load":
                load += weight
        if not group:
            raise ValueError("No box fits an empty pallet")
        groups.append(group)
        sequence = rest[::-1] if wrong == "reverse_rest" else rest
    return describe(boxes, groups), skipped


# The independent audit receives completed records. It never enumerates drops
# or calls the geometric reference used to choose a placement.
def audit_region(under, bounds):
    points = set()
    for original in under:
        poly = list(original)
        for axis, cut, sign in ((0, bounds[0], 1), (1, bounds[1], 1),
                                (0, bounds[3], -1), (1, bounds[4], -1)):
            clipped = []
            for a, b in zip(poly[-1:]+poly[:-1], poly):
                da, db = sign*(a[axis]-cut), sign*(b[axis]-cut)
                if (da < 0) != (db < 0):
                    clipped.append(tuple(F(da*y-db*x, da-db) for x, y in zip(a, b)))
                if db >= 0:
                    clipped.append(b)
            poly = clipped
        points.update(poly)

    def chain(vertices):
        path = []
        for x, y in vertices:
            while len(path) >= 2:
                (ax, ay), (bx, by) = path[-2:]
                if (bx-ax)*(y-ay) > (by-ay)*(x-ax):
                    break
                path.pop()
            path.append((x, y))
        return path[:-1]

    ordered = []
    for x, y in sorted(points):
        if all((x-u)**2+(y-v)**2 > TOL*TOL for u, v in ordered):
            ordered.append((x, y))
    hull = chain(ordered)+chain(reversed(ordered))
    return hull if len(hull) >= 3 else []


def audit_center(bounds, hull):
    if not hull:
        return False
    x, y = F(bounds[0]+bounds[3], 2), F(bounds[1]+bounds[4], 2)
    for (a, b), (u, v) in zip(hull, hull[1:]+hull[:1]):
        signed = (u-a)*(y-b)-(v-b)*(x-a)
        if signed <= 0 or signed*signed < TOL*TOL*((u-a)**2+(v-b)**2):
            return False
    return True


def audit_plan(boxes, plan, omit=None):
    """Separate exact audit for the synthetic, integral, two-angle orders."""
    faults = {key: set() for key in CODES}

    def flag(key, identity):
        if key != omit:
            faults[key].add(identity)

    def text(value):
        return type(value) is str and bool(value.strip())

    def numbers(values, length):
        return isinstance(values, list) and len(values) == length and all(type(v) is int for v in values)

    catalog = {box_id(i): b for i, b in enumerate(boxes, 1)}
    rows, pallets = plan["placements"], plan["pallets"]
    ids = [a.get("boxId") for a in rows]
    pids = [p.get("palletId") for p in pallets]
    valid = []
    if all(map(text, ids)):
        for key in catalog.keys()-set(ids):
            flag("boxes", key)
    for i, a in enumerate(rows):
        key, pid = ids[i], a.get("palletId")
        angle = a.get("rotationDeg")
        if not (text(key) and text(pid) and numbers(a.get("xyzMm"), 3)
                and numbers([a.get("sequence"), angle], 2)):
            flag("record", ("box", i))
            continue
        if pid not in pids:
            flag("pallets", ("orphan", key))
        if key not in catalog or ids.count(key) > 1:
            flag("boxes", key)
        if key not in catalog:
            valid.append((a, None))
            continue
        w, d, h, _ = catalog[key]
        x, y, z = a["xyzMm"]
        if angle == 90:
            w, d = d, w
        legal = angle in (0, 90)
        if not legal:
            flag("rotation", key)
        if min(x, y, z) < 0 or (legal and (x+w > DECK[0] or y+d > DECK[1])):
            flag("outside", key)
        if z+h > HEIGHT:
            flag("height", key)
        valid.append((a, (x, y, z, x+w, y+d, z+h) if legal else None))

    for p, r in enumerate(pallets, 1):
        pid = r.get("palletId")
        if not (text(pid) and text(r.get("orderId")) and r.get("state") == "Closed"
                and isinstance(r.get("boxIds"), list) and all(map(text, r["boxIds"]))
                and numbers([r.get("totalWeightKg"), r.get("topMm")], 2)):
            flag("record", ("pallet", p))
            continue
        if pid != pallet_id(p) or r["orderId"] != ORDER_ID:
            flag("pallets", ("number", p))
        group = sorted(((a, v) for a, v in valid if a["palletId"] == pid),
                       key=lambda pair: pair[0]["sequence"])
        complete = len(group) == sum(a.get("palletId") == pid for a in rows)
        ordered = complete and all(a["sequence"] == j for j, (a, _) in enumerate(group, 1))
        keys = [a["boxId"] for a, _ in group]
        if complete and not group:
            flag("pallets", ("empty", pid))
        if complete and (not ordered or keys != r["boxIds"]):
            flag("sequence", pid)
        if complete and keys and all(k in catalog for k in keys):
            mass = sum(catalog[k][3] for k in keys)
            top = max(a["xyzMm"][2]+catalog[a["boxId"]][2] for a, _ in group)
            if mass > WEIGHT:
                flag("weight", pid)
            if abs(mass-r["totalWeightKg"]) > F(1, 10**9) or abs(top-r["topMm"]) > TOL:
                flag("totals", pid)

        regions = {}
        for j, (a, b) in enumerate(group):
            if b is None:
                continue
            area, under = 0, []
            for i, (_, prev) in enumerate(group[:j]):
                if prev is None:
                    continue
                dx, dy, dz = (min(b[t+3], prev[t+3])-max(b[t], prev[t]) for t in range(3))
                if dx <= TOL or dy <= TOL:
                    continue
                if dz > TOL:
                    flag("overlap", (p, i, j))
                if ordered and prev[2] >= b[5]-TOL:
                    flag("order", keys[j])
                if abs(prev[5]-b[2]) <= TOL:
                    area += dx*dy
                    under.append(regions.get(i, []))
            if not ordered or any(v is None for _, v in group[:j]):
                continue
            if abs(b[2]) <= TOL:
                regions[j] = [(b[0], b[1]), (b[3], b[1]), (b[3], b[4]), (b[0], b[4])]
            else:
                regions[j] = audit_region(under, b)
                if F(area, (b[3]-b[0])*(b[4]-b[1])) < MINIMUM:
                    flag("support", keys[j])
                elif not audit_center(b, regions[j]):
                    flag("balance", keys[j])
    return [key for key in CODES for _ in faults[key]]


def bad_plans():
    """Each row specifies one corruption and its complete expected diagnostics."""
    unit = (200, 200, 100, 10)
    one = [unit]
    floor = [[(1, 0, 0, 0, 0)]]
    pair = [[(1, 0, 0, 0, 0), (2, 200, 0, 0, 0)]]
    rows = []

    def change(name, expected, boxes, groups, table, row, key, value):
        plan = describe(boxes, groups)
        if audit_plan(boxes, plan):
            raise ValueError(f"{name}: damaged starting plan")
        target = plan[table][row]
        if value is None:
            del target[key]
        else:
            target[key] = value
        rows.append(dict(name=name, boxes=boxes, plan=plan, expected=expected.split()))

    def edit(name, expected, key, value, boxes=one, groups=floor, row=0, table="placements"):
        change(name, expected, boxes, groups, table, row, key, value)

    edit("open", "record", "state", "Open", table="pallets")
    edit("absentPoint", "record", "xyzMm", None)
    edit("typedPoint", "record", "xyzMm", "origin")
    edit("wrongMassType", "record", "totalWeightKg", "ten", table="pallets")
    edit("foreign", "boxes boxes sequence", "boxId", "foreign")
    edit("repeated", "boxes boxes sequence", "boxId", box_id(1), one*2, pair, 1)
    rows.append(dict(name="unplaced", boxes=one*2, plan=describe(one, floor), expected=["boxes"]))
    edit("otherOrder", "pallets", "orderId", "OTHER", table="pallets")
    edit("orphan", "pallets pallets sequence", "palletId", pallet_id(2))
    edit("numberGap", "pallets pallets pallets sequence", "palletId", pallet_id(4), table="pallets")
    rows.append(dict(name="empty", boxes=one, plan=describe(one, floor+[[]]), expected=["pallets"]))
    edit("gap", "sequence", "sequence", 2)
    edit("sameRank", "sequence", "sequence", 1, one*2, pair, 1)
    edit("boxList", "sequence", "boxIds", [box_id(2), box_id(1)], one*2, pair, 0, "pallets")
    edit("halfTurn", "rotation", "rotationDeg", 180)
    edit("tilt", "rotation", "rotationDeg", 45)
    edit("negativeX", "outside", "xyzMm", [-1, 0, 0])
    edit("pastY", "outside", "xyzMm", [0, 601, 0])
    edit("belowDeck", "outside support totals", "xyzMm", [0, 0, -1])
    for j, delta in enumerate((1, 50)):
        # Change just one physical dimension or mass in an otherwise valid input.
        before = [(200, 200, HEIGHT, WEIGHT)]
        plan = describe(before, floor)
        rows.append(dict(name=f"height{j}", boxes=[(200, 200, HEIGHT+delta, WEIGHT)],
                         plan=plan, expected=["height", "totals"]))
        rows.append(dict(name=f"weight{j}", boxes=[(200, 200, HEIGHT, WEIGHT+delta)],
                         plan=plan, expected=["weight", "totals"]))
    edit("intersect", "overlap", "xyzMm", [199, 0, 0], one*2, pair, 1)
    edit("coincide", "overlap", "xyzMm", [0, 0, 0], one*2, pair, 1)
    stack = [[(1, 0, 0, 0, 0), (2, 0, 0, 100, 0)]]
    # One bad loading decision, with both derived totals still accurate.
    tall = [unit, (200, 200, HEIGHT-99, 5)]
    heavy = [unit, (200, 200, 100, WEIGHT-9)]
    rows.append(dict(name="stackTooTall", boxes=tall, plan=describe(tall, stack), expected=["height"]))
    rows.append(dict(name="loadedTooMuch", boxes=heavy, plan=describe(heavy, pair), expected=["weight"]))
    edit("tooLittle", "support", "xyzMm", [41, 0, 100], one*2, stack, 1)
    edit("floating", "support", "xyzMm", [201, 0, 100], one*2, stack, 1)
    tower = [(800, 400, 200, 5), (1000, 400, 100, 5), (300, 400, 200, 5)]
    upper = [[(1, 0, 0, 0, 0), (2, 0, 0, 200, 0), (3, 0, 0, 300, 0)]]
    edit("centerOnEdge", "balance", "xyzMm", [650, 0, 300], tower, upper, 2)
    edit("overhang", "balance", "xyzMm", [760, 0, 300], tower, upper, 2)
    bridge = [unit, unit, (500, 200, 100, 5), (100, 200, 80, 5)]
    group = [[(1, 0, 0, 0, 0), (2, 300, 0, 0, 0), (3, 0, 0, 100, 0), (4, 500, 0, 0, 0)]]
    edit("underBridge", "order", "xyzMm", [200, 0, 0], bridge, group, 3)
    edit("partlyUnder", "order", "xyzMm", [200, 150, 0], bridge, group, 3)
    edit("staleMass", "totals", "totalWeightKg", 9, table="pallets")
    edit("staleTop", "totals", "topMm", 101, table="pallets")
    return rows


@lru_cache(maxsize=1)
def plan_cases():
    good = []
    for boxes, sequence in order_inputs():
        plan, skipped = place_order(boxes, sequence)
        errors = audit_plan(boxes, plan)
        if errors:
            raise ValueError(f"Unexpected violation in reference order {len(good)+1}: {errors}")
        good.append(dict(boxes=boxes, sequence=sequence, plan=plan, skipped=skipped))
    bad = bad_plans()
    for case in bad:
        codes = audit_plan(case["boxes"], case["plan"])
        if codes != case["expected"]:
            raise ValueError(f"{case['name']}: {codes} differs from {case['expected']}")
    return good, bad


def plan_bytes():
    good, bad = plan_cases()

    def lines(rows):
        return ",\n".join("    "+json.dumps(row, separators=(",", ":")) for row in rows)

    return ('{\n  "good": [\n'+lines(good)+'\n  ],\n  "bad": [\n'+lines(bad)+'\n  ]\n}\n').encode("ascii")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="Refresh the synthetic plan fixture")
    args = cli.parse_args()
    result = expected_bytes()
    if len(result) > 128 * 1024:
        cli.exit(1, "Geometry fixture exceeds the release member limit.\n")
    if result != EXPECTED.read_bytes():
        cli.exit(1, "Geometry fixture differs from the exact reference.\n")
    plans = plan_bytes()
    if len(plans) > 128 * 1024:
        cli.exit(1, "Plan fixture exceeds the release member limit.\n")
    if args.write:
        PLANS.write_bytes(plans)
    if plans != PLANS.read_bytes():
        cli.exit(1, "Plan fixture differs from the independent reference.\n")
    good, bad = plan_cases()
    print("Good orders:", len(good), "Bad plans:", len(bad), "Fixture bytes:", len(plans))
    print("Multiple pallets:", sum(len(g["plan"]["pallets"]) > 1 for g in good),
          "Center skips:", sum(g["skipped"] > 0 for g in good))
    print("Support cases:", len(support_cases()), coverage(support_cases()))
    print("Candidate cases:", len(list(candidate_inputs())), "Fixture bytes:", len(result))


if __name__ == "__main__":
    main()
