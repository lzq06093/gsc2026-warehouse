"""Independent reconstruction of the twelve figure datasets. Reads only exported evidence."""
from __future__ import annotations

import csv
from collections import Counter,defaultdict
import json
import math
from pathlib import Path
from statistics import fmean

import reference_statistics as stats
import reference_islands as island
import express_route as cart
import reference_oversize as wide
from freeze_p1 import require,read_json

ROOT = stats.ROOT
RATES = (1,3,5,10)
BUDGETS = ("minus1","base","plus1","free")
PACK = ("B0","B1","B2","M1","M1R")
ALL_PACK = (*PACK,"M1RB","B1B2","M1RB2")
SUPPLY = ("fixed","oneway","twoway")
REPAIR = ("rebuild","restore","local")
ALL_REPAIRS = ("rebuild","rebuildAmple","restore","local")
TIERS = ("lower","middle","upper")
STRESS = ("risk","robot","rack","urgent","closure","energy","burst")
LOC = ("expected","inbound","rack","robot","feed","deck","sealed")
SOURCES = ("random","rule","ai")
NAMES = ("01_floor","02_erc","03_e1_sampling","04_e2_tradeoff","05_e2_differences","06_e3_supply",
         "07_e4_repair","08_e5_stress","09_e8_recall","10_e6_discovery","11_e7_timing","12_gates")
HEADERS = (
    "unit,role,x_cell,y_cell,heavy,dy",
    "box,p_request,moves_alone,erc_contribution,pair_contribution",
    "rate_pct,order_rank_or_zero,pallet_or_bin,formula_moves,sample_moves,pair_moves,pair_excess,members,orders",
    "rate_pct,method,budget,n,mean_pallets,mean_erc,over_effective",
    "position,order,m1r_erc,b1_erc,delta_moves,m1r_pallets,b1_pallets,m1rb_erc,b1b2_erc,pool_delta_moves,m1rb_pallets,b1b2_pallets,bound_delta_moves",
    "design,robots,max_delay_s,feed_slots,mode,method,n_runs,n_warehouses,mean_seal_s,vs_fixed_s",
    "tier,policy,slots,available,manual,matched,mean_moves,mean_seconds,total_recorded_moves,total_recorded_seconds,local_pairs,local_handoffs,local_minus_policy_s,policy_stops,local_stops",
    "factor,level,setting,groups,mean_seal_s,mean_change_s,mean_late_s,human_calls,mean_extra_pallets,stalls,lost,duplicates,collisions",
    "location,n,mean_latency_s,mean_extra_moves,mean_other_late_s,mean_pallet_delta",
    "source,attempt,admitted,level,distinct",
    "case,slowed,light_s,simulink_s,change_pct,min_gap_mm,close_samples,seed",
    "assessment,runs,passed,failed,lower_pass,lower_n,qualified")
PAIR_FIELDS = ("id","n","seed","draws","mean","median","better","worse","tied","worst","constant","usable",
               "bias","acceleration","percentileLo","percentileHi","bcaLo","bcaHi","studentizedLo","studentizedHi",
               "scope","confidence","design","feed_slots","available","first_handoffs","second_handoffs","first_stops","second_stops")
FIXTURE = ROOT/"tests"/"fixtures"/"figure_numbers.json"


def read(folder,name):
    f = folder/(name+".csv")
    require(f.resolve()==f and f.is_file(),"Missing CSV "+name)
    with f.open(encoding="utf-8-sig",newline="") as handle:
        rows = csv.DictReader(handle,strict=True)
        header = rows.fieldnames
        require(header and len(set(header))==len(header),"CSV header "+name)
        data = list(rows)
    require(data and all(None not in v and None not in v.values() for v in data),"CSV width "+name)
    return data


def number(x):
    v = float(x)
    require(math.isfinite(v),"Nonfinite value")
    return v


def block(x):
    return [number(y) for y in x.split("/")]


def tagged(folder,name,mode):
    require(mode=="pilot","Formal results remain locked before table access")
    data = read(folder,"p5_"+name+"_"+mode)
    require(all(row["label"]==mode for row in data),"Mixed analysis labels")
    if name.startswith(("e1_","e2_","e4")):
        key = "tuningRank" if mode=="pilot" else "orderRank"
        require([int(q[key]) for q in data]==list(range(1,len(data)+1)),"Order ranks")
        require(len(data)==(50 if mode=="pilot" else 500),"Expected complete order panel")
    return data


