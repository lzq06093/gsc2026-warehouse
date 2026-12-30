"""Independent selector, fixed candidate controls and read-only Gate 1 reconstruction."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
import io
import json
import math
from pathlib import Path

import reference_pallet as pallet
from freeze_p1 import require

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT/"results"/"p1_gate_runs.csv"
GATE_SHA = "5df07947ec4e8a75e02d1de10403dbf638541637fd1c3894a2ec2f4aff51a82a"
FIXTURE = ROOT/"tests"/"fixtures"/"pool_choices.json"
RATES = (1,3,5,10)
CAPS = ("base","plus1","minus1","free")
NAMES = ("M1RB","B1B2")
RULE = (1,2,3,4,5)
RISK = (1,14,15,16,17)
SETS = (RULE+RISK[1:],RULE+(6,7,8,9))
EPS = 1e-9
SEED = 2027630000


def choices(counts, costs, free):
    """Use one-based frozen column identities. Ties refer to the eligible minimum."""
    require(len(counts)==len(costs)==17 and type(free) is int and
            all(type(q) is int and 1<=q<=free for q in counts) and
            all(type(q) in (int,float) and math.isfinite(q) and q>=0 for q in costs), "Pool inputs")

    def select(candidates, limit):
        subset = [c for c in candidates if counts[c-1]<=limit]
        missed = not subset
        if missed:
            fewest = min(counts[c-1] for c in candidates)
            subset = [c for c in candidates if counts[c-1]==fewest]
        best = min(costs[c-1] for c in subset)
        near = (c for c in subset if costs[c-1]-best<=EPS)
        return min(near,key=lambda c:counts[c-1]),int(missed)

    basis,selected = [],[]
    b0 = counts[0]
    for k,cap in enumerate((b0,b0+1,b0-1,free),1):
        simple,_ = select(RULE,cap)
        bound = free if k==4 else counts[simple-1]
        old,unavailable = select(RISK,bound)
        basis.append([simple,old,unavailable])
        for method,subset in enumerate(SETS,6):
            j,missed = select(subset,bound)
            n,value = counts[j-1],costs[j-1]
            require(not missed and n<=bound,"The B1 winner must be available")
            if method==6:
                target = costs[simple-1] if unavailable else min(costs[old-1],costs[simple-1])
                require(abs(value-target)<=EPS, "Minimum of feasible family winners")
            selected.append([k,method,j,n,value,int(j==1),cap,bound,int(n>cap),missed])
    return dict(columns=[list(c) for c in SETS],basis=basis,picks=selected)


def study(raw, free):
    require(len(raw)==68,"Candidate count")
    result = []
    for k,pct in enumerate(RATES):
        chunk = raw[17*k:17*k+17]
        require(all((p,i)==(pct,col) for col,(p,i,_,_) in enumerate(chunk,1)),"Candidate order")
        result.append(choices([q[2] for q in chunk],[q[3] for q in chunk],free))
    return result


def gate():
    """Use only the original 3400 recorded configurations at 3 percent."""
    require(GATE.resolve()==GATE and GATE.is_file(),"Gate 1 result path")
    data = GATE.read_bytes()
    require(sha256(data).hexdigest()==GATE_SHA,"Gate 1 candidate table changed")
    table = list(csv.reader(io.StringIO(data.decode("ascii")),strict=True))
    require(table.pop(0)==["gateIndex","configId","pallets","erc"] and len(table)==3400,"Gate roster")
    expected = [q[0] for q in pallet.catalog()]
    for n in range(1,201):
        rows = table[(n-1)*17:n*17]
        require([r[1] for r in rows]==expected and all(r[0]==str(n) and len(r)==4 for r in rows),"Gate ordering")
        count = [int(row[2]) for row in rows]
        cost = [float(row[3]) for row in rows]
        yield dict(label="exploratory",index=n,counts=count,costs=cost,
                   choices=choices(count,cost,max(count)))


def effects(cases, k):
    """Report all four requested contrasts at one cap and all pallet totals."""
    diffs = [[] for _ in range(4)]
    pallets = [0]*4
    for x in cases:
        b,r,_ = x["choices"]["basis"][k-1]
        one,two = x["choices"]["picks"][2*k-2:2*k]
        cols = (b,r,one[2],two[2])
        a,t,u,v = (x["costs"][j-1] for j in cols)
        for i,j in enumerate(cols):
            pallets[i] += x["counts"][j-1]
        for dst,value in zip(diffs,(t-a,u-a,v-a,u-v),strict=True):
            dst.append(value)
    stats = []
    for vec in diffs:
        stats.append(dict(mean=math.fsum(vec)/len(vec),better=sum(x < -EPS for x in vec),
                          tied=sum(abs(x)<=EPS for x in vec),worse=sum(x>EPS for x in vec)))
    return dict(label="exploratory",cap=CAPS[k-1],n=len(diffs[0]),pallets=pallets,comparisons=stats)


def gate_controls(cases):
    require(len(cases)==200,"Exploratory size")
    outcomes = [effects(cases,k) for k in range(1,5)]
    keys = {
        "plus1":([500,481,486],[-.193939314872,-.450270022652,-.000087219159,-.450182803493],
                 [(172,0,28),(172,28,0),None,(172,28,0)]),
        "base":([404,403,403],[-.339314226821,-.682929999534,-.751136203246,.068206203712],
                [(129,44,27),(129,71,0),None,(129,26,45)])}
    for entry in outcomes[:2]:
        totals,means,counts = keys[entry["cap"]]
        require(entry["pallets"][:3]==totals,"Gate pallet counts")
        for result,m,c in zip(entry["comparisons"],means,counts,strict=True):
            require(abs(result["mean"]-m)<=EPS,"Gate mean")
            require(c is None or (result["better"],result["tied"],result["worse"])==c,"Gate signs")
    return outcomes


def invented(index):
    """Cost tables exercise limits independently of geometry, including infeasible families."""
    words = iter(pallet.orders.seeded_order(200,SEED+index))
    count = [1+next(words)%5 for _ in range(17)]
    cost = [float(next(words)%11) for _ in range(17)]
    if index<=7:
        count,cost = [2]*17,[9.]*17
        if index==1:
            cost[1],cost[5],cost[13] = 1.,.5,2.
        elif index==2:
            count[1],cost[1],cost[5],cost[13] = 1,4.,1.,.25
        elif index==3:
            count[1],cost[1],cost[2],cost[13] = 3,3.,3.+5e-10,3.
        elif index==4:
            count[1],count[2],cost[1],cost[2],cost[13] = 3,3,0.,0.,1e-9
        elif index==5:
            count[1],cost[1],cost[13] = 1,5.,.1
        elif index==6:
            count,cost = [1]*17,[0.]*17
        else:
            count[1],count[13],cost[1],cost[13] = 1,1,1.75,1.75
    return dict(index=index,counts=count,costs=cost,free=5,choices=choices(count,cost,5))


def fixture():
    return pallet.encoded(dict(label="synthetic",cases=[invented(i) for i in (1,2,3,4,5,6,7,41)]))


def synthetic(index):
    stream = iter(pallet.orders.seeded_order(180,SEED+2000+index))
    n = 1+(index-1)%5
    boxes = [[(350,450,640,800,1000)[next(stream)%5],(300,420,550,740)[next(stream)%4],
              100+next(stream),1+next(stream)%9,1+next(stream)%min(n,3)] for _ in range(n)]
    return dict(index=index,boxes=boxes,table=invented(index))


def prediction(item):
    rank,boxes = item
    baseline = pallet.budget(boxes,rank)
    return dict(rank=rank,baseline=baseline,choices=study(baseline["raw"],len(boxes)))


def export(folder):
    require(folder==folder.resolve() and not folder.exists(),"Fresh tuning reference path")
    items = pallet.tuning()
    require(pallet.local.sha(pallet.manifest(items))==pallet.TUNING_SHA,"Verify tuning manifest")
    folder.mkdir(parents=True)
    with ProcessPoolExecutor(6) as workers:
        for entry in workers.map(prediction,items.items()):
            rank = entry["rank"]
            with (folder/f"p{rank:02d}.json").open("xb") as f:
                f.write(pallet.encoded(dict(label="pilot",**entry)))
            print("Paired tuning controls",rank,flush=True)


def batch(path):
    require(path==path.resolve(),"Private synthetic output path")
    with path.open("xb") as f,ProcessPoolExecutor(6) as workers:
        items = [synthetic(i) for i in range(1,1001)]
        for item,v in zip(items,workers.map(prediction,((t["index"],t["boxes"]) for t in items),
                                            chunksize=5),strict=True):
            f.write(pallet.encoded(dict(label="synthetic",**item,expected=v)))
            if v["rank"]%100==0:
                print("Synthetic controls",v["rank"],flush=True)


def match(source,observed):
    inputs = source.read_bytes().splitlines()
    require(len(inputs)==1000,"Synthetic input count")
    left = set(range(1,1001))
    gate_records = list(gate())
    coverage = set()
    for path in observed:
        for h in map(json.loads,path.read_bytes().splitlines()):
            i = h["index"]
            if h["label"]=="exploratory":
                require(i in range(1,201) and i not in coverage,"Gate index")
                pallet.equal(h,gate_records[i-1],"Gate")
                coverage.add(i)
                continue
            require(h["label"]=="synthetic" and i in left,"Synthetic index")
            left.remove(i)
            sample = json.loads(inputs[i-1])
            require(all(sample[k]==v for k,v in synthetic(i).items()),"Synthetic input changed")
            pilot = h["result"]
            ref = sample["expected"]
            observe(pilot,i,len(sample["boxes"]),ref)
            pallet.equal(h["choices"],sample["table"]["choices"],"Synthetic selection")
    require(not left and len(coverage)==200,"Missing comparisons")
    print("All 1000 orders and cost tables plus 200 exploratory Gate 1 records matched.")


def observe(result,rank,count,oracle):
    import audit_pilots
    require(oracle["rank"]==rank,"Order rank")
    copy = dict(result)
    measured = copy.pop("pools")
    audit_pilots.budget(copy,count)
    pallet.equal(copy,oracle["baseline"],"Original E2")
    require(len(measured)==len(RATES),"Missing pooled rates")
    for k,(entry,expected) in enumerate(zip(measured,oracle["choices"],strict=True)):
        require(entry["rate"]==RATES[k],"Wrong rate")
        pallet.equal(entry["choices"],expected,"Independent pooled selection")
    audit_measured(result,rank,count)


def audit_measured(result,rank,count):
    require(set(result)=={"density","stratum","raw","selection","fill","front","pools"},"Pooled fields")
    expected = study(result["raw"],count)
    require(len(result["pools"])==4,"Pooled rate count")
    for z,item in enumerate(result["pools"]):
        require(set(item)=={"rate","choices","runs","timing"} and item["rate"]==RATES[z],"Pool structure")
        require(item["choices"]==expected[z],"Pool identity, limit or tie")
        old = result["selection"][z*20:z*20+20]
        for k,(b,r,m) in enumerate(expected[z]["basis"]):
            require([old[5*k+1][3],old[5*k+4][3],old[5*k+4][-1]]==[b,r,m],"Legacy winners")
        timing,runs = item["timing"],item["runs"]
        require(len(timing)==2 and len(runs)==14,"Incomplete timers")
        first = 5+(rank+z+1)%2
        start = 0
        for turn,(fam,width) in enumerate(((first,5 if first==5 else 9),(11-first,9 if first==5 else 5)),1):
            q = timing[turn-1]
            require(len(q)==4 and q[:3]==[turn,fam,width] and pallet.local.number(q[3]) and q[3]>0,
                    "Timing observation")
            for pos,j in enumerate(RISK if fam==5 else SETS[0]):
                record = runs[start+pos]
                require(record==[fam,*result["raw"][17*z+j-1][1:]],"Timed input differs")
            start += width


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--export",type=Path)
    group.add_argument("--batch",type=Path)
    group.add_argument("--compare",type=Path,nargs="+")
    args = cli.parse_args()
    if args.export:
        export(args.export.absolute())
    elif args.batch:
        batch(args.batch.absolute())
    elif args.compare:
        match(args.compare[0],args.compare[1:])
    else:
        require(fixture()==FIXTURE.read_bytes(),"Synthetic pool examples changed")
        for data in gate_controls(list(gate())):
            print("Gate 1 exploratory",data["cap"],data["pallets"],data["comparisons"])


if __name__=="__main__":
    main()
