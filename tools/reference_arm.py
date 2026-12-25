"""Deterministic, offline kinematics and distance oracle for synthetic scenes."""
from __future__ import annotations

import argparse
from functools import lru_cache
from itertools import product
import json
from math import atan2, cos, degrees, dist, hypot, radians, sin, sqrt
from pathlib import Path
import random
import re

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT/"tests"/"fixtures"
SEED = 20270106


@lru_cache
def model(name):
    """Read numeric inputs from the one project model without evaluating MATLAB."""
    src = (ROOT/"src"/"+rap"/"armModel.m").read_text(encoding="utf8")
    body = src.split('case "'+name+'"')[1].split("build(name,")[1].split(");")[0]
    d, a, other, radii = re.fullmatch(
        r"\[([^\]]+)\],\[([^\]]+)\],([\d.,]+),\[([^\]]+)\]", re.sub(r"\s*\.\.\.\s+", "", body)
    ).groups()
    payload, s, e = map(float, other.split(","))
    alpha = re.search(r"'alphaDeg',\[([^\]]+)\]", src)[1]
    return [tuple(map(float, x.split())) for x in (d, a, alpha, radii)]+[s, e, payload]


def add(a, b):
    return tuple(x+y for x, y in zip(a, b, strict=True))


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b, strict=True))


