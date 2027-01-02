"""Read-only audit of S19 plans and logs. No packing, ranking or search routines."""
from __future__ import annotations

from fractions import Fraction
import math

from freeze_p1 import require
from reference_orders import recall
from reference_packing import DECK, HEIGHT, WEIGHT, MINIMUM, audit_region, audit_center

EPS = 1e-9
BASIC = set(range(1,6))
RISK = {14,15,16,17}
TRIAL_WEIGHTS = {0,100,200,500,1500,2000}


def number(v):
    return type(v) in (int,float) and math.isfinite(v) and v>=0


def vector(v):
    # MATLAB writes singleton structures and some string vectors as scalars.
    return v if isinstance(v,list) else [v]


def permutation(v,n):
    return len(v)==n and all(type(k) is int for k in v) and sorted(v)==list(range(1,n+1))


def placement(boxes,probability,entry,bound):
    """Rebuild custody, support polygons and lift dependencies from the final geometry."""
    require(set(entry)=={"sequence","lambdaMm","muMm","pallets","erc","found","column","plan"}
            and type(entry["plan"]) is dict and set(entry["plan"])=={"placements","pallets"},
            "Plan fields")
    n=len(boxes)
    seq=vector(entry["sequence"])
    require(permutation(seq,n) and len(probability)==n,"Selected permutation")
    priority={key:pos for pos,key in enumerate(seq)}
    require(type(entry["pallets"]) is int and 0<entry["pallets"]<=bound,"Plan limit")
    require(number(entry["erc"]) and all(type(entry[k]) is int and entry[k]>=0
            for k in ("lambdaMm","muMm","found","column")),"Plan metadata")
    ids={f"example-{i:03d}":i for i in range(1,n+1)}
    decks=vector(entry["plan"]["pallets"])
    rows=iter(vector(entry["plan"]["placements"]))
    require(len(decks)==entry["pallets"],"Pallet inventory")
    costs=[]
    observed=[]
    for pallet,record in enumerate(decks,1):
        name=f"example-P{pallet:02d}"
        require(set(record)=={"palletId","orderId","state","boxIds","totalWeightKg","topMm"} and
                record["palletId"]==name and record["orderId"]=="example" and record["state"]=="Closed",
                "Pallet label")
        members=vector(record["boxIds"])
        require(members,"Empty pallet")
        mass=0
        placed=[]
        last=-1
        for turn,code in enumerate(members,1):
            row=next(rows,None)
            require(type(row) is dict and set(row)=={"boxId","palletId","sequence","rotationDeg","xyzMm"}
                    and row["boxId"]==code and row["palletId"]==name
                    and type(row["sequence"]) is int and row["sequence"]==turn,"Placement custody")
            require(type(code) is str and code in ids,"Unknown or duplicate carton")
            index=ids.pop(code)
            require(priority[index]>last,"Reversed input order within pallet")
            last=priority[index]
            w,d,h,kg=boxes[index-1][:4]
            angle=row["rotationDeg"]
            require(type(angle) is int and angle in (0,90),"Plan rotation")
            if angle:
                w,d=d,w
            position=row["xyzMm"]
            require(type(position) is list and len(position)==3 and all(type(x) is int for x in position),
                    "Placement coordinates")
            x,y,z=position
            bounds=(x,y,z,x+w,y+d,z+h)
            require(min(position)>=0 and x+w<=DECK[0] and y+d<=DECK[1],"Pallet footprint")
            require(z+h<=HEIGHT,"Pallet height")
            mass+=kg
            require(mass<=WEIGHT,"Pallet weight")
            underneath=set()
            contact=0
            polygons=[]
            for prev,other,hull,ancestors in placed:
                dx=min(other[3],bounds[3])-max(other[0],x)
                dy=min(other[4],bounds[4])-max(other[1],y)
                if dx<=0 or dy<=0:
                    continue
                require(other[5]<=z,"Overlap or blocked loading path")
                underneath.add(prev)
                underneath.update(ancestors)
                if other[5]==z:
                    contact+=dx*dy
                    polygons.append(hull)
            if z:
                require(Fraction(contact,w*d)>=MINIMUM,"Insufficient support")
                region=audit_region(polygons,bounds)
                require(audit_center(bounds,region),"Centre outside inherited support")
            else:
                region=[(x,y),(x+w,y),(x+w,y+d),(x,y+d)]
            placed.append((index,bounds,region,underneath))
            # Disjoint first-recall events on the lift predecessors of this carton.
            survive=1-probability[index-1]
            for k in sorted(underneath):
                costs.append(survive*probability[k-1])
                survive*=1-probability[k-1]
            observed.append([index,pallet,turn,x,y,z,angle])
        require(number(record["totalWeightKg"]) and abs(record["totalWeightKg"]-mass)<=EPS and
                type(record["topMm"]) is int and record["topMm"]==max(r[1][5] for r in placed),"Pallet totals")
    require(not ids and next(rows,None) is None,"Missing or extra carton")
    require(abs(math.fsum(costs)-entry["erc"])<=EPS,"Independent plan ERC")
    return dict({k:v for k,v in entry.items() if k!="plan"},sequence=seq,layout=observed)


