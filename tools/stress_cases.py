"""Expanded v44 search design. No dispatched warehouse rule changes."""
from functools import lru_cache
from hashlib import sha256
import json

import reference_pallet as pilot
import stall_cases as cases
import stall_search as search
from freeze_p1 import require

SIZES = {k:10*v for k,v in cases.BUDGET.items()}
OFFSETS = {k:253000000+200000*j for j,k in enumerate(SIZES)}
DRAW = 150000
SAMPLE = 200
HEADS = 20
STEP_COUNT = 200
GROUP = 20
SCHEMA = "stall-extended/1"
PREFIX = search.ROOT/"out"/"autopilot"/"v46-input"/"pilot_tuning.json"
FIXTURE = search.ROOT/"tests"/"fixtures"/"stress.json"
OUTPUT = search.ROOT/"out"/"autopilot"/"v53-repeat"


def encode(x):
    return search.encode(x).encode("ascii")


def digest(x):
    return sha256(encode(x)).hexdigest()


def design():
    return dict(schema=SCHEMA,origins=OFFSETS,counts=SIZES,sample=SAMPLE,starts=HEADS,
                steps=STEP_COUNT,block=GROUP,draw=DRAW,pilot=pilot.TUNING_SHA)


def decode_prefix(path):
    require(path.resolve()==path and path.is_file(),"Staged pilot file")
    data = path.read_bytes()
    require(sha256(data).hexdigest()==pilot.TUNING_SHA,"Pilot digest")
    x = json.loads(data)
    require(x["label"]=="pilot" and x["group"]=="tuning" and
            [q["rank"] for q in x["orders"]]==list(range(1,51)),"Pilot ranks")
    return {q["rank"]:tuple(tuple(b[:4]) for b in q["boxes"]) for q in x["orders"]}


@lru_cache(maxsize=1)
def prefix():
    return decode_prefix(PREFIX)


def make(name,i):
    require(name in SIZES and type(i) is int and 1<=i<=SIZES[name],"Case identity")
    src = prefix() if name=="large" else None
    return cases.build(name,i,src,seed=OFFSETS[name]+i)


def restored(name,i,kept):
    """Build the last accepted input, with no calls to a simulation."""
    require(list(kept)==sorted(set(kept)) and
            all(type(a) is int and 1<=a<=STEP_COUNT for a in kept),"Accepted step order")
    row = make(name,i)
    for step in kept:
        row = cases.mutate(row,step)
    return row


def attempt(spec,step=0):
    data = search.run(spec)
    data.update(step=step,input=digest(spec))
    return data


def problem(row):
    return bool(row["problem"] or set(row["violated"])-{"feed"})


def ordered(rows):
    """The first key is descending. Family, case and step break ties."""
    return sorted(rows,key=lambda r:(-r["score"],r["family"],r["index"],r["step"]))


def choose(all_rows):
    """Select unique inputs at the top, then the fixed v44 stratified sample."""
    import stall_panel
    chosen = []
    seen = set()
    for row in ordered(all_rows):
        if row["input"] not in seen:
            chosen.append(row)
            seen.add(row["input"])
            if len(chosen)==stall_panel.HIGHEST:
                break
    require(len(chosen)==stall_panel.HIGHEST,"Too few ranked inputs")
    index = {(r["family"],r["index"]):r for r in all_rows if r["step"]==0}
    for name,n in stall_panel.COUNTS.items():
        ranked = cases.FLOW.orders.seeded_order(SIZES[name],OFFSETS[name]+DRAW)
        used = 0
        for k in ranked:
            r = index[name,k]
            if r["input"] not in seen:
                chosen.append(r)
                seen.add(r["input"])
                used += 1
                if used==n:
                    break
        require(used==n,"Stratum too small")
    return chosen


def parent_steps(rows):
    """Index accepted changes, including the last step if it was an improvement."""
    scores = {}
    accepted = {}
    for item in rows:
        k = (item["family"],item["index"])
        if item["step"]==0:
            scores[k] = item["score"]
        elif item["score"]>scores[k]:
            accepted.setdefault(k,[]).append(item["step"])
            scores[k] = item["score"]
    return accepted


def restore_trial(row,accepted):
    family,i,j = row["family"],row["index"],row["step"]
    parents = [q for q in accepted.get((family,i),[]) if q<j]
    spec = restored(family,i,parents)
    if j:
        spec = cases.mutate(spec,j)
    require(digest(spec)==row["input"],"Selected input history")
    return spec
