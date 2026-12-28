"""Independent pallet pilots on authenticated tuning records and generated controls."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
from itertools import islice
import io
import json
import math
from pathlib import Path
import re
import time
from zipfile import ZipFile

import package_t1 as pkg
import reference_orders as orders
import reference_methods as methods
import reference_packing as geom
import reference_erc as erc
import reference_compare as compare
import recall_report as gate
import run_local as local
from freeze_p1 import require

ROOT = pkg.ROOT
FIXTURE = ROOT/"tests"/"fixtures"/"pallet_pilots.json"
PERCENTS = (1,3,5,10)
LABELS = ("B0","B1","B2","M1","M1R")
VOLUME = math.prod(geom.DECK)*geom.HEIGHT
SAMPLES = 100000
BOUNDARIES = (0.42781458333333333,0.4507847222222222)
TUNING_SHA = "0db69266a5478cefa91c632895a8700d3cbc92e8f69671f8ae22e1560f2a99f9"


def encoded(value):
    return (json.dumps(value,separators=(",",":"),allow_nan=False)+"\n").encode("ascii")


@lru_cache(maxsize=1)
def frozen():
    f = ROOT/pkg.FROZEN
    require(local.file_digest(f)==pkg.FROZEN_SHA,"Frozen settings changed")
    return json.loads(f.read_bytes())


def tuning():
    """Authenticate the 50 keys before decoding any order. No alternate-group input."""
    origin = ROOT/"dist"/"T2_v16_S5_local_results.zip"
    require(origin.resolve()==origin and local.file_digest(origin)==frozen()["resultBundleSha256"],"Tuning archive")
    with ZipFile(origin) as z:
        proof = json.loads(z.read(next(x for x in z.namelist() if x.startswith("run-"))))
        require(proof["s5_complete"] and proof["computeVersion"]==frozen()["computeVersion"],"Tuning metadata")
        with ZipFile(io.BytesIO(z.read(proof["result_zip"]))) as records:
            probes = json.loads(records.read("summary.json"))["probes"]
    ids = [p["details"]["orderId"] for p in probes[:-1]]
    require(len(ids)==len(set(ids))==50 and orders.ids_digest(ids)==frozen()["orderIdsSha256"],"Tuning order keys")
    raw = ROOT/"data"/"raw"/local.DATA_NAME
    require(raw.resolve()==raw and raw.stat().st_size==local.DATA_BYTES,"Source path or size")
    blob = raw.read_bytes()
    require(local.sha(blob)==frozen()["dataSha256"]==local.DATA_SHA256,"Source checksum")
    decoder = json.JSONDecoder()
    text = blob.decode("utf-8")
    chosen = {}
    for ordinal,key in enumerate(ids,1):
        require(re.fullmatch(r"[0-9]{8}",key),"Tuning identity")
        token = '"'+key+'"'
        candidates = list(re.finditer(re.escape(token)+r'\s*:\s*(?=\{)',text))
        require(len(candidates)==1,"Missing or duplicate tuning entry")
        bounds = candidates[0]
        item = decoder.raw_decode(text,bounds.end())[0]
        cartons = item["item_sequence"]
        require(len(cartons)==probes[ordinal-1]["details"]["boxCount"],"Tuning size")
        group = {}
        row = []
        for k in range(1,len(cartons)+1):
            b = cartons[str(k)]
            require(b["sequence"]==k and all(x==int(x) for x in orders.dimensions(b)),"Sequence or dimensions")
            code = group.setdefault(b["article"],len(group)+1)
            row.append((*map(int,orders.dimensions(b)),b["weight/kg"],code))
        chosen[ordinal] = tuple(row)
    return chosen


def manifest(rows):
    return encoded(dict(label="pilot",group="tuning",orders=[{"rank":k,"boxes":v} for k,v in rows.items()]))


@lru_cache(maxsize=1)
def catalog():
    by_id = {x[0]:x for x in methods.catalog()}
    ids = ["B0"]+[k for group in frozen()["methods"] for k in group["configIds"]]
    require(len(ids)==len(set(ids))==17 and frozen()["simpleRule"]=="B1","Frozen rule changed")
    return tuple(by_id[s] for s in ids)


def risk(n,rank,percent):
    _,high = orders.recall(n,percent/100,100000+rank)
    factor = percent/100*n/(n+19*sum(high))
    return [factor*(20 if v else 1) for v in high],high


def mixed_layout(boxes,seq,flags,penalty):
    """Class separation counts both direct and inherited lower cartons."""
    pending = list(seq)
    pallets = []
    while pending:
        above,high,rows,hulls,deck,rest = [],0,[],[],[],[]
        total = 0
        for j in pending:
            b = boxes[j-1]
            opposite = ((1<<len(rows))-1)^high if flags[j-1] else high
            candidates = gate.drops(rows,b[:3],total+b[3],above,lambda m: penalty*(opposite&m).bit_count())
            for _,pose,angle,prior in candidates:
                poly,_,ok,_ = geom.support(rows,hulls,pose)
                if ok:
                    high |= int(flags[j-1])<<len(rows)
                    deck.append((j,pose,angle))
                    rows.append(pose)
                    above.append(prior)
                    hulls.append(poly)
                    total += b[3]
                    break
            else:
                rest.append(j)
        require(deck,"Infeasible carton")
        pallets.append(deck)
        pending = rest
    return pallets


def price(deck,p):
    total = []
    rows = [b for _,b,_ in deck]
    relations = erc.lifts(rows)
    for j,(number,_,_) in enumerate(deck):
        none = math.prod(1-p[deck[k][0]-1] for k in range(len(rows)) if relations[k][j])
        total.append((1-p[number-1])*(1-none))
    return math.fsum(total)


def configurations(boxes,rank,rates=PERCENTS,columns=None):
    """Cache only identical geometric problems. Recalculate costs for every rate."""
    known = {}
    table = {}
    use = tuple(range(len(catalog()))) if columns is None else columns
    for rate in rates:
        p,flags = risk(len(boxes),rank,rate)
        raw = [(i,*b[:3],flags[i-1]) for i,b in enumerate(boxes,1)]
        for c in use:
            _,_,theta,lam,mu = catalog()[c]
            seq = methods.loading(raw,round(theta*8))
            key = (seq,lam,mu,rate if lam else None)
            if key not in known:
                if mu:
                    decks = mixed_layout(boxes,seq,flags,mu)
                else:
                    decks,_ = gate.pack(boxes,p,seq,lam)
                known[key] = decks
            decks = known[key]
            require(sorted(i for d in decks for i,_,_ in d)==list(range(1,len(boxes)+1)),"Layout lost an ID")
            total = math.fsum(price(d,p) for d in decks)
            table[rate,c] = (len(decks),total,decks)
    return table


def columns(method):
    return (0,) if method==0 else (0,*range(4*method-3,4*method+1))


def choose(table,rate,method,limit):
    group = columns(method)
    data = {i:(table[rate,i][0],Fraction(str(table[rate,i][1]))) for i in group}
    return compare.pick(data,group,limit)


def standard(boxes,rank):
    tab = configurations(boxes,rank,(3,),columns(1)+columns(4)[1:])
    simple,_ = choose(tab,3,1,tab[3,0][0]+1)
    pos,_ = choose(tab,3,4,tab[3,simple][0])
    return pos+1,tab[3,pos][2]


def b0_fill(row):
    rank,boxes = row
    n = configurations(boxes,rank,(3,),(0,))[3,0][0]
    return sum(math.prod(a[:3]) for a in boxes)/(n*VOLUME)


def thresholds(data):
    with ProcessPoolExecutor(max_workers=6) as pool:
        density = sorted(pool.map(b0_fill,data.items()))
    return density[16],density[33]


def budget(boxes,rank):
    tab = configurations(boxes,rank)
    fill = sum(math.prod(a[:3]) for a in boxes)/(tab[3,0][0]*VOLUME)
    scores,levels,picks,front = [],[],[],[]
    for rate in PERCENTS:
        for c in range(len(catalog())):
            n,cost,decks = tab[rate,c]
            scores.append([rate,c+1,n,cost])
            for i,deck in enumerate(decks,1):
                volume = sum(math.prod(b[3:]) for _,b,_ in deck)
                levels.append([rate,c+1,i,volume/VOLUME])
        base = tab[rate,0][0]
        for index,cap in enumerate((base,base+1,base-1,len(boxes)),1):
            simple,_ = choose(tab,rate,1,cap)
            for method in range(5):
                limit = tab[rate,simple][0] if method>=3 and index<4 else cap
                pos,over = choose(tab,rate,method,limit)
                count,cost,_ = tab[rate,pos]
                picks.append([rate,index,method+1,pos+1,count,cost,int(pos==0 and method!=0),cap,limit,
                              int(count>cap),int(over)])
        for method in range(5):
            groups = columns(method)
            for amount in sorted({tab[rate,c][0] for c in groups}):
                cost = min(tab[rate,c][1] for c in groups if tab[rate,c][0]==amount)
                pos = next(c for c in groups if tab[rate,c][0]==amount and tab[rate,c][1]-cost<=1e-12)
                front.append([rate,method+1,amount,cost,pos+1])
    return dict(density=fill,stratum=1+sum(fill>q for q in BOUNDARIES),
                raw=scores,fill=levels,selection=picks,front=front)

def uniform(n,seed):
    require(type(n) is int and 0<=n<=10000000 and type(seed) is int and 0<seed<=4294944442,"Uniform input")
    return (u/4294967088 for u in islice(orders.words(seed),1000,1000+n))


def exact(graph,p):
    if len(p)>12:
        return -1
    masses = [Fraction(str(x)) for x in p]
    return float(sum(erc.enumerate_recalls(graph,masses)))


def trial_moments(graph,draws,ps):
    # Use one bit in each byte for a draw. A union counts a shared blocker once.
    recalled = [int.from_bytes(bytes(z<p for z in column),"little") for column,p in zip(draws,ps,strict=True)]
    handled = []
    for j in range(len(recalled)):
        mask = 0
        for i,item in enumerate(recalled):
            if graph[i][j]:
                mask |= item
        handled.append(mask & ~recalled[j])
    total = sum(x.bit_count() for x in handled)
    squared = total+2*sum((a&b).bit_count() for j,b in enumerate(handled) for a in handled[:j])
    return total,squared


def interval(n,total,squared):
    mean = total/n
    half = 1.959963984540054*math.sqrt(max(0,squared-total*mean)/(n*(n-1)))
    return [total,squared,mean,mean-half,mean+half]


def expected(graph,p):
    return math.fsum((1-p[j])*(1-math.prod(1-v for i,v in enumerate(p) if graph[i][j]))
                      for j in range(len(p)))


def sample(deck,boxes,rank,number,trials=SAMPLES):
    from array import array
    graph = erc.lifts([pose for _,pose,_ in deck])
    idx = [i-1 for i,_,_ in deck]
    members = [boxes[j][4] for j in idx]
    stream = uniform(trials*len(idx),202746000+100*rank+number)
    draws = [array("d",islice(stream,trials)) for _ in idx]
    result = []
    for rate in PERCENTS:
        full,_ = risk(len(boxes),rank,rate)
        p = [full[j] for j in idx]
        value = expected(graph,p)
        enumerated = exact(graph,p)
        if enumerated!=-1:
            require(abs(enumerated-value)<=1e-12,"ERC disagrees with exhaustive recall")
        pairs = math.fsum(p[i]*sum(row) for i,row in enumerate(graph))
        independent = interval(trials,*trial_moments(graph,draws,p))
        joint = [math.fsum(p[k] for k,a in enumerate(members) if a==label)/members.count(label) for label in members]
        base = expected(graph,joint)
        same = [draws[members.index(label)] for label in members]
        together = interval(trials,*trial_moments(graph,same,joint))
        result.append([number,rate,len(idx),len(set(members)),0 if enumerated<0 else 2**len(idx),value,enumerated,
                       pairs,pairs-value,*independent,int(independent[-2]<=value<=independent[-1]),base,
                       *together,together[2]-value,together[2]-base])
    return result


def exact_control(k):
    n = 1+(k-1)%12
    lanes = 1+((k-1)//12)%4
    size = [(250*(z%lanes)+2*(z//lanes),0,100*(z//lanes),220,180,100) for z in range(n)]
    p,_ = risk(n,5000+k,PERCENTS[((k-1)//48)%4])
    graph = erc.lifts(size)
    value = expected(graph,p)
    other = exact(graph,p)
    require(abs(value-other)<=1e-12,"Synthetic enumeration")
    return [k,n,2**n,value,other]


def e1(boxes,rank):
    column,layout = standard(boxes,rank)
    observed = [r for number,d in enumerate(layout,1) for r in sample(d,boxes,rank,number)]
    synthetic = [exact_control(k) for k in range(10*rank-9,10*rank+1)]
    return dict(column=column,samples=SAMPLES,observed=observed,synthetic=synthetic)

def equal(a,b,where="entry",tol=1e-12):
    if isinstance(b,dict):
        require(isinstance(a,dict) and a.keys()==b.keys(),where+" fields")
        for key in b:
            equal(a[key],b[key],where+"."+key,tol)
    elif isinstance(b,(tuple,list)):
        require(isinstance(a,(tuple,list)) and len(a)==len(b),where+" size")
        for i,(left,right) in enumerate(zip(a,b,strict=True)):
            equal(left,right,f"{where}[{i}]",tol)
    elif type(b) is float:
        require(local.number(a) and abs(a-b)<=tol,f"{where} differs {a} vs {b}")
    else:
        require(a==b and (type(a) is type(b) or type(b) is int and local.number(a)),where+" identity")


def uniform_examples():
    return [list(uniform(8,s)) for s in (1,202746,4294944442)]


def synthetic(index):
    # Tiny orders vary footprint ties, risk classes and the probability of a layer.
    v = iter(orders.seeded_order(150,202746000+index))
    n = 1+(index-1)%4
    return tuple(((400,600,800,1000)[next(v)%4],(320,420,600,720)[next(v)%4],
                  80+next(v),1+next(v)%6,1+next(v)%min(n,2)) for _ in range(n))


def control(index):
    data = synthetic(index)
    column,layout = standard(data,index)
    sample_rows = sample(layout[0],data,index,1,257)
    return dict(index=index,boxes=data,column=column,observed=sample_rows,budget=budget(data,index))


def fixture():
    return encoded(dict(label="pilot",uniform=uniform_examples(),exact=[exact_control(k) for k in (1,2,3,12,131)],
                        controls=[control(i) for i in (1,2,3,4,8)]))


def export_one(item):
    rank,boxes = item
    started = time.perf_counter()
    data = dict(label="pilot",rank=rank,E1=e1(boxes,rank),E2=budget(boxes,rank))
    return data,time.perf_counter()-started


def export(target,workers=8):
    require(target==target.resolve() and not target.exists() and 1<=workers<=12,"Fresh control folder")
    boxes = tuning()
    require(local.sha(manifest(boxes))==TUNING_SHA and thresholds(boxes)==BOUNDARIES,"Pilot or fill groups changed")
    target.mkdir(parents=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for row,elapsed in pool.map(export_one,boxes.items()):
            with (target/f"p{row['rank']:02d}.json").open("xb") as f:
                f.write(encoded(row))
            print("pilot",row["rank"],len(row["E1"]["observed"])//len(PERCENTS),round(elapsed,3),flush=True)


def batch(target):
    with target.open("xb") as f, ProcessPoolExecutor(max_workers=8) as pool:
        for case in pool.map(control,range(1,1001),chunksize=5):
            f.write(encoded(case))
    print("pilot 1000 independent synthetic pallet controls.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--export",type=Path)
    mode.add_argument("--batch",type=Path)
    args = parser.parse_args()
    if args.export:
        export(args.export.absolute())
    elif args.batch:
        batch(args.batch)
    else:
        require(fixture()==FIXTURE.read_bytes(),"Pallet controls changed")
        print("pilot E1/E2 uniform, enumeration, sampling and capacity controls matched.")


if __name__=="__main__":
    main()
