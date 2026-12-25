"""Exact synthetic checks for vertical removal and static contact forces."""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
import random

FIXTURE = Path(__file__).resolve().parents[1]/"tests"/"fixtures"/"safety_expected.json"
SEED = 20270105
GROUPS = {"stable": 40, "drop": 40, "force": 100}
TOL = F(1, 1000000)


def footprint(a, b):
    return tuple((max(a[i], b[i]), min(a[i]+a[i+3], b[i]+b[i+3])) for i in (0, 1))


def intersects(rect):
    return all(hi-lo > TOL for lo, hi in rect)


def cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def hull(points):
    def chain(seq):
        out = []
        for t in seq:
            while len(out) > 1 and cross(out[-2], out[-1], t) <= 0:
                out.pop()
            out.append(t)
        return out[:-1]
    vertices = sorted(set(points))
    h = chain(vertices)+chain(reversed(vertices))
    return h if len(h) >= 3 else []


def clip(poly, rect):
    """Sutherland-Hodgman clipping, including single-point and line contacts."""
    for i, bounds in enumerate(rect):
        for sign, bound in zip((1, -1), bounds):
            out = []
            for a, b in zip(poly, poly[1:]+poly[:1]):
                inside = (a[i]-bound)*sign >= 0
                if inside:
                    out.append(a)
                if inside != ((b[i]-bound)*sign >= 0):
                    u = F(bound-a[i], b[i]-a[i])
                    out.append(tuple(x+u*(y-x) for x, y in zip(a, b)))
            poly = out
    return poly


def stable(rows):
    regions = []
    for i, a in enumerate(rows):
        rect = footprint(a, a)
        if not a[2]:
            regions.append(hull(product(*rect)))
            continue
        area = 0
        points = []
        for b, poly in zip(rows[:i], regions):
            contact = footprint(a, b)
            if abs(b[2]+b[5]-a[2]) <= TOL and intersects(contact):
                (x, u), (y, v) = contact
                area += (u-x)*(v-y)
                points.extend(clip(poly, rect))
        region = hull(points)
        if 5*area < 4*a[3]*a[4] or not region:
            return False
        center = tuple(F(x+y, 2) for x, y in rect)
        for b, c in zip(region, region[1:]+region[:1]):
            d = cross(b, c, center)
            if d <= 0 or d*d < TOL*TOL*sum((x-y)**2 for x, y in zip(b, c)):
                return False
        regions.append(region)
    return True


def subtract(row, source, scale):
    for j, v in source.items():
        new = row.get(j, 0)-scale*v
        if new:
            row[j] = new
        elif j in row:
            del row[j]


def feasible(equations, rhs, variables):
    """Phase I simplex. Minimize the sum of artificials with Bland pivots."""
    n = len(rhs)
    basis = list(range(variables, variables+n))
    cost = {}
    for i, row in enumerate(equations):
        if rhs[i] < 0:
            rhs[i] *= -1
            row.update({j: -v for j, v in row.items()})
        subtract(cost, row, -1)
        row[basis[i]] = F(1)
    while any(b >= variables and value for b, value in zip(basis, rhs)):
        entering = min((j for j, v in cost.items() if v > 0), default=None)
        if entering is None:
            return False
        ratio, _, k = min((rhs[i]/row[entering], basis[i], i)
                          for i, row in enumerate(equations) if row.get(entering, 0) > 0)
        basis[k] = entering
        pivot = equations[k][entering]
        unit = {j: v/pivot for j, v in equations[k].items()}
        equations[k] = unit
        rhs[k] = ratio
        for i, row in enumerate(equations):
            if i != k and entering in row:
                factor = row[entering]
                rhs[i] -= factor*ratio
                subtract(row, unit, factor)
        subtract(cost, unit, cost[entering])
    return True


@lru_cache(maxsize=8192)
def balanced(rows):
    # Moments about a common origin, in exact kg and kg mm units.
    equations = [{} for _ in range(3*len(rows))]
    rhs = []
    k = 0
    for i, a in enumerate(rows):
        w = F(a[6])
        rhs.extend((w, w*F(2*a[0]+a[3], 2), w*F(2*a[1]+a[4], 2)))
        faces = [(-1, footprint(a, a))] if not a[2] else []
        for j, b in enumerate(rows):
            if j != i and abs(b[2]+b[5]-a[2]) <= TOL and intersects(footprint(a, b)):
                faces.append((j, footprint(a, b)))
        for j, face in faces:
            for x, y in product(*face):
                for offset, value in enumerate((1, x, y)):
                    if value:
                        equations[3*i+offset][k] = F(value)
                        if j >= 0:
                            equations[3*j+offset][k] = -F(value)
                k += 1
    return feasible(equations, rhs, k)


def remove(rows, i):
    take = {i}
    for j, a in enumerate(rows):
        if any(a[2] >= rows[k][2]+rows[k][5] and intersects(footprint(a, rows[k])) for k in take):
            take.add(j)
    return tuple(a for j, a in enumerate(rows) if j not in take)


