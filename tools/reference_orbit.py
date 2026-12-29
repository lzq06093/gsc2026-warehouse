"""Independent camera, track and side-pick samples for the MATLAB-only orbit."""
from bisect import bisect_right
from collections import defaultdict
from functools import lru_cache
from itertools import accumulate
import json
from math import radians, sin
from pathlib import Path

from freeze_p1 import require
import make_film_case as movie
import reference_scene as scene
import reference_rack as rack
from reference_rack_film import sample

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT/"tests"/"fixtures"/"orbit.json"
MARKS = (0,150,215,249,250,330,420,497,540,611,699,700,784,856,929,950,990,1079)


def clock(i):
    require(type(i) is int and 0<=i<1080,"Frame range")
    s = i/30-5
    if s<=0:
        delta = 0
    elif s<2:
        delta = s*s/4
    elif s<=26:
        delta = s-1
    elif s<28:
        delta = 26-(28-s)**2/4
    else:
        delta = 26
    az = -65+360*delta/26
    return [390+i/5,az,24+11*sin(radians(az))**2]


def fleet(before,after,part):
    require(0<=part<5 and after["timeS"]==before["timeS"]+1,"Tick pair")
    out = []
    for a,b in zip(before["robots"],after["robots"],strict=True):
        require(sum(abs(u-v) for u,v in zip(a[:2],b[:2]))<=1,"Robot step")
        xy = [1000*(x-.5)+200*(y-x)*part for x,y in zip(a[:2],b[:2])]
        out.append([*xy,int(bool(a[2])),a[3]])
    return out


def scenes(raw,ticks):
    return scene.reconstruct(dict(raw,layout="islands",times=ticks))["scenes"]


def lane(n,j):
    return 0,0,n if j%2 else 5-n


def slot(address,j):
    _,col,level=address.split("-")
    k = int(col)
    if j%2==0:
        k = next(p for p,(heading,offset) in enumerate(rack.COLUMNS,1)
                 if (heading,offset)==({-90:90,90:-90,180:180}[rack.COLUMNS[k-1][0]],-rack.COLUMNS[k-1][1]))
    return k,int(level),0


def recipe(source,dest,prior):
    target = next((rack.slot_pose(c,h) for c,h,b in (source,dest) if c),rack.POSES[0])
    path = [(False,segment) for segment in rack.changes(prior,target)]
    for index,key in enumerate((source,source,dest,dest)):
        loaded = index in (1,2)
        legs = rack.route(*key,target,180,loaded)
        if index%2:
            legs.reverse()
            for leg in legs:
                leg.q.reverse()
        path.extend((loaded,leg) for leg in legs)
        if index in (0,2):
            path.append((False,rack.Leg("pause",[legs[-1].q[-1]],(.25 if index==0 else .4),0,0,False)))
    return target,path


def visits(raw):
    slots = {}
    queues = defaultdict(dict)
    posture = dict.fromkeys(scene.islands.ISLANDS,rack.POSES[0])
    roster = defaultdict(list)
    for entry in raw["events"]:
        _,t,kind,actor,box,_,_,where,result = entry.split("|")
        end = int(t)
        if kind=="Pick":
            for line in queues.values():
                line.pop(box,None)
        if kind=="Drop" and where.endswith("-IN") or kind=="Retrieve":
            line = queues[where]
            line[box] = min({1,2}-set(line.values()))
        if kind not in ("Retrieve","Shelve"):
            continue
        j = int(actor[1:])
        inlet = queues[actor+"-IN"]
        if kind=="Shelve" or result=="passed":
            source = lane(3-inlet.pop(box),j)
        else:
            source = slots.pop(box)
        if kind=="Shelve":
            dest = slots[box] = slot(where,j)
        else:
            dest = lane(2+queues[where][box],j)
        previous = posture[j]
        selected,path = recipe(source,dest,previous)
        posture[j] = selected
        cuts = list(accumulate(leg.seconds for _,leg in path))
        roster[j].append((end-scene.islands.RACK,end,box,selected,path,cuts))
    return roster


def joints(roster,j,t):
    at = rack.POSES[0]
    for start,end,box,pose,legs,cuts in roster[j]:
        if t<start:
            break
        if t>=end:
            at=pose
            continue
        instant = (t-start)*cuts[-1]/(end-start)
        k = bisect_right(cuts,instant)
        carry,leg = legs[k]
        q = sample(leg,instant-(cuts[k-1] if k else 0))
        return q,box,carry
    return rack.home(at),"",False


@lru_cache(maxsize=1)
def source():
    raw = json.loads(movie.FIX.read_bytes())["cases"][0]
    ids = [f"{q['orderId']}-{b+1:03d}" for q in raw["orders"] for b in range(len(q["boxes"]))]
    return raw,ids,scenes(raw,list(range(390,607))),visits(raw)


def snapshot(k):
    raw,ids,batch,roster = source()
    a,u = divmod(k,5)
    current = batch[a]
    frame = clock(k)
    r = fleet(current,batch[a+1],u)
    probes = [joints(roster,j,frame[0]) for j in scene.islands.ISLANDS]
    work = [ids.index(box)+1 if box else 0 for _,box,_ in probes]
    require(work==[ids.index(v[1])+1 if v[1] else 0 for v in current["racks"]],"Rack service start")
    return dict(index=k,clock=frame,counts=current["counts"],fleet=r,active=work,
                loaded=[int(carry) for _,_,carry in probes],q=[list(q) for q,_,_ in probes])


def check_fleet(given,lines,offset):
    from reference_orders import seeded_order
    cases = json.loads(Path(given).read_bytes())["cases"]
    require(offset in (0,512) and len(cases)==(512 if offset==0 else 528),"Fleet bank size")
    rows = Path(lines).read_bytes().splitlines()
    vehicles = 0
    moved = 0
    for i,(case,record) in enumerate(zip(cases,rows,strict=True),offset+1):
        vector = seeded_order(1000,2027580000+i)
        t = (31*vector[0]+vector[1])%case["report"]["endS"]
        a,b = scenes(case,[t,t+1])
        sample = json.loads(record)
        require(sample["index"]==i and sample["name"]==case["name"] and sample["tick"]==t,"Synthetic draw")
        expected = [point for robot in zip(*(fleet(a,b,k) for k in range(5)),strict=True) for point in robot]
        require(sample["positions"]==expected,"Synthetic fleet")
        vehicles += len(a["robots"])
        moved += sum(x[:2]!=y[:2] for x,y in zip(a["robots"],b["robots"],strict=True))
    return [len(cases),vehicles,5*vehicles,moved]


def example():
    raw = movie.film()
    require(movie.ref.fixture_bytes(raw)==movie.FIX.read_bytes(),"Synthetic history changed")
    values = [snapshot(i) for i in (0,149,150,151,249,250,330,540,699,700,950,990,1079)]
    rounded = json.loads(json.dumps(values,allow_nan=False),parse_float=lambda s:round(float(s),8))
    return (json.dumps(dict(name="synthetic island orbit",frames=rounded),separators=(",",":"))+"\n").encode("ascii")


if __name__=="__main__":
    require(FIXTURE.read_bytes()==example(),"Camera or joint example changed")
    print("13 independent synthetic keyframes with all 8 rack poses. No video generated.")
