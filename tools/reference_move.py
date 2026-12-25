"""Offline single-box motion oracle and dense independent checks, synthetic only."""
from functools import lru_cache
from math import acos, atan2, ceil, degrees, dist, hypot, inf, radians, sin, sqrt
from pathlib import Path
import argparse
import json
import random
import re

import reference_arm as geom

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT/"tests"/"fixtures"/"move_expected.json"
SEED = 20270107
TOL = 1e-6


def station():
    text = (ROOT/"src"/"+rap"/"recallStation.m").read_text(encoding="utf8")
    def vector(key):
        return tuple(map(float, re.search(r"s\."+key+r" = \[([^\]]+)\]", text)[1].split()))
    def number(key):
        return float(re.search(r"s\."+key+r" = ([\d.]+);", text)[1])
    values = vector("fixedMm")
    target = re.search(r"rap.armPosture\(s,\[([^\]]+)\],0\)", text)[1]
    return (vector("baseMm"), vector("toolMm"), number("toolMassKg"), number("linkMarginMm"),
            number("heldMarginMm"), number("liftMm"), [values[k:k+6] for k in range(0,len(values),6)],
            tuple(map(float, target.split())), vector('bufferOriginMm'), vector('returnCenterMm'))


BASE, TOOL, MASS, LINK, HELD, LIFT, FIXED, HOME, BUFFER, RETURN = station()
D, A, _, RADII, S, E, PAYLOAD = geom.model("UR20")
L2, L3 = -A[1], -A[2]
RHO = hypot(L2+L3+D[4], S)
PAIRS = [(i, j) for i in range(3) for j in range(4+(i == 2), 8)]


def posture(p, yaw):
    x, y, z = geom.sub(p, BASE)
    radius = hypot(x, y)
    if radius <= D[3]:
        return None
    horizontal = sqrt(radius**2-D[3]**2)
    u = horizontal-D[4]
    h = z+D[5]-D[0]
    length = hypot(u, h)
    k = (length**2-L2**2-L3**2)/(2*L2*L3)
    if u <= 0 or abs(k) > 1 or 1-k*k < .01:
        return None
    direction = degrees(atan2(y, x))
    q1 = (180 if direction == -180 else direction)+degrees(atan2(D[3], horizontal))
    beta = acos((L2**2+length**2-L3**2)/(2*L2*length))
    q2 = degrees(atan2(h, u)+beta)-180
    q3 = -degrees(acos(k))
    q4, q6 = -270-q2-q3, q1-90-yaw
    return (q1, q2, q3, q4, 90, q6) if max(abs(q4), abs(q6)) <= 360 else None


def margin(w, h):
    total = MASS+w
    cg = (TOOL[2]+(TOOL[2]+h)*w/total)/2
    return .95*min(PAYLOAD, 24-cg/50)-total


def ends(q):
    # Analytic bends, expressed in radial, tangential and vertical coordinates.
    c, s = geom.trig(q[0])
    c2, s2 = geom.trig(q[1])
    c3, s3 = geom.trig(q[1]+q[2])
    def point(r, offset, z):
        return BASE[0]+c*r+s*offset, BASE[1]+s*r-c*offset, BASE[2]+z
    r, h = -L2*c2, D[0]-L2*s2
    t, z = r-L3*c3, h-L3*s3
    return [BASE, point(0, 0, D[0]), point(0, S, D[0]), point(r, S, h), point(r, E, h),
            point(t, E, z), point(t, D[3], z), point(t+D[4], D[3], z), point(t+D[4], D[3], z-D[5])]


def limits(b):
    x, y, z, u, v, w = b
    return x, y, z, x+u, y+v, z+w


def bounds(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), min(a[2], b[2]),
            max(a[0], b[0]), max(a[1], b[1]), max(a[2], b[2]))


def bound(a, b):
    return hypot(max(0, a[0]-b[3], b[0]-a[3]), max(0, a[1]-b[4], b[1]-a[4]),
                 max(0, a[2]-b[5], b[2]-a[5]))


