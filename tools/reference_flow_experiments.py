"""Independent warehouse pilot designs and simulations. No evaluation data."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from functools import lru_cache
import json
import math
from pathlib import Path
import time

import gate4_cases as gate
import reference_pallet as pallet
from freeze_p1 import require

flow = gate.flow
grid = gate.grid
clock = grid.CLOCK
draw = gate.rng
METHODS = gate.MODES
COUNT = {"S14":360,"S15":280,"S16":10}
CAUSES = ("risk","robot","rack","urgent","closure","energy","burst")
LEVELS = ((0,20,50,100),(0,120,600,-1),(0,300,900,-1),(0,1,2,3),
          (0,300,900,900),(100,60,40,20),(0,2,5,10))
FIXTURE = flow.FIXTURE.with_name("flow_pilots.json")


def recipe(stage,n):
    require(stage in COUNT and type(n) is int and 1<=n<=COUNT[stage],"Pilot index")
    width = COUNT[stage]//10
    group,k = divmod(n-1,width)
    order,design = divmod(k,12) if stage=="S14" else (0,-1)
    cause,level = divmod(k,4) if stage=="S15" else (-1,0)
    seed = 2027470000+100*(3*group+order+1)
    vehicles,lag,spots,stock = len(grid.HOMES),0,grid.FEED_COUNT,0
    if stage=="S14":
        variants = [(i,4,spots,0) for i in range(3,vehicles+1)]
        variants.extend((vehicles,j,spots,0) for j in (0,8,16))
        variants.extend((vehicles,4,k,0) for k in (2,3,4))
        variants.append((vehicles,4,spots,1))
        vehicles,lag,spots,stock = variants[design]
    return [group+1,order+1,design+1,vehicles,lag,spots,stock,cause+1,level,seed]


def changed_risk(n,rank,percent,seed,position):
    vector,original = flow.orders.recall(n,.03,100000+rank)
    flags = list(original)
    swapped = []
    if percent:
        high = [i for i,v in enumerate(original) if v]
        low = [i for i,v in enumerate(original) if not v]
        m = (percent*len(high)+50)//100
        require(len(low)>=m,"Insufficient distinct low risks")
        if m:
            a = draw(len(high),seed+30+position)[:m]
            b = draw(len(low),seed+40+position)[:m]
            for u,v in zip(a,b,strict=True):
                i,j = high[u-1],low[v-1]
                swapped.append([i+1,j+1])
                vector[j],vector[i] = vector[i],vector[j]
                flags[i],flags[j] = False,True
    return vector,flags,swapped


@lru_cache(maxsize=160)
def biased_decks(boxes,ordinal,members,percent,seed,j):
    if not percent or not members:
        return flow.choose_decks(boxes,ordinal,members)
    probabilities,flags,_ = changed_risk(len(boxes),ordinal,percent,seed,j)
    cargo = [boxes[i-1] for i in members]
    scores = {}
    shapes = [(i,*boxes[i-1][:3],flags[i-1]) for i in members]
    weight = [probabilities[i-1] for i in members]
    computed = {}
    for col,(label,method,theta,penalty,_) in enumerate(pallet.catalog()):
        if method not in ("B0","B1","M1R"):
            continue
        sequence = pallet.methods.loading(shapes,round(8*theta))
        if (sequence,penalty) not in computed:
            computed[sequence,penalty] = pallet.gate.pack(cargo,weight,sequence,penalty)
        layout,cost = computed[sequence,penalty]
        scores[col] = (len(layout),Fraction(str(cost)),layout)
    def pick(indices,cap):
        ok = [k for k in indices if scores[k][0]<=cap]
        least = min(scores[k][1] for k in ok)
        return min((scores[k][0],k) for k in ok if scores[k][1]-least<=Fraction(1,10**9))[1]
    simple = pick(range(5),scores[0][0]+1)
    selected = pick((0,13,14,15,16),scores[simple][0])
    return [[[members[b-1],*p[:3],angle] for b,p,angle in deck] for deck in scores[selected][2]]


def build_input(source,control,method="fixed"):
    group,rep,design,fleet,lag,spots,stock,cause,level,seed = control
    ranks = list(range(5*group-4,5*group+1))
    size = sum(len(source[r]) for r in ranks)
    notice = clock.truck*(1+math.ceil(size*clock.arrival_gap/clock.truck)) if stock else 0
    spec = dict(series="pilot",index=group,knownS=notice,stock=bool(stock),ranks=ranks,removed=[],seed=seed,desired=[])
    item = dict(name="pilot",orders=[],robots=fleet,slotCount=len(grid.SLOTS),stops=[],labels=[],recalls=[],arm=[],
                pallets=[],supply=method,changes=[],outages=[],closures=[],feedLimit=spots)
    if design:
        item["jitter"] = dict(seed=seed+10,maxS=lag)
    offset = 0
    swapped = []
    chosen = draw(len(ranks),seed+12)[:level] if cause==4 else []
    pct = LEVELS[0][level] if cause==1 else 0
    for j,rank in enumerate(ranks,1):
        boxes = source[rank]
        times = [0]*len(boxes)
        for step,pos in enumerate(draw(len(boxes),seed+j),1):
            times[pos-1] = (offset+step)*clock.arrival_gap
        service = "urgent" if j in chosen else "normal"
        item["orders"].append(gate.fault.cart.order(j,service,times,notice,boxes,notice+clock.first_due+(j-1)*clock.truck))
        for a,b in changed_risk(len(boxes),rank,pct,seed,j)[2]:
            swapped.append([offset+a,offset+b])
        offset += len(boxes)
    setting = LEVELS[cause-1][level] if cause else 0
    if cause in (2,3) and level:
        length = math.inf if setting<0 else setting
        count = fleet if cause==2 else len(grid.ISLANDS)-1
        for j,number in enumerate(draw(count,seed+11)[:2 if level==2 else 1],1):
            item["outages"].append(gate.fault.fail(("R" if cause==2 else "K")+str(number),clock.window*j,length))
    if cause==5 and level:
        y = grid.STOPS[grid.RACK_OUT[1]][1]
        for j,name in enumerate(grid.DOORS[:2 if level==3 else 1],1):
            item["closures"].append(gate.fault.close(clock.window*j,setting,(grid.STOPS[name][0],y)))
    if cause==6:
        item["battery"] = dict(start=[gate.CAPACITY*setting//100]*fleet)
    asks = []
    if cause==7 and level:
        count = (size*setting+50)//100
        stamps = draw(max(count,clock.load),seed+14)
        asks = sorted([[i,2*clock.window+(t-1)%clock.load] for i,t in zip(draw(size,seed+13)[:count],stamps)],
                      key=lambda a:(a[1],a[0]))
    return item,spec,swapped,asks


def windows(d):
    """Restore the v35 timeline format from the emitted rank-only history."""
    orders = []
    for i in range(1,6):
        key = f"O{i:02d}"
        orders.append(dict(orderId=key,boxes=[b for b in d["ids"] if b.startswith(key+'-')]))
    decks = []
    for row in d["decks"]:
        t,p,why,built,*members = row.split("|")
        decks.append([int(t),p,why,int(built),[[int(s.split(",")[0][-3:])] for s in members]])
    return flow.windows(dict(d,orders=orders,decks=decks),0)


def select_boxes(d,seed):
    by_id = {}
    for i,place,a,b in windows(d):
        if b-a>=4:
            by_id.setdefault(i,{}).setdefault(place,(a,b))
    available = sorted(i for i,v in by_id.items() if len(v)==7)
    chosen = set()
    trials = []
    for slot in (1,2,3):
        fresh = [i for i in available if d["ids"][i-1].split("-")[0] not in chosen]
        # Keep the pre-draw size even when returning to an already used order.
        pool = fresh or available.copy()
        if not pool:
            trials.extend([[slot,k,0,0,0,0,0,0] for k in range(1,8)])
            continue
        pos = draw(len(pool),seed+60+slot)[0]
        i = pool[pos-1]
        available.remove(i)
        chosen.add(d["ids"][i-1].split("-")[0])
        for k in range(1,8):
            a,b = by_id[i][k]
            trials.append([slot,k,i,a,b,(a+b)//2,len(pool),pos])
    return trials


def simulate(source,control,method="fixed",target=None):
    data,plan,swaps,asks = build_input(source,control,method)
    if target:
        asks = [[target[2],target[5]]]
    if target and not target[2]:
        return dict(status="unavailable")
    choice = [[2,2,i,t,t+1,t,1,1] for i,t in asks]
    plan["desired"] = ["inbound"]*len(choice)
    ranks = plan["ranks"]
    pct = LEVELS[0][control[8]] if control[7]==1 else 0
    def plan_pick(boxes,ordinal,members):
        return biased_decks(boxes,ordinal,members,pct,plan["seed"],ranks.index(ordinal)+1)
    extras = gate.fault
    faulty = bool(data["outages"] or data["closures"])
    try:
        run = flow.build(source,control[0],"rehearsal",prepared=(data,plan),fixed=choice,shuffle=ranks,
                         zone=extras.cart.ranking.heavy.Zone,priority=extras.edit.policies(data["orders"]),
                         fault=extras.faults.Failures if faulty else None,
                         battery=gate.Batteries if "battery" in data else None,allocator=plan_pick)
    except ValueError as exc:
        if str(exc)!="rap:WarehouseStalled":
            raise
        return dict(status="stalled")
    run["status"] = "ok"
    run["inputSha"] = gate.stamp(data,plan,ranks,[gate.pipe(*control)])
    run["swaps"] = swaps
    return run


def sample(stage,n):
    if stage=="S14":
        return [1,2,3]
    if stage=="S15":
        return [1] if n in draw(COUNT[stage],20274751)[:math.ceil(COUNT[stage]/3)] else []
    require(stage=="S16","Unknown pilot")
    return [0,*sorted(draw(21,20274760+n)[:7])]


def trial(source,stage,n,full=False):
    setting = recipe(stage,n)
    panel = list(range(22)) if full and stage=="S16" else [1] if full and stage=="S15" else sample(stage,n)
    results = {}
    targets = []
    for j in panel:
        mode = METHODS[j-1] if stage=="S14" else "fixed"
        row = simulate(source,setting,mode,targets[j-1] if stage=="S16" and j else None)
        if stage=="S16" and not j:
            targets = select_boxes(row,setting[-1]) if row["status"]=="ok" else [[s,k,0,0,0,0,0,0]
                      for s in (1,2,3) for k in range(1,8)]
        results[str(j)] = row
    return dict(label="pilot",stage=stage,index=n,control=setting,targets=targets,rows=results)


def tuning():
    rows = pallet.tuning()
    require(pallet.local.sha(pallet.manifest(rows))==pallet.TUNING_SHA,"Expected authenticated tuning rows")
    return {rank:tuple(b[:4] for b in boxes) for rank,boxes in rows.items()}


def save(args):
    data,stage,n,dest = args
    start = time.perf_counter()
    item = trial(data,stage,n)
    with (dest/f"{stage}-{n:03d}.json").open("xb") as output:
        output.write(pallet.encoded(item))
    return stage,n,round(time.perf_counter()-start,3),[q["status"] for q in item["rows"].values()]


def export(dest,stages):
    require(dest.resolve()==dest and not dest.exists(),"Use a new independent control folder")
    dest.mkdir(parents=True)
    source = tuning()
    work = []
    for stage in stages:
        for n in range(1,COUNT[stage]+1):
            if sample(stage,n):
                g = recipe(stage,n)[0]
                work.append(({i:source[i] for i in range(g*5-4,g*5+1)},stage,n,dest))
    faults = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        handles = {pool.submit(save,k):k[1:3] for k in work}
        for h in as_completed(handles):
            try:
                print("pilot",*h.result(),flush=True)
            except Exception as ex:
                faults.append(handles[h])
                print("Control error",handles[h],type(ex).__name__,str(ex)[:120],flush=True)
    require(not faults,"Unfinished independent controls "+str(faults))


def fixture():
    runs = [recipe("S14",n) for n in (1,5,6,9,12,360)]
    stress = [recipe("S15",n) for n in range(1,29)]
    base = {i:tuple((590,390,170+j,3) for j in range(5)) for i in range(1,6)}
    sample_run = simulate(base,recipe("S16",1))
    flags = changed_risk(10,1,50,2027470100,1)
    return pallet.encoded(dict(label="pilot",e3=runs,e5=stress,levels=LEVELS,
                              swaps=flags[2],controls=sample_run["events"],target=select_boxes(sample_run,runs[1][-1])))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--export",type=Path)
    cli.add_argument("--stages",nargs="+",choices=COUNT,default=list(COUNT))
    args = cli.parse_args()
    if args.export:
        export(args.export.absolute(),args.stages)
    else:
        require(fixture()==FIXTURE.read_bytes(),"Pilot design, delays, stressors or windows changed")
        print("pilot E3 settings, E5 levels, E8 windows and synthetic controls matched.")


if __name__=="__main__":
    main()
