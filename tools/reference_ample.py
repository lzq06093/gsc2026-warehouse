"""Independent E4 ample-storage control on synthetic or authenticated tuning inputs."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import audit_pilots as audit
import reference_repair as repair
from freeze_p1 import require

pallet = repair.pallet
FIXTURE = repair.FIXTURE.with_name("ample_storage.json")
SEED = 2027620000


def ample(rows, original, asked):
    """Only the parcel being presented at a buffer port can occupy that port."""
    state = repair.episode.Recall(rows, asked)
    remote = {}
    history = []

    def transport(event):
        if not event or not event["box"]:
            return False
        history.append(repair.action(dict(event, pid=state.active), state.last_plan))
        return True

    def handoff():
        return history + [repair.action(dict(kind="Handover", box=0, pid=state.active), None)]

    for box in reversed(tuple(state.deck)):
        require(not state.store, "Buffer port must start empty")
        if box in asked:
            if not transport(state.extract(box)):
                return handoff()
        else:
            if not transport(state.try_store("Buffer", box)):
                return handoff()
            remote[box] = state.store.pop(box)
    for index, deck in enumerate(repair.restack(rows, original, asked)):
        if index and not repair.finish(state, history, True):
            return handoff()
        for box, dest, turn in deck:
            require(not state.store and box in remote, "Missing stored carton")
            state.store[box] = remote.pop(box)
            event, _ = state.attempt(("PlaceBack", box, dest, turn))
            if not transport(event):
                return handoff()
    require(not remote and not state.store, "Unclaimed remote carton")
    return history if repair.finish(state, history) else handoff()


def controls(rows, original, ids):
    expected = repair.controls(rows, original, ids)
    log = ample(rows, original, ids)
    metrics = repair.check_trace(rows, ids, log, "rebuildAmple", 0)
    expected["rebuildAmple"] = dict(metrics, trace=log)
    return expected


def example(index):
    require(type(index) is int and 1<=index<=1000, "Synthetic index")
    words = iter(pallet.orders.seeded_order(256, SEED+index))
    count = 1+next(words)%5
    height = 105+next(words)%115
    x, y = next(words)%3*100, next(words)%2*100
    size = (240+next(words)%190, 150+next(words)%140, height)
    boxes = [[x,y,height*i,*size,3+next(words)%5,90*(next(words)%2)] for i in range(count)]
    requested = pallet.orders.seeded_order(count, SEED+2000+index)[:min(count,1+int(index%4==0))]
    if index%13==0:
        boxes[-1][6] = 40
    if index<=3:
        boxes = [[0,0,150*i,300,200,150,5,0] for i in range(4-index)]
        requested = [1]
    elif index==4:
        boxes, requested = [[0,0,0,350,250,160,40,0]], [1]
    elif index==5:
        boxes = [[0,0,0,300,200,150,4,0],[0,0,150,300,200,150,4,0]]
        requested = [2,1]
    elif index==6:
        boxes = [[0,0,150*i,300,200,150,5,0] for i in range(5)]
        requested = [1,3]
    result = controls(boxes, list(range(1,len(boxes)+1)), requested)
    return dict(index=index, rows=boxes, ids=requested, expected=result)


def fixture():
    return pallet.encoded(dict(label="pilot", examples=[example(k) for k in (1,2,3,4,5,6,7,13)]))


def sample(item):
    boxes, record, trials = item
    selected = {}
    for q in record["cases"]:
        if (record["rank"], q["code"]) in trials:
            deck = record["decks"][q["deck"]-1]
            selected[str(q["code"])] = controls(repair.values(boxes, deck), [i for i,_,_ in deck], q["ids"])
    return dict(label="pilot", record=record, checks=selected, removals=[])


def export(folder):
    require(folder.resolve()==folder and not folder.exists(), "Fresh pilot reference folder")
    source = pallet.tuning()
    require(pallet.local.sha(pallet.manifest(source))==pallet.TUNING_SHA, "Authenticated tuning data required")
    folder.mkdir(parents=True)
    with ProcessPoolExecutor(8) as jobs:
        records = list(jobs.map(repair.inventory,source.items()))
        trials, _ = repair.schedule(records)
        require(len(set(trials))==len(trials)==100, "E4 sample")
        with (folder/"selection.json").open("xb") as f:
            f.write(pallet.encoded(dict(label="pilot", seed=20274681, trials=trials)))
        print("pilot sample fixed before motion calculation",len(trials),flush=True)
        work = [(source[r["rank"]], r, trials) for r in records]
        for item in jobs.map(sample, work):
            rank = item["record"]["rank"]
            with (folder/f"r{rank:02d}.json").open("xb") as f:
                f.write(pallet.encoded(item))
            print("pilot E4",rank,"checks",len(item["checks"]),flush=True)


def compare(inputs, paths):
    expected = {e["index"]: e for e in map(json.loads, inputs.read_bytes().splitlines())}
    require(sorted(expected)==list(range(1,1001)), "Synthetic case count")
    counts = Counter()
    more = []
    for path in paths:
        for row in map(json.loads,path.read_bytes().splitlines()):
            item = expected.pop(row["index"])
            observed = dict(ids=item["ids"], plans=row["plans"])
            audit.repair_case(observed,item["rows"],item["expected"],ample=True)
            z = row["plans"]
            a,b = z["rebuildAmple"],z["rebuild"]
            both = not a["manual"] and not b["manual"]
            if both and a["moves"]>b["moves"]:
                more.append([item["index"],a["moves"],b["moves"]])
            counts.update(cases=1, ampleMoves=a["moves"], handoffs=a["manual"],
                          originalHandoffs=b["manual"], both=int(both), policies=len(z))
    require(not expected, "Missing controls")
    print("E4 synthetic comparisons",dict(counts),"extra moves on complete pairs",more)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument("--export",type=Path)
    modes.add_argument("--batch",type=Path)
    modes.add_argument("--compare",type=Path,nargs="+")
    args = cli.parse_args()
    if args.export:
        export(args.export.absolute())
    elif args.batch:
        with args.batch.open("xb") as f, ProcessPoolExecutor(8) as jobs:
            for item in jobs.map(example,range(1,1001),chunksize=3):
                f.write(pallet.encoded(item))
                if item["index"]%100==0:
                    print("synthetic",item["index"],flush=True)
    elif args.compare:
        compare(args.compare[0],args.compare[1:])
    else:
        require(fixture()==FIXTURE.read_bytes(), "Ample storage controls changed")
        print("Eight synthetic E4 controls and all four policies matched.")


if __name__=="__main__":
    main()