def nearest_segment_box(a, b, box):
    # Find the root of the continuous piecewise-linear derivative by a
    # monotone sweep of its changes in slope at the six face planes.
    slopes = []
    f = g = 0.
    for i in range(3):
        v = b[i]-a[i]
        if not v:
            continue
        first, last = sorted(((box[i]-a[i])/v, (box[i+3]-a[i])/v))
        if first > 0:
            f -= first*v*v
            g += v*v
            if first < 1:
                slopes.append((first, -v*v))
        if last <= 0:
            f -= last*v*v
            g += v*v
        elif last < 1:
            slopes.append((last, v*v))
    x = 0.
    for y, change in sorted(slopes)+[(1., 0.)]:
        if f >= -1e-10:
            break
        if g > 0 and f+(y-x)*g >= 0:
            x -= f/g
            break
        f += (y-x)*g
        g += change
        x = y
    p = [u+x*(v-u) for u, v in zip(a, b)]
    return hypot(*(max(0, box[i]-p[i], p[i]-box[i+3]) for i in range(3)))


def nearest_segments(a, b, c, d):
    u, v, p = geom.sub(b, a), geom.sub(d, c), geom.sub(c, a)
    aa, bb, ab = geom.dot(u, u), geom.dot(v, v), geom.dot(u, v)
    ac, bc = geom.dot(u, p), geom.dot(v, p)
    det = aa*bb-ab*ab
    if det > 1e-13*aa*bb:
        h, k = (bb*ac-ab*bc)/det, (ab*ac-aa*bc)/det
        if 0 <= h <= 1 and 0 <= k <= 1:
            return hypot(*(x*h-y*k-z for x, y, z in zip(u, v, p)))
    return min(dist(x, geom.point_segment(x, y, z)) for x, y, z in
               ((a, c, d), (b, c, d), (c, a, b), (d, a, b)))


def transform(p, origin, c, s):
    x, y, z = p[0]-origin[0], p[1]-origin[1], p[2]-origin[2]
    return c*x+s*y, c*y-s*x, z


def held_boxes(load):
    def local(size, top):
        x, y, z = size
        return -x/2, -y/2, top-z, x/2, y/2, top
    return [local(TOOL, 0)]+([local(load, -TOOL[2])] if load else [])


def overlap(tip, yaw, load, obstacles):
    best = -inf
    for x, y, z, u, v, h in held_boxes(load):
        rect = [*tip[:2], u-x, v-y, yaw]
        for a, b, j, dx, dy, dz in obstacles:
            depth = min(tip[2]+h, j+dz)-max(tip[2]+z, j)
            if depth > best:
                best = max(best, min(depth, geom.rectangle(rect, [a+dx/2, b+dy/2, dx, dy, 0])))
    return best


def nearest_boxes(points, solids, indices):
    smallest = inf
    for i in indices:
        a, b = points[i:i+2]
        box = bounds(a, b)
        for solid in solids:
            if bound(box, solid)-RADII[i] < smallest:
                smallest = min(smallest, nearest_segment_box(a, b, solid)-RADII[i])
    return smallest


def gaps(q, load, obstacles, joint):
    points = ends(q)
    yaw = q[0]-q[5]-90
    c, s = geom.trig(yaw)
    carried = [transform(p, points[-1], c, s) for p in points[:6]]
    one = nearest_boxes(points, list(map(limits, obstacles)), range(1, 8))
    two = nearest_boxes(carried, held_boxes(load), range(5))
    boxes = list(map(bounds, points, points[1:]))
    three = inf
    for i, j in PAIRS:
        radii = RADII[i]+RADII[j]
        if bound(boxes[i], boxes[j])-radii < three:
            three = min(three, nearest_segments(*points[i:i+2], *points[j:j+2])-radii)
    four = -overlap(points[-1], yaw, load, obstacles) if joint else inf
    return one, two, three, four


def interpolate(a, b, t):
    return tuple(x+t*(y-x) for x, y in zip(a, b))


def budget(q, r, load):
    u = [radians(y-x) for x, y in zip(q, r)]
    w = max(hypot(*TOOL[:2]), hypot(*load[:2]))/2
    return abs(u[0])*RHO+abs(u[1])*L2+abs(u[1]+u[2])*L3+abs(u[0]-u[5])*w


