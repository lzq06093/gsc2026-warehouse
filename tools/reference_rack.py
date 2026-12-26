"""Independent, standard-library side-grip route and clearance reference."""
import argparse
from dataclasses import dataclass
from functools import lru_cache
from itertools import product, pairwise
import json
from math import (acos, atan2, ceil, cos, degrees, dist, floor, hypot, inf,
                  isfinite, pi, radians, sin, sqrt)
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[1]/"tests"/"fixtures"/"rack_expected.json"
POSES = tuple(product(("low", "high"), (1, -1)))
COLUMNS = [(-90, t) for t in (-900, -300, 300, 900)]
COLUMNS += [(180, t) for t in (600, 0, -600)]
COLUMNS += [(90, t) for t in (900, 300, -300, -900)]
BELTS = (-840, -320, 320, 840)
SPEED = (96, 96, 120, 168, 168, 168)
ACCEL = (80, 80, 80, 160, 160, 160)
RADII = (125, 125, 100, 100, 80, 65, 65, 65)
PAIRS = [(i, j) for i in range(3) for j in range(4+(i == 2), 8)]


def load(dim, kg):
    b, length = sorted(dim[:2])
    h = dim[2]
    y = min(h-20, 200)
    force = .03*min(b-20, 300)*y
    mass = kg+1.7
    lever = (170+kg*(200+length/2))/mass
    margins = [.5*force-2*kg*11.61, (.5*force*y-kg*(11.61*length+1.8*h))/1000,
               .95*min(20, 24-lever/50)-mass]
    return margins, h < 100 or min(margins) < -1e-6


def inverse(wrist, z, psi, pose):
    mode, side = pose
    r = hypot(*wrist)
    if r <= 201:
        return None
    x, y = wrist
    first = atan2(y, x)+pi/2+side*acos(201/r)
    e = 1 if mode == "high" else -1
    down = 1336.3+e*159.3-z
    back = -x*cos(first)-y*sin(first)
    k = (back*back+down*down-862**2-728.7**2)/(2*862*728.7)
    if abs(k) >= 1:
        return None
    elbow = side*acos(k)
    shoulder = atan2(down, back)-atan2(728.7*sin(elbow), 862+728.7*k)
    angle = first-radians(psi)
    roll = atan2(e*cos(angle), sin(angle))
    bend = (pi if e == 1 else 0)-shoulder-elbow
    return tuple(map(degrees, (first, shoulder, elbow, bend, roll, 0)))


def wind(previous, raw):
    if raw is None:
        raise ValueError("unreachable wrist")
    return tuple(x if i == 2 else x+360*floor((p-x+180)/360)
                 for i, (p, x) in enumerate(zip(previous, raw, strict=True)))


@lru_cache(None)
def home(pose):
    mode, side = pose
    if mode == "low":
        return wind(home(("high", side)), inverse((-140, -520*side), 900, 0, pose))
    anchor = (0,)*6 if side == 1 else home(("high", 1))
    return wind(anchor, inverse((-60, -440*side), 2250, 0, pose))


def raised(pose):
    x, y, z = (260, -250, 1550) if pose[0] == "low" else (300, -200, 1600)
    return wind(home(pose), inverse((x, y*pose[1]), z, 0, pose))


@dataclass
class Leg:
    label: str
    q: list
    seconds: float
    speed: float
    acceleration: float
    straight: bool


def duration(d, v, a):
    t = min(v/a, sqrt(d/a))
    return t+d/(a*t)


def joint(label, start, end, loaded):
    dif = [abs(a-b)*(1+loaded) for a, b in zip(start, end)]
    v, a = [min(x/d for x, d in zip(limits, dif) if d) for limits in (SPEED, ACCEL)]
    return Leg(label, [start, end], duration(1, v, a), v, a, False)


def changes(src, dest):
    order = [POSES[i] for i in (0, 2, 3, 1)]
    if order.index(dest) < order.index(src):
        order.reverse()
    return [joint("change", home(a), home(b), False)
            for a, b in pairwise(order[order.index(src):order.index(dest)+1])]


