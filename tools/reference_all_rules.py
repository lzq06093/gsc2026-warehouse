"""Two thirteen-plan selectors, independent order predictions and observed gate replay."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import json
import math
from pathlib import Path

from freeze_p1 import require
import reference_pools as prior

pallet = prior.pallet
HOME = prior.ROOT
FIXTURE = HOME/"tests"/"fixtures"/"all_rules.json"
EPS = 1e-9
SEED = 2027650000
NAMES = ("M1RB2","B1B2M1")
COLUMNS = ((*range(1,10),14,15,16,17),tuple(range(1,14)))
AGAINST = ("B1B2","M1RB","B1","B1B2M1")


def select(counts,costs,free):
    """A constrained shortlist ranked by pallet count and the given order within the near-minimum."""
    require(len(counts)==len(costs)==17 and type(free) is int and
            all(type(n) is int and 1<=n<=free for n in counts) and
            all(type(x) in (int,float) and math.isfinite(x) and x>=0 for x in costs),"All-rule inputs")
    table = dict(enumerate(zip(counts,costs),1))

    def leader(columns,cap):
        eligible = [j for j in columns if table[j][0]<=cap]
        if not eligible:
            fewest = min(table[j][0] for j in columns)
            eligible = [j for j in columns if table[j][0]==fewest]
        least = min(table[j][1] for j in eligible)
        tied = [(table[j][0],pos,j) for pos,j in enumerate(eligible) if table[j][1]-least<=EPS]
        return min(tied)[-1]

    rows = []
    b0 = counts[0]
    for k,cap in enumerate((b0,b0+1,b0-1,free),1):
        maximum = free if k==4 else table[leader((1,2,3,4,5),cap)][0]
        for family,candidates in enumerate(COLUMNS,8):
            j = leader(candidates,maximum)
            n,cost = table[j]
            require(n<=maximum,"Missing the feasible B1 choice")
            rows.append([k,family,j,n,cost,int(j==1),cap,maximum,int(n>cap),0])
    return dict(columns=[list(x) for x in COLUMNS],picks=rows)


def study(raw,free):
    require(len(raw)==68,"All-rule candidate count")
    result = []
    for offset,pct in enumerate(prior.RATES):
        rows = raw[offset*17:(offset+1)*17]
        require([(p,j) for p,j,n,x in rows]==[(pct,j) for j in range(1,18)],"All-rule columns")
        result.append(select([n for p,j,n,x in rows],[x for p,j,n,x in rows],free))
    return result


def gate():
    for q in prior.gate():
        yield dict(q,additional=select(q['counts'],q['costs'],max(q['counts'])))


def population(cases,k):
    """Return order-matched effects, preserving the original method and cap identities."""
    require(k in range(1,5),"Budget index")
    effects = {name:[] for name in AGAINST}
    winners = Counter()
    count = 0
    for q in cases:
        b1 = q["choices"]["basis"][k-1][0]
        mixed,simple = q["choices"]["picks"][2*k-2:2*k]
        new,earlier = q["additional"]["picks"][2*k-2:2*k]
        require(all(r[7]==new[7] and r[3]<=new[7] and r[9]==0 for r in (mixed,simple,new,earlier)) and
                (k==4 or new[7]==q["counts"][b1-1]),"Nonmatching common limit")
        require(abs(new[4]-min(mixed[4],simple[4]))<=EPS,"Union identity")
        right = (simple[4],mixed[4],q["costs"][b1-1],earlier[4])
        for name,x in zip(AGAINST,right,strict=True):
            effects[name].append(new[4]-x)
        family = ("B0",*["B1"]*4,*["B2"]*4,*["M1"]*4,*["M1R"]*4)[new[2]-1]
        winners[family] += 1
        count += new[3]
    stats = {}
    for key,values in effects.items():
        stats[key] = [math.fsum(values)/len(values),sum(x<-EPS for x in values),
                      sum(abs(x)<=EPS for x in values),sum(x>EPS for x in values)]
    return dict(pallets=count,source=dict(winners),**stats)


def controls(cases,cohort):
    """Reference values are used only after all portfolios have been selected."""
    require(cohort in ("gate","tuning") and len(cases)==(200 if cohort=="gate" else 50),"Control population")
    expected = {
        "gate":{
            "plus1":[(-.450182803493,172,28,0),(0,0,200,0),(-.450270022652,172,28,0),(-.439624699658,170,27,3)],
            "base":[(-.480653281115,129,71,0),(-.548859484827,45,155,0),(-1.231789484361,174,26,0),
                    (-.331073922047,127,28,45)]},
        "tuning":{
            "plus1":[(-.456982021201,44,6,0),(0,0,50,0)],
            "base":[(-.336869459130,31,19,0),(-.465299365372,11,39,0)]}}
    out = {name:population(cases,k) for k,name in enumerate(prior.CAPS,1)}
    for name,targets in expected[cohort].items():
        for key,t in zip(AGAINST,targets):
            v = out[name][key]
            require(abs(v[0]-t[0])<=EPS and tuple(v[1:])==t[1:],f"{cohort} {name} {key} mismatch: {v}")
        if cohort=="gate":
            amount,origins = (486,{"B1":28,"M1R":172}) if name=="plus1" else (403,{"B1":26,"B2":45,"M1R":129})
            require(out[name]["pallets"]==amount and out[name]["source"]==origins,"Gate sources or pallet total")
    return out


def example(j):
    """Small tables distinguish rule order, count, membership, fallback and absolute ties."""
    n,cost = [2]*17,[9.]*17
    if j==1:
        cost[1],cost[5],cost[9],cost[13] = 4.,.25,2.,1.
    elif j==2:
        cost[1],cost[5],cost[13] = 1.,1.,1.
    elif j==3:
        n[1],cost[1],cost[5],cost[9],cost[13] = 1,4.,1.,.5,.25
    elif j==4:
        n[5],cost[1],cost[5],cost[13] = 1,1.,1.+5e-10,1.5
    elif j==5:
        n[1],cost[1],cost[5],cost[13] = 1,3.,1.,4.
    elif j==6:
        cost[5],cost[9],cost[13] = 3.,.125,.25
    elif j==7:
        n[1],n[5],cost[1],cost[5],cost[13] = 1,1,1e-9,0.,1.
    elif j==8:
        n[0],n[1],n[5],n[13] = 1,2,3,3
        cost[1],cost[5],cost[13] = 5.,3.,.25
    elif j==9:
        n[5],cost[1],cost[5] = 1,0.,1.01e-9
    elif j==10:
        cost[0],cost[-1] = 0.,0.
    else:
        raise ValueError("Unknown example")
    return panel(n,cost,5)


def panel(counts,costs,free):
    return dict(counts=counts,costs=costs,free=free,choices=prior.choices(counts,costs,free),
                additional=select(counts,costs,free))


def fixture():
    return pallet.encoded(dict(label="synthetic",cases=[example(i) for i in range(1,11)]))


def synthetic(index):
    words = iter(pallet.orders.seeded_order(256,SEED+index))
    counts = [1+next(words)%6 for _ in range(17)]
    costs = [float(next(words)%11) for _ in range(17)]
    shape = iter(pallet.orders.seeded_order(200,SEED+2000+index))
    size = 1+(index-1)%5
    boxes = [[(280,400,560,720,910,1100)[next(shape)%6],(320,400,530,690,780)[next(shape)%5],
              140+next(shape),1+next(shape)%8,1+next(shape)%min(size,3)] for _ in range(size)]
    return dict(index=index,boxes=boxes,table=panel(counts,costs,6))


def prediction(item):
    rank,boxes = item
    old = prior.prediction((rank,boxes))
    return dict(old,additional=study(old["baseline"]["raw"],len(boxes)))


def export(folder):
    require(folder==folder.resolve() and not folder.exists(),"Use a fresh reference folder")
    orders = pallet.tuning()
    require(len(orders)==50 and pallet.local.sha(pallet.manifest(orders))==pallet.TUNING_SHA,"Tuning only")
    folder.mkdir(parents=True)
    with ProcessPoolExecutor(6) as pool:
        for q in pool.map(prediction,orders.items()):
            i = q['rank']
            with (folder/f'p{i:02d}.json').open('xb') as f:
                f.write(pallet.encoded(dict(label="pilot",**q)))
            print("Tuning controls",i,flush=True)


def batch(path):
    require(path.resolve()==path,"Expected a private test file")
    with path.open('xb') as f,ProcessPoolExecutor(6) as pool:
        bank = [synthetic(i) for i in range(1,1001)]
        inputs = ((q['index'],q['boxes']) for q in bank)
        for trial,expected in zip(bank,pool.map(prediction,inputs,chunksize=4),strict=True):
            require(trial['index']==expected['rank'],"Synthetic order index")
            f.write(pallet.encoded(dict(label="synthetic",**trial,expected=expected)))
            if trial['index']%100==0:
                print("Orders and cost tables",trial['index'],flush=True)


def gate_intervals(cases):
    """Only recorded Gate 1 costs enter this exploratory readback."""
    import reference_statistics as stats
    cfg = stats.plan()["allRulesAmendment"]
    require(len(cases)==200 and all(q["label"]=="exploratory" for q in cases),"Gate 1 sample")
    table = []
    for k in range(4):
        assigned = []
        for x in cases:
            i = 2*k
            mixed,simple = x["choices"]["picks"][i:i+2]
            full,early = x["additional"]["picks"][i:i+2]
            b1 = x["choices"]["basis"][k][0]
            assigned.append([full[4],simple[4],mixed[4],x["costs"][b1-1],early[4]])
        left,*others = zip(*assigned,strict=True)
        for j,(spec,values) in enumerate(zip(cfg["contrasts"].values(),others,strict=True),1):
            estimate = stats.paired(left,values,spec["seed"],spec["confidence"])
            stats.audit(left,values,estimate)
            table.append([k+1,j,len(left),estimate["mean"],estimate["better"],spec["confidence"],
                          *(v for method in stats.METHODS for v in estimate[method])])
    return table


def compare(path,files):
    import audit_all_rules as audit
    rows = list(map(json.loads,path.read_bytes().splitlines()))
    require(len(rows)==1000 and [x["index"] for x in rows]==list(range(1,1001)),"Expected 1000 controls")
    left = set(range(1,1001))
    historic = {x["index"]:x for x in gate()}
    for file in files:
        for o in map(json.loads,file.read_bytes().splitlines()):
            i = o['index']
            if o["label"]=="exploratory":
                require(i in historic,"Unexpected Gate 1 record")
                audit.panel(o["counts"],o["costs"],max(o["counts"]),o["choices"],o["additional"])
                pallet.equal(o,historic.pop(i),f"Historical order {i}")
            else:
                require(o['label']=='synthetic' and i in left,"Synthetic index")
                left.remove(i)
                item = rows[i-1]
                require(item["label"]=="synthetic" and all(item[k]==v for k,v in synthetic(i).items()),
                        "Altered synthetic input")
                tab = item["table"]
                audit.panel(tab["counts"],tab["costs"],tab["free"],o["choices"],o["additional"])
                pallet.equal(o["choices"],tab["choices"],f"Historical selection {i}")
                pallet.equal(o["additional"],tab["additional"],f"Table {i}")
                audit.measured(o["result"],i,len(item["boxes"]),item["expected"])
    require(not left and not historic,"Missing comparisons")
    intervals, = [f.parent/"gate_intervals.json" for f in files if (f.parent/"gate_intervals.json").is_file()]
    pallet.equal(json.loads(intervals.read_bytes()),gate_intervals(list(gate())),"Recorded gate intervals",1e-9)
    print("Matched 1000 synthetic orders, 1000 cost tables and 200 archived Gate 1 records.")


def main():
    args = argparse.ArgumentParser(description=__doc__)
    group = args.add_mutually_exclusive_group()
    group.add_argument('--export',type=Path)
    group.add_argument('--batch',type=Path)
    group.add_argument('--compare',nargs='+',type=Path)
    q = args.parse_args()
    if q.export:
        export(q.export.absolute())
    elif q.batch:
        batch(q.batch.absolute())
    elif q.compare:
        compare(q.compare[0],q.compare[1:])
    else:
        require(FIXTURE.read_bytes()==fixture(),"Thirteen-plan examples differ")
        for cap,r in controls(list(gate()),'gate').items():
            print("Gate 1 exploratory 3 percent",cap,r['pallets'],r['source'],
                  "mean and improved", {k:v[:2] for k,v in r.items() if k in AGAINST})


if __name__=="__main__":
    main()
