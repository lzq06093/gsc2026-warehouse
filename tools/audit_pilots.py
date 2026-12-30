"""Replay pilot receipts without calling the dispatch, packing or policy selectors."""
from __future__ import annotations

from collections import Counter
import json
import math
from pathlib import Path

import reference_pallet as p
import reference_repair as repair
from freeze_p1 import require
from run_local import number


def seq(a):
    return a if isinstance(a,list) else [a]


def table(a,fields):
    rows = repair.matrix(a)
    require(all(isinstance(r,list) and len(r)==fields and all(number(x) for x in r) for r in rows),"Numeric table")
    return rows


def estimate(n,sums):
    total,sq,average,lo,hi = sums
    require(total>=0 and sq>=total and sq*n>=total*total,"Impossible sample moments")
    e = math.sqrt((sq-total**2/n)/((n-1)*n))*1.959963984540054
    require(max(abs(average-total/n),abs(lo-(average-e)),abs(hi-(average+e)))<=1e-12,"Sample interval")


def erc(result,rank):
    require(set(result)=={"column","samples","observed","synthetic"} and result["samples"]==100000
            and result["column"] in (1,14,15,16,17),"E1 identity")
    cases = table(result["synthetic"],5)
    require([r[0] for r in cases]==list(range(10*rank-9,10*rank+1)),"Synthetic ordinal")
    for k,n,outcomes,total,exact in cases:
        require(1<=n<=12 and outcomes==2**n and abs(total-exact)<=1e-12,"Synthetic enumeration")
    rows = table(result["observed"],23)
    require(len(rows)>=4 and len(rows)%4==0,"Incomplete pallet rate table")
    for i,r in enumerate(rows):
        deck,rate,n,groups,count,value,full,pairs,difference = r[:9]
        require((deck,rate)==(1+i//4,p.PERCENTS[i%4]) and 1<=groups<=n and value>=0,"Pallet or rate")
        require((count==0 and n>12 and full==-1) or
                (n<=12 and count==2**n and abs(full-value)<=1e-12),"E1 exhaustive result")
        require(abs(pairs-value-difference)<=1e-12 and difference>=-1e-12,"Pair cost")
        estimate(result["samples"],r[9:14])
        estimate(result["samples"],r[16:21])
        require(r[14]==int(r[12]<=value<=r[13]) and abs(r[18]-value-r[21])<=1e-12 and
                abs(r[18]-r[15]-r[22])<=1e-12,"E1 coverage or joint comparison")


def budget(result,count):
    require(set(result)=={"density","stratum","raw","selection","fill","front"},"E2 fields")
    raw = table(result["raw"],4)
    levels = table(result["fill"],4)
    picks = table(result["selection"],11)
    front = table(result["front"],5)
    expect = [(q,j) for q in p.PERCENTS for j in range(1,18)]
    require([(r[0],r[1]) for r in raw]==expect and all(1<=r[2]<=count and r[3]>=0 for r in raw),"E2 raw")
    density = result["density"]
    require(0<density<=1 and result["stratum"]==1+sum(density>v for v in p.BOUNDARIES),"Fill class")
    require(sum(row[2] for row in raw)==len(levels),"Missing pallet volume")
    for rate,col,n,_ in raw:
        obs = [a for a in levels if a[:2]==[rate,col]]
        require([a[2] for a in obs]==list(range(1,n+1)) and all(0<a[3]<=1 for a in obs) and
                abs(sum(a[3] for a in obs)-density*raw[0][2])<1e-12,"Volume changed")
    require(len(picks)==80,"Budget count")
    frontier = []
    for z,rate in enumerate(p.PERCENTS):
        data = raw[z*17:(z+1)*17]
        b0 = data[0][2]
        for g in range(5):
            cohort = [data[0]]+data[1+4*(g-1):1+4*g] if g else [data[0]]
            for n in sorted({r[2] for r in cohort}):
                best = min(v[3] for v in cohort if v[2]==n)
                col = min(v[1] for v in cohort if v[2]==n and v[3]-best<=1e-12)
                frontier.append([rate,g+1,n,best,col])
            for k,requested in enumerate((b0,b0+1,b0-1,count)):
                i = 20*z+5*k
                limit = picks[i+1][4] if k!=3 and g>2 else requested
                scope = [r for r in cohort if r[2]<=limit]
                miss = not scope
                if miss:
                    scope = [r for r in cohort if r[2]==min(x[2] for x in cohort)]
                minimum = min(r[3] for r in scope)
                good = [r for r in scope if r[3]-minimum<=1e-9]
                _,j,n,cost = min(good,key=lambda r:(r[2],r[1]))
                want = [rate,k+1,g+1,j,n,cost,int(g>0 and j==1),requested,limit,int(n>requested),int(miss)]
                require(picks[i+g]==want,"Selection or fallback differs")
    require(front==frontier,"Frontier differs")


def timing(actions,legs):
    timing = repair.P
    require(all(int(m[0])==m[0] and 1<=m[0]<=len(actions) and m[1] in (0,1)
                and m[2]>1e-9 and m[3] in (0,1,2) for m in legs),"Motion segment")
    require([x[0] for x in legs]==sorted(x[0] for x in legs),"Unordered timing")
    by_step = {}
    for row in legs:
        by_step.setdefault(row[0],[]).append(row)
    for j,action in enumerate(actions,1):
        block = by_step.get(j,[])
        require(bool(block)==(action[0]<=6) and
                [r[3] for r in block if r[3]]==([1,2] if action[0]<6 else []),"Grip / release count")
        seconds = 0
        for _,line,distance,after in block:
            v,a = (timing.lineSpeed,timing.lineAccel) if line else (timing.jointSpeed,timing.jointAccel)
            seconds += (2*math.sqrt(distance/a) if distance<=v*v/a else distance/v+v/a)
            seconds += (0,timing.gripS,timing.releaseS)[after]
        require(abs(seconds-action[-1])<=1e-8,"Motion time")


def repair_case(case,rows,expected=None,*,ample=False):
    plans = case["plans"]
    require(set(plans)==set(repair.EXPANDED if ample else repair.ROLES),"Missing strategy")
    for role,snapshot in plans.items():
        log = table(snapshot["trace"],8)
        timing(log,table(snapshot["segments"],4))
        failed = snapshot["restoreFailed"]
        require(failed in (0,1,2) and (role=="restore" or failed==0),"Invalid fallback")
        report = repair.check_trace(rows,seq(case["ids"]),log,role,failed)
        p.equal({k:v for k,v in snapshot.items() if k not in ("segments","trace")},report,role,1e-7)
        if expected is not None:
            p.equal(dict(report,trace=log),expected[role],role,1e-7)
    if plans["restore"]["restoreFailed"]:
        require(plans["restore"]["trace"]==plans["local"]["trace"],"Restore did not resume local")


def survey(result):
    rows = table(result["survey"],7)
    require(rows and sorted(r[2] for r in rows)==list(range(1,len(rows)+1)),"One removal per carton")
    require(all(all(x in (0,1) for x in r[3:6]) and r[6]>=0 and int(r[6]<=1e-7)==r[5] for r in rows),
            "Stability result")
    require(result["disagree"]==sum(r[4]!=r[5] for r in rows),"Unreported stability difference")
    return rows


def repairs(result,boxes,witness,*,ample=False):
    record = witness["record"]
    decks = record["decks"]
    require(result["column"]==record["column"] and result["skipped"]==record["skipped"]
            and result["pallets"]==len(decks),"Repair deck selection")
    checks = survey(result)
    require(len(checks)==len(boxes),"Removal coverage")
    locations = [(j,k,x[0]) for j,deck in enumerate(decks,1) for k,x in enumerate(deck,1)]
    require([tuple(r[:3]) for r in checks]==locations,"Deck members")
    for j,k,safe,forces in witness["removals"]:
        q = next(v for v in checks if v[:2]==[j,k])
        require(q[4:6]==[safe,forces],"Single-removal stability")
    for q,ref in zip(seq(result["cases"]),record["cases"],strict=True):
        require(dict(code=q["code"],deck=q["deck"],ids=seq(q["ids"]))==ref,"Scenario selection")
        rows = repair.values(boxes,decks[q["deck"]-1])
        repair_case(q,rows,witness["checks"].get(str(q["code"])),ample=ample)


def synthetic_removals(rows,measured):
    """Reconstruct every single deletion, including the empty last remainder."""
    observed = table(measured,7)
    require(len(rows)==len(observed),"Removal count")
    stack = dict(enumerate(rows))
    for i,row in enumerate(observed):
        rest = tuple(map(tuple,rows[:i]+rows[i+1:]))
        flags = [int(bool(repair.episode.above(stack,i))),int(repair.checks.stable(rest)),
                 int(repair.checks.balanced(rest))]
        require(row[:6]==[1,i+1,i+1,*flags] and row[6]>=0 and int(row[6]<=1e-7)==flags[-1]
                and (rest or row[6]==0),"Synthetic single removal")


def synthetic(source,observations,expected=1000):
    controls = [json.loads(row) for row in source.read_bytes().splitlines()]
    require(len(controls)==expected,"Synthetic case count")
    results = Counter()
    for file in observations:
        for line in file.read_bytes().splitlines():
            entry = json.loads(line)
            rank = entry["index"]
            require(1<=rank<=expected and entry["label"]=="pilot" and "error" not in entry,"Pilot execution")
            c = controls[rank-1]
            require(c and c["index"]==rank,"Wrong source")
            controls[rank-1] = None
            x = entry["result"]
            if "budget" in c:
                p.equal(x,{k:c[k] for k in ("column","observed","budget")})
                budget(x["budget"],len(c["boxes"]))
                results["choices"] += len(x["budget"]["selection"])
                results["sampleRows"] += len(x["observed"])
            else:
                repair_case(dict(plans=x,ids=c["ids"]),c["rows"],c["expected"])
                synthetic_removals(c["rows"],entry["survey"])
                results["removals"] += len(c["rows"])
                results["singleton"] += int(len(c["rows"])==1)
                results["motions"] += sum(r["moves"] for r in x.values())
                results["restoreFailed"] += int(x["restore"]["restoreFailed"]>0)
            results["matched"] += 1
    require(not any(controls),"Missing synthetic case")
    print("pilot",dict(results))