class Trial:
    def __init__(self):
        self.link, self.held = inf, inf
        self.near = False

    def check(self, q, load, obstacles, joint):
        a, b, c, d = gaps(q, load, obstacles, joint)
        self.link, self.held = min(self.link, a, b, c), min(self.held, d)
        self.near |= min(abs(a-LINK), abs(b-LINK), abs(c-LINK), abs(d-HELD)) <= 1e-5
        free = min(a-LINK, (b-LINK)/2, (c-LINK)/2, d-HELD)
        return max(10., free) if free >= -TOL else None

    def joint(self, path, load, obstacles):
        for a, b in zip(path, path[1:]):
            m, t = budget(a, b, load), 0.
            while True:
                jump = self.check(interpolate(a, b, t), load, obstacles, True)
                if jump is None:
                    return False
                if t == 1:
                    break
                t = min(1., t+jump/m) if m else 1.
        return True

    def line(self, xy, start, end, yaw, load, obstacles):
        # The XY projection is fixed. Check the full interval in Z.
        for x, y, z, u, v, w in held_boxes(load):
            dims = (u-x, v-y) if yaw % 180 == 0 else (v-y, u-x)
            left, bottom = xy[0]-dims[0]/2, xy[1]-dims[1]/2
            low, high = min(start, end)+z, max(start, end)+w
            for a, b, c, dx, dy, dz in obstacles:
                if min(min(left+dims[0], a+dx)-max(left, a),
                       min(bottom+dims[1], b+dy)-max(bottom, b),
                       min(high, c+dz)-max(low, c)) > TOL:
                    return False
        level = BASE[2]+D[0]-D[5]
        direction = 1 if end > start else -1
        z = start
        while True:
            q = posture((*xy, z), yaw)
            if q is None:
                return False
            step = self.check(q, load, obstacles, False)
            if step is None:
                return False
            if z == end:
                return True
            e = min(step, abs(end-z))
            while True:
                candidate = end if e == abs(end-z) else z+direction*e
                heights = [z, candidate]
                if min(heights) < level < max(heights):
                    heights.append(level)
                test = [posture((*xy, h), yaw) for h in heights]
                m = min(abs(geom.trig(a[2])[1]) if a else 0 for a in test)
                if m >= .1 and e <= step*m:
                    z = candidate
                    break
                if e < .5:
                    return False
                e /= 2


def center(b):
    return b[0]+b[3]/2, b[1]+b[4]/2, b[2]+b[5]+TOOL[2]


def high(b, others):
    levels = []
    for gap in (25, 800):
        z = max([b[2]]+[a[2]+a[5] for a in others
                      if all(max(a[k]-b[k]-b[k+3], b[k]-a[k]-a[k+3]) < gap for k in (0, 1))])
        height = z+LIFT+b[5]+TOOL[2]
        if height not in levels:
            levels.append(height)
    return levels


def contacted(b, obstacles):
    return any(a[2]+a[5]-b[2] > TOL and all(
        min(a[k]+a[k+3], b[k]+b[k+3])-max(a[k], b[k]) > TOL for k in (0, 1))
        for a in obstacles)


def angle(p, options, last):
    candidates = [(abs(q[5]-last), yaw, q) for yaw in options if (q := posture(p, yaw))]
    if not candidates:
        return None
    best = min(x[0] for x in candidates)
    return min((yaw, q) for gap, yaw, q in candidates if gap <= best+TOL)


def routes(q, r, load, obstacles, state):
    a, b = ends(q)[-1], ends(r)[-1]
    for code, (radius, extra) in enumerate([(0, 0), (700, 0), (700, 300), (850, 0), (850, 300)]):
        waypoints = [q]
        if radius:
            for target, joints in ((a, q), (b, r)):
                x, y, _ = geom.sub(target, BASE)
                scale = min(1, radius/hypot(x, y))
                point = BASE[0]+x*scale, BASE[1]+y*scale, max(a[2], b[2])+extra
                waypoints.append(posture(point, joints[0]-90-joints[5]))
        waypoints.append(r)
        if None in waypoints:
            continue
        check = Trial()
        ok = check.joint(waypoints, load, obstacles)
        state.near |= check.near
        if ok:
            return code, waypoints, check
    return None