def interpolate(a, b, t):
    return tuple(x+(y-x)*t for x, y in zip(a, b))


def slot_pose(col, level):
    return ("low" if level < 4 else "high", 1 if COLUMNS[col-1][1] <= 0 else -1)


def route(col, level, lane, pose, h, loaded):
    heading, off = COLUMNS[col-1] if col else (0, BELTS[lane-1])
    angle = radians(heading)
    side = pose[1]
    path = []

    def current():
        return path[-1].q[-1] if path else home(pose)

    def at(a, z, prev):
        along = a-154.3
        xy = along*cos(angle)-off*sin(angle), along*sin(angle)+off*cos(angle)
        return wind(prev, inverse(xy, z, heading, pose))

    def swing(label, end):
        path.append(joint(label, current(), end, loaded))

    def slide(label, start, end):
        length = dist(start, end)
        count = ceil(length/10-1e-9)
        nodes = [current()]
        for k in range(1, count+1):
            nodes.append(at(*interpolate(start, end, k/count), nodes[-1]))
        rate = max(abs(a-b)/v for left, right in pairwise(nodes)
                   for a, b, v in zip(left, right, SPEED))
        v = min(250 if label == "seat" else 1000, length/(count*rate))/(1+loaded)
        path.append(Leg(label, nodes, duration(length, v, 1200), v, 1200, True))

    if col:
        rotation = heading*side if heading == 180 else heading
        swing("turn", (current()[0]+rotation, *current()[1:]))
        z = 500*level-300+h/2+20*loaded
        if col == 6:
            swing("diagonal", wind(current(), inverse((-230, 450*side), z, 210*side, pose)))
        radius = 584.3 if col == 6 else 350
        swing("draw", at(radius, z, current()))
        slide("touch", (radius, z), (1040, z))
        if loaded:
            slide("seat", (1040, z), (1040, z-20))
    else:
        radius = 980+20*loaded
        z = 700+h/2
        swing("lift", raised(pose))
        swing("above", at(radius, 1400, current()))
        slide("lower", (radius, 1400), (radius, z))
        if not loaded:
            slide("touch", (radius, z), (1000, z))
    return path


def seconds(legs):
    return sum(leg.seconds for leg in legs)


def scene(col, level, lane):
    table = (1210, -1090, 0, 790, 2180, 700)
    boxes = [(-3000, -3000, -200, 6000, 6000, 200), (-125, -125, 0, 250, 250, 1100),
             table, (2000, -2000, 0, 200, 4000, 3000)]
    boxes.extend((1200, y-240, 700, 670, 480, 430)
                 for k, y in enumerate(BELTS, 1) if k != lane)
    chosen, center = COLUMNS[col-1] if col else (0, 0)
    support = table if lane else None
    z = level*500-300
    for face, lo, hi in [(-90, -1950, 1220), (90, -1220, 1950), (180, -1240, 1240)]:
        regions = [(1240, lo, hi, 0, 2630)]
        if face == chosen:
            regions = []
            for a, w, under, over in [(1250, 280, z, z+460), (1240, 360, z-70, z+500)]:
                left, right = center-w, center+w
                regions.extend([(a, lo, left, 0, 2630), (a, right, hi, 0, 2630),
                                (a, left, right, 0, under), (a, left, right, over, 2630)])
        for a, t, u, bottom, top in regions:
            if top <= bottom or u <= t:
                continue
            if face == 180:
                box = -1950, -u, bottom, 1950-a, u-t, top-bottom
            elif face == 90:
                box = -u, a, bottom, u-t, 1950-a, top-bottom
            else:
                box = t, -1950, bottom, u-t, 1950-a, top-bottom
            if a == 1250 and top == z:
                support = box
            boxes.append(box)
    return sorted(boxes), support


