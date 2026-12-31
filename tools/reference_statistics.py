"""Paired costs and coverage controls using integer binomial weights and the project word stream."""
from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
from functools import lru_cache
from hashlib import sha256
from itertools import islice
import json
import math
from pathlib import Path
from statistics import NormalDist,median

from freeze_p1 import read_json,require
import reference_pallet as stream

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT/"config"/"analysis_plan.json"
SHA = "57591af763df50374a0a2b973f8bdf615fd469a49392ea5346199a1410ae0ab0"
FIXTURE = ROOT/"tests"/"fixtures"/"statistics.json"
DRAWS = 10000
WORD = 4294967088
MAX_SEED = 4294944442
NORMAL = NormalDist()
METHODS = ("percentile","bca","studentized")
SHAPES = ("symmetric","skew85","skew97","zero")
SIZES = (50,200,500)
TRIALS = 2000
SCALARS = ("mean","median","better","worse","tied","worst","acceleration","bias","usable","constant")
HEADER = ("shape","n","trial","sampleSeed","bootstrapSeed","upper","truth",*SCALARS,
          *(v+end for v in METHODS for end in ("Lo","Hi")))


def plan(mode="pilot",source=PLAN):
    """Check the approved reporting convention and the independent access lock."""
    a = _validated_plan(mode,source)
    require(a["interval"]=="bca","Primary interval must be BCa")
    require(mode=="pilot","Formal results remain locked after interval selection")
    return a


def _validated_plan(mode,source):
    """Validate the method vocabulary and the original method-neutral commitment."""
    require(mode in ("pilot","formal"),"Analysis mode")
    require(source.resolve()==source and source.is_file(),"Analysis plan")
    data = source.read_bytes()
    a = read_json(data)
    method = a.get("interval")
    require(method in (*METHODS,"undecided"),"Unknown interval")
    if mode=="formal":
        require(method in METHODS,"Choose the primary interval before formal analysis")
    canonical = data.replace(f'"interval": "{method}"'.encode("ascii"),b'"interval": "undecided"')
    require(sha256(canonical).hexdigest()==SHA,"Unapproved analysis plan")
    require(a["schema"]=="rap-analysis/5" and a["draws"]==DRAWS and
            list(a["primary"])==["E2","E2Pool","E3","E3Feed3","E4","E4Moves"] and a["confidence"]==.95
            and list(a["secondary"])==["E3Oneway","E3Feed3Oneway"] and list(a["reference"])==["E4TwoTables","E4Ample"],
            "Unexpected contrasts")
    pair = a["amendment"]["e3Family"]
    require(pair["contrasts"]==["E3","E3Feed3"] and pair["method"]=="Bonferroni" and
            all(a["primary"][k]["confidence"]==1-(1-pair["confidence"])/len(pair["contrasts"])
                for k in pair["contrasts"]), "E3 family coverage")
    amendment = a["poolAmendment"]
    pair = amendment["e2Family"]
    require(pair["contrasts"]==["E2","E2Pool"] and pair["method"]=="Bonferroni" and
            all(a["primary"][k]["confidence"]==1-(1-pair["confidence"])/2 for k in pair["contrasts"]) and
            a["primary"]["E2Pool"]==dict(a["primary"]["E2"],first="M1RB",second="B1B2") and
            a["descriptive"]=={"E2Bound":dict(a["primary"]["E2"],first="M1RB",confidence=.95)} and
            amendment["candidatesPerSide"]==9 and amendment["otherConditions"]=="exploratory",
            "E2 family coverage or descriptive contrast")
    extra = a["allRulesAmendment"]
    require(extra["number"]==4 and extra["unchangedPrimaries"]==pair["contrasts"] and
            extra["columns"]==dict(M1RB2=[*range(1,10),14,15,16,17],B1B2M1=list(range(1,14))) and
            list(extra["contrasts"])==["E2AllRules","E2AddB2","E2VsB1","E2Equal13"] and
            extra["clockCycle"]==["M1R","M1RB","M1RB2"] and extra["finalOrdersExamined"]==0,"All-rule plan")
    for item,control,n in zip(extra["contrasts"].values(),("B1B2","M1RB","B1","B1B2M1"),(9,9,5,13),strict=True):
        role = "exploratory" if control=="B1B2M1" else "descriptive"
        require(item==dict(first="M1RB2",second=control,scope=role,counts=[13,n],metric="ERC",unit="order",
                           seed=20275002,confidence=.95),"All-rule comparator")
    revision = a["rebuildAmendment"]
    pair = revision["e4Family"]
    base = a["reference"]["E4TwoTables"]
    require(pair==dict(method="Bonferroni",contrasts=["E4","E4Moves"],confidence=.95) and
            all(a["primary"][k]["confidence"]==1-(1-pair["confidence"])/2 for k in pair["contrasts"]) and
            a["primary"]["E4"]==dict(base,second="rebuildFree",confidence=.975) and
            a["primary"]["E4Moves"]==dict(base,metric="moves",second="fullRebuildBound",confidence=.975,
                 censoring="keep-all-add-bound-to-sunk-moves-on-local-handoff") and
            a["reference"]["E4Ample"]==dict(base,second="rebuildAmple") and revision["bound"]=="2*n-r" and
            revision["transportCountOnly"] is True and revision["number"]==3,"E4 family coverage")
    return a


