"""Local directed stress tests with explicit search history."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import time

import stall_cases as c
from stall_search import encode,make,run


def read(folder):
    all_rows = {name:[] for name in c.BUDGET}
    for p in sorted(folder.glob("*.jsonl")):
        for row in map(json.loads,p.read_bytes().splitlines()):
            all_rows[row["family"]].append(row)
    for name,n in c.BUDGET.items():
        assert sorted(x["index"] for x in all_rows[name])==list(range(1,n+1)),name
    return all_rows


def climb(job):
    row,limit,*audit = job
    name,i = row["family"],row["index"]
    best = make(name,i)
    spec = dict(family=name,index=i,initial=row["score"],attempts=limit)
    score = row["score"]
    accepted = []
    problems = []
    maximum = row
    observed = []
    checks = {}
    motion = 0
    for step in range(1,limit+1):
        child = c.mutate(best,step)
        current = run(child)
        if audit:
            receipt = audit[0]/f"{name}-{i:03d}.steps"
            with receipt.open("x" if step==1 else "a",encoding="ascii",newline="\n") as f:
                print(encode(current),file=f)
        observed.append(current["score"])
        for k,v in current.get("checked",{}).items():
            checks[k] = checks.get(k,0)+v
        motion = max(motion,current.get("motion",0))
        if current["problem"] or current.get("violated"):
            problems.append(dict(step=step,detail=current))
        if current["score"]>score and current["problem"] not in ("AssertionError","ValueError"):
            accepted.append(step)
            best = child
            maximum = current
            score = current["score"]
    return dict(spec,accepted=accepted,maximum=maximum,problems=problems,scores=observed,
                checks=checks,motion=motion)


def restore(h,trial=0):
    s = make(h["family"],h["index"])
    for q in h["accepted"]:
        if trial and q>=trial:
            break
        s = c.mutate(s,q)
    return c.mutate(s,trial) if trial else s


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original",type=Path)
    parser.add_argument("results",type=Path)
    parser.add_argument("families",nargs="*")
    parser.add_argument("--attempts",type=int,default=c.DIRECTIONS)
    args = parser.parse_args()
    assert 1<=args.attempts<=c.DIRECTIONS
    rows = read(args.original)
    args.results.mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(10) as pool:
        for name in args.families or c.BUDGET:
            samples = sorted(rows[name],key=lambda r:(-r["score"],r["index"]))[:20]
            start = time.monotonic()
            with (args.results/(name+".jsonl")).open("x",encoding="ascii",newline="\n") as f:
                for history in pool.map(climb,[(row,args.attempts,args.results) for row in samples]):
                    print(encode(history),file=f,flush=True)
                    print(name,history["index"],history["initial"],history["maximum"]["score"],
                          "issues",len(history["problems"]),"elapsed",round(time.monotonic()-start,3),flush=True)


if __name__=="__main__":
    main()