def examples():
    f = tuple((100*i, 0, 200*i, 500, 400, 200, 5) for i in range(6))
    g = ((0, 0, 0, 800, 400, 200, 5), (0, 0, 200, 1000, 400, 100, 1),
         (0, 0, 300, 400, 400, 200, 4), (760, 0, 300, 300, 400, 200, 4))
    def heavy(n):
        return tuple(r[:6]+(20 if i == n-1 else 1,) for i, r in enumerate(f[:n]))
    return {
        "A": ((0, 0, 0, 400, 400, 200, 10), (250, 0, 200, 400, 400, 200, 5)),
        "B": ((0, 0, 0, 400, 400, 200, 5), (600, 0, 200, 400, 400, 200, 5)),
        "C": ((0, 0, 0, 400, 400, 300, 5), (0, 0, 300, 1200, 400, 200, 10)),
        "D": ((0, 0, 0, 200, 200, 300, 5), (0, 600, 0, 200, 200, 300, 5),
              (0, 0, 300, 600, 800, 200, 10)),
        "E": ((0, 0, 0, 600, 400, 200, 10), (350, 250, 200, 600, 400, 200, 10)),
        "F": f, "G": g, "H": g[:2]+g[3:],
        "I": ((0, 0, 0, 400, 400, 300, 5), (800, 0, 0, 400, 400, 300, 5),
              (0, 0, 300, 1200, 400, 200, 10)),
        "J": f[:5], "K": heavy(3), "L": heavy(4)
    }


def counterweights(r):
    # Stratify the force sample with wide beams and independently varied loads.
    width = 100*r.randint(7, 11)
    depth = 50*r.randint(4, 12)
    h = 50*r.randint(1, 4)
    overhang = width//2-50
    return ((0, 0, 0, width-overhang, depth, h, r.randint(1, 30)),
            (0, 0, h, width, depth, h, r.randint(1, 15)),
            (0, 0, 2*h, 200, depth, h, r.randint(15, 30)),
            (width-200, 0, 2*h, 200, depth, h, r.randint(8, 19)))


def generate(r, group, index):
    n = 3+index % 7
    rows = ()
    if group == "force" and index % 4 == 1:
        for row in counterweights(r):
            trial = rows+(row,)
            assert balanced(trial)
            rows = trial
        n = max(4, n)
    # Drop each candidate vertically onto the highest intersected face.
    for _ in range(3000):
        if len(rows) == n:
            return rows
        if not rows:
            dx, dy = 50*r.randint(8, 17), 50*r.randint(6, 12)
            x, y = 50*r.randint(0, 24-dx//50), 50*r.randint(0, 16-dy//50)
        else:
            b = r.choice(rows)
            dx = 50*r.randint(3, min(16, b[3]//50+2))
            dy = 50*r.randint(3, min(12, b[4]//50+2))
            x = 50*r.randint(max(0, b[0]//50-2), min(24-dx//50, (b[0]+b[3])//50-1))
            y = 50*r.randint(max(0, b[1]//50-2), min(16-dy//50, (b[1]+b[4])//50-1))
        hits = [b[2]+b[5] for b in rows if intersects(footprint((x, y, 0, dx, dy), b))]
        z, h = max(hits, default=0), 50*r.randint(1, 4)
        if (rows and not hits) or z+h > 1500:
            continue
        trial = rows+((x, y, z, dx, dy, h, r.randint(1, 30)),)
        if group == "stable" and not stable(trial):
            continue
        if group == "force" and not balanced(trial):
            continue
        rows = trial
    raise AssertionError((group, index, "generator exhausted"))


def fixture():
    fixed = examples()
    for name, rows in fixed.items():
        assert stable(rows) == (name == "K")
        assert balanced(rows) == (name in "GIJK")
    trials, losses, lost_moves = [], 0, 0
    r = random.Random(SEED)
    for group, count in GROUPS.items():
        for index in range(count):
            rows = generate(r, group, index)
            for i, a in enumerate(rows):
                assert all(not intersects(footprint(a, b)) or a[2] >= b[2]+b[5] for b in rows[:i])
                if group == "force":
                    assert balanced(rows[:i+1])
                if group == "stable":
                    assert stable(rows[:i+1])
            samples = [rows]+[remove(rows, i) for i in range(len(rows))]
            # Bit 1 means gate pass and bit 0 means force feasibility.
            flags = [2*int(stable(s))+int(balanced(s)) for s in samples]
            assert 2 not in flags and (flags[0] != 3 or all(f == 3 for f in flags))
            if group == "force":
                lost_moves += flags.count(0)
                losses += 0 in flags
            trials.append(dict(group=group, rows=rows, flags=flags))
    assert losses >= 5
    counts = Counter(flag for t in trials for flag in t["flags"])
    return dict(seed=SEED, examples=fixed, trials=trials, counts=[counts[k] for k in range(4)],
                losses=losses, lostMoves=lost_moves)


def expected_bytes():
    return (json.dumps(fixture(), separators=(",", ":"))+"\n").encode("ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = expected_bytes()
    if len(data) > 128*1024:
        parser.exit(1, "Safety fixture too large.\n")
    if args.write:
        FIXTURE.write_bytes(data)
    if FIXTURE.read_bytes() != data:
        parser.exit(1, "Safety fixture differs.\n")
    result = json.loads(data)
    print("groups", GROUPS, "counts", result["counts"], "losses", result["losses"],
          "lost moves", result["lostMoves"], "bytes", len(data))
