"""Post hoc interval sensitivity for the published anonymous P1 gate table."""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction
import hashlib
import io
import json
import math
from pathlib import Path
import random
from statistics import NormalDist

import reference_compare as reference

ROOT = Path(__file__).resolve().parents[1]
CSV_SHA256 = "5df07947ec4e8a75e02d1de10403dbf638541637fd1c3894a2ec2f4aff51a82a"
SEED = 20261225
RESAMPLES = 20_000
N = 200


def differences(payload):
    """The reviewed CSV has B0 followed by four choices per family. B1 was frozen."""
    if hashlib.sha256(payload).hexdigest() != CSV_SHA256:
        raise ValueError("CSV checksum differs from the reviewed input.")
    lines = list(csv.reader(io.StringIO(payload.decode("ascii")), strict=True))
    if len(lines) != 1+17*N or lines[0] != ["gateIndex", "configId", "pallets", "erc"]:
        raise ValueError("Expected 3,400 measurements with the gate CSV header.")
    labels = [r[1] for r in lines[1:18]]
    if (labels[0] != "B0" or len(set(labels)) != 17 or
            labels != sorted(labels, key=reference.LABELS.index) or
            any(not labels[4*i+j].startswith(family+"-")
                for i, family in enumerate(reference.FAMILIES) for j in range(1, 5))):
        raise ValueError("Invalid configuration order.")
    table = []
    for i in range(N):
        row = []
        for j, label in enumerate(labels):
            rank, config, count, cost = lines[17*i+j+1]
            p, e = int(count), Fraction(cost)
            if rank != str(i+1) or config != label or p <= 0 or e < 0:
                raise ValueError(f"Invalid measurement at gate index {i+1}.")
            row.append((p, e))
        table.append(row)
    frozen = (0, [dict(cols=range(i, i+4)) for i in (1, 5, 9, 13)])
    return [[float(r[3]) for r in group] for group in reference.decisions(table, frozen)]


def quantile(ordered, p):
    pos = (len(ordered)-1)*p
    left = math.floor(pos)
    return ordered[left]+(ordered[math.ceil(pos)]-ordered[left])*(pos-left)


def moments(values):
    mean = math.fsum(values)/len(values)
    return mean, math.sqrt(math.fsum((x-mean)**2 for x in values)/(len(values)-1))


def intervals(d):
    if len(d) != N or not all(math.isfinite(x) for x in d):
        raise ValueError("Expected 200 finite paired differences.")
    m, s = moments(d)
    if s == 0 or min(d) == max(d):
        raise ValueError("Zero sample standard deviation. Studentization is undefined.")
    # Restart the same stream for each comparison so the order draws are paired.
    rng = random.Random(SEED)
    means, pivots = [], []
    root = math.sqrt(N)
    for _ in range(RESAMPLES):
        sample_mean, sample_sd = moments(rng.choices(d, k=N))
        if sample_sd == 0:
            raise ValueError("Zero resample standard deviation. Studentization is undefined.")
        means.append(sample_mean)
        pivots.append((sample_mean-m)/(sample_sd/root))
    means.sort()
    pivots.sort()
    normal = NormalDist()
    proportion = sum(x < m for x in means)/RESAMPLES
    if not 0 < proportion < 1:
        raise ValueError("Cannot estimate a finite BCa bias correction.")
    z0 = normal.inv_cdf(proportion)
    omitted = [math.fsum(d[:i]+d[i+1:])/(N-1) for i in range(N)]
    center = math.fsum(omitted)/N
    u = [center-x for x in omitted]
    acceleration = math.fsum(x**3 for x in u)/(6*math.fsum(x*x for x in u)**1.5)

    def adjusted(p):
        z = z0+normal.inv_cdf(p)
        return normal.cdf(z0+z/(1-acceleration*z))

    tails = (0.025, 0.975)
    return dict(meanDifference=m, sampleStd=s,
                percentile=[quantile(means, p) for p in tails],
                bca=[quantile(means, adjusted(p)) for p in tails],
                studentized=[m-quantile(pivots, p)*s/root for p in reversed(tails)])


def reference_bytes(payload):
    values = []
    for i, d in enumerate(differences(payload)):
        values.append(dict(budget=("loose", "tight")[i//2], proposal=("M1R", "M1")[i % 2],
                           **intervals(d)))
    result = dict(purpose="Post hoc sensitivity analysis after viewing the provisional results. "
                          "These reference intervals do not enter the gate decision.",
                  usedForDecision=False, csvSha256=CSV_SHA256, simpleRule="B1",
                  recallLabel="synthetic recall probabilities", meanRecallRate=0.03,
                  orderCount=N, confidence=0.95, seedPerComparison=SEED,
                  bootstrapResamples=RESAMPLES, comparisons=values)
    return (json.dumps(result, indent=2, allow_nan=False)+"\n").encode("ascii")


def check(write=False):
    folder = ROOT/"results"
    source = folder/"p1_gate_runs.csv"
    target = folder/"p1_gate_reference.json"
    if source.resolve() != source or target.resolve() != target:
        raise ValueError("Redirected reference path.")
    content = reference_bytes(source.read_bytes())
    if write and not target.exists():
        with target.open("xb") as stream:
            stream.write(content)
    if not target.is_file() or target.read_bytes() != content:
        raise ValueError("Missing or different reference JSON. Existing files are never overwritten.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Create the reference JSON if absent")
    args = parser.parse_args(argv)
    try:
        check(args.write)
    except (ValueError, ArithmeticError, OSError, IndexError, csv.Error) as exc:
        parser.exit(1, f"Reference check failed: {exc}\n")
    print("Verified 12 post hoc reference intervals for four comparisons.")


if __name__ == "__main__":
    main()