def chain(q):
    """Radial, lateral and vertical projections, independent of DH matrix products."""
    a, b, c, d, e, _ = map(radians, q)
    cs, sn = cos(a), sin(a)
    s = b+c+d
    u, v = -862*cos(b), -862*sin(b)
    r, z = u-728.7*cos(b+c), v-728.7*sin(b+c)
    dx = -sin(e)*cos(s)
    normal = (cs*dx+sn*cos(e), sn*dx-cs*cos(e), -sin(s)*sin(e))

    def xyz(radial, lateral, height):
        return cs*radial+sn*lateral, sn*radial-cs*lateral, 1336.3+height

    shoulder = xyz(0, 0, 0)
    upper = xyz(0, 260, 0)
    elbow = xyz(u, 260, v)
    low = xyz(u, 43, v)
    fore = xyz(r, 43, z)
    bend = xyz(r, 201, z)
    wrist = xyz(r+159.3*sin(s), 201, z-159.3*cos(s))
    tip = tuple(x+154.3*y for x, y in zip(wrist, normal))
    links = [((0, 0, 1100), shoulder), (shoulder, upper), (upper, elbow), (elbow, low),
             (low, fore), (fore, bend), (bend, wrist), (wrist, tip)]
    return links, tip, normal


def sub(a, b):
    return a[0]-b[0], a[1]-b[1], a[2]-b[2]