def geometry():
    floor = []
    for j,b in enumerate(island.DOORS,1):
        floor.append([f"U{j}","intake",*island.STOPS[b],int(j==len(island.DOORS)),0])
    for k in island.ISLANDS:
        x,y = island.STOPS[island.RACK_IN[k]]
        floor.append([f"K{k}","rack",x+(-2.5 if k%2 else 2.5),y+.5,int(k==len(island.ISLANDS)),0])
    for j,lane in island.FEEDS.items():
        xy = [island.STOPS[f] for f in lane]
        floor.append([f"A{j}","outbound",fmean(z[0] for z in xy),xy[0][1],int(j==island.ARM_COUNT),0])
    for j,xy in island.HOMES.items():
        floor.append([f"R{j}","home",*xy,0,0])
    for j,x in enumerate(sorted({x for x,y in island.CELLS if island.BIT[x,y] & (island.NORTH|island.SOUTH)}),1):
        north = bool(island.BIT[x,6] & island.NORTH)
        floor.append([f"L{j}","direction",x,7.5,0,-1 if north else 1])
    for name,corner in ((cart.ID,cart.DOCK),(cart.ID+"-out",cart.OUT)):
        floor.append([name,"carrier",*(fmean(z) for z in zip(*cart.area(corner))),0,0])
    center = max(x for x,y in island.CELLS)+3
    service = ["O-IN",*[f"O-{i+1}" for i in range(len(wide.BAYS))],"O-RET","O-OUT"]
    floor.extend([[label,"oversize",center,wide.abscissa(i)[1]/1000+.5,0,0]
                  for i,label in enumerate(service,1)])
    # Marginalize all eight recall subsets directly. A blocker is charged once.
    risk = [.10,.20,.05]
    each = [0.]*3
    for word in range(8):
        hit = [bool(word & (1<<b)) for b in range(3)]
        chance = math.prod(p if target else 1-p for p,target in zip(risk,hit))
        for j in range(3):
            if not hit[j] and any(hit[:j]):
                each[j]+=chance
    stack = [[label,risk[j],2-j,each[j],sum(risk[:j])] for j,label in enumerate("ABC")]
    return floor,stack


def samples(rows):
    """Large panels store weighted means in adjacent cost groups with the order count."""
    n = len({r[1] for r in rows})
    if len(rows)<=160:
        return [[*r,1,n] for r in rows]
    by_cost = sorted(rows,key=lambda x:(x[3],x[1],x[2]))
    size = 1+(len(rows)-1)//160
    result = []
    for start in range(0,len(rows),size):
        group = by_cost[start:start+size]
        stats4 = [fmean(z) for z in list(zip(*group,strict=True))[3:]]
        result.append([rows[0][0],0,len(result)+1,*stats4,len(group),n])
    return result


def experiments12(folder,mode,*,expanded=False):
    sampling,trade,points = [],[],[]
    for pct in RATES:
        orders = tagged(folder,f"e1_{pct:02d}",mode)
        pallets = []
        for rank,row in enumerate(orders,1):
            details = list(map(block,row["perPallet"].split("|")))
            for index,v in enumerate(details,1):
                require(len(v)==23 and v[:2]==[index,pct],"Pallet identity")
                require(abs(v[9]/100000-v[11])<1e-9 and abs(v[7]-v[5]-v[8])<1e-9,"Sampling fields")
                pallets.append([pct,rank,index,v[5],v[11],v[7],v[8]])
            require(abs(math.fsum(v[5] for v in details)-number(row["independentErc"]))<1e-8,"Formula total")
        sampling.extend(samples(pallets))
        if expanded:
            data = all_data(folder,pct,mode)
        else:
            data = tagged(folder,f"e2_{pct:02d}",mode)
        for method in (ALL_PACK if expanded else PACK):
            for limit in BUDGETS:
                v = [block(r[f"{method}_{limit}"]) for r in data]
                require(all(a[1]>=1 and len(a)==8+a[1] and a[7]==int(a[1]>a[5]) for a in v),"Budget record")
                trade.append([pct,method,limit,len(v),fmean(t[1] for t in v),fmean(t[2] for t in v),sum(t[7] for t in v)])
        if pct==3:
            for i,d in enumerate(data,1):
                a,b = block(d["M1R_plus1"]),block(d["B1_plus1"])
                require(a[5]==b[1] and a[1]<=b[1] and a[7]==0 and b[4]==block(d["B0_base"])[1]+1,"B1 cap")
                line = [i,a[2],b[2],a[2]-b[2],a[1],b[1]]
                if expanded:
                    x,y = block(d["M1RB_plus1"]),block(d["B1B2_plus1"])
                    line += [x[2],y[2],x[2]-y[2],x[1],y[1],x[2]-b[2]]
                points.append(line)
    points.sort(key=lambda a:(a[3],a[0]))
    def pair(first,last):
        return tuple([x[j] for x in sorted(points)] for j in (first,last))
    vectors = pair(1,2)
    if expanded:
        vectors = dict(E2=vectors,E2Pool=pair(6,7),E2Bound=pair(6,2))
    return sampling,trade,[[i,*v] for i,v in enumerate(points,1)],vectors


