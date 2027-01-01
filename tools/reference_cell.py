"""Offline, independent time-domain reconstruction of checked recall paths."""
from dataclasses import dataclass
from itertools import pairwise
from math import cos, dist, hypot, radians, sin, sqrt
from pathlib import Path
from types import SimpleNamespace
import argparse
import json
import re

import fixture_check
import reference_move as arm
import reference_run as recall

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT/"tests"/"fixtures"/"cell_expected.json"
NAMES = ("A", "H", "R", "A_stop", "A_nogrip")
LEGS = ("approach", "descend", "lift", "carry", "lower", "retreat")


def timing():
    src = (ROOT/"src"/"+rap"/"cellTiming.m").read_text(encoding="ascii")
    raw = re.findall(r"^p\.(\w+) = (.*?);$", src, re.M)
    return SimpleNamespace(**{k: tuple(map(float, v[1:-1].split())) if v.startswith("[") else float(v)
                              for k, v in raw})


P = timing()
DT = P.stepS


def tip(q):
    # Resolve the wrist offsets in the plane of the shoulder, then rotate about Z.
    a, b, c, e, f = radians(q[0]), radians(q[1]), radians(q[1]+q[2]), radians(sum(q[1:4])), radians(q[4])
    d, links = arm.D, arm.A
    radius = links[1]*cos(b)+links[2]*cos(c)+d[4]*sin(e)-d[5]*cos(e)*sin(f)
    offset = d[3]+d[5]*cos(f)
    height = d[0]+links[1]*sin(b)+links[2]*sin(c)-d[4]*cos(e)-d[5]*sin(e)*sin(f)
    return (arm.BASE[0]+cos(a)*radius+sin(a)*offset, arm.BASE[1]+sin(a)*radius-cos(a)*offset,
            arm.BASE[2]+height)


@dataclass
class Segment:
    step: int
    name: str
    line: bool
    a: tuple
    b: tuple

    def __post_init__(self):
        self.start, self.end = tip(self.a), tip(self.b)
        self.delta = [y-x for x, y in zip(self.a, self.b, strict=True)]
        self.norm2 = sum(x*x for x in self.delta)
        self.action = {"descend": 1, "lower": 2}.get(self.name, 0)
        self.length = abs(self.end[2]-self.start[2]) if self.line else max(map(abs, self.delta))
        speed, self.acc = (P.lineSpeed, P.lineAccel) if self.line else (P.jointSpeed, P.jointAccel)
        self.ramp = min(speed/self.acc, sqrt(self.length/self.acc))
        self.duration = self.ramp+self.length/(self.acc*self.ramp) if self.length else 0

    def at(self, t):
        if t <= 0:
            return self.a
        if t >= self.duration:
            return self.b
        left = self.duration-t
        if t < self.ramp:
            s = self.acc*t*t/2
        elif left < self.ramp:
            s = self.length-self.acc*left*left/2
        else:
            s = self.acc*self.ramp*(t-self.ramp/2)
        k = s/self.length
        if self.line:
            z = self.start[2]+k*(self.end[2]-self.start[2])
            return arm.posture((*self.start[:2], z), self.a[0]-90-self.a[5])
        return [x+k*d for x, d in zip(self.a, self.delta)]

    def error(self, q):
        p = tip(q)
        if self.line:
            lateral = hypot(p[0]-self.start[0], p[1]-self.start[1])
            lo, hi = sorted((self.start[2], self.end[2]))
            return hypot(lateral, max(0, lo-p[2], p[2]-hi)), lateral
        f = sum((v-x)*d for v, x, d in zip(q, self.a, self.delta))/self.norm2
        foot = [x+min(1., max(0., f))*d for x, d in zip(self.a, self.delta)]
        return dist(p, tip(foot)), 0.


def table(steps):
    result = []
    for index, step in enumerate(steps, 1):
        legs = step["legs"]
        for leg in legs if isinstance(legs, list) else (legs,):
            q = leg["qDeg"]
            line = leg["kind"] == "line"
            for first, last in ([(q[0], q[-1])] if line else pairwise(q)):
                row = Segment(index, leg["name"], line, first, last)
                if row.length > 1e-9:
                    result.append(row)
    if not 1 <= len(result) <= 1000:
        raise ValueError("Invalid motion table length.")
    return result