def dot(a, b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def clamp(x):
    return max(0, min(1, x))


def segment_distance(first, second):
    p, q = first
    r, s = second
    x, y, w = sub(q, p), sub(s, r), sub(p, r)
    xx, yy, xy, wx, wy = dot(x, x), dot(y, y), dot(x, y), dot(w, x), dot(w, y)
    denom = xx*yy-xy*xy
    a = clamp((xy*wy-yy*wx)/denom) if denom > 0 else 0
    b = clamp((wy+xy*a)/yy)
    a = clamp((xy*b-wx)/xx)
    return hypot(*(w[j]+a*x[j]-b*y[j] for j in range(3)))


def segment_box(link, box):
    """Minimize point-box distance on intervals between slab crossings."""
    p, q = link
    pieces = [(a, b-a, c, c+w) for a, b, c, w in zip(p, q, box, box[3:])]
    cuts = sorted([0., 1.]+[t for a, d, c, e in pieces if d
                            for t in ((c-a)/d, (e-a)/d) if 0 < t < 1])
    best = inf
    for left, right in pairwise(cuts):
        mid = (left+right)*.5
        linear = quad = 0.
        for a, d, c, e in pieces:
            y = a+d*mid
            if y < c or y > e:
                linear += d*((c if y < c else e)-a)
                quad += d*d
        t = max(left, min(right, linear/quad)) if quad else left
        best = min(best, sum(max(c-a-d*t, a+d*t-e, 0)**2 for a, d, c, e in pieces))
    return sqrt(best)


def nearest(links, radii, boxes):
    best = inf
    for (a, b), radius in zip(links, radii):
        left = tuple(map(min, a, b))
        right = tuple(map(max, a, b))
        for box in boxes:
            bound = best+radius
            if (left[0]-box[0]-box[3] >= bound or box[0]-right[0] >= bound
                    or left[1]-box[1]-box[4] >= bound or box[1]-right[1] >= bound
                    or left[2]-box[2]-box[5] >= bound or box[2]-right[2] >= bound):
                continue
            best = min(best, segment_box((a, b), box)-radius)
    return best


def gaps(q, h, world, ignore=None, changing=None):
    links, tip, normal = chain(q)
    first = nearest(links[1:], RADII[1:], world)
    third = min(segment_distance(links[i], links[j])-RADII[i]-RADII[j] for i, j in PAIRS)
    if changing is None:
        changing = abs(normal[2]) > 1e-7
    if changing:
        tool = tip, tuple(x+200*y for x, y in zip(tip, normal))
        radius = hypot(150, 100)
        second = min(segment_distance(tool, link)-radius-r for link, r in zip(links[:5], RADII))
        return first, second, third, nearest([tool], [radius], world)
    c, s, _ = normal
    tool = [(0, -50, -50, 150, 100, 100), (150, -150, -100, 50, 300, 200)]
    if h:
        tool.append((200, -240, -h/2, 670, 480, h))

    def local(p):
        x, y, z = sub(p, tip)
        return c*x+s*y, c*y-s*x, z

    second = nearest([(local(a), local(b)) for a, b in links[:5]], RADII, tool)
    last = inf
    for i, (a, _, _, length, width, height) in enumerate(tool):
        along = a+length/2
        for box in world:
            if i == 2 and box == ignore:
                continue
            x, y, z, dx, dy, dz = box
            x += dx/2-tip[0]-c*along
            y += dy/2-tip[1]-s*along
            last = min(last, max(abs(z+dz/2-tip[2])-(dz+height)/2,
                                 abs(x)-(dx+abs(c)*length+abs(s)*width)/2,
                                 abs(y)-(dy+abs(s)*length+abs(c)*width)/2,
                                 abs(c*x+s*y)-(length+abs(c)*dx+abs(s)*dy)/2,
                                 abs(c*y-s*x)-(width+abs(c)*dy+abs(s)*dx)/2))
    return first, second, third, last

def recompute(data):
    out = {"schema": "rack/1"}
    if data.keys() != {"schema", "rest", "inverse", "slots", "lanes", "changes", "moves",
                       "passes", "scenes", "gaps", "loads"}:
        raise ValueError("unexpected fixture groups")
    for name in list(data)[1:]:
        rows = out[name] = []
        for x in data[name]:
            def inputs(*keys):
                return {k: x[k] for k in keys}

            def pose():
                return x["mode"], x["side"]

            if name == "rest":
                y = dict(inputs("mode", "side"), qDeg=home(pose()), liftDeg=raised(pose()))
            elif name == "inverse":
                y = inputs("wristMm", "flangeZMm", "headingDeg", "mode", "side")
                y.update(qDeg=inverse(x["wristMm"], x["flangeZMm"], x["headingDeg"], pose()))
            elif name == "slots":
                y = inputs("column", "level", "heightMm", "loaded")
                col, level = x["column"], x["level"]
                path = route(col, level, 0, slot_pose(col, level), x["heightMm"], x["loaded"])
                y.update(wayDeg=[p.q[-1] for p in path], seconds=seconds(path))
            elif name == "lanes":
                y = inputs("lane", "mode", "side", "heightMm", "loaded")
                path = route(0, 0, x["lane"], pose(), x["heightMm"], x["loaded"])
                y.update(wayDeg=[p.q[-1] for p in path[1:]], toLiftS=seconds(path[1:]),
                         restToLiftS=path[0].seconds)
            elif name == "changes":
                y = inputs("fromPose", "toPose")
                y.update(seconds=seconds(changes(tuple(x["fromPose"]), tuple(x["toPose"]))))
            elif name == "moves":
                y = inputs("column", "level", "lane", "heightMm", "fromPose")
                c, l = x["column"], x["level"]
                target = slot_pose(c, l)
                duration_s = .65+seconds(changes(tuple(x["fromPose"]), target))
                for loaded in (True, False):
                    duration_s += seconds(route(c, l, 0, target, x["heightMm"], loaded))
                    duration_s += seconds(route(0, 0, x["lane"], target, x["heightMm"], loaded))
                y.update(seconds=duration_s)
            elif name == "passes":
                y = inputs("fromLane", "toLane", "mode", "side", "heightMm")
                y.update(seconds=.65+sum(seconds(route(0, 0, k, pose(), x["heightMm"], loaded)[int(loaded):])
                                         for k in (x["fromLane"], x["toLane"]) for loaded in (False, True)))
            elif name == "scenes":
                y = inputs("column", "level", "lane")
                y.update(boxes=scene(x["column"], x["level"], x["lane"])[0])
            elif name == "gaps":
                y = inputs("qDeg", "heightMm", "column", "level", "lane", "supportSkipped")
                world, support = scene(x["column"], x["level"], x["lane"])
                y.update(gapMm=gaps(x["qDeg"], x["heightMm"], world, support if x["supportSkipped"] else None))
            else:
                y = inputs("sizeMm", "weightKg")
                margins, only = load(x["sizeMm"], x["weightKg"])
                y.update(marginNNmKg=margins, island8Only=only)
            rows.append(y)
    return out


def compare(a, b, where="rack"):
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        for name in a:
            compare(a[name], b[name], where+"."+name)
    elif isinstance(a, (tuple, list)) and isinstance(b, list) and len(a) == len(b):
        for j, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f"{where}[{j}]")
    elif type(a) in (float, int) and type(b) in (float, int) and abs(a-b) <= 1e-5:
        return
    elif type(a) is not type(b) or a != b:
        raise ValueError(f"Mismatch at {where}: {a!r} != {b!r}")