def pool_data(folder,pct,mode):
    data = tagged(folder,f"e2_pool_{pct:02d}",mode)
    if mode=="pilot":
        old = tagged(folder,f"e2_{pct:02d}",mode)
        for i,(a,b) in enumerate(zip(old,data,strict=True),1):
            require(all(a[k]==b[k] for k in a if k!="computeSeconds"),"Historical E2 fields changed")
            require(number(b["M1RSeconds"])>0 and number(b["M1RBSeconds"])>0,"Timing observation")
            require(b["firstTimed"]==("M1R","M1RB")[(i+1+RATES.index(pct))%2],"Timing order")
    for d in data:
        for limit in BUDGETS:
            b,r,x,y = (block(d[k+"_"+limit]) for k in ("B1","M1R","M1RB","B1B2"))
            bound = b[4] if limit=="free" else b[1]
            require(all(k[5]==bound for k in (r,x,y)) and max(x[1],y[1])<=bound and x[7]==y[7]==0,"Pool limit")
            require(x[0] in (1,2,3,4,5,14,15,16,17) and y[0] in range(1,10),"Pool candidate")
            best = b[2] if r[7] else min(b[2],r[2])
            require(abs(x[2]-best)<=1e-9,"Pool portfolio bound")
    return data


def all_data(folder,pct,mode):
    """Validate extended E2 reports against the locked earlier selections and the new timing cycle."""
    data = tagged(folder,f"e2_all_{pct:02d}",mode)
    if mode=="pilot":
        earlier = pool_data(folder,pct,mode)
        clocks = {"computeSeconds","M1RSeconds","M1RBSeconds","firstTimed"}
        sequence = ("M1R","M1RB","M1RB2")
        for k,(a,b) in enumerate(zip(earlier,data,strict=True)):
            require(all(a[key]==b[key] for key in a if key not in clocks),"Earlier seven choices changed")
            require(all(number(b[x+"Seconds"])>0 for x in sequence),"Three positive clocks required")
            expected = tuple(sequence[(k+RATES.index(pct)+z)%3] for z in range(3))
            require(tuple(b[x+"Timed"] for x in ("first","second","third"))==expected,"Three-clock rotation")
    for row in data:
        for cap in BUDGETS:
            base,mixed,simple,full,early = (block(row[name+"_"+cap]) for name in
                                           ("B1","M1RB","B1B2","M1RB2","B1B2M1"))
            bound = base[4] if cap=="free" else base[1]
            for target,roster in ((full,(*range(1,10),14,15,16,17)),(early,range(1,14))):
                require(len(target)>=9 and target[0] in roster and target[1].is_integer() and
                        target[1]>=1 and len(target)==8+target[1] and target[2]>=0 and
                        target[3]==int(target[0]==1) and all(0<x<=1 for x in target[8:]),"All-rule candidate")
                require(target[4:8]==[base[4],bound,int(target[1]>base[4]),0] and target[1]<=bound,
                        "All-rule effective limit")
            require(abs(full[2]-min(mixed[2],simple[2]))<=1e-9,"All-rule union cost")
    return data


def tight_means(tables):
    """Recover the two supporting mean differences from the figure 04 coordinates."""
    data = {r[1]:r[5] for r in tables[3] if r[0]==3 and r[2]=="base"}
    return data["M1RB"]-data["B1B2"],data["M1RB2"]-data["B1B2"]


