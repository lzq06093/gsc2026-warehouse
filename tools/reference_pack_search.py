"""Independent S19 permutation search, identifiers only for the two unopened groups."""
from __future__ import annotations

import argparse
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile

import reference_pallet as pallet
from freeze_p1 import require

ROOT = pallet.ROOT
FIXTURE = ROOT/"tests"/"fixtures"/"pack_search.json"
SEED = 2027690000
SYNTHETIC_SEED = 2027750000
EPS = 1e-9
METHODS = ("M1RS", "B1B2S")
LAMBDAS = (0, 100, 200, 500, 1500, 2000)
# Index the prior Python catalog from zero. The public columns start at one.
SIMPLE = (0, 1, 2, 3, 4)
MIXED = (5, 6, 7, 8)
AWARE = (13, 14, 15, 16)
S2_SHA = "aaa03108df2d06ff406b387a54e579a34d1c62acbbcaa1713d946b1a72832c01"
COMMITMENTS = {
    "tuning2": (751, 850, "f03f350529f6006540074f137a441c31ea8a1e35e7d075ecd71f7c7271dc2dfa"),
    "check2": (851, 1050, "6cd5b17fdb7a66fd4ee99921d05ae4c5ddd7d9b55f5c235de1f0bfbd27098b6a"),
}


def fingerprints(ids, request="hashes"):
    require(request=="hashes", "Group contents locked")
    require(len(ids)==2467 and all(type(i) is str and re.fullmatch("[0-9]{8}",i) for i in ids)
            and list(ids)==sorted(set(ids)), "Expected sorted distinct S2 identifiers")
    perm=pallet.orders.seeded_order(len(ids),20261230)
    seen={ids[i-1] for i in perm[:750]}
    require(len(seen)==750, "Original rank collision")
    result={}
    for key,(lo,hi,_) in COMMITMENTS.items():
        batch=[ids[i-1] for i in perm[lo-1:hi]]
        require(len(batch)==len(set(batch))==hi-lo+1 and seen.isdisjoint(batch), "Rank collision")
        seen.update(batch)
        result[key]=dict(first=lo,last=hi,count=len(batch),orderIdsSha256=pallet.orders.ids_digest(batch))
    return result


def check_groups():
    """Decode only uniqueIds in the original S2 summary. Return no identifiers."""
    source=ROOT/"dist"/"T2_v09_S2_local_results.zip"
    require(source.resolve()==source and source.stat().st_size==24875, "S2 source")
    buf=source.read_bytes()
    require(sha256(buf).hexdigest()==S2_SHA, "S2 archive changed")
    with ZipFile(BytesIO(buf)) as outer:
        name,=[n for n in outer.namelist() if n.startswith("results_v09_S2_") and n.endswith(".zip")]
        with ZipFile(BytesIO(outer.read(name))) as inner:
            raw=inner.read("summary.json")
    values,=re.findall(rb'"uniqueIds"\s*:\s*(\[[^\]]+\])',raw)
    ids=json.loads(values)
    require(pallet.orders.ids_digest(ids)==pallet.local.IDS_SHA256, "S2 identifiers")
    result=fingerprints(ids)
    for k,(_,_,digest) in COMMITMENTS.items():
        require(result[k]["orderIdsSha256"]==digest, "Reservation changed")
    return result


def propose(sequence, high, weight, method, numbers):
    """Draw positions in the current permutation, then use the gaps after removal."""
    a,b,c,d,l=numbers
    seq=list(sequence)
    n=len(seq)
    if a<.5:
        if b<.5:
            targets=[i for i,k in enumerate(seq) if k in high]
            pos=targets[int(2*b*len(targets))]
        else:
            pos=int((2*b-1)*n)
        box=seq.pop(pos)
        seq.insert(int(c*n),box)
    elif a<.8:
        i,j=int(b*n),int(c*n)
        seq[i],seq[j]=seq[j],seq[i]
    else:
        start=int(b*n)
        stop=start+2+int(d*4)
        block=seq[start:stop]
        del seq[start:stop]
        gap=int(c*(1+len(seq)))
        seq[gap:gap]=block
    if method=="M1RS" and l<.3:
        weight=LAMBDAS[int(20*l)]
    return tuple(seq),weight


def pose_list(decks):
    return [[i,j,t,*p[:3],r] for j,deck in enumerate(decks,1)
            for t,(i,p,r) in enumerate(deck,1)]


def outcome(sequence,weight,mixed,decks,cost,trial,column):
    return dict(sequence=list(sequence),lambdaMm=weight,muMm=mixed,pallets=len(decks),erc=cost,
                found=trial,column=column,layout=pose_list(decks))


def trial_order(rank):
    return METHODS if rank%2 else METHODS[::-1]


def walk(candidates,extra,method,draws,high,pack):
    """Keep accepted and best states separate. Include the B2 alternatives only at readout."""
    require(method in METHODS and extra in (0,1), "Search method or request")
    start=SIMPLE+(AWARE if method=="M1RS" else ())
    safety=tuple(sorted(start+MIXED))
    scores={k:(item["pallets"],Fraction(str(item["erc"]))) for k,item in candidates.items()}

    def pick(indices,cap):
        choice,over=pallet.compare.pick(scores,indices,cap)
        require(not over, "Infeasible menu")
        return candidates[choice]

    requested=scores[0][0]+extra
    b1=pick(SIMPLE,requested)
    bound=b1["pallets"]
    first=pick(start,bound)
    fallback=pick(safety,bound)
    state=best=first
    trace=[]
    answers=[]
    accepted=over=0
    for turn,block in enumerate(draws,1):
        seq,lam=propose(state["sequence"],high,state["lambdaMm"],method,block)
        decks,cost=pack(seq,lam)
        count=len(decks)
        feasible=count<=bound
        take=feasible and cost<=state["erc"]+EPS
        trace.append([int(take),count,cost,lam,*seq])
        over+=int(not feasible)
        if take:
            accepted+=1
            state=outcome(seq,lam,0,decks,cost,turn,0)
            if best["erc"]-cost>EPS:
                best=state
        if turn in (30,len(draws)):
            preferred=best if fallback["erc"]-best["erc"]>EPS else fallback
            answers.append(dict(trials=turn,accepted=accepted,overLimit=over,searchBest=best["erc"],
                                searchFound=best["found"],selected=preferred))
    return dict(method=method,extra=extra,requested=requested,bound=bound,simpleColumn=b1["column"],
                startColumn=first["column"],startErc=first["erc"],fallback=fallback,trace=trace,answers=answers)