def fixture_bytes(value):
    def numeric(x, precision):
        if isinstance(x, (tuple, list)):
            return [numeric(k, precision) for k in x]
        return round(x, precision) if isinstance(x, float) else x

    parts = [' "schema":"rack/1"']
    for key, rows in list(value.items())[1:]:
        rendered = []
        for row in rows:
            obj = {k: numeric(v, 7 if k.endswith("Deg") else 6) for k, v in row.items()}
            rendered.append("  "+json.dumps(obj, separators=(",", ":"), allow_nan=False))
        parts.append(f' "{key}":[\n'+",\n".join(rendered)+"\n ]")
    return ("{\n"+",\n".join(parts)+"\n}\n").encode("ascii")


def peak_acceleration(leg):
    # Differentiate the radial wrist projection twice with respect to time.
    a, v = leg.acceleration, leg.speed
    t_acc = min(v/a, leg.seconds/2)
    delta = [radians(y-x) for x, y in zip(*leg.q)]
    dq, de, df, _, dw, _ = delta
    df += de
    sign = 1 if cos(radians(sum(leg.q[0][1:4]))) < 0 else -1
    rate = dq+sign*dw
    peak = 0.
    for phase in range(3):
        for k in range(101):
            if phase == 1:
                t = (leg.seconds-2*t_acc)*k/100
                u, speed, accel = a*t_acc*(t_acc/2+t), a*t_acc, 0.
            else:
                t = t_acc*k/100
                u, speed, accel = a*t*t/2, a*t, a
                if phase == 2:
                    u, accel = 1-u, -accel
            _, b, c, _, w, _ = map(radians, interpolate(*leg.q, u))
            r = dr = ddr = ddz = 0.
            for x, dx, length in [(b, de, 862), (b+c, df, 728.7)]:
                r -= length*cos(x)
                dr += length*sin(x)*dx*speed
                ddr += length*(sin(x)*dx*accel+cos(x)*(dx*speed)**2)
                ddz += length*(-cos(x)*dx*accel+sin(x)*(dx*speed)**2)
            radial = ddr-r*(dq*speed)**2+201*dq*accel
            side = 2*dr*dq*speed+r*dq*accel+201*(dq*speed)**2
            off = sign*w-pi/2
            ax = -cos(off)*(rate*speed)**2-sin(off)*rate*accel
            ay = -sin(off)*(rate*speed)**2+cos(off)*rate*accel
            for length in (100, 400, 670):
                f = 354.3+length/2
                peak = max(peak, hypot(radial+f*ax, side+f*ay, ddz))
    return peak/1000


def bound(start, end, h, switch):
    x, y, z, w, t, _ = [radians(b-a) for a, b in zip(start, end)]
    m = abs(x)*hypot(1590.7, 201)+862*abs(y)+728.7*abs(y+z)
    if switch:
        f = 354.3+hypot(150, 100)
        return m+(abs(x)+abs(y+z+w))*(159.3+f)+abs(t)*f
    f = hypot(1024.3, 240, h/2) if h else hypot(354.3, 150, 100)
    return m+max(abs(x-t), abs(x+t))*f


