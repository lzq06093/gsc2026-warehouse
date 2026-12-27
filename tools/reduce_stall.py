"""Delete one cause at a time to a fixed point. Never change the approved floor."""
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json

import stall_search as search


def reduce_order(row,j,box=None):
    item = deepcopy(row)
    key = item["orders"][j]["orderId"]
    if box is not None:
        if len(item["orders"][j]["boxes"])==1:
            return None
        del item["orders"][j]["boxes"][box]
    else:
        if len(item["orders"])==1:
            return None
        del item["orders"][j]
        del item["ranks"][j]
    remap = {}
    rename = {}
    for q,o in enumerate(item["orders"],1):
        old = o["orderId"]
        updated = o["orderId"] = f"O{q:02d}"
        rename[old] = updated
        for i in range(1,len(o["boxes"])+1):
            k = i+int(box is not None and old==key and i>box)
            remap[f"{old}-{k:03d}"] = f"{updated}-{i:03d}"
    item["asks"] = []
    for g,k,t in row["asks"]:
        name = remap.get(f"O{g:02d}-{k:03d}")
        if name:
            item["asks"].append([int(name[1:3]),int(name[4:]),t])
    item["labels"] = [[remap[b],problem] for b,problem in row["labels"] if b in remap]
    changes = []
    for edit in item["edits"]:
        if edit["orderId"] not in rename:
            continue
        edit["orderId"] = rename[edit["orderId"]]
        if edit["kind"]=="drop":
            edit["value"] = [remap[b] for b in edit["value"] if b in remap]
            if not edit["value"]:
                continue
        changes.append(edit)
    item["edits"] = changes
    return item


def candidates(row):
    for key in ("asks","stops","closures","outages","labels","edits","side"):
        for k in range(len(row[key])):
            step = deepcopy(row)
            del step[key][k]
            if key=="outages" and step["approach"]:
                step["approach"] = []
            yield step
    for j,order in enumerate(row["orders"]):
        if len(row["orders"])>1:
            yield reduce_order(row,j)
        if len(order["boxes"])>1:
            for n in range(len(order["boxes"])):
                yield reduce_order(row,j,n)


def minimize(row,problem):
    tried = 0
    while True:
        for reduced in candidates(row):
            tried += 1
            if search.run(reduced)["problem"]==problem:
                row = reduced
                break
        else:
            return dict(spec=row,before=search.run(row),tried=tried)


def original(r):
    return minimize(search.make(r["family"],r["index"]),r["problem"])


def sample(folder,destination):
    items = [x for path in ([folder] if folder.is_file() else sorted(folder.glob("*.jsonl"))) for x in map(json.loads,path.read_bytes().splitlines())
             if x["problem"] in ("limit","stalled")]
    with destination.open("x",encoding="ascii",newline="\n") as f, ProcessPoolExecutor(4) as pool:
        for value in pool.map(original,items):
            f.write(search.encode(value)+"\n")
            f.flush()
    print("Reduced",len(items),"examples.")


if __name__=="__main__":
    import sys
    sample(Path(sys.argv[1]),Path(sys.argv[2]))
