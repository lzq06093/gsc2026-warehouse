"""Run fresh, resumable stress blocks. Outputs are local and exclusive."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta
import hashlib
import json
from pathlib import Path
import time

from freeze_p1 import require
import stall_cases as c
import stall_panel
import stress_cases as s

JST = timezone(timedelta(hours=9))
STAMP = s.digest(s.design())


def now():
    return datetime.now(JST).isoformat(timespec="milliseconds")


def store(path,raw):
    require(not path.exists() and path.resolve()==path and (s.search.ROOT/"out") in path.parents,
            "New local output required")
    tmp = path.with_suffix(".partial-"+str(time.time_ns()))
    with tmp.open("xb") as stream:
        stream.write(raw)
    require(not path.exists(),"Output exists")
    tmp.rename(path)


def seal(path,key,rows,start):
    payload = dict(plan=STAMP,key=key,started=start,ended=now(),rows=rows)
    store(path,s.encode(dict(data=payload,sha256=s.digest(payload)))+b"\n")


def load(path,key):
    require(path.resolve()==path and path.is_file(),"Missing block "+path.name)
    item = json.loads(path.read_bytes())
    data = item["data"]
    require(item["sha256"]==s.digest(data) and data["plan"]==STAMP and data["key"]==key,
            "Block contents "+path.name)
    return data["rows"]


def partial_check(row,name,i,step):
    require(row["family"]==name and row["seed"]==s.OFFSETS[name]+i and row["index"]==i and
            row["step"]==step,"Receipt identity")
    require(not s.problem(row),f"Inspect {name} {i} step {step}: "+str(row.get("problem")))


def task(job):
    return s.attempt(s.make(*job))


def blocks(name):
    for a in range(1,s.SIZES[name]+1,s.SAMPLE):
        b = min(a+s.SAMPLE-1,s.SIZES[name])
        yield [name,a,b],f"{name}-{a:06d}-{b:06d}.json"


def base_block(folder,name,key,filename,pool=None):
    _,first,last = key
    path = folder/filename
    if not path.exists() and pool is not None:
        start = now()
        jobs = ((name,i) for i in range(first,last+1))
        data = list(pool.map(task,jobs,chunksize=1 if name=="large" else 4))
        seal(path,key,data,start)
    rows = load(path,key)
    require(len(rows)==last-first+1,"Base block length")
    for i,row in enumerate(rows,first):
        partial_check(row,name,i,0)
    return rows


def bases(folder,action,pool):
    names = list(s.SIZES)
    if action!="sample":
        for name in names:
            key,path = next(blocks(name))
            base_block(folder,name,key,path)
        names = ["large",*names[:-1]]
    for name in names:
        start = time.monotonic()
        checked = 0
        for key,file in blocks(name):
            if action=="sample" and key[1]>1:
                break
            rows = base_block(folder,name,key,file,pool)
            checked += len(rows)
            if checked%5000==0 or name=="large" or checked==s.SIZES[name] or action=="sample":
                print(now(),name,checked,"through",key[2],"seconds",round(time.monotonic()-start,3),
                      "block peak",max(r["score"] for r in rows),flush=True)


def integer_drops(stock,dims,angles,kg,added,geometry):
    """Default geometry in integral millimetres. Only a common highest top supports a footprint."""
    if kg+added>geometry.WEIGHT or dims[2]>geometry.HEIGHT:
        return ()
    # Index from the highest box downward. One mask bit is one box.
    boxes = sorted(stock,key=lambda b:b[2]+b[5],reverse=True)
    tops = [b[2]+b[5] for b in boxes]
    levels = {}
    for i,z in enumerate(tops):
        levels[z] = levels.get(z,0)|(1<<i)

    def spans(axis,extent):
        result = []
        for p in geometry.coordinates(stock,axis,extent,-1):
            widths = [max(0,min(p+extent,b[axis]+b[axis+3])-max(p,b[axis])) for b in boxes]
            mask = sum(1<<i for i,width in enumerate(widths) if width)
            result.append((p,mask,widths))
        return result

    rows = []
    h = dims[2]
    for angle in angles:
        if angle and dims[0]==dims[1] and 0 in angles:
            continue
        w,d = dims[1::-1] if angle else dims[:2]
        need = (w*d*geometry.MINIMUM.numerator+geometry.MINIMUM.denominator-1)//geometry.MINIMUM.denominator
        ys = spans(1,d)
        for x,xmask,xs in spans(0,w):
            for y,ymask,heights in ys:
                both = xmask&ymask
                z = 0
                if both:
                    # The lowest set bit belongs to a highest contact.
                    z = tops[(both&-both).bit_length()-1]
                    if z+h>geometry.HEIGHT:
                        continue
                    active = both&levels[z]
                    total = 0
                    while active:
                        bit = active&-active
                        i = bit.bit_length()-1
                        total += xs[i]*heights[i]
                        active ^= bit
                    if total<need:
                        continue
                rows.append((x,y,z,w,d,h,angle))
    return tuple(sorted(rows,key=lambda v:(v[2]+v[5],v[2],v[0]+v[1],v[0],v[6])))


def enable_candidate_cache():
    """Worker-only acceleration. The two views leave the shared oracle intact."""
    from functools import lru_cache
    from types import SimpleNamespace
    import reference_run as recovery
    import reference_two_arms as packing
    geometry = packing.geometry
    require(geometry is recovery.grid,"Expected shared packing functions")

    misses = 0

    @lru_cache(maxsize=2048,typed=True)
    def memo(stock,dims,angles,kg,added):
        nonlocal misses
        result = integer_drops(stock,dims,angles,kg,added,geometry)
        # Sample the original Cartesian enumeration even on the fast path.
        if misses%127==0:
            expected = geometry.candidates(stock,dims,angles,kg,added)
            require(s.encode(result)==s.encode(expected),"Candidate projection changed")
        misses += 1
        return result

    def candidates(placed,dims,angles,kg,added):
        if not (type(placed) in (tuple,list) and type(dims) is tuple and type(angles) is tuple and
                0<=geometry.TOL<1 and len(dims)==3 and all(type(q) is int and q>0 for q in dims) and
                all(type(a) is int and a in (0,90) for a in angles) and
                all(type(row) is tuple and len(row)==6 and all(type(v) is int for v in row) for row in placed) and
                type(kg) in (float,int) and type(added) in (float,int)):
            return geometry.candidates(placed,dims,angles,kg,added)
        return list(memo(tuple(placed),dims,angles,kg,added))

    packing.geometry = SimpleNamespace(**dict(vars(geometry),candidates=candidates))
    reusable = lru_cache(maxsize=16384)(geometry.support)

    def support(placed,inherited,box):
        # The exact inherited polygons are in the key, including their order.
        if type(box) is not tuple or any(type(x) is not int for x in box):
            return geometry.support(placed,inherited,box)
        return reusable(tuple(placed),tuple(inherited),box)

    recovery.grid = SimpleNamespace(**dict(vars(geometry),candidates=candidates,support=support))
    return memo


def retain_proposals():
    """Reuse only a proposal search. All attempts, motions and physical audits still run."""
    from copy import deepcopy
    from pickle import dumps
    import reference_run as recovery
    proposals = {}

    class Planner(recovery.Recall):
        def arrange(self,blocked):
            # The byte key includes all ordered state, identities, exclusions,
            # previous pose and blocked items. It never leaves this worker.
            key = dumps((vars(self),blocked),protocol=5)
            if key in proposals:
                self.near,self.fill,actions = proposals[key]
                return deepcopy(actions)
            near,fill = self.near,self.fill
            actions = super().arrange(blocked)
            clean = dict(vars(self),near=near,fill=fill)
            require(key==dumps((clean,blocked),protocol=5),"Unexpected proposal side effect")
            if len(proposals)>=128:
                del proposals[next(iter(proposals))]
            proposals[key] = self.near,self.fill,deepcopy(actions)
            return actions

    recovery.Recall = Planner
    return proposals


def retain_distances():
    """Cache an immutable tuple of four distances, never the pass or fail decision."""
    from pickle import dumps
    import reference_move as motion
    original = motion.gaps
    distances = {}
    counts = {"stored":0,"reused":0,"checked":0}

    def gaps(q,load,obstacles,joint):
        key = dumps((q,load,obstacles,joint),protocol=5)
        if key in distances:
            value = distances[key]
            if counts["reused"]%1021==0:
                direct = original(q,load,obstacles,joint)
                require(dumps(value,protocol=5)==dumps(direct,protocol=5),"Distance projection changed")
                counts["checked"] += 1
            counts["reused"] += 1
            return value
        if len(distances)>=65536:
            distances.clear()
        value = original(q,load,obstacles,joint)
        distances[key] = value
        counts["stored"] += 1
        return value

    motion.gaps = gaps
    return counts


def initialize_walk():
    enable_candidate_cache()
    retain_proposals()
    retain_distances()


def walk_group(job):
    name,i,best,keep,first,last = job
    spec = s.restored(name,i,keep)
    results = []
    for j in range(first,last+1):
        x = c.mutate(spec,j)
        item = s.attempt(x,j)
        results.append(item)
        if s.problem(item):
            break
        if item["score"]>best:
            spec,best = x,item["score"]
    return results


def walk_file(name,i,first,last):
    return f"{name}-{i:06d}-{first:03d}-{last:03d}.json"


def track(state,data,first,last):
    name,i = state["id"]
    for j,r in enumerate(data,first):
        partial_check(r,name,i,j)
        if r["score"]>state["score"]:
            state["score"] = r["score"]
            state["kept"].append(j)
    require(len(data)==last-first+1,"Walk block length")


def heads(folder):
    selected = []
    for name in ["large",*list(s.SIZES)[:-1]]:
        values = [r for key,path in blocks(name) for r in base_block(folder,name,key,path)]
        for row in s.ordered(values)[:s.HEADS]:
            selected.append(dict(id=(name,row["index"]),score=row["score"],kept=[]))
    return selected


def walk(base,folder,pool):
    leaders = heads(base)
    for first in range(1,s.STEP_COUNT+1,s.GROUP):
        last = min(first+s.GROUP-1,s.STEP_COUNT)
        jobs = {}
        for state in leaders:
            name,i = state["id"]
            key = [name,i,first,last,state["score"],list(state["kept"])]
            path = folder/walk_file(name,i,first,last)
            if path.exists():
                track(state,load(path,key),first,last)
            else:
                start = now()
                job = name,i,state["score"],list(state["kept"]),first,last
                jobs[pool.submit(walk_group,job)] = state,key,path,start
        for handle in as_completed(jobs):
            state,key,path,start = jobs[handle]
            seal(path,key,handle.result(),start)
            data = load(path,key)
            track(state,data,first,last)
            if key[0]=="large":
                print(now(),"pilot",key[1],"through",last,"peak",state["score"],flush=True)
        print(now(),"Through step",last,"trials",len(leaders)*last,
              "strict improvements",sum(len(r["kept"]) for r in leaders),flush=True)


def walk_rows(base,folder):
    for state in heads(base):
        name,i = state["id"]
        for first in range(1,s.STEP_COUNT+1,s.GROUP):
            last = min(first+s.GROUP-1,s.STEP_COUNT)
            key = [name,i,first,last,state["score"],list(state["kept"])]
            rows = load(folder/walk_file(name,i,first,last),key)
            track(state,rows,first,last)
            yield from rows


def present(job):
    number,row,accepted = job
    spec = s.restore_trial(row,accepted)
    record = stall_panel.evidence(spec)
    prog,ref = record["progress"],record["reference"]
    require((prog["quietS"],prog["movingS"],prog["startS"])==
            (row["score"],row["motion"],row["at"]),"Changed duration")
    require(s.digest([ref[k] for k in ("events","jobs","tracks","decks")])==row["digest"],"Changed history")
    record.update(number=number,step=row["step"])
    return s.encode(record)+b"\n"


def panel(folder,pool):
    rows = [r for name in s.SIZES for key,path in blocks(name) for r in base_block(folder/"base",name,key,path)]
    rows.extend(walk_rows(folder/"base",folder/"walk"))
    selected = s.choose(rows)
    accepted = s.parent_steps(rows)
    jobs = []
    for n,row in enumerate(selected,1):
        key = row["family"],row["index"]
        jobs.append((n,row,{key:accepted.get(key,[])}))
    print(now(),"Panel",dict(Counter(x["family"] for x in selected)),flush=True)
    target = folder/"selected.jsonl"
    require(not target.exists(),"Panel is already present")
    tmp = folder/("panel.partial-"+str(time.time_ns()))
    with tmp.open("xb") as out:
        for n,data in enumerate(pool.map(present,jobs),1):
            out.write(data)
            if n%200==0:
                print(now(),"Replayed",n,flush=True)
    require(not target.exists() and n==len(selected),"Panel write")
    tmp.rename(target)
    print(now(),"Selected SHA-256",hashlib.sha256(target.read_bytes()).hexdigest(),flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=["sample","base","walk","panel"])
    cli.add_argument("--workers",type=int,choices=range(1,13),default=12)
    cli.add_argument("--integer-walk",action="store_true",help="Reuse exact integer geometry in walk workers")
    args = cli.parse_args()
    if args.integer_walk and args.action!="walk":
        cli.error("--integer-walk is only available for the directed walk")
    folder = s.OUTPUT
    require(folder.resolve()==folder and s.SAMPLE==200 and s.GROUP>0,"Output or block configuration")
    for p in [folder,folder/"base",folder/"walk"]:
        require(p.resolve()==p,"Output path")
        p.mkdir(exist_ok=True,parents=True)
    print(now(),args.action,"workers",args.workers,"plan",STAMP,flush=True)
    start = time.monotonic()
    initialize = initialize_walk if args.integer_walk else None
    if initialize:
        print(now(),"Exact integer walk, scheduled cross-checks enabled",flush=True)
    with ProcessPoolExecutor(max_workers=args.workers,initializer=initialize) as pool:
        if args.action in ("sample","base"):
            bases(folder/"base",args.action,pool)
        elif args.action=="walk":
            walk(folder/"base",folder/"walk",pool)
        else:
            panel(folder,pool)
    print(now(),"Done",args.action,round(time.monotonic()-start,3),"seconds",flush=True)


if __name__=="__main__":
    main()
