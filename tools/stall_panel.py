"""Replay a prespecified stratified panel plus the 200 highest-scoring inputs."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path

import stall_cases as cases
import stall_search as search
import stall_hunt as hunt
from freeze_p1 import require

COUNTS = dict(mixed=600,tight=300,blocked=300,recall=300,low=245,opposed=250,large=5)
HIGHEST = 200


def panel(base,history):
    priorities = []
    lookup = {}
    for family in cases.BUDGET:
        for r in base[family]:
            priorities.append((-r["score"],family,r["index"],0))
        for h in history[family]:
            lookup[family,h["index"]] = h
            for step,score in enumerate(h["scores"],1):
                priorities.append((-score,family,h["index"],step))
    priorities.sort()
    chosen = []
    seen = set()
    for score,family,i,step in priorities:
        if step:
            record = lookup[family,i]
            a = hunt.restore(record,step)
        else:
            a = search.make(family,i)
        key = hashlib.sha256(search.encode(a).encode()).digest()
        if key in seen:
            continue
        seen.add(key)
        chosen.append((family,i,step,-score))
        if len(chosen)==HIGHEST:
            break
    plain = {(g,i) for g,i,j,_ in chosen if j==0}
    for name,size in COUNTS.items():
        indexes = cases.FLOW.orders.seeded_order(cases.BUDGET[name],cases.SEEDS[name]+70000)
        used = [i for i in indexes if (name,i) not in plain][:size]
        require(len(used)==size,"Insufficient controls")
        by = {a["index"]:a for a in base[name]}
        chosen.extend((name,i,0,by[i]["score"]) for i in used)
    require(len(chosen)==HIGHEST+sum(COUNTS.values()),"Panel count")
    return chosen,lookup


def histories(folder):
    return {name:list(map(json.loads,(folder/(name+".jsonl")).read_bytes().splitlines())) for name in cases.BUDGET}


def evidence(row):
    full = search.run(row,True)
    require(not full["problem"],"Cannot replay "+str(full.get("problem")))
    ref = dict(row,progress=full["progress"],reference=full["reference"])
    if row["family"]=="large":
        ref["inputArrival"] = [b[4] for o in row["orders"] for b in o["boxes"]]
        ref["orders"] = [dict(o,boxes=[]) for o in row["orders"]]
    return ref


def worker(args):
    order,(name,k,step,score),history = args
    spec = hunt.restore(history,step) if step else search.make(name,k)
    record = evidence(spec)
    require(record["progress"]["quietS"]==score,"Score changed on replay")
    record.update(number=order,step=step)
    return record


def export(raw,directed,dest):
    rows = hunt.read(raw)
    selected,lookup = panel(rows,histories(directed))
    jobs = [(n,key,lookup[key[:2]] if key[2] else None) for n,key in enumerate(selected,1)]
    with dest.open("x",encoding="ascii",newline="\n") as file, ProcessPoolExecutor(8) as pool:
        for n,r in enumerate(pool.map(worker,jobs),1):
            print(search.encode(r),file=file)
            if n%100==0:
                print("Selected",n,flush=True)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("original",type=Path)
    cli.add_argument("directed",type=Path)
    cli.add_argument("dest",type=Path)
    args = cli.parse_args()
    export(args.original,args.directed,args.dest)