def home(q, boxes):
    start = q
    target = posture(HOME, 0)
    obs = FIXED + boxes
    trial = Trial()
    path = []
    rise = None
    route = routes(q, target, (), obs, trial)
    if route is None:
        x, y, z = ends(q)[-1]
        rise = max((b[2]+b[5] for b in boxes), default=0)+LIFT+TOOL[2]
        yaw = round((q[0]-90-q[5])/90)*90
        if rise <= z or not trial.line((x, y), z, rise, yaw, (), obs):
            return None, trial.near
        q = posture((x, y, rise), yaw)
        path.append([start, q])
        route = routes(q, target, (), obs, trial)
        if route is None:
            return None, trial.near
    code, joints, result = route
    return dict(legs=path+[joints], endDeg=target, riseToMm=rise, route=code,
                linkMm=min(result.link, trial.link), heldMm=result.held), trial.near


def plan(source, dest, weight, boxes, start):
    obstacles = FIXED+boxes
    pick, place = center(source), center(dest)
    state = Trial()
    def fail(code):
        return dict(reason=code), state.near
    headroom = margin(weight, source[5])
    state.near |= abs(headroom) <= 1e-5
    if headroom < -TOL:
        return fail("heavy")
    if contacted(source, obstacles) or contacted(dest, obstacles):
        return fail("covered")
    grab = angle(pick, range(-720, 721, 90), start[5])
    if not grab:
        return fail("reach")
    yaw, at = grab
    load = source[3:] if yaw % 180 == 0 else (source[4], source[3], source[5])
    offset = 90 if source[3:5] != dest[3:5] else 0
    reasons = ["reach", "pick", "approach", "place", "carry"]
    level = 0
    for top in high(source, boxes):
        above = posture((*pick[:2], top), yaw)
        if not above:
            continue
        first = Trial()
        if not (first.line(pick[:2], top, pick[2], yaw, (), obstacles+[source]) and
                first.line(pick[:2], pick[2], top, yaw, load, obstacles)):
            level = max(level, 1)
            state.near |= first.near
            continue
        state.near |= first.near
        empty = routes(start, above, (), obstacles+[source], state)
        if not empty:
            level = max(level, 2)
            continue
        release = angle(place, [yaw+offset+180*i for i in range(-4, 5)], above[5])
        if not release:
            continue
        final_yaw, down = release
        for z in high(dest, boxes):
            finish = posture((*place[:2], z), final_yaw)
            if not finish:
                continue
            last = Trial()
            if not (last.line(place[:2], z, place[2], final_yaw, load, obstacles) and
                    last.line(place[:2], place[2], z, final_yaw, (), obstacles+[dest])):
                level = max(level, 3)
                state.near |= last.near
                continue
            state.near |= last.near
            full = routes(above, finish, load, obstacles, state)
            if not full:
                level = 4
                continue
            legs = [empty[1], [above, at], [at, above], full[1], [finish, down], [down, finish]]
            return dict(reason="", route=[empty[0], full[0]], flangeZMm=[top, z],
                        yawDeg=[yaw, final_yaw], endDeg=finish, legs=legs,
                        linkMm=min(first.link, last.link, empty[2].link, full[2].link),
                        heldMm=min(empty[2].held, full[2].held)), state.near
    return fail(reasons[level])


def fixed():
    a, b = (0, 0, 0, 600, 400, 200), (0, -1700, 0, 600, 400, 200)
    t = [(600, 0, 0, 600, 400, 200)]
    wall = t+[(1100, -850, 0, 800, 800, 2600)]
    q = posture(HOME, 0)
    cases = [(a, b, 12, t), (b, (0, 0, 0, 400, 600, 200), 12, t),
             ((0, 400, 0, 400, 300, 300), (1300, -600, 0, 400, 300, 300), 8,
              [(400, 400, 0, 400, 300, 300), (400, 400, 300, 400, 300, 300), (0, 0, 0, 600, 400, 250)]),
             (a, b, 20, t), (a, b, 12, t+[(100, 100, 200, 400, 300, 200)]),
             ((400, 400, 0, 400, 300, 200), (0, -1700, 0, 400, 300, 200), 8,
              [(400, 0, 0, 400, 400, 1200), (0, 400, 0, 400, 300, 1200)]),
             (a, (1500, 300, 0, 600, 400, 200), 12, t),
             ((0, 0, 0, 400, 300, 200), (400, -1300, 0, 400, 300, 200), 8,
              [(400, -1600, 0, 400, 300, 1200), (0, -1300, 0, 400, 300, 1200),
               (800, -1300, 0, 400, 300, 1200)]),
             (a, b, 12, wall), (a, b, 12, wall)]
    plans = []
    for i, (start, end, mass, others) in enumerate(cases):
        initial = plans[0]["endDeg"] if i == 1 else plans[1]["endDeg"] if i == 9 else q
        result, _ = plan(start, end, mass, others, initial)
        plans.append(result)
        yield start, end, mass, others, initial, result