def experiments3(folder,mode,*,expanded=False):
    data = tagged(folder,"e3",mode)
    grouped = defaultdict(dict)
    for r in data:
        pos = (int(r["warehouse"]),int(r["arrivalDraw"]))
        key = int(r["design"])
        require(int(r["seed"])==2027470000+100*(3*(pos[0]-1)+pos[1]),"Supply seed")
        require(pos not in grouped[key] and all(r[k+"_status"]=="ok" for k in SUPPLY),"Missing E3 pair")
        grouped[key][pos]=r
    rows = []
    for key in range(1,13):
        runs = grouped[key]
        require(set(runs)==set(grouped[5]) and runs,"Unpaired E3 roster")
        n = len(runs)//3
        require(set(runs)=={(w,d) for w in range(1,n+1) for d in range(1,4)},"Three draws per warehouse")
        require(all((int(r["robots"]),int(r["maxS"]),int(r["feedLimit"]),r["mode"])==
                    (key+2 if key<=5 else 7,{6:0,7:8,8:16}.get(key,4),key-7 if key in (9,10,11) else 6,
                     "stock" if key==12 else "through") for r in runs.values()),"Design labels")
        means = {k:fmean(number(v[k+"_sealS"]) for v in runs.values()) for k in SUPPLY}
        r = runs[1,1]
        for k in SUPPLY:
            rows.append([key,int(r["robots"]),int(r["maxS"]),int(r["feedLimit"]),r["mode"],k,
                         len(runs),n,means[k],means[k]-means["fixed"]])
    require(set(grouped)==set(range(1,13)) and (mode!="pilot" or n==10),"E3 design inventory")
    def means_for(key,side):
        return [fmean(number(grouped[key][w,d][side+"_sealS"]) for d in range(1,4)) for w in range(1,n+1)]
    if not expanded:
        return rows,(means_for(5,"twoway"),means_for(5,"fixed"))
    vectors = {}
    for key,base in ((5,"E3"),(10,"E3Feed3")):
        for side,suffix in (("fixed",""),("oneway","Oneway")):
            vectors[base+suffix] = means_for(key,"twoway"),means_for(key,side)
    return rows,vectors


def experiments4(folder,mode,*,expanded=False):
    data = tagged(folder,"e4_ample" if expanded else "e4",mode)
    roles = ALL_REPAIRS if expanded else REPAIR
    if expanded and mode=="pilot":
        for old,new in zip(tagged(folder,"e4",mode),data,strict=True):
            require(all(old[k]==new[k] for k in old if k!="computeSeconds"), "Changed historical E4 receipt")
    rows = []
    matched = []
    for t in TIERS:
        runs = []
        for entry in data:
            values = [entry[t+"_"+k] for k in roles]
            if entry[t+"_request"]=="unavailable":
                require(values==["unavailable"]*len(roles),"Missing E4 marker")
                continue
            require(len(block(entry[t+"_request"]))==2,"Single request only")
            trial = {k:block(v) for k,v in zip(roles,values,strict=True)}
            require(all(len(q)==6 and q[3] in (0,1) and min(q[0],q[1])>=0 for q in trial.values()),"Repair fields")
            runs.append(trial)
        complete = [trial for trial in runs if all(v[3]==0 for v in trial.values())]
        require(complete,"No complete shared E4 comparison")
        for k in roles:
            paired = [r for r in runs if r["local"][3]==r[k][3]==0]
            details = [len(paired),sum(int(r["local"][3]) for r in runs),
                       fmean(r["local"][1]-r[k][1] for r in paired)] if expanded else []
            rows.append([t,k,len(data),len(runs),sum(int(q[k][3]) for q in runs),len(complete),
                         fmean(q[k][0] for q in complete),fmean(q[k][1] for q in complete),
                         sum(q[k][0] for q in runs),math.fsum(q[k][1] for q in runs),*details])
        if t=="lower":
            matched = runs
    def completed(other):
        subset = [r for r in matched if r["local"][3]==r[other][3]==0]
        return tuple([r[k][1] for r in subset] for k in ("local",other))
    if expanded:
        return rows,{"E4":completed("rebuildAmple"),"E4TwoTables":completed("rebuild")}
    return rows,completed("rebuild")