def mul(v, s):
    return tuple(x*s for x in v)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def trig(x):
    if x % 90 == 0:
        return ((1, 0), (0, 1), (-1, 0), (0, -1))[int(x//90) % 4]
    return cos(radians(x)), sin(radians(x))


def rotate(x, y, q):
    c, s = trig(q)
    return add(mul(x, c), mul(y, s)), sub(mul(y, c), mul(x, s))


def forward(name, q):
    # Transport orthonormal axes and origins, without homogeneous matrices.
    d, a, alpha, *_ = model(name)
    pos, x, y, z = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)
    chain = [(pos, x, y, z)]
    for length, off, twist, theta in zip(a, d, alpha, q, strict=True):
        x, y = rotate(x, y, theta)
        pos = add(pos, add(mul(x, length), mul(z, off)))
        y, z = rotate(y, z, twist)
        chain.append((pos, x, y, z))
    return chain


def principal(angle):
    result = angle % 360
    return result-360 if result > 180 else result


def azimuth(x, y):
    return degrees(atan2(y, x))


def inverse(name, position, yaw):
    # Intersect a circle with the base tangent, then intersect two circles
    # at the elbow. Recover joint six by projecting the requested X axis.
    d, a, *_ = model(name)
    x, y, z = position
    r = hypot(x, y)
    if not r or d[3]/r >= 1+1e-12:
        return []
    out = []
    for side in (-1, 1):
        rho = side*sqrt(max(0, r*r-d[3]**2))
        q1 = azimuth(x*rho-y*d[3], y*rho+x*d[3])
        for q5 in (-90, 90):
            u = rho-d[4]*trig(q5)[1]
            v = z+d[5]-d[0]
            l2 = u*u+v*v
            ratio = (l2-a[1]**2-a[2]**2)/(2*a[1]*a[2])
            if not l2 or abs(ratio) >= 1+1e-12:
                continue
            t = (l2+a[1]**2-a[2]**2)/(2*l2)
            altitude = sqrt(max(0, a[1]**2/l2-t*t))
            for sign in (-1, 1):
                ex = t*u-sign*altitude*v
                ey = t*v+sign*altitude*u
                q2 = azimuth(-ex, -ey)
                beta = azimuth(ex-u, ey-v)
                q = [q1, q2, beta-q2, q5-beta, q5, 0]
                _, i, j, _ = forward(name, q)[-1]
                target = (*trig(yaw), 0)
                q[5] = azimuth(dot(target, i), dot(target, j))
                row = list(map(principal, q))
                if not any(max(abs(principal(x-y)) for x, y in zip(row, prev)) < 1e-6
                           for prev in out):
                    out.append(row)
    return sorted(out, key=lambda row: [round(x, 6) for x in row])


def down(r):
    q5 = r.choice((-90, 90))
    q1, q2, q3, q6 = [r.randrange(-1799, 1800)/10 for _ in range(4)]
    return [q1, q2, q3, round(principal(q5-q2-q3), 1), q5, q6]


def rounded(rows, digits):
    return [[round(x, digits) for x in row] for row in rows]


def arm_data():
    r = random.Random(SEED)
    data = {}
    for name, count, detail in [("UR20", 300, 100), ("UR10e", 100, 30)]:
        checks, full, originals = [], [], []
        for i in range(count):
            target = [r.randint(-1350, 1350), r.randint(-1150, 1150),
                      r.randint(-950, 1150), r.randint(-1800, 1800)/10]
            sols = inverse(name, target[:3], target[-1])
            checks.append(target+[len(sols)])
            for q in sols:
                p, x, _, z = forward(name, q)[-1]
                assert dist(p, target[:3]) <= 1e-6
                assert dist(x, (*trig(target[-1]), 0)) <= 1e-9 and dist(z, (0, 0, -1)) <= 1e-9
            if sols and len(full) < detail:
                full.append(dict(index=i+1, angles=rounded(sols, 9)))
        assert len(full) == detail and {0, 4, 8} <= {c[-1] for c in checks}
        for _ in range(count):
            q = down(r)
            pos, x, _, _ = forward(name, q)[-1]
            rows = inverse(name, pos, azimuth(*x[:2]))
            assert any(max(abs(principal(a-b)) for a, b in zip(q, row)) < 1e-6 for row in rows)
            originals.append(q)
        data[name] = dict(queries=checks, full=full, downward=originals)
    blends = []
    for _ in range(110):
        q = [r.randint(-140, 140) for _ in range(6)]
        q[4] = r.choice((-90, 90))
        q[3] = q[4]-q[1]-q[2]
        second = [r.randint(-125, 125) for _ in range(6)]
        second[4] = q[4]
        second[3] = q[4]-second[1]-second[2]
        if abs(q[3]) > 360:
            q[1] += 20 if q[3] > 0 else -20
            q[3] = q[4]-q[1]-q[2]
        blends.append(q+second+[r.randint(1, 99)])
    data["blends"] = blends
    return data


def point_box(p, box):
    return tuple(min(a+h, max(a, x)) for x, a, h in zip(p, box[:3], box[3:]))


def point_segment(p, a, b):
    d = sub(b, a)
    if not dot(d, d):
        return a
    return add(a, mul(d, min(1, max(0, dot(sub(p, a), d)/dot(d, d)))))


def segment_distance(a, b, nearest, sample=False):
    # The derivative of squared distance to a convex set is monotone.
    v = sub(b, a)
    lo, hi = 0., 1.
    for _ in range(60):
        mid = (lo+hi)/2
        p = add(a, mul(v, mid))
        if dot(sub(p, nearest(p)), v) > 0:
            hi = mid
        else:
            lo = mid
    result = dist(p, nearest(p))
    if sample:
        # Independent nested point grids, without using derivatives.
        left, right = 0., 1.
        for _ in range(10):
            step = (right-left)/32
            grid = [add(a, mul(v, left+i*step)) for i in range(33)]
            value, j = min((dist(x, nearest(x)), i) for i, x in enumerate(grid))
            left, right = left+max(0, j-1)*step, left+min(32, j+1)*step
        assert abs(result-value) <= 1e-6
    return result


def box_distance(a, b, box, check=False):
    return segment_distance(a, b, lambda p: point_box(p, box), check)


def pair_distance(a, b, c, d, check=False):
    return segment_distance(a, b, lambda p: point_segment(p, c, d), check)


def turn(xy, angle):
    c, s = trig(angle)
    x, y = xy
    return c*x-s*y, s*x+c*y


def interval(a, b):
    return min(max(a), max(b))-max(min(a), min(b))


def rectangle(p, q, check=False):
    def project(b, theta):
        center = dot(b[:2], trig(theta))
        c, s = map(abs, trig(b[4]-theta))
        extent = (c*b[2]+s*b[3])/2
        return center-extent, center+extent

    def sample(b):
        points = []
        for k in range(65):
            w = k/32-1
            for u, v in [(w, 1), (w, -1), (1, w), (-1, w)]:
                points.append(add(b[:2], turn((u*b[2]/2, v*b[3]/2), b[4])))
        return points

    angles = [b[4]+a for b in (p, q) for a in (0, 90)]
    answer = min(interval(project(p, a), project(q, a)) for a in angles)
    if check:
        left, right = sample(p), sample(q)
        sampled = min(interval([dot(x, trig(a)) for x in left], [dot(x, trig(a)) for x in right])
                      for a in angles)
        assert abs(answer-sampled) <= 1e-6
    return answer


def geometry(r):
    def point():
        return [r.randint(-500, 500) for _ in range(3)]

    def dims():
        return [r.randint(1, 500) for _ in range(3)]

    def rect():
        return point()[:2]+dims()[:2]+[r.randint(-1800, 1800)/10]

    boxes, pairs, rectangles = [], [], []
    for i in range(200):
        a, b, c, d = [point() for _ in range(4)]
        box, p, q = point()+dims(), rect(), rect()
        if i % 10 == 0:
            a = b
        if i % 13 == 0:
            c = d
        if i % 9 == 0:
            d = list(add(c, sub(b, a)))
        boxes.append(a+b+box+[round(box_distance(a, b, box, True), 9)])
        pairs.append(a+b+c+d+[round(pair_distance(a, b, c, d, True), 9)])
        rectangles.append(p+q+[round(rectangle(p, q, True), 9)])
    return dict(boxes=boxes, pairs=pairs, rectangles=rectangles)


def clearance(q, base, tool, load, offset, angle, obstacles):
    _, _, _, radii, shoulder, elbow, _ = model("UR20")
    frames = forward("UR20", q)
    origins = [add(base, f[0]) for f in frames]
    shift = lambda k, s: add(origins[k], mul(frames[k][3], s))
    # Join successive world-space bends instead of transforming capsule endpoints.
    bends = [base, origins[1], shift(1, shoulder), shift(2, shoulder), shift(2, elbow),
             shift(3, elbow), origins[4], origins[5], origins[6]]
    caps = list(zip(bends, bends[1:], radii))
    flange = origins[-1]
    yaw = azimuth(*frames[-1][1][:2])
    held = [(sub(flange, (0, 0, tool[2]/2)), tool, yaw)]
    if load:
        shift_xy = turn(offset, yaw)
        held.append((add(flange, (*shift_xy, -tool[2]-load[2]/2)), load, yaw+angle))

    def local(p, center, rot):
        x, y, z = sub(p, center)
        return (*turn((x, y), -rot), z)

    def penetration(obstacle, center, size, rot):
        x, y, z, w, h, height = obstacle
        b = [x+w/2, y+h/2, w, h, 0]
        xy = rectangle([*center[:2], *size[:2], rot], b)
        return min(xy, interval([z, z+height], [center[2]-size[2]/2, center[2]+size[2]/2]))

    external = [box_distance(a, b, o)-radius for a, b, radius in caps[1:] for o in obstacles]
    carried = [box_distance(local(a, c, rot), local(b, c, rot), (*mul(size, -0.5), *size))-radius
               for a, b, radius in caps[:5] for c, size, rot in held]
    internal = [pair_distance(a, b, c, e)-r-s
                for i, (a, b, r) in enumerate(caps[:3]) for c, e, s in caps[4+(i == 2):]]
    overlap = [penetration(o, *h) for h in held for o in obstacles]
    return external, carried, internal, overlap


def cells(r):
    result = []
    for i in range(100):
        q = down(r)
        base = [r.randint(-700, 700), r.randint(-700, 700), r.randint(100, 1200)]
        tool = [r.randint(70, 280) for _ in range(3)]
        load = [] if i % 4 == 0 else [r.randint(120, 620) for _ in range(3)]
        offset = [r.randint(-80, 80), r.randint(-80, 80)]
        yaw = r.randint(-900, 900)/10
        obstacles = []
        for j in range(1+i % 3):
            corner = [r.randint(-1200, 1200) for _ in range(3)]
            if j == 0 and i % 5 == 0:
                # Include deliberate intersections near the moving tool.
                tip = add(base, forward("UR20", q)[-1][0])
                corner = [round(x-50) for x in tip]
            obstacles.append(corner+[r.randint(100, 650) for _ in range(3)])
        matrices = clearance(q, base, tool, load, offset, yaw, obstacles)
        result.append(dict(q=q, base=base, tool=tool, load=load, offset=offset, yaw=yaw,
                           obstacles=obstacles, values=rounded(matrices, 7)))
    return result


def fixtures():
    r = random.Random(SEED+1)
    other = geometry(r)
    other["cells"] = cells(r)
    return {name: (json.dumps(value, separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")
            for name, value in (("arm_expected.json", arm_data()), ("arm_cell_expected.json", other))}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    expected = fixtures()
    for name, content in expected.items():
        print(name, len(content))
        if len(content) > 128*1024:
            cli.exit(1, "Fixture too large.\n")
    for name, content in expected.items():
        path = FIXTURES/name
        if args.write:
            path.write_bytes(content)
        if path.read_bytes() != content:
            cli.exit(1, "Arm fixture differs.\n")