def sweep(heights):
    full, _ = scene(0, 0, 0)
    minima = {name: [inf]*4 for name in ("slot", "lane", "change")}
    total = dict(poses=0, paths=0, changes=0, maxAccel=0., maxMoveS=0., maxPassS=0., maxChangeS=0.)
    failed = []

    def test(kind, key, path, height, boxes, support):
        swap = kind == "change"
        total["changes" if swap else "paths"] += 1
        for part in path:
            if any(abs(angle) > (180 if j == 2 else 360) for node in part.q for j, angle in enumerate(node)):
                failed.append([kind, key, height, part.label, "limit"])
            if height and not part.straight:
                peak = peak_acceleration(part)
                total["maxAccel"] = max(total["maxAccel"], peak)
                if peak > 1.8:
                    failed.append([kind, key, height, part.label, peak])
            world = full if part.label in ("lift", "above") else boxes
            omit = support if height and part.label in ("seat", "lower") else None
            for start, end in pairwise(part.q):
                length = bound(start, end, height, swap)
                u = 0.
                while True:
                    q = interpolate(start, end, u) if u < 1 else end
                    gap = gaps(q, height, world, omit, swap)
                    minima[kind] = list(map(min, minima[kind], gap))
                    total["poses"] += 1
                    slack = min(gap[0]-40, (gap[1]-40)/2, (gap[2]-40)/2, gap[3]-8)
                    if slack < 0:
                        failed.append([kind, key, height, part.label, gap])
                        return
                    if u >= 1:
                        break
                    u = min(1., u+max(10., slack)/length) if length else 1.

    delay = {}
    for a, b in product(POSES, repeat=2):
        chain_legs = changes(a, b)
        delay[a, b] = seconds(chain_legs)
        if a < b and len(chain_legs) == 1:
            test("change", [a, b], chain_legs, 0, full, None)
    total["maxChangeS"] = max(delay.values())
    for height in heights:
        costs, short = {}, {}
        for pose, lane in product(POSES, range(1, 5)):
            paths = [route(0, 0, lane, pose, height, load_it) for load_it in (False, True)]
            costs[pose, lane] = sum(map(seconds, paths))
            short[pose, lane] = seconds(paths[0])+seconds(paths[1][1:])
            for h, path in zip([0, height], paths):
                test("lane", [pose, lane], path, h, *scene(0, 0, lane))
        for pose, i, j in product(POSES, (1, 2), (3, 4)):
            total["maxPassS"] = max(total["maxPassS"], short[pose, i]+short[pose, j]+.65)
        for col, level in product(range(1, 12), range(1, 6)):
            pose = slot_pose(col, level)
            cycle = .65
            for loaded in (False, True):
                path = route(col, level, 0, pose, height, loaded)
                cycle += seconds(path)
                test("slot", [col, level], path, height if loaded else 0, *scene(col, level, 0))
            for prior, lane in product(POSES, range(1, 5)):
                move = cycle+delay[prior, pose]+costs[pose, lane]
                if move > total["maxMoveS"]:
                    total.update(maxMoveS=move, slowMove=[col, level, lane, height, prior])
    return dict(total, minMm=minima, failed=failed)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--heights")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    if args.heights is not None:
        values = [float(v) for v in args.heights.split(",")]
        if len(values) != len(set(values)) or not all(isfinite(h) and 100 <= h <= 430 for h in values):
            parser.error("Expected distinct heights from 100 to 430 mm.")
        report = sweep(values)
        print(json.dumps(report, allow_nan=False))
        if report["failed"] or max(report["maxMoveS"], report["maxPassS"]) > 42:
            raise SystemExit(1)
        return
    data = json.loads(FIXTURE.read_bytes())
    fresh = recompute(data)
    if args.write:
        encoded = fixture_bytes(fresh)
        compare(fresh, json.loads(encoded))
        if len(encoded) > 131072:
            raise ValueError("Oversize fixture")
        FIXTURE.write_bytes(encoded)
    else:
        compare(fresh, data)
    print(FIXTURE.name, ", ".join(f"{k}={len(v)}" for k, v in fresh.items() if k != "schema"))


if __name__ == "__main__":
    main()