FREE_ROLES = ("rebuild","rebuildFree","restore","local")
E4_CLASSES = (*TIERS,"pair","triple","batch","all")
E4_AGAINST = ("rebuildFree","fullRebuildBound","rebuildAmple","rebuild")
E4_IDS = ("E4","E4Moves","E4Ample","E4TwoTables")
E4_HEADER = ("condition","scope","comparator","unit","available","paired","local_handoffs","other_handoffs",
             "local_stops","other_stops","mean","median","lower","tied","higher")


def repair_entries(data):
    """Trace one case to its n, r, charged moves and diagnoses, including local handoffs."""
    import audit_free
    by_type = {t:[] for t in E4_CLASSES}
    methods = (*FREE_ROLES,"rebuildAmple")
    extra = ["n","r","bound","charged","difference",*(k+s for k in methods for s in ("_stage","_reason"))]
    for entry in data:
        events = []
        for name in E4_CLASSES[:-1]:
            key = name+"_"
            selected = entry[key+"request"]
            if selected=="unavailable":
                require(all(entry[key+k]=="unavailable" for k in (*methods,*extra)),"Missing repair marker")
                continue
            request = block(selected)
            counts = [int(entry[key+k]) for k in extra[:5]]
            n,r,lb,total,delta = counts
            require(len(request)==r+1 and len(set(request[1:]))==r and
                    all(x==int(x) and 1<=x<=n for x in request[1:]) and request[0].is_integer() and
                    1<=request[0]<=int(entry["pallets"]) and
                    ((name=="batch" and r>=2) or r==dict(lower=1,middle=1,upper=1,pair=2,triple=3).get(name)),
                    "E4 requested set")
            case = {"charged":total,"bound":lb}
            for role in methods:
                q = block(entry[key+role])
                require(len(q)==6 and q[3] in (0,1) and min(q[:3])>=0 and q[0]==int(q[0]),"Repair fields")
                stage,why = (entry[key+role+"_"+f] for f in ("stage","reason"))
                if q[3]:
                    require(stage in ("unload","refill","exchange","close","local") and
                            why in (*audit_free.NAMES[1:],"gate","access","arrange","attempts","home"),"Handoff marker")
                else:
                    require(stage==why=="none","Automatic stop marker")
                case[role] = (int(q[0]),q[1],int(q[3]),stage+"/"+why)
            audit_free.comparison(dict(zip(extra[:5],counts,strict=True)),n,r,case["local"][0],case["local"][2])
            if not case["rebuildFree"][2]:
                require(case["rebuildFree"][0]==lb,"Free move count")
            elif not (case["rebuildAmple"][2] and case["rebuild"][2]):
                raise ValueError("Lost rebuild completion")
            by_type[name].append(case)
            by_type["all"].append(case)
            events.append(case)
        require(len(events)==int(entry["available"]) and
                int(entry["localFreePairs"])==sum(not (q["local"][2] or q["rebuildFree"][2]) for q in events)
                and all(int(entry[role+"Handoffs"])==sum(q[role][2] for q in events) for role in methods),
                "E4 order totals")
    return by_type


def stop_summary(group,role):
    counted = Counter(q[role][3] for q in group if q[role][2])
    return sum(counted.values())," + ".join(f"{k}={v}" for k,v in sorted(counted.items())) or "none"


