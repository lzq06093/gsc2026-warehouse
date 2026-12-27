"""Deterministic stress search. Raw and selected evidence remain local."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import time
import traceback

import reference_stall as service
import stall_cases as cases

ROOT = Path(__file__).resolve().parents[1]
SOURCE = None


def source_data():
    global SOURCE
    if SOURCE is None:
        path = ROOT/"data"/"raw"/cases.FLOW.local.DATA_NAME
        SOURCE = cases.FLOW.dataset(path,"rehearsal")
    return SOURCE


def make(name,i):
    return cases.build(name,i,source_data() if name=="large" else None)


def encode(obj):
    return json.dumps(obj,ensure_ascii=True,separators=(",",":"),allow_nan=False)


def run(spec,detail=False):
    basic = dict(family=spec["family"],index=spec["index"],seed=spec["seed"])
    try:
        full = service.run(spec)
        if detail:
            return full
        if full["problem"]:
            summary = full["summary"]
            return dict(basic,problem=full["problem"],clock=summary["clock"],wait=summary["blocked"],
                        pending=summary["pending"],score=full.get("progress",{}).get("quietS",cases.GRID.CLOCK.limit))
        d = full["reference"]
        traffic = full["progress"]
        return dict(basic,problem="",score=traffic["quietS"],at=traffic["startS"],motion=traffic["movingS"],
                    events=len(d["events"]),jobs=len(d["jobs"]),checked=full["checked"],violated=full["violated"],
                    blocked=full["blocked"],
                    digest=hashlib.sha256(encode([d["events"],d["jobs"],d["tracks"],d["decks"]]).encode()).hexdigest())
    except Exception as ex:
        location = traceback.extract_tb(ex.__traceback__)[-1]
        return dict(basic,problem=type(ex).__name__,message=str(ex)[:180],
                    where=Path(location.filename).name+":"+str(location.lineno),score=-1)


def trial(args):
    name,i = args
    row = make(name,i)
    return run(row)


def stage(path,name,start,end,pool):
    timer = time.monotonic()
    outputs = []
    with path.open("x",encoding="ascii",newline="\n") as file:
        jobs = [(name,i) for i in range(start,end+1)]
        for n,item in enumerate(pool.map(trial,jobs,chunksize=1 if name=="large" else 6),1):
            file.write(encode(item)+"\n")
            outputs.append(item)
            if n%200==0:
                file.flush()
    print(encode(dict(family=name,start=start,end=end,wall=round(time.monotonic()-timer,3),
                      problems=dict(Counter(s["problem"] or "ok" for s in outputs)))),flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=["sample","remainder"])
    cli.add_argument("folder",type=Path)
    cli.add_argument("families",nargs="*")
    args = cli.parse_args()
    args.folder.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(8) as pool:
        for name in args.families or list(cases.BUDGET):
            if name not in cases.BUDGET:
                raise ValueError("Unknown family")
            start,end = (1,200) if args.action=="sample" else (201,cases.BUDGET[name])
            if start<=end:
                stage(args.folder/f"{name}-{start}-{end}.jsonl",name,start,end,pool)


if __name__=="__main__":
    main()
