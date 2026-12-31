"""Verify coverage replicas against both independent implementations and report both tails."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import math
from pathlib import Path

import reference_statistics as ref
from freeze_p1 import require

ROOT = ref.ROOT
SOURCE = ROOT/"out"/"autopilot"/"v50-controls"/"coverage.csv"
REPLICA = ROOT/"out"/"autopilot"/"v50-matlab"/"coverage.csv"
REPORT = ROOT/"results"/"p5_interval_study.md"
COUNTERS = ("n","trial","sampleSeed","bootstrapSeed","upper","better","worse","tied","usable","constant")


def counts(pair,truth):
    a,b = pair
    require(math.isfinite(a) and math.isfinite(b) and b>=a,"Interval order")
    return "below" if truth<a-1e-12 else "above" if truth>b+1e-12 else "covered"


def parse(line):
    require(len(line)==len(ref.HEADER),"Trial width")
    out = {k:float(v) for k,v in zip(ref.HEADER[1:],line[1:],strict=True)}
    require(all(math.isfinite(x) for x in out.values()),"Nonfinite interval")
    for k in COUNTERS:
        require(out[k]==int(out[k]),"Nonintegral field "+k)
        out[k]=int(out[k])
    out["shape"]=line[0]
    return out


def review(r,k,j,i):
    n = ref.SIZES[j-1]
    order = 100000*k+10000*j+i
    require((r["shape"],r["n"],r["trial"],r["sampleSeed"],r["bootstrapSeed"])==
            (ref.SHAPES[k-1],n,i,2027500000+order,2077500000+order),"Study roster")
    high = r["upper"]
    require(0<=high<=n,"Impossible sample")
    x,y = ((-1,1),(-.52,1.83),(-.52,1.83),(0,0))[k-1]
    truth = [0,-.1675,-.4495,0][k-1]
    require(abs(r["truth"]-truth)<=1e-12 and (k<4 or high==0),"Population mean")
    values = [x]*(n-high)+[y]*high
    summary = {key:r[key] for key in (*ref.SCALARS,"n")}
    require(summary["constant"] in (0,1),"Constant flag")
    summary.update(seed=r["bootstrapSeed"],draws=ref.DRAWS,constant=bool(summary["constant"]))
    for method in ref.METHODS:
        summary[method] = [r[method+t] for t in ("Lo","Hi")]
    ref.audit(values,[0.]*n,summary)
    return {name:counts(summary[name],truth) for name in ref.METHODS}


def analyze(control=SOURCE,observed=REPLICA):
    ref.plan()
    require(control.resolve()!=observed.resolve(),"Independent paths required")
    stats = []
    largest = 0
    with control.open(encoding="ascii",newline="") as c, observed.open(encoding="ascii",newline="") as m:
        expected,actual = csv.reader(c,strict=True),csv.reader(m,strict=True)
        require(tuple(next(expected))==tuple(next(actual))==ref.HEADER,"Coverage header")
        for k,name in enumerate(ref.SHAPES,1):
            for j,n in enumerate(ref.SIZES,1):
                study = {key:Counter() for key in ref.METHODS}
                points = skipped = 0
                for i in range(1,ref.TRIALS+1):
                    p,q = parse(next(expected)),parse(next(actual))
                    try:
                        labels = review(q,k,j,i)
                        require(review(p,k,j,i)==labels,"Different tail outcome")
                        require(all(p[key]==q[key] for key in COUNTERS),"Different counts")
                        for key in ref.HEADER[1:]:
                            err = abs(p[key]-q[key])
                            require(err<=1e-9,f"{key} differs by {err}")
                            largest = max(err,largest)
                    except ValueError as ex:
                        raise ValueError(f"{name} n={n} trial={i} {ex}") from ex
                    for key,label in labels.items():
                        study[key][label]+=1
                    points+=q["constant"]
                    if not q["constant"]:
                        skipped+=ref.DRAWS-q["usable"]
                for key,events in study.items():
                    require(sum(events.values())==ref.TRIALS,"Trial accounting")
                    stats.append(dict(shape=name,n=n,interval=key,trials=ref.TRIALS,covered=events["covered"],
                                      percent=100*events["covered"]/ref.TRIALS,below=events["below"],above=events["above"],
                                      points=points,omittedPivots=skipped if key=="studentized" else 0))
        require(next(expected,None) is None and next(actual,None) is None,"Extra replication")
    return stats,largest


def document(stats):
    """Reconstruct the immutable v50 report, including the selection status recorded at that time."""
    lines = ["# Coverage of paired mean intervals | Synthetic study","",
        "Each row uses 2,000 independent outer seeds. Every sample has 10,000 paired bootstrap replicates. "
        "The nominal coverage is 95%. The experiment contains 24,000 synthetic samples. "
        "No warehouse order or observed paired difference was resampled for this study.","",
        "| Population | Low outcome | High outcome | High probability | True mean |",
        "|---|---:|---:|---:|---:|",
        "| symmetric | -1.00 | 1.00 | 50% | 0 |",
        "| skew85 | -0.52 | 1.83 | 15% | -0.1675 |",
        "| skew97 | -0.52 | 1.83 | 3% | -0.4495 |",
        "| zero | 0 | 0 | 0% | 0 |","",
        "The unequal outcomes use the two rounded magnitudes in [limitations](../docs/limitations.md). "
        "The probabilities define artificial two-point populations. The zero population is constant. "
        "The 500-observation samples are synthetic.","",
        "Below and above count the true mean strictly below the lower endpoint and strictly above the upper endpoint. "
        "Equality within 1e-12 is covered. Each of those counts plus covered sums to 2,000. "
        "A constant sample returns its point for all methods. The points column counts those samples. "
        "Omitted pivots counts zero-spread resamples from nonconstant samples for studentization only.","",
        "| Population | n | Interval | Covered | Coverage | Below | Above | Points | Omitted pivots |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|"]
    for s in stats:
        name = dict(percentile="Percentile",bca="BCa",studentized="Studentized")[s["interval"]]
        lines.append(f'| {s["shape"]} | {s["n"]} | {name} | {s["covered"]} | {s["percent"]:.2f}% | '
                     f'{s["below"]} | {s["above"]} | {s["points"]} | {s["omittedPivots"]} |')
    lines.extend(["","Within each population the same outer samples and bootstrap draws feed all three methods. "
                  "For one-based population h, size index j and trial i, the outer seed is "
                  "2027500000 + 100000 h + 10000 j + i. The bootstrap seed adds 50000000. "
                  "See the [analysis plan](../docs/analysis_plan.md) for the interval definitions. "
                  "The recorded interval choice remains undecided."])
    return ("\n".join(lines)+"\n").encode("ascii")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write",action="store_true")
    mode.add_argument("--compare",action="store_true")
    args=cli.parse_args()
    result,delta=analyze()
    raw=document(result)
    require(len(raw)<=131072 and REPORT.resolve()==REPORT,"Study output")
    if args.write:
        with REPORT.open("xb") as f:
            f.write(raw)
    require(REPORT.read_bytes()==raw,"Coverage text changed")
    print("Matched 24000 samples, 72000 intervals and all 36 tail tallies. Max absolute discrepancy",delta)
    print("Historical study retained. The 2027-01-01 JST plan selects BCa for future conclusions.")


if __name__=="__main__":
    main()
