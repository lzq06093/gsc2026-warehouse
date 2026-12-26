"""Reconstruct the two synthetic camera takes from the independent route model."""
import argparse
from itertools import accumulate
import json
from math import ceil

import reference_rack as rack

FIX = rack.FIXTURE.with_name("rack_clip.json")


def transfers():
    # The same physical trip is played forward and backward on different paths.
    prior = rack.POSES[0]
    for box, (column, level, lane) in enumerate(((6, 1, 1), (2, 5, 3)), 1):
        pose = rack.slot_pose(column, level)
        for leg in rack.changes(prior, pose):
            yield box, False, leg
        prior = pose
        for visit in range(4):
            carrying = visit in (1, 2)
            use_belt = (box == 1) == (visit < 2)
            target = (0, 0, lane) if use_belt else (column, level, 0)
            route = rack.route(*target, pose, 240, carrying)
            if visit % 2:
                route.reverse()
                for leg in route:
                    leg.q.reverse()
            for leg in route:
                yield box, carrying, leg
            if visit in (0, 2):
                yield box, False, rack.Leg("pause", [route[-1].q[-1]], .25 if visit == 0 else .4, 0, 0, False)


def sample(leg, elapsed):
    if len(leg.q) == 1:
        return leg.q[0]
    v, a = leg.speed, leg.acceleration
    half = min(elapsed, leg.seconds-elapsed)
    tau = min(v/a, leg.seconds/2)
    distance = a*tau*(leg.seconds-tau)
    x = .5*a*half**2 if half <= tau else a*tau*(half-.5*tau)
    progress = (x if elapsed <= leg.seconds/2 else distance-x)/distance
    index = (len(leg.q)-1)*progress
    k = max(0, min(int(index), len(leg.q)-2))
    return rack.interpolate(leg.q[k], leg.q[k+1], index-k)


def controls():
    sections = list(transfers())
    ends = list(accumulate(leg.seconds for _, _, leg in sections))
    fps, speed = 30, 2
    count = ceil(ends[-1]*fps/speed)
    points = []
    for index in range(count):
        t = index*speed/fps
        j = next(i for i, end in enumerate(ends) if end > t)
        box, held, leg = sections[j]
        q = sample(leg, t-(ends[j-1] if j else 0))
        _, flange, direction = rack.chain(q)
        if held:
            assert abs(direction[2]) < 1e-7
        if index % 6 == 0 or index == count-1:
            points.append([t, box, int(held), *q, *flange, *direction])
    return dict(seconds=ends[-1], fps=fps, speed=speed, frames=2*count, points=points)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args(argv)
    data = controls()
    if args.write:
        FIX.write_text(json.dumps(data, separators=(",", ":"))+"\n", encoding="ascii", newline="\n")
    rack.compare(data, json.loads(FIX.read_bytes()))
    print(FIX.name, "samples", len(data["points"]), "frames", data["frames"], "seconds", data["seconds"])


if __name__ == "__main__":
    main()