def free_repairs(folder,mode):
    from statistics import median
    data = tagged(folder,"e4_free",mode)
    if mode=="pilot":
        for a,b,c in zip(tagged(folder,"e4",mode),tagged(folder,"e4_ample",mode),data,strict=True):
            require(all(a[k]==b[k] for k in a if k!="computeSeconds") and
                    all(b[k]==c[k] for k in b if k!="computeSeconds"),"Changed historical E4 receipt")
    by_type = repair_entries(data)
    bars,records,pairs = [],[],{}
    for t,group in by_type.items():
        lh,ls = stop_summary(group,"local")
        if t in TIERS:
            shared = [q for q in group if all(not q[k][2] for k in FREE_ROLES)]
            require(shared,"No complete shared E4 comparison")
            for k in FREE_ROLES:
                both = [q for q in group if not (q["local"][2] or q[k][2])]
                hand,stops = stop_summary(group,k)
                bars.append([t,k,len(data),len(group),hand,len(shared),fmean(q[k][0] for q in shared),
                             fmean(q[k][1] for q in shared),sum(q[k][0] for q in group),math.fsum(q[k][1] for q in group),
                             len(both),lh,fmean(q["local"][1]-q[k][1] for q in both),stops,ls])
        for index,(key,base) in enumerate(zip(E4_IDS,E4_AGAINST,strict=True)):
            if key=="E4Moves":
                a,b = [q["charged"] for q in group],[q["bound"] for q in group]
                hand,stops,unit = 0,"none","moves"
            else:
                hand,stops = stop_summary(group,base)
                both = [q for q in group if not (q["local"][2] or q[base][2])]
                a,b = [q["local"][1] for q in both],[q[base][1] for q in both]
                unit = "seconds"
            scope = ("primary" if index<2 else "reference") if t=="lower" else "exploratory"
            diff = [x-y for x,y in zip(a,b,strict=True)]
            require(diff,"No observed E4 pair")
            records.append([t,scope,base,unit,len(group),len(diff),lh,hand,ls,stops,fmean(diff),median(diff),
                            sum(x<0 for x in diff),diff.count(0),sum(x>0 for x in diff)])
            if t=="lower":
                pairs[key] = a,b
    return bars,pairs,records


def experiments58(folder,mode):
    data = tagged(folder,"e5",mode)
    stress = []
    groups = len(data)//28
    require(groups>=1 and groups*28==len(data) and (mode!="pilot" or groups==10),"E5 groups")
    settings = ((0,20,50,100),(0,120,600,-1),(0,300,900,-1),(0,1,2,3),(0,300,900,900),(100,60,40,20),(0,2,5,10))
    for name,expected in zip(STRESS,settings,strict=True):
        for i,setting in enumerate(expected):
            v = [r for r in data if r["cause"]==name and int(r["level"])==i]
            require(sorted(int(r["warehouse"]) for r in v)==list(range(1,groups+1)) and
                    all(int(r["setting"])==setting and r["status"]=="ok" for r in v),"Stress level")
            require(all(int(r["seed"])==2027470100+300*(int(r["warehouse"])-1) for r in v),"Stress seed")
            seal = fmean(number(r["sealS"]) for r in v)
            if i==0:
                reference = seal
            require(all(x["stalled"] in ("True","False") for x in v),"Missing stall result")
            stress.append([name,i,setting,len(v),seal,seal-reference,fmean(number(r["lateS"]) for r in v),
                           sum(int(x["human"]) for x in v),fmean(number(x["palletsMinusControl"]) for x in v),
                           sum(x["stalled"]=="True" for x in v),
                           *(sum(int(x[k]) for x in v) for k in ("lost","duplicate","collisions"))])
    data = tagged(folder,"e8",mode)
    profiles = []
    for location in LOC:
        v = [x for x in data if x["location"]==location]
        require(len(v)==groups*3 and all(x["status"]==x["baselineStatus"]=="ok" for x in v),"E8 missing result")
        order = sorted((int(x["warehouse"]),int(x["slot"]),x["carton"]) for x in v)
        require({z[:2] for z in order}=={(i,j) for i in range(1,groups+1) for j in range(1,4)} and
                all(number(x["startS"])<=number(x["requestS"])<number(x["endExclusiveS"]) and
                    number(x["resolvedS"])-number(x["requestS"])==number(x["latencyS"])>=0 for x in v),
                "Withdrawal window")
        if not profiles:
            identities = order
        require(identities==order and len({z[:2] for z in order})==len(order),"E8 carton or slot")
        profiles.append([location,len(v),*(fmean(number(x[k]) for x in v)
                         for k in ("latencyS","extraMoves","otherLateDeltaS","palletDelta"))])
    require(len(data)==len(LOC)*3*groups,"E8 population")
    return stress,profiles


def discovery(folder):
    rows = read(folder,"p5_weak_spots")
    curve = []
    for src in SOURCES:
        hits = set()
        first = [x for x in rows if x["source"]==src and x["pass"]=="before"]
        require([int(x["attempt"]) for x in first]==list(range(1,61)),"Proposal order")
        for i,q in enumerate(first,1):
            flag = int(q["admitted"])
            require(flag in (0,1) and bool(flag)==bool(q["level"]),"Proposal validity")
            level = int(q["level"]) if flag else -1
            require(not flag or 0<=level<=4,"Alert level")
            if level>0:
                require(q["signature"],"Missing discovery key")
                hits.add(q["signature"])
            require(int(q["distinct_so_far"])==len(hits),"Cumulative discoveries")
            curve.append([src,i,flag,level,len(hits)])
    return curve


