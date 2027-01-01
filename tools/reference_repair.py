"""Physical repair controls and independent replay of pilot receipts."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import copy
from fractions import Fraction
from itertools import pairwise
import json
import math
from pathlib import Path
import time

import fixture_check
import reference_pallet as pallet
import reference_run as episode
import reference_cell as clock
import reference_safety as checks
from freeze_p1 import require

geom, motion = pallet.geom, episode.motion
ROLES = ("rebuild","restore","local")
EXPANDED = (*ROLES,"rebuildAmple")
KINDS = ("Buffer","MakeRoom","Shift","Extract","PlaceBack","Home","NewPallet","Close","Handover")
QUESTIONS = ("lower","middle","upper","pair","triple","batch")
FIXTURE = pallet.FIXTURE.with_name("repair_pilots.json")
P = clock.P


def matrix(x):
    return [x] if x and not isinstance(x[0],list) else x


def values(boxes,deck):
    return [(*row,boxes[i-1][3],rot) for i,row,rot in deck]


def requests(boxes,decks,rank):
    pools = [[] for _ in QUESTIONS]
    skipped = 0
    for d,deck in enumerate(decks,1):
        rows = values(boxes,deck)
        if any(motion.margin(row[6],row[5]) < -1e-6 for row in rows):
            skipped += 1
            continue
        graph = pallet.erc.lifts(rows)
        groups = {}
        for i,(r,blocks) in enumerate(zip(rows,graph,strict=True),1):
            tier = (1 if r[2] else 0) if any(blocks) else (2 if r[2] else None)
            if tier is not None:
                pools[tier].append((d,[i]))
            groups.setdefault(boxes[deck[i-1][0]-1][4],[]).append(i)
        for m in (2,3):
            if len(rows)>=m:
                pools[m+1].append((d,list(range(1,len(rows)+1))))
        pools[5].extend((d,ids) for ids in groups.values() if len(ids)>1)
    out = []
    for j,candidates in enumerate(pools,1):
        if not candidates:
            continue
        seed = 202746500+rank*100+j
        k = pallet.orders.seeded_order(len(candidates),seed)[0]
        d,ids = candidates[k-1]
        if j in (4,5):
            ids = pallet.orders.seeded_order(len(ids),seed+20)[:j-2]
        out.append(dict(code=j,deck=d,ids=ids))
    return out,skipped


def duration(plan,home):
    names = (["rise","home"][-len(plan["legs"]):] if home else clock.LEGS)
    duration_s = 0
    for name,leg in zip(names,plan["legs"],strict=True):
        vertical = name not in ("approach","carry","home")
        for a,b in ([(leg[0],leg[-1])] if vertical else pairwise(leg)):
            segment = clock.Segment(1,name,vertical,a,b)
            if segment.length>1e-9:
                duration_s += segment.duration+(0,P.gripS,P.releaseS)[segment.action]
    return duration_s


def action(event,plan):
    op,i = event["kind"],event["box"]
    duration_s = duration(plan,op=="Home") if plan else 0
    target = event["dest"][:3] if i else (0,0,0)
    return [KINDS.index(op)+1,i,event["pid"],*target,event.get("rotation",0),duration_s]


def margin(deck):
    prior = []
    clearance = math.inf
    for i,b in enumerate(deck):
        require(all(0<=x and x+y<=z for x,y,z in zip(b[:3],b[3:6],(*geom.DECK,geom.HEIGHT))),"Outside deck")
        require(not any(min(min(b[k]+b[k+3],a[k]+a[k+3])-max(a[k],b[k]) for k in range(3))>0
                        for a in deck[:i]),"Overlapping freight")
        poly,_,ok,_ = geom.support(deck[:i],prior,b)
        require(ok,"Unstable deposit")
        prior.append(poly)
        center = (Fraction(2*b[0]+b[3],2),Fraction(2*b[1]+b[4],2))
        clearance = min(clearance,min(float(geom.turn(a,c,center))/math.sqrt(geom.squared(a,c))
                                      for a,c in geom.edges(poly)))
    return clearance


def restack(rows,original,asked):
    """Pack survivors with B0. Tie keys retain their original order sequence."""
    order = [(original[i],*b[3:6],False) for i,b in enumerate(rows)]
    seq = [i for i in pallet.methods.loading(order,0) if i not in asked]
    dims = [(b[4],b[3],b[5],b[6]) if b[7]==90 else tuple(b[3:7]) for b in rows]
    return pallet.gate.pack(dims,[0]*len(rows),seq,0)[0]


def check_trace(rows,ids,log,role,failed):
    """Reconstruct custody from opening geometry and the serialized action list only."""
    n = len(rows)
    ample = role=="rebuildAmple"
    remote = ample or role=="rebuildFree"
    complete_unload = remote or role=="rebuild"
    unloading = list(range(1,n+1))
    where = [1]*n
    state = [tuple(r[:6]) for r in rows]
    turns = [r[7] for r in rows]
    clearance = margin(state)
    returned = set()
    sequence = list(range(n))
    moves,extra,manual = 0,0,0
    actual = []
    cleared = False
    for index,x in enumerate(log):
        kind,b,p,*point = x
        require(1<=kind<=9 and type(kind) is int and len(x)==8 and x[7]>=0,"Invalid action")
        if remote:
            require(kind not in (2,3),"Access move in ample storage")
            if unloading and kind!=9:
                if ample:
                    require(b==unloading.pop() and kind==(4 if b in ids else 1),"Ample unload order")
                else:
                    require(b in unloading and kind==(4 if b in ids else 1),"Free unload identity")
                    unloading.remove(b)
            else:
                require(kind>=5,"Repeated ample transfer")
            require(p==1+extra+int(kind==7) and (kind!=8 or index==len(log)-1),"Ample deck order")
        if kind==7:
            extra += 1
            require(p==extra+1,"Pallet number")
        if kind==9:
            manual += 1
            require(index==len(log)-1,"Motion after handover")
        if kind>5:
            require(not b and (kind==6 or x[7]==0),"Non-transport action")
            continue
        i=b-1
        require(0<=i<n and b not in returned and x[7]>P.gripS+P.releaseS,"Duplicate identity or timing")
        source = where[i]
        require((source==p or source<0) and
                (kind==4 or (source<0)==(kind in (3,5))),"Inconsistent lift source")
        surface = {k:state[k] for k in sequence if where[k]==source}
        require(not episode.above(surface,i),"Covered lift")
        if role=="restore" and not failed:
            require(kind not in (2,3),"Extra access movement in strict restoration")
        sequence.remove(i)
        where[i] = 0
        moves += 1
        if kind==4:
            require(b in ids and point[:3]==[motion.RETURN[0]-state[i][3]/2,
                    motion.RETURN[1]-state[i][4]/2,motion.RETURN[2]],"Unrequested return")
            require(point[3]==turns[i],"Extraction angle")
            returned.add(b)
            continue
        require(point[3] in (0,90) and all(z==int(z) for z in point[:3]),"Pose")
        span = tuple(rows[i][3:6])
        if point[3]!=rows[i][7]:
            span = (span[1],span[0],span[2])
        pose = (*map(int,point[:3]),*span)
        if kind==5:
            target,origin = p,(0,0,0)
            if role=="restore" and not failed:
                require(p==1 and pose==tuple(rows[i][:6]) and point[3]==rows[i][7],"Restored pose")
            if complete_unload and not cleared:
                require(not any(a>0 for a in where) and set(ids)==returned,"Refill before unloading")
                cleared = True
        else:
            require(not complete_unload or not cleared or kind==3,"Unload after rebuild")
            table = [j for j,base in enumerate(episode.TABLES) if episode.inside(pose,base)]
            require(len(table)==1,"Unknown side table")
            target,origin = (-b if remote else -1-table[0]),episode.TABLES[table[0]]
        where[i] = target
        state[i] = pose
        turns[i] = point[3]
        sequence.append(i)
        occupied = [k for k in sequence if where[k]==target]
        require(sum(rows[k][6] for k in occupied)<=geom.WEIGHT,"Overweight surface")
        clearance = min(clearance,margin([episode.shift(state[k],origin,-1) for k in occupied]))
    require(log and log[-1][0] in (8,9),"Terminal state missing")
    if not manual:
        require(returned==set(ids) and all(k>=0 for k in where),"Incomplete automatic return")
        if remote:
            require(not unloading and moves==2*n-len(ids),"Ample transport count")
    require(len(sequence)+len(returned)==n,"Conservation")
    return dict(moves=moves,seconds=sum(x[7] for x in log),added=extra,manual=manual,
                minMarginMm=clearance,restoreFailed=failed)


def finish(state,history,extra=False):
    if state.q!=motion.posture(motion.HOME,0):
        plan,_ = motion.home(state.q,list(state.deck.values())+list(state.store.values()))
        if not plan:
            return False
        history.append(action(dict(kind="Home",box=0,pid=state.active),plan))
        state.q = plan["endDeg"]
    if extra:
        state.active += 1
        state.deck = state.decks[state.active] = {}
    history.append(action(dict(kind="NewPallet" if extra else "Close",box=0,pid=state.active),None))
    return True


def restore(rows,asked,local):
    survivors = [r[:6] for j,r in enumerate(rows,1) if j not in asked]
    if not checks.stable(survivors):
        return local,1
    state = episode.Recall(rows,asked)
    history = []
    while state.wanted:
        e = state.step()
        if e["kind"] not in ("Buffer","Extract"):
            return local,2
        history.append(action(dict(e,pid=1),state.last_plan))
    for i in reversed(list(state.store)):
        step,_ = state.attempt(("PlaceBack",i,tuple(rows[i-1][:6]),rows[i-1][7]))
        if not step or step["kind"]!="PlaceBack":
            return local,2
        history.append(action(dict(step,pid=1),state.last_plan))
    return (history,0) if finish(state,history) else (local,2)


def rebuild(rows,original,asked):
    model = episode.Recall(rows,asked)
    history = []
    def handoff():
        return history+[action(dict(kind="Handover",box=0,pid=model.active),None)]
    def move(step):
        if not step or not step["box"]:
            return False
        history.append(action(dict(step,pid=model.active),model.last_plan))
        return True
    for i in range(len(rows),0,-1):
        if not move(model.extract(i) if i in asked else model.try_store("Buffer",i)):
            return handoff()
    for d,deck in enumerate(restack(rows,original,asked)):
        if d and not finish(model,history,True):
            return handoff()
        for i,pose,turn in deck:
            while above:=episode.above(model.store,i):
                j = next(b for b in reversed(model.store) if b in above and not episode.above(model.store,b))
                if not move(model.try_store("Shift",j,i)):
                    return handoff()
                require(episode.above(model.store,i)<above,"Shift failed to clear the intended source")
            step,_ = model.attempt(("PlaceBack",i,pose,turn))
            if not move(step):
                return handoff()
    return history if finish(model,history) else handoff()


def controls(rows,original,ids):
    trace = []
    episode.run(rows,ids,trace=trace)
    local = [action(m,p) for m,p in trace]
    back,failed = restore(rows,ids,local)
    answer = {}
    for role,log in zip(ROLES,(rebuild(rows,original,ids),back,local),strict=True):
        metrics = check_trace(rows,ids,log,role,failed if role=="restore" else 0)
        answer[role] = dict(metrics,trace=log)
    return answer

def inventory(item):
    k,boxes = item
    c,decks = pallet.standard(boxes,k)
    cases,skipped = requests(boxes,decks,k)
    return dict(rank=k,column=c,decks=decks,cases=cases,skipped=skipped)


def schedule(records):
    trials = [(r["rank"],q["code"]) for r in records for q in r["cases"]]
    singles = [(r["rank"],p+1,i+1) for r in records for p,deck in enumerate(r["decks"]) for i,_ in enumerate(deck)]
    def select(data,seed):
        require(len(data)>=100,"Insufficient predeclared controls")
        return [data[i-1] for i in pallet.orders.seeded_order(len(data),seed)[:100]]
    return select(trials,20274681),select(singles,20274682)


def independent(item):
    boxes,record,trials,singles = item
    rank = record["rank"]
    started = time.perf_counter()
    results = {}
    for q in record["cases"]:
        if (rank,q["code"]) in trials:
            deck = record["decks"][q["deck"]-1]
            results[str(q["code"])] = controls(values(boxes,deck),[i for i,_,_ in deck],q["ids"])
    sample = []
    for n,p,j in singles:
        if n==rank:
            rows = values(boxes,record["decks"][p-1])
            remaining = rows[:j-1]+rows[j:]
            sample.append([p,j,int(checks.stable(remaining)),int(checks.balanced(tuple(remaining)))])
    return dict(label="pilot",record=record,checks=results,removals=sample),time.perf_counter()-started


def export(folder):
    require(folder.resolve()==folder and not folder.exists(),"Use a fresh local folder")
    folder.mkdir(parents=True)
    source = pallet.tuning()
    require(pallet.local.sha(pallet.manifest(source))==pallet.TUNING_SHA,"Pilot manifest")
    with ProcessPoolExecutor(max_workers=8) as pool:
        records = list(pool.map(inventory,source.items()))
        trials,singles = schedule(records)
        with (folder/"selection.json").open("xb") as f:
            f.write(pallet.encoded(dict(label="pilot",trials=trials,singles=singles)))
        print("pilot",sum(len(r["cases"]) for r in records),"eligible trials",len(trials),"controls",flush=True)
        jobs = [(source[r["rank"]],r,trials,singles) for r in records]
        pending = {pool.submit(independent,job):job[1]["rank"] for job in jobs}
        errors = []
        for completed in as_completed(pending):
            try:
                result,elapsed = completed.result()
            except Exception as ex:
                errors.append(pending[completed])
                print("pilot error",pending[completed],type(ex).__name__,str(ex)[:200],flush=True)
                continue
            rank = result["record"]["rank"]
            with (folder/f"r{rank:02d}.json").open("xb") as f:
                f.write(pallet.encoded(result))
            print("pilot",rank,len(result["checks"]),len(result["removals"]),round(elapsed,3),flush=True)
        require(not errors,"Unresolved independent trials "+str(errors))


def example(index):
    v = iter(pallet.orders.seeded_order(200,202746900+index))
    n = 1+(index-1)%3
    x,y = (0,0) if index%2 else (220,150)
    dims = (255+next(v),180+next(v),90+next(v))
    rows = [(x,y,i*dims[2],*dims,2+next(v)%5,0) for i in range(n)]
    ids = pallet.orders.seeded_order(n,202750000+index)[:1+int(index%7==0)]
    if index==1:
        rows,ids = [(0,0,0,300,200,150,5,0)],[1]
    if index==2:
        rows,ids = [(0,0,0,300,200,150,5,0),(0,0,150,300,200,150,5,0)],[1]
    if index==3:
        rows,ids = [(0,0,0,350,250,160,40,0)],[1]
    people = list(range(1,len(rows)+1))
    return dict(index=index,rows=rows,ids=ids,expected=controls(rows,people,ids))


def fixture():
    return pallet.encoded(dict(label="pilot",examples=[example(k) for k in (1,2,3,6,7,14)]))


def batch(file):
    with file.open("xb") as f,ProcessPoolExecutor(max_workers=8) as pool:
        for example_case in pool.map(example,range(1,1001),chunksize=3):
            f.write(pallet.encoded(example_case))
            if example_case["index"]%100==0:
                print("pilot",example_case["index"],flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--export",type=Path)
    mode.add_argument("--batch",type=Path)
    args = cli.parse_args()
    if args.export:
        export(args.export.absolute())
    elif args.batch:
        batch(args.batch)
    else:
        fixture_check.check(FIXTURE.name, FIXTURE.read_bytes(), fixture())
        print("pilot repair motion and stability examples matched.")


if __name__=="__main__":
    main()
