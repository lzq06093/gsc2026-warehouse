"""Passive replay of all-rule portfolios. No ranking or packing implementation is called."""
import math

import audit_pilots as old
from freeze_p1 import require
from reference_pallet import equal

EPS = 1e-9
NINE = ([1,2,3,4,5,14,15,16,17],list(range(1,10)))
THIRTEEN = ([1,2,3,4,5,6,7,8,9,14,15,16,17],list(range(1,14)))
RATES = (1,3,5,10)


def scalar(x):
    return type(x) in (float,int) and math.isfinite(x)


def evidence(n,x,roster,bound):
    valid = [j for j in roster if n[j-1]<=bound]
    miss = int(not valid)
    if miss:
        least = min(n[j-1] for j in roster)
        valid = [j for j in roster if n[j-1]==least]
    floor = min(x[j-1] for j in valid)
    near = [j for j in valid if x[j-1]-floor<=EPS]
    fewest = min(n[j-1] for j in near)
    first = next(j for j in near if n[j-1]==fewest)
    return first,miss,near


def panel(n,x,free,prior,extra):
    require(len(n)==len(x)==17 and type(free) is int and all(type(v) is int and 1<=v<=free for v in n)
            and all(scalar(v) and v>=0 for v in x),"All-rule input table")
    require(set(prior)=={"basis","picks","columns"} and len(prior["basis"])==4 and
            prior["columns"]==list(NINE) and len(prior["picks"])==8,"Earlier portfolios")
    require(set(extra)=={"columns","picks"} and len(extra["columns"])==2 and len(extra["picks"])==8,
            "All-rule fields")
    for left,right in zip(extra["columns"],THIRTEEN,strict=True):
        require(all(type(j) is int for j in left) and sorted(left)==right,"Candidate membership")
        require(left==right,"Candidate order")
    for k,cap in enumerate([n[0],n[0]+1,n[0]-1,free],1):
        simple = evidence(n,x,range(1,6),cap)[0]
        bound = free if k==4 else n[simple-1]
        risk,miss,_ = evidence(n,x,[1,14,15,16,17],bound)
        require(prior['basis'][k-1]==[simple,risk,miss],"Earlier B1 or M1R changed")
        offset = 2*(k-1)
        choices = prior["picks"][offset:offset+2]+extra["picks"][offset:offset+2]
        for role,(row,roster) in enumerate(zip(choices,(*NINE,*THIRTEEN),strict=True),6):
            require(len(row)==10 and all(scalar(t) for t in row) and
                    all(type(row[t]) is int for t in (0,1,2,3,5,6,7,8,9)),"Choice record")
            require(row[6:8]==[cap,bound] and row[3]<=bound,"Effective B1 limit")
            winner,missed,tied = evidence(n,x,roster,bound)
            require(row[2] not in tied or row[2]==winner,"Wrong pallet or candidate tie")
            require(not missed and row==[k,role,winner,n[winner-1],x[winner-1],int(winner==1),cap,bound,
                                         int(n[winner-1]>cap),0],"Candidate evidence")
        union(choices)


def union(rows):
    require(len(rows)==4 and rows[0][7]==rows[1][7]==rows[2][7]==rows[3][7],"Common capacity")
    require(abs(rows[2][4]-min(rows[0][4],rows[1][4]))<=EPS,"Union minimum")


def measured(result,rank,count,expected=None):
    require(type(rank) is int and rank>=1 and isinstance(result,dict) and "pools" in result,"Receipt rank")
    base = {s:v for s,v in result.items() if s!="pools"}
    old.budget(base,count)
    if expected is not None:
        require(expected["rank"]==rank and len(expected["choices"])==len(expected["additional"])==4,
                "Witness identity")
        equal(base,expected["baseline"],f"Full E2 baseline rank {rank}")
    require(len(result["pools"])==4,"Four rates required")
    groups = {5:[1,14,15,16,17],6:NINE[0],8:THIRTEEN[0]}
    for z,event in enumerate(result["pools"]):
        require(set(event)=={"rate","timing","runs","choices","additional"} and event["rate"]==RATES[z],
                "Receipt rate")
        raw = result["raw"][17*z:17*z+17]
        counts = [r[2] for r in raw]
        costs = [r[3] for r in raw]
        panel(counts,costs,count,event["choices"],event["additional"])
        for i,basis in enumerate(event["choices"]["basis"]):
            at = 20*z+5*i
            b1,risk = result["selection"][at+1],result["selection"][at+4]
            require([b1[3],risk[3],risk[-1]]==basis and (i!=3 or b1[7]==count),"Original choices")
        if expected is not None:
            for field in ("choices","additional"):
                equal(event[field],expected[field][z],f"{field} rank {rank} rate {event['rate']}")
        timed,details = event["timing"],event["runs"]
        require(len(timed)==3 and len(details)==27,"Missing clock or plan")
        run_order = ((5,6,8),(6,8,5),(8,5,6))[(rank-1+z)%3]
        pos = 0
        for turn,(clock,method) in enumerate(zip(timed,run_order,strict=True),1):
            cols = groups[method]
            require(len(clock)==4 and all(scalar(v) for v in clock) and clock[:3]==[turn,method,len(cols)]
                    and clock[3]>0,"Timing order or duration")
            for col in cols:
                require(details[pos]==[method,*raw[col-1][1:]],"Timed candidate record")
                pos += 1