def dense_poses(i, nodes, load, yaw):
    """Bound every grid interval by 5 mm, independently of the adaptive walk."""
    if i in (0, 3):
        for a, b in zip(nodes, nodes[1:]):
            steps = max(1, ceil(budget(a, b, load)/5))
            for j in range(steps+1):
                yield interpolate(a, b, j/steps)
        return
    a, b = [geom.add(BASE, geom.forward("UR20", q)[-1][0]) for q in nodes]
    # Bound the entire vertical interval by the worst elbow sine on it.
    xy = a[:2]
    z = min(max(BASE[2]+D[0]-D[5], min(a[2], b[2])), max(a[2], b[2]))
    mid = posture((*xy, z), yaw)
    assert mid is not None
    sine = min(abs(sin(radians(q[2]))) for q in [*nodes, mid])
    steps = max(1, ceil(abs(b[2]-a[2])/(5*sine)))
    for j in range(steps+1):
        target = (*xy, a[2]+(b[2]-a[2])*j/steps)
        # Select the matching branch independently via the v21 two-circle inverse.
        options = geom.inverse("UR20", geom.sub(target, BASE), yaw)
        branch = [row for row in options if row[2] < 0 and row[4] == 90 and
                  abs(geom.principal(row[0]-nodes[0][0])) < 1e-6]
        assert len(branch) == 1
        yield branch[0]


def check_sample(q, load, obstacles, joint):
    """Use v21 frames, separation certificates and independent distance solvers."""
    chain = geom.forward("UR20", q)
    pos = [geom.add(BASE, f[0]) for f in chain]
    def offset(i, h):
        return geom.add(pos[i], geom.mul(chain[i][3], h))
    points = [pos[0], pos[1], offset(1, S), offset(2, S), offset(2, E), offset(3, E),
              pos[4], pos[5], pos[6]]
    envelopes = [bounds(a, b) for a, b in zip(points, points[1:])]
    for i in range(1, 8):
        for o, env in obstacles:
            if bound(envelopes[i], env) < RADII[i]+45:
                assert geom.box_distance(points[i], points[i+1], o)-RADII[i] >= 45
    for i, j in PAIRS:
        need = RADII[i]+RADII[j]+40
        if bound(envelopes[i], envelopes[j]) < need:
            assert geom.pair_distance(*points[i:i+2], *points[j:j+2]) >= need
    tip, axis = pos[-1], chain[-1][1]
    assert dist(chain[-1][3], (0, 0, -1)) < 1e-9
    yaw = geom.azimuth(*axis[:2])
    # Express the five links and the vertical prisms in the flange yaw basis.
    c, s = axis[:2]
    local = [transform(p, tip, c, s) for p in points[:6]]
    local_bounds = [bounds(a, b) for a, b in zip(local, local[1:])]
    max_depth = -15 if joint else TOL
    for rect in held_boxes(load):
        size = geom.sub(rect[3:], rect[:3])
        for i in range(5):
            if bound(local_bounds[i], rect) < RADII[i]+40:
                assert geom.box_distance(local[i], local[i+1], (*rect[:3], *size))-RADII[i] >= 40
        for o, env in obstacles:
            dz = min(tip[2]+rect[5], env[5])-max(tip[2]+rect[2], env[2])
            if dz > max_depth:
                other = [o[0]+o[3]/2, o[1]+o[4]/2, o[3], o[4], 0]
                assert geom.rectangle([*tip[:2], *size[:2], yaw], other) <= max_depth


def dense(source, dest, boxes, answer):
    y1, y2 = answer["yawDeg"]
    size = source[3:] if y1 % 180 == 0 else (source[4], source[3], source[5])
    counts = []
    for i, path in enumerate(answer["legs"]):
        others = FIXED+boxes+([source] if i < 2 else [dest] if i == 5 else [])
        solids = [(b, limits(b)) for b in others]
        load = size if i in (2, 3, 4) else ()
        n = 0
        for q in dense_poses(i, path, load, y1 if i < 3 else y2):
            check_sample(q, load, solids, i in (0, 3))
            n += 1
        counts.append(n)
    return counts


