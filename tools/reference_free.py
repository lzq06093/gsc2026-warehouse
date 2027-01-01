"""Independent flexible unload and B0 refill for synthetic or authenticated pilot decks."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import islice
import json
from pathlib import Path

from freeze_p1 import require
import fixture_check
import reference_repair as repair

pallet = repair.pallet
station = repair.episode
ROLES = (*repair.ROLES, "rebuildFree")
REASONS = ("ok","heavy","pick","approach","reach","covered","place","carry","buffer")
FIXTURE = repair.FIXTURE.with_name("rebuild_free.json")
SEED = 2027640000


def movement(n,r,moves,manual):
    """A handoff charges the sunk moves in addition to a clean full rebuild."""
    require(all(type(x) is int for x in (n,r,moves,manual)) and 1<=r<=n and moves>=0 and manual in (0,1),
            "Invalid movement inputs")
    lower = n+(n-r)
    total = moves+manual*lower
    return dict(n=n,r=r,bound=lower,charged=total,difference=total-lower)


def exposed(order):
    """A smaller z and a positive-area horizontal intersection impose precedence."""
    return [k for k,v in order.items() if not any(
        b[2]<v[2] and all(b[j]<v[j]+v[j+3] and v[j]<b[j]+b[j+3] for j in (0,1))
        for b in order.values())]


def rebuild_free(rows,original,ids):
    cell = station.Recall(rows,ids)
    remote = {}
    history,tests,targets = [],[],[]
    cart = list(range(1,len(rows)+1))

    def result(phase="none",why="none"):
        if phase!="none":
            history.append(repair.action(dict(kind="Handover",box=0,pid=cell.active),None))
        metrics = repair.check_trace(rows,ids,history,"rebuildFree",0)
        return dict(metrics,trace=history,stage=phase,reason=why,trials=tests,targets=targets)

    def test(phase,part,slot,width,proposal):
        marker = [len(history)+1,phase,cell.active,part,slot,width]
        if not proposal:
            tests.append([*marker,REASONS.index("buffer")])
            return "buffer"
        decision,why = cell.attempt(proposal)
        tests.append([*marker,REASONS.index(why or "ok")])
        if not why:
            require(decision and decision["box"]==part,"Motion violated deck safety")
            history.append(repair.action(dict(decision,pid=cell.active),cell.last_plan))
        return why

    while cell.deck:
        why = None
        for part in reversed(cart):
            if part not in cell.deck or station.above(cell.deck,part):
                continue
            if part in ids:
                source = cell.deck[part]
                x,y,z = repair.motion.RETURN
                dest = (x-source[3]/2,y-source[4]/2,z,*source[3:])
                why = test(1,part,1,1,("Extract",part,dest,cell.rotation[part]))
            else:
                ports = list(islice(cell.store_options(part),8))
                if not ports:
                    why = test(1,part,0,0,None)
                for j,(pose,angle) in enumerate(ports,1):
                    why = test(1,part,j,len(ports),("Buffer",part,pose,angle))
                    if not why:
                        remote[part] = cell.store.pop(part)
                        break
                    if why in ("heavy","pick","approach"):
                        break
            if not why:
                break
        else:
            require(why is not None,"No exposed carton")
            return result("unload",why)

    layout = repair.restack(rows,original,ids) if remote else []
    targets = [[pid,i,*dest,turn] for pid,deck in enumerate(layout,1) for i,dest,turn in deck]
    for pid,deck in enumerate(layout,1):
        if pid!=cell.active and not repair.finish(cell,history,True):
            return result("exchange","home")
        remaining = {i:pose for i,pose,_ in deck}
        turns = {i:angle for i,_,angle in deck}
        while remaining:
            ready = exposed(remaining)
            require(ready,"B0 dependency cycle")
            for i in ready:
                cell.store[i] = remote[i]
                why = test(2,i,1,1,("PlaceBack",i,remaining[i],turns[i]))
                if not why:
                    del remaining[i],remote[i]
                    break
                del cell.store[i]
            else:
                return result("refill",why)
    require(not remote and not cell.store and not cell.wanted,"Missing final delivery")
    return result() if repair.finish(cell,history) else result("close","home")

def predict(item):
    rank,boxes = item
    record = repair.inventory((rank,boxes))
    checks = {}
    for case in record["cases"]:
        deck = record["decks"][case["deck"]-1]
        rows = repair.values(boxes,deck)
        checks[str(case["code"])] = rebuild_free(rows,[i for i,_,_ in deck],case["ids"])
    return dict(label="pilot",record=record,checks=checks)


def export(folder):
    require(folder.resolve()==folder and not folder.exists(),"Use a new private folder")
    source = pallet.tuning()
    require(len(source)==50 and pallet.local.sha(pallet.manifest(source))==pallet.TUNING_SHA,"Tuning only")
    folder.mkdir(parents=True)
    with ProcessPoolExecutor(8) as jobs:
        for item in jobs.map(predict,source.items()):
            rank = item["record"]["rank"]
            with (folder/f"r{rank:02d}.json").open("xb") as f:
                f.write(pallet.encoded(item))
            print("pilot free",rank,len(item["checks"]),flush=True)


def inputs(index):
    require(type(index) is int and 1<=index<=1002,"Fixture range")
    if index==1001:
        return [[0,0,0,300,200,600,40,0],[300,0,0,200,200,100,5,0],[600,0,0,200,200,100,5,0]],[3,2]
    if index==1002:
        return [[0,0,0,1000,800,600,5,0],[1000,0,0,200,800,110,5,0],[1000,0,110,200,800,100,5,0],
                [1000,0,210,200,800,90,5,0],[1000,0,300,200,800,80,5,0]],[5]
    if index==1:
        return [[0,0,z,300,200,150,5,0] for z in (0,150,300)],[1]
    if index==2:
        return [[0,0,0,300,200,600,5,0],[300,0,0,200,200,100,5,0]],[2]
    if index==3:
        return [[0,0,0,300,200,600,5,0],[0,200,0,200,200,100,5,0]],[1]
    if index==4:
        return [[0,0,0,350,250,160,40,0]],[1]
    if index==5:
        return [[0,0,0,250,250,200,5,90],[0,0,200,250,250,200,5,0]],[1,2]
    if index==6:
        return [[0,0,150*i,800,650,150,4,0] for i in range(4)],[2]
    if index==7:
        return [[0,0,0,300,200,600,5,0],[300,0,0,200,200,100,5,0],
                [600,0,0,200,200,100,5,0]],[3]
    if index==8:
        return [[0,0,0,300,200,150,40,0],[550,0,0,300,200,150,5,0]],[1]
    words = iter(pallet.orders.seeded_order(256,SEED+index))
    stacks = 1+next(words)%3
    boxes = []
    for col in range(stacks):
        count = 1+next(words)%(4 if stacks==1 else 2)
        width = 160+next(words)%195
        depth = 165+next(words)%230
        if index%11==0:
            depth = width
        z = 0
        for level in range(count):
            height = 80+next(words)%170
            if col==0 and level==0 and stacks>1 and index%3==0:
                height += 380
            boxes.append([col*400,next(words)%70 if not level else boxes[-1][1],z,width,depth,height,
                          3+next(words)%7,90*(next(words)%2)])
            z += height
    if index%19==0:
        boxes[0][6] = 40
    count = min(len(boxes),1+index%3 if index%4==0 else 1)
    ids = pallet.orders.seeded_order(len(boxes),SEED+2000+index)[:count]
    return boxes,ids


def example(index):
    rows,ids = inputs(index)
    seq = list(range(1,len(rows)+1))
    free = rebuild_free(rows,seq,ids)
    recorded = []
    repair.episode.run(rows,ids,trace=recorded)
    trace = [repair.action(step,plan) for step,plan in recorded]
    local = repair.check_trace(rows,ids,trace,"local",0)
    comparison = movement(len(rows),len(ids),local["moves"],local["manual"])
    return dict(index=index,rows=rows,ids=ids,free=free,local=dict(local,trace=trace),comparison=comparison)


def fixture():
    return pallet.encoded(dict(label="synthetic",examples=[example(i) for i in (*range(1,9),1001,1002)]))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--batch",type=Path)
    group.add_argument("--export",type=Path)
    group.add_argument("--compare",type=Path,nargs="+")
    args = cli.parse_args()
    if args.batch:
        with args.batch.open("xb") as f,ProcessPoolExecutor(8) as pool:
            for item in pool.map(example,range(1,1001),chunksize=2):
                f.write(pallet.encoded(item))
                if item["index"]%100==0:
                    print("synthetic",item["index"],flush=True)
    elif args.export:
        export(args.export.absolute())
    elif args.compare:
        import audit_free
        audit_free.compare(args.compare[0],args.compare[1:])
    else:
        fixture_check.check(FIXTURE.name, FIXTURE.read_bytes(), fixture())
        print("Ten synthetic free rebuild and fallback controls matched.")


if __name__=="__main__":
    main()