def quantile(sorted_values,p):
    r = (len(sorted_values)-1)*p
    j = int(r)
    return sorted_values[j]+(r-j)*(sorted_values[math.ceil(r)]-sorted_values[j])


def grouped_quantile(values,counts,p):
    """Order statistics of a multiset without expanding all copies."""
    c = 0
    r = (sum(counts)-1)*p
    i,j = int(r),math.ceil(r)
    for value,k in zip(values,counts,strict=True):
        if c<=i<c+k:
            lo = value
        if c<=j<c+k:
            return lo+(r-i)*(value-lo)
        c+=k
    raise ValueError("Quantile rank")


@lru_cache(maxsize=640)
def thresholds(n,k):
    # Exact rational binomial CDF at the actual resolution of the word generator.
    mass = (n-k)**n
    denominator = n**n
    c = 0
    out = []
    for i in range(n):
        c+=mass
        out.append((c*WORD+denominator-1)//denominator)
        mass = mass*(n-i)*k//((i+1)*(n-k))
    require(c+mass==denominator,"Binomial normalization")
    return tuple(out)


def words(count,seed):
    return islice(stream.orders.words(seed),1000,1000+count)


def binary(n,k,low,high,seed):
    """Two-point resamples depend only on the count of the larger value."""
    steps = thresholds(n,k)
    hits = Counter(bisect_right(steps,z) for z in words(DRAWS,seed))
    width = high-low
    means,counts,pivots,use = [],[],[],[]
    for j in sorted(hits):
        means.append(low+width*j/n)
        counts.append(hits[j])
        if 0<j<n:
            # This pivot is increasing in j for a non-constant source.
            pivots.append((j-k)*math.sqrt((n-1)/(j*(n-j))))
            use.append(hits[j])
    centered = sum(c for j,c in hits.items() if j<k)+.5*hits[k]
    return centered,sum(use),lambda p:grouped_quantile(means,counts,p),lambda p:grouped_quantile(pivots,use,p)


def general(d,m,seed):
    n = len(d)
    averages = []
    pivots = []
    ties = 0
    scale = max(1,max(map(abs,d)))
    margin = 32*math.ulp(scale)*n
    block = max(1,10000000//n)
    for j in range(0,DRAWS,block):
        todo = min(block,DRAWS-j)
        source = words(todo*n,1+(seed-1+j//block)%MAX_SEED)
        for _ in range(todo):
            sample = [d[(r*n)//WORD] for r in islice(source,n)]
            x = math.fsum(sample)/n
            averages.append(x)
            ties+=.5 if abs(x-m)<=margin else int(x<m)
            if min(sample)!=max(sample):
                v = math.fsum((y-x)**2 for y in sample)/(n*(n-1))
                pivots.append((x-m)/math.sqrt(v))
    averages.sort()
    pivots.sort()
    return ties,len(pivots),lambda p:quantile(averages,p),lambda p:quantile(pivots,p)


def paired(a,b,seed,confidence=.95):
    require(type(confidence) is float and confidence in (.95,.975),"Interval level")
    require(type(seed) is int and 1<=seed<=MAX_SEED,"Bootstrap seed")
    require(len(a)==len(b)>=2 and all(type(x) in (float,int) and math.isfinite(x) for z in (a,b) for x in z),
            "Finite paired observations")
    d = [float(x)-float(y) for x,y in zip(a,b)]
    require(all(map(math.isfinite,d)),"Difference overflow")
    n = len(d)
    lo,hi = min(d),max(d)
    m = math.fsum(d)/n
    good,bad = sum(x<0 for x in d),sum(x>0 for x in d)
    summary = dict(n=n,seed=seed,draws=DRAWS,mean=m,median=median(d),better=good,worse=bad,
                   tied=n-good-bad,worst=max(0,hi),constant=lo==hi,usable=0,bias=0.,acceleration=0.)
    if lo==hi:
        return dict(summary,mean=lo,**{method:[lo,lo] for method in METHODS})
    se = math.sqrt(math.fsum((x-m)**2 for x in d)/(n*(n-1)))
    # Leave-one-out influence for a mean, written as the omitted-mean difference.
    jack = [(x-m)/(n-1) for x in d]
    accel = math.fsum(x**3 for x in jack)/(6*math.fsum(x*x for x in jack)**1.5)
    h = d.count(hi)
    if h+d.count(lo)==n:
        mid,usable,value,pivot = binary(n,h,lo,hi,seed)
    else:
        mid,usable,value,pivot = general(d,m,seed)
    require(usable>0,"No nonconstant resamples")
    z0 = NORMAL.inv_cdf(min(DRAWS-.5,max(.5,mid))/DRAWS)
    def adjusted(p):
        t = z0+NORMAL.inv_cdf(p)
        require(1-accel*t>0,"Singular BCa adjustment")
        return NORMAL.cdf(z0+t/(1-accel*t))
    lower = round((1-confidence)/2, 6)
    p = (lower, 1-lower)
    return dict(summary,usable=usable,bias=z0,acceleration=accel,
                percentile=[value(t) for t in p],bca=[value(adjusted(t)) for t in p],
                studentized=[m-pivot(t)*se for t in reversed(p)])


def audit(a,b,r):
    """Arithmetic and endpoints from the record only. Never select a preferred method."""
    require(set(r)=={"n","seed","draws",*SCALARS,*METHODS} and r["n"]==len(a)==len(b)>=2 and
            r["draws"]==DRAWS and type(r["seed"]) in (int,float) and 1<=r["seed"]<=MAX_SEED and
            int(r["seed"])==r["seed"],"Summary schema")
    z = sorted(x-y for x,y in zip(a,b))
    count = len(z)
    center = (z[(count-1)//2]+z[count//2])/2
    require(abs(r["mean"]-math.fsum(z)/count)<=1e-9 and abs(r["median"]-center)<=1e-9,"Location")
    require(r["better"]==sum(x<0 for x in z) and r["worse"]==sum(x>0 for x in z)
            and r["tied"]==z.count(0) and abs(r["worst"]-max(0,z[-1]))<=1e-9,"Direction")
    require(type(r["constant"]) is bool and r["constant"]==(z[0]==z[-1]) and
            (r["usable"]==0 if r["constant"] else 0<r["usable"]<=DRAWS),"Degeneracy")
    for name in METHODS:
        x,y = r[name]
        require(math.isfinite(x) and math.isfinite(y) and x<=y,"Reversed "+name)
        require(not r["constant"] or x==y==z[0],"Constant "+name)
        if name!="studentized":
            require(x>=z[0]-1e-9 and y<=z[-1]+1e-9,"Support "+name)


def compare(x,y):
    require(set(x)==set(y),"Missing statistic")
    errors = []
    for key in y:
        v,w = x[key],y[key]
        if key=="seed":
            require(type(v) in (int,float) and v==w and v==int(v),"Bootstrap seed")
        elif key in ("n","draws","better","worse","tied","usable","constant"):
            require(type(v) is type(w) and v==w,"Counter "+key)
        else:
            left,right = (v,w) if key in METHODS else ([v],[w])
            for u,t in zip(left,right,strict=True):
                require(type(u) in (float,int) and abs(u-t)<=1e-9,"Mismatch "+key+f" {u} vs {t}")
                errors.append(abs(u-t))
    return max(errors,default=0)


def fixture():
    data = [([-2.,0.,2.],[0.]*3,20275041),([4.,4.,4.],[7.]*3,20275042),
            ([4.,1.],[2.,3.],20275043),([-.52]*17+[1.83]*3,[0.]*20,20275044),
            ([0.,0.,1.,11.,8.,42.],[1.,.5,1.,10.,12.,8.],20275045)]
    return (json.dumps(dict(cases=[dict(a=a,b=b,expected=paired(a,b,seed)) for a,b,seed in data]),
                       separators=(",",":"),allow_nan=False)+"\n").encode("ascii")


def study_row(kind,size,trial):
    name = SHAPES[kind-1]
    n = SIZES[size-1]
    lo,hi,p = ((-1.,1.,.5),(-.52,1.83,.15),(-.52,1.83,.03),(0.,0.,0.))[kind-1]
    offset = 100000*kind+10000*size+trial
    seed,inner = 2027500000+offset,2077500000+offset
    k = sum(v<p for v in stream.uniform(n,seed))
    a,b = [hi]*k+[lo]*(n-k),[0.]*n
    y = paired(a,b,inner)
    audit(a,b,y)
    return (name,n,trial,seed,inner,k,lo+p*(hi-lo),*(int(y[v]) if v=="constant" else y[v] for v in SCALARS),
            *(z for key in METHODS for z in y[key]))


def coverage_chunk(arg):
    family,size,start,end = arg
    return [study_row(family,size,i) for i in range(start,end)]


def export(path):
    require(path.resolve()==path and not path.exists(),"New study file required")
    chunks = [(h,j,i,i+100) for h in range(1,5) for j in range(1,4) for i in range(1,TRIALS+1,100)]
    with path.open("x",encoding="ascii",newline="") as f, ProcessPoolExecutor(6) as workers:
        out = csv.writer(f,lineterminator="\n")
        out.writerow(HEADER)
        for i,rows in enumerate(workers.map(coverage_chunk,chunks),1):
            out.writerows(rows)
            if i%20==0:
                print("Independent coverage",i*100,flush=True)


def exposures(record):
    """Elapsed seconds from synthetic arrival through the last event naming that carton."""
    import reference_weak_spots as w
    last = {}
    for line in w.flow.items(record["events"]):
        _,time,_,_,box,*_ = line.split("|")
        if box:
            last[box]=int(time)
    return [last[k]-t for k,t in zip(w.flow.items(record["ids"]),w.flow.items(record["arrivals"]),strict=True)]


def warehouse_control(i):
    import reference_weak_spots as w
    s = w.small(i)
    both = w.replay((s,i))
    a,b = [exposures(both[k]["reference"]) for k in ("challenge","baseline")]
    result = paired(a,b,2027509000+i)
    audit(a,b,result)
    return i,s,both,dict(a=a,b=b,summary=result)


def auxiliary(folder):
    require(folder.resolve()==folder and not folder.exists(),"Fresh auxiliary destination")
    folder.mkdir(parents=True)
    with ProcessPoolExecutor(6) as workers:
        for i,s,both,r in workers.map(warehouse_control,range(1,1001),chunksize=4):
            for key,x in (("m",s),("control",both),("stats",r)):
                p = folder/f"{key}{i:04d}.json"
                with p.open("x",encoding="ascii",newline="\n") as f:
                    print(json.dumps(x,separators=(",",":"),allow_nan=False),file=f)
    print("Wrote 1000 warehouse controls and paired exposures.")


def compare_aux(folder,logs):
    import reference_weak_spots as w
    maximum = 0.
    stats = Counter()
    seen = set()
    require(logs and len(set(p.resolve() for p in logs))==len(logs),"Distinct warehouse logs required")
    for path in logs:
        with path.open("rb") as f:
            for line in f:
                q = read_json(line)
                i = q["attempt"]
                require(type(i) is int and 1<=i<=1000 and i not in seen,"Repeated case")
                seen.add(i)
                sample = w.small(i)
                require(read_json((folder/f"m{i:04d}.json").read_bytes())==sample,"Changed synthetic warehouse")
                w.compare_record(sample,q,read_json((folder/f"control{i:04d}.json").read_bytes()),stats)
                control = read_json((folder/f"stats{i:04d}.json").read_bytes())
                a,b = [exposures(q["outcome"][k]["data"]) for k in ("challenge","baseline")]
                require(control["a"]==a==q["a"] and control["b"]==b==q["b"],"Mismatched event pair")
                audit(a,b,q["summary"])
                maximum = max(maximum,compare(q["summary"],control["summary"]))
                stats["degenerate"]+=int(q["summary"]["constant"])
                stats["pairs"]+=len(a)
    require(len(seen)==1000,"Incomplete comparison set")
    print("Independent exposure controls",dict(stats),"max abs error",maximum)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    branch = cli.add_mutually_exclusive_group()
    branch.add_argument("--study",type=Path)
    branch.add_argument("--small",type=Path)
    branch.add_argument("--compare",type=Path)
    cli.add_argument("--logs",type=Path,nargs="+")
    args = cli.parse_args()
    plan()
    require(FIXTURE.read_bytes()==fixture(),"Hand controls changed")
    if args.study:
        export(args.study.absolute())
    elif args.small:
        auxiliary(args.small.absolute())
    elif args.compare:
        compare_aux(args.compare,args.logs or [])
    else:
        print("Five synthetic paired controls, three interval methods and 10000 replicates matched.")


if __name__=="__main__":
    main()