def audit_walk(boxes,probs,run,steps):
    require(set(run)=={"method","extra","requested","bound","simpleColumn","startColumn","startErc",
                      "fallback","trace","answers"},"Walk fields")
    n=len(boxes)
    require(all(type(run[k]) is int for k in ("extra","requested","bound","simpleColumn","startColumn"))
            and run["extra"] in (0,1) and 1<=run["bound"]<=run["requested"]<=n+run["extra"]
            and run["simpleColumn"] in BASIC and number(run["startErc"]),"Pallet request")
    aware=run["method"]=="M1RS"
    start=BASIC|RISK if aware else BASIC
    require((aware or run["method"]=="B1B2S") and run["startColumn"] in start,"Start menu")
    bound=run["bound"]
    fallback=placement(boxes,probs,run["fallback"],bound)
    require(fallback["found"]==0 and fallback["column"] in start|{6,7,8,9}
            and fallback["erc"]<=run["startErc"]+EPS,"Fallback menu")
    if not aware:
        require(fallback["lambdaMm"]==0,"Unweighted baseline")
    markers=sorted({steps,min(30,steps)})
    snapshots=vector(run["answers"])
    require(len(snapshots)==len(markers),"Readout count")
    trace=run["trace"] if steps>1 else [run["trace"]]
    require(type(trace) is list and len(trace)==steps,"Proposal count")
    current=best=run["startErc"]
    accepted=over=when=0
    limit=fallback["erc"]
    duration=0
    answers=[]
    for i,row in enumerate(trace,1):
        require(type(row) is list and len(row)==4+n and permutation(row[4:],n),f"Trial {i} permutation")
        take,count,cost,weight=row[:4]
        require(type(count) is int and 1<=count<=n and number(cost) and type(weight) is int and
                weight in (TRIAL_WEIGHTS if aware else {0}),f"Trial {i} metadata")
        require(type(take) is int and take==int(count<=bound and cost<=current+EPS),f"Trial {i} acceptance")
        over+=int(count>bound)
        if take:
            accepted+=1
            current=cost
            if best-cost>EPS:
                best=cost
                when=i
        if i not in markers:
            continue
        answer=snapshots[len(answers)]
        expect=dict(trials=i,accepted=accepted,overLimit=over,searchFound=when)
        require(set(answer)==set(expect)|{"searchBest","selected","seconds"} and
                all(type(answer[k]) is int and answer[k]==v for k,v in expect.items()) and
                number(answer["searchBest"]) and abs(answer["searchBest"]-best)<=EPS,"Readout history")
        require(number(answer["seconds"]) and answer["seconds"]>duration,"Cumulative time")
        duration=answer["seconds"]
        chosen=placement(boxes,probs,answer["selected"],bound)
        if fallback["erc"]-best>EPS:
            require(when>0 and chosen["found"]==when and chosen["column"]==0 and chosen["muMm"]==0,
                    "Search origin")
            decision=trace[when-1]
            require(chosen["sequence"]==decision[4:] and chosen["lambdaMm"]==decision[3]
                    and chosen["pallets"]==decision[1] and abs(chosen["erc"]-best)<=EPS,"Best proposal")
        else:
            require(chosen==fallback,"Missing fallback or changed winner on a tie")
        require(chosen["erc"]<=limit+EPS and chosen["erc"]<=fallback["erc"]+EPS,"Dominance")
        limit=chosen["erc"]
        answers.append(dict(expect,searchBest=best,selected=chosen))
    return dict(run,fallback=fallback,answers=answers,trace=trace),duration


def inspect(boxes,rank,runs,steps,elapsed=None):
    """Validate reported results without calling the reference search or any placement function."""
    require(type(runs) is list and len(runs)==4,"Expected four walks")
    methods=("M1RS","B1B2S") if rank%2 else ("B1B2S","M1RS")
    require([(r["extra"],r["method"]) for r in runs]==[(c,m) for c in (0,1) for m in methods],
            "Method order")
    probs,_=recall(len(boxes),.03,100000+rank)
    normalized=[]
    times=[]
    for r in runs:
        row,seconds=audit_walk(boxes,probs,r,steps)
        normalized.append(row)
        times.append(seconds)
    require(len({v["requested"]-v["extra"] for v in runs})==1 and all(
            (x["bound"],x["simpleColumn"])==(y["bound"],y["simpleColumn"])
            for x,y in (runs[:2],runs[2:])),"Common B1 limit")
    if elapsed is not None:
        require(number(elapsed) and math.fsum(times)<=elapsed+1e-6,"Impossible search time")
    return normalized