def timing(folder):
    entries = read(folder,"p5_e7_timing")
    close = read(folder,"p5_e7_clearance")
    f = folder/"p5_e7.json"
    require(f.resolve()==f,"Model receipt path")
    details = read_json(f.read_bytes())["cases"]
    totals = [x for x in entries if x["milestone"]=="total"]
    require(len(details)==7 and len(totals)==14,"Timed schedules")
    result = []
    for i,d in enumerate(details,1):
        require(d["seed"]==20274800+i,"Offset seed")
        for k in (0,1):
            name = d["name"]
            row, = [x for x in totals if x["case"]==name and int(x["slowed"])==k]
            short = [number(x["gap_mm"]) for x in close if x["case"]==name and int(x["slowed"])==k]
            v, = [u for u in d["variants"] if int(u["slow"])==k]
            gap = v["closest"][3]
            require(v["under100"]==len(short) and all(t<100 for t in short) and
                    (abs(min(short)-gap)<1e-9 if short else gap>=100),"Gap ledger")
            a,b = number(row["light_s"]),number(row["simulink_s"])
            change = 100*(b-a)/a
            require(a==d["lightS"] and abs(b-v["activeEndS"])<=1e-9 and
                    abs(change-100*number(row["fraction_longer"]))<=1e-9,"Timing source")
            result.append([name,k,a,b,change,gap,len(short),d["seed"]])
    require(len({tuple(q[:2]) for q in result})==14 and sum(q[6] for q in result)==len(close),"Model ledger")
    return result


def gates(folder):
    out = []
    for title,filename in (("G2_first","p2_recall_first"),("G2_repeat","p2_recall_runs")):
        data = read(folder,filename)
        lower = [x for x in data if x["tier"]=="lower"]
        require(len(data)==20 and len(lower)==7,"Recall evaluation counts")
        done = sum(r["outcome"]=="done" for r in data)
        base = sum(r["outcome"]=="done" for r in lower)
        issues = sum(int(x[k]) for x in data for k in ("collisions","unstable","mismatches"))
        out.append([title,len(data),done,len(data)-done,base,len(lower),int(not issues and base==len(lower))])
    data = read(folder,"p3_flow_runs")
    flags = [json.loads(x["checks"]) for x in data]
    require(len(data)==20 and all(len(v)==6 and all(type(k) is bool for k in v) for v in flags),"S9 checks")
    ok = sum(all(v) for v in flags)
    out.append(["G3",len(data),ok,len(data)-ok,0,0,int(ok==len(data))])
    for title,key in (("G4_first","p4_exceptions_runs"),("G4_repeat","p4_exceptions_repeat_runs")):
        data = read(folder,key)
        require(len(data)==50 and all(x["passed"] in ("True","False") and
                (x["passed"]=="False")==bool(x["failedConditions"]) for x in data),"S10 checks")
        ok = sum(x["passed"]=="True" for x in data)
        out.append([title,len(data),ok,len(data)-ok,0,0,int(ok==len(data))])
    return out


def primary_row(key,r):
    return [key,*[int(r[n]) if n=="constant" else r[n] for n in PAIR_FIELDS[1:14]],
            *(x for method in stats.METHODS for x in r[method]),*(r[f] for f in PAIR_FIELDS[20:])]