def episode(rows, stop=None, fail=0, stride=0):
    """Drive the command phase and observe the plant before each synchronous update."""
    ends = [None]*len(rows)
    q, v = list(rows[0].a), [0.]*6
    n = index = wanted = sensed = streak = wait = 0
    mode, speed, elapsed = 1, 1., 0.
    log, dwell = [], [0]*7
    grips = releases = 0
    peak = deviation = side = 0.
    while mode < 5:
        if n*DT >= 1200:
            raise TimeoutError("Cell time limit.")
        row = rows[index]
        if stride and n % stride == 0:
            log.append([n, index+1, mode, sensed, *q])
        dwell[mode] += 1
        target = int(not (stop and stop[0] <= n < stop[1]))
        speed += min(DT/P.brakeS, max(-DT/P.brakeS, target-speed))
        speed = min(1., max(0., speed))
        new_time = min(elapsed+DT*speed, row.duration) if mode == 1 else elapsed
        ref = row.at(elapsed)
        future = row.at(new_time) if new_time != elapsed else ref
        finish = False
        if mode == 1:
            elapsed = new_time
            if elapsed >= row.duration:
                mode = 2
        elif mode == 2:
            if (speed == 1 and max(map(abs, v)) <= P.settleSpeed
                    and max(abs(x-y) for x, y in zip(q, row.b)) <= P.settleDeg):
                if row.action:
                    mode, wanted, wait = row.action+2, int(row.action == 1), 0
                else:
                    finish = True
        else:
            wait += 1
            finish = speed == 1 and sensed == wanted
            if mode == 3 and not sensed and wait >= round(P.gripLimitS/DT):
                mode = 6

        streak = streak+1 if sensed != wanted else 0
        if wanted == 1 and index+1 == fail:
            streak = 0
        if streak >= round((P.gripS if wanted else P.releaseS)/DT):
            sensed, streak = wanted, 0
            grips += sensed
            releases += 1-sensed
        err, lat = row.error(q)
        deviation, side = max(deviation, err), max(side, lat)
        for j, limit in enumerate(P.speedLimit):
            peak = max(peak, abs(v[j])/limit)
            u = (future[j]-ref[j])/DT+P.gain*(ref[j]-q[j])
            q[j] += DT*v[j]
            v[j] += DT*(max(-limit, min(limit, u))-v[j])/P.lagS
        if finish:
            ends[index] = n
            index += 1
            mode = 5 if index == len(rows) else 1
            elapsed = 0.
        n += 1
    return dict(outcome="done" if mode == 5 else "grip", samples=n, timeS=n*DT,
                idealS=sum(r.duration for r in rows), rows=len(rows), grips=grips, releases=releases,
                settleSamples=dwell[2], gripSamples=dwell[3], releaseSamples=dwell[4],
                toolMm=deviation, lateralMm=side, speedRatio=peak, finalDeg=q, rowEnds=ends, trace=log)


def synthetic(name):
    label = name[0]
    args = dict(zip("ABCDEFGHIJKLMNPQR", [*recall.cases(), *recall.extra_cases()], strict=True))[label]
    trace = []
    recall.run(*args, trace=trace)
    steps = []
    for entry, plan in trace:
        legs = []
        if plan:
            home = entry["kind"] == "Home"
            names = ("rise", "home")[-len(plan["legs"]):] if home else LEGS
            for key, path in zip(names, plan["legs"], strict=True):
                kind = "joint" if key in ("approach", "carry", "home") else "line"
                legs.append(dict(kind=kind, name=key, qDeg=path))
        steps.append(dict(legs=legs))
    rows = table(steps)
    stop = [3300, 4300] if name == "A_stop" else None
    fail = 2 if name == "A_nogrip" else 0
    return dict(name=name, recall=label, stopSamples=stop, failRow=fail,
                table=[[r.step, r.name, int(r.line), r.length, r.duration, r.action] for r in rows],
                **episode(rows, stop, fail, 100 if label == "A" else 500))


def expected_bytes():
    return (json.dumps([synthetic(n) for n in NAMES], allow_nan=False, separators=(",", ":"))+"\n").encode("ascii")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    data = expected_bytes()
    if args.write:
        FIXTURE.write_bytes(data)
    else:
        fixture_check.check(FIXTURE.name, FIXTURE.read_bytes(), data)
    print("Reconstructed five synthetic timing examples.")
