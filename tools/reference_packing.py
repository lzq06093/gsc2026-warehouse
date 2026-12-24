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


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="Refresh only the synthetic geometry answers")
    args = cli.parse_args()
    result = expected_bytes()
    if len(result) > 128 * 1024:
        cli.exit(1, "Geometry fixture exceeds the release member limit.\n")
    if args.write:
        EXPECTED.write_bytes(result)
    if result != EXPECTED.read_bytes():
        cli.exit(1, "Geometry fixture differs from the exact reference.\n")
    print("Support cases:", len(support_cases()), coverage(support_cases()))
    print("Candidate cases:", len(list(candidate_inputs())), "Fixture bytes:", len(result))


if __name__ == "__main__":
    main()