def build(folder=ROOT/"results",mode="pilot"):
    config = stats.plan(mode)
    require(folder.resolve()==folder and folder.is_dir(),"Results folder")
    samples,trade,difference,erc = experiments12(folder,mode,expanded=True)
    supply,seal = experiments3(folder,mode,expanded=True)
    layers,repair,e4 = free_repairs(folder,mode)
    stress,recall = experiments58(folder,mode)
    tables = [*geometry(),samples,trade,difference,supply,layers,stress,recall,
              discovery(folder),timing(folder),gates(folder)]
    contrasts = {}
    vectors = {**erc, **seal, **repair}
    for k in ("E2","E2Pool","E2Bound","E3","E3Feed3","E3Oneway","E3Feed3Oneway",*E4_IDS):
        a,b = vectors[k]
        scope, = [name for name in ("primary","secondary","reference","descriptive") if k in config[name]]
        spec = config[scope][k]
        level = spec.get("confidence",config["confidence"])
        result = stats.paired(a,b,spec["seed"],level)
        stats.audit(a,b,result)
        available,manual_a,manual_b = len(a),0,0
        first_stop = second_stop = "none"
        if k.startswith("E4"):
            row = e4[E4_IDS.index(k)]
            require(row[:4]==["lower",scope,spec["second"],spec["metric"]] and row[5]==len(a) and
                    abs(result["mean"]-row[10])<=1e-9,"E4 comparison population")
            available,manual_a,manual_b,first_stop,second_stop = row[4],*row[6:10]
        contrasts[k] = dict(result,scope=scope,confidence=level,design=spec.get("design",0),
                            feed_slots=spec.get("feedLimit",0),available=available,
                            first_handoffs=manual_a,second_handoffs=manual_b,first_stops=first_stop,second_stops=second_stop)
    contrasts["E4"]["conditions"] = e4
    return tables,contrasts


def verify_csv(path,header,expected):
    require(path.is_file() and path.resolve()==path,"Figure CSV path")
    with path.open(encoding="ascii",newline="") as f:
        rows = csv.reader(f,strict=True)
        require(next(rows)==header,"Figure headers "+path.name)
        delta = 0.
        for i,(actual,desired) in enumerate(zip(rows,expected,strict=True),1):
            require(len(actual)==len(header)==len(desired),"Figure width")
            for field,x,y in zip(header,actual,desired):
                if isinstance(y,str):
                    require(x==y,f"Label {path.name} {field} row {i}")
                else:
                    gap = abs(number(x)-y)
                    require(gap<=1e-9,f"Number {path.name} {field} row {i} difference {gap}")
                    delta = max(gap,delta)
    return delta


def check_e2(folder,source,mode):
    """Reconstruct 48 earlier estimates and 64 new descriptive or exploratory comparisons."""
    plan = stats.plan(mode)
    values = []
    for pct in RATES:
        rows = all_data(source,pct,mode)
        more = plan["allRulesAmendment"]["contrasts"]
        for limit in BUDGETS:
            loose = pct==3 and limit=="plus1"
            for key in ("E2","E2Pool","E2Bound",*more):
                if key in more:
                    cfg = more[key]
                    role = cfg["scope"]
                    level = cfg["confidence"]
                else:
                    home = "descriptive" if key=="E2Bound" else "primary"
                    cfg = plan[home][key]
                    role = home if loose else "exploratory"
                    level = cfg["confidence"] if loose else plan["confidence"]
                parts = [[block(q[cfg[k]+"_"+limit])[2] for q in rows] for k in ("first","second")]
                estimate = stats.paired(*parts,cfg["seed"],level)
                stats.audit(*parts,estimate)
                values.append([pct,limit,key,role,len(rows),estimate["mean"],estimate["better"],level,cfg["seed"],
                               *(v for method in stats.METHODS for v in estimate[method])])
    cols = ["rate_pct","budget","id","scope","n","mean","better","confidence","seed",*PAIR_FIELDS[14:20]]
    return verify_csv(folder/"e2_conditions.csv",cols,values)


def check(folder,built):
    tables,contrasts = built
    gap = max(verify_csv(folder/(name+".csv"),cols.split(","),data)
              for name,cols,data in zip(NAMES,HEADERS,tables,strict=True))
    gap = max(gap,verify_csv(folder/"paired.csv",list(PAIR_FIELDS),
                            [primary_row(k,v) for k,v in contrasts.items()]))
    return max(gap,verify_csv(folder/"e4_comparisons.csv",list(E4_HEADER),contrasts["E4"]["conditions"]))


def fixture():
    f,s = geometry()
    return (json.dumps(dict(floor=f,stack=s),separators=(",",":"))+"\n").encode("ascii")


def main():
    require(FIXTURE.read_bytes()==fixture(),"Layout or three-carton example changed")
    tables,pairs = build()
    print("Recomputed",len(tables),"figure datasets with",sum(map(len,tables)),"rows")
    for k,r in pairs.items():
        print(k,"n",r["n"],"mean difference",r["mean"],"interval selection",stats.plan()["interval"])


if __name__=="__main__":
    main()