def predict(boxes,rank,steps):
    """One stream and one pass per method and cap. No solver output is an input."""
    require(type(steps) is int and 1<=steps<=100 and type(rank) is int and rank>=1, "Search controls")
    prob,flags=pallet.risk(len(boxes),rank,3)
    high={k for k,v in enumerate(flags,1) if v}
    descriptors=[(k,*b[:3],flags[k-1]) for k,b in enumerate(boxes,1)]
    numbers=list(pallet.uniform(5*steps,SEED+rank))
    blocks=list(zip(*[iter(numbers)]*5,strict=True))
    table=pallet.configurations(boxes,rank,(3,),SIMPLE+MIXED+AWARE)
    initial={}
    for (_,index),(_,cost,decks) in table.items():
        _,_,theta,lam,mu=pallet.catalog()[index]
        seq=pallet.methods.loading(descriptors,round(8*theta))
        initial[index]=outcome(seq,lam,mu,decks,cost,0,index+1)
    # Cache only exact duplicate inputs for this order, outside the MATLAB time measurements.
    cache={}
    def pack(seq,lam):
        if (seq,lam) not in cache:
            cache[seq,lam]=pallet.gate.pack(boxes,prob,seq,lam)
        return cache[seq,lam]
    return [walk(initial,extra,method,blocks,high,pack)
            for extra in (0,1) for method in trial_order(rank)]


def synthetic(index):
    require(type(index) is int and 1<=index<=1000, "Synthetic case number")
    stream=iter(pallet.orders.seeded_order(256,SYNTHETIC_SEED+index))
    n=2+(index-1)%11
    boxes=[]
    for _ in range(n):
        length=(240,300,400,480,500,600,700,900,1000,1200)[next(stream)%10]
        width=(200,250,300,400,500,600,700,800)[next(stream)%8]
        height=(130,200,250,300,420,500,600,750)[next(stream)%8]
        mass=1+next(stream)%(320 if index%5==0 else 20)
        boxes.append([length,width,height,mass,1+next(stream)%min(3,n)])
    return dict(label="synthetic",index=index,rank=SYNTHETIC_SEED+index-SEED,boxes=boxes)


def vectors():
    stream=list(pallet.uniform(100,SEED+1))
    rows=[]
    for turn in (1,2,3,4,5,9,20):
        sequence,lam=propose(range(1,11),{3,7},500,"M1RS",stream[5*turn-5:5*turn])
        rows.append([turn,lam,*sequence])
    return rows

# Include a binding B1 limit, a rejected step, a risk-aware start and a four-box B2 winner.
CONTROLS = ((4,1,"B1B2S",20),(5,0,"M1RS",20),(6,0,"M1RS",20),(6,0,"B1B2S",20),
            (630,0,"B1B2S",30),(630,0,"M1RS",30),(1,0,"M1RS",100),(146,0,"B1B2S",20))


def examples():
    bank={}
    cases=[]
    for index,extra,method,steps in CONTROLS:
        x=synthetic(index)
        if index not in bank:
            bank[index]=predict(x["boxes"],x["rank"],steps)
        run,=[r for r in bank[index] if (r["method"],r["extra"])==(method,extra)]
        cases.append(dict(index=index,boxes=x["boxes"],rank=x["rank"],steps=steps,expected=run))
    return dict(label="synthetic",vectors=vectors(),cases=cases)


def check_fixture():
    expected=json.loads(FIXTURE.read_bytes())
    def check(left,right):
        if isinstance(left,dict):
            require(type(right) is dict and left.keys()==right.keys(), "Control fields")
            for k,v in left.items():
                check(v,right[k])
        elif isinstance(left,list):
            require(type(right) is list and len(left)==len(right), "Control length")
            for x,y in zip(left,right,strict=True):
                check(x,y)
        elif type(left) is float:
            require(type(right) is float and abs(left-right)<=EPS, "Control ERC")
        else:
            require(type(left) is type(right) and left==right, "Control value")
    check(examples(),expected)
    print("Search reference matched seven seeded moves and eight synthetic trajectories.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument("--s2",action="store_true",help="Verify only the two identifier commitments")
    mode.add_argument("--generate",type=Path,help="New private 1000-order synthetic JSONL file")
    args=parser.parse_args()
    if args.s2:
        print(json.dumps(check_groups(),sort_keys=True))
    elif args.generate:
        out=args.generate.absolute()
        require(out.resolve()==out and (ROOT/"out") in out.parents, "Use a fresh file under out")
        out.parent.mkdir(exist_ok=True,parents=True)
        with out.open("xb") as f:
            for i in range(1,1001):
                f.write(pallet.encoded(synthetic(i)))
        print("Generated 1000 synthetic inputs. Index range 1 to 1000.")
    else:
        check_fixture()


if __name__=="__main__":
    main()