def postures(r):
    values = []
    while len(values) < 220:
        target = (r.randint(-150, 1700), r.randint(-1700, 800),
                  r.randint(350, 2150), r.randint(-300, 300))
        q = posture(target[:3], target[3])
        if q and min(abs(sin(radians(q[2])))-.1, 360-abs(q[5])) > 1e-5:
            values.append(target)
    return values


def gap_cases(r, targets):
    cases = []
    for i in range(100):
        n = 40 if i < 32 else 0 if i >= 96 else r.randint(1, 8)
        obstacles = [[r.randint(-750, 1700), r.randint(-1800, 850), r.randint(-150, 1600),
                      r.randint(70, 600), r.randint(70, 600), r.randint(60, 600)] for _ in range(n)]
        load = [] if i % 2 else [r.randint(100, 600), r.randint(100, 600), r.randint(100, 450)]
        cases.append(dict(pose=targets[i], load=load, obstacles=obstacles))
    return cases


def random_moves(r):
    cases = []
    while len(cases) < 40:
        i = len(cases)
        w = r.randint(160, 420)
        d = r.randint(125, 335)
        h = r.randint(100, 310)
        turn = bool(i % 2)
        dx, dy = (d, w) if turn else (w, d)
        def corner(x, y, buffer):
            return (r.randint(10, 1190-x), r.randint(10, 790-y)+(BUFFER[1] if buffer else 0), 0, x, y, h)
        source = corner(w, d, i % 3 == 1)
        dest = corner(dx, dy, i % 3 == 0)
        if i % 3 == 2:
            dest = (RETURN[0]-dx/2, RETURN[1]-dy/2, RETURN[2], dx, dy, h)
        mass = r.randint(4, 12) if i % 9 else r.randint(19, 24)
        others = [(r.randint(10, 925), r.randint(5, 515), 0, r.randint(100, 240),
                   r.randint(100, 240), r.randint(105, 440)) for _ in range(i % 3)]
        if any(abs(max(a[k]-b[k]-b[k+3], b[k]-a[k]-a[k+3])) in (0, 25, 800)
               for a in (source, dest) for b in others for k in (0, 1)):
            continue
        start = posture(HOME, 0)
        ans, near = plan(source, dest, mass, others, start)
        if near:
            continue
        cases.append(dict(source=source, dest=dest, weight=mass, boxes=others, answer=ans))
    return cases


def shrunk(ans):
    if ans["reason"]:
        return ans
    return dict(reason="", route=ans["route"], flangeZMm=ans["flangeZMm"], yawDeg=ans["yawDeg"],
                linkMm=round(ans["linkMm"], 8), heldMm=round(ans["heldMm"], 8),
                angles=geom.rounded([q for leg in ans["legs"] for q in leg], 8),
                lengths=[len(leg) for leg in ans["legs"]])


def fixture():
    points = postures(random.Random(SEED))
    queries = gap_cases(random.Random(SEED+1), points)
    moves = random_moves(random.Random(SEED+2))
    known = []
    for src, dst, weight, boxes, _, answer in fixed():
        samples = dense(src, dst, boxes, answer) if not answer["reason"] else []
        known.append(dict(source=src, dest=dst, weight=weight, boxes=boxes,
                          answer=shrunk(answer), samples=samples))
    for t in moves:
        ans = t["answer"]
        t["samples"] = dense(t["source"], t["dest"], t["boxes"], ans) if not ans["reason"] else []
        t["answer"] = shrunk(ans)
    return dict(postures=points, gaps=queries, fixed=known, moves=moves)


@lru_cache
def expected_bytes():
    return (json.dumps(fixture(), separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    data = expected_bytes()
    if len(data) > 128*1024:
        cli.exit(1, "Motion fixture too large.\n")
    if args.write:
        FILE.write_bytes(data)
    if data != FILE.read_bytes():
        cli.exit(1, "Motion fixture differs.\n")
    cases = json.loads(data)
    print("Dense poses", sum(sum(t["samples"]) for t in cases["fixed"]+cases["moves"]), "bytes", len(data))
