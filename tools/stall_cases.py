"""Fixed synthetic and tuning-only scenarios for offline progress testing."""
from copy import deepcopy

import reference_faults as ref
import reference_oversize as wide
import supply_model

FLOW = ref.flow
GRID = ref.faults.sim
BUDGET = dict(mixed=10000,tight=3000,blocked=3000,recall=2000,low=1000,opposed=1000,large=200)
SEEDS = {name:202844000+j*100000 for j,name in enumerate(BUDGET)}
DIRECTIONS = 200
FLEET = len(GRID.HOMES)
SERVICE = sorted(set(GRID.STOPS.values()))
DOORWAYS = sorted({(x,y-1) for name,(x,y) in GRID.STOPS.items() if name.startswith("F")})
CROSSINGS = sorted(c for c in GRID.CELLS if len(GRID.NEAR[c])>=3 and c not in SERVICE
                   and c not in DOORWAYS and c not in GRID.HOMES.values())
ROADS = [(2,2),(6,4),(6,6),(6,8),(11,3),(2,13)]
MODES = supply_model.METHODS


def build(family,i,source=None,*,seed=None):
    if seed is None:
        seed = SEEDS[family]+i
    stream = iter(FLOW.orders.seeded_order(512,seed))
    def draw(m):
        return next(stream)%m
    def dims(heavy=False):
        return [225+draw(130),140+draw(100),100+draw(140),20 if heavy else 3]
    def parcel(n,kind="official",known=0,simultaneous=False,heavy=0,start=1):
        at = [start if simultaneous else start+7*k+draw(6) for k in range(n)]
        orders.append(ref.cart.order(len(orders)+1,kind,at,known,[dims(k<heavy) for k in range(n)]))
    orders,requests,labels,fail,roads,edits,brief,side = ([] for _ in range(8))
    fleet,capacity = FLEET,len(GRID.SLOTS)
    carrier = False
    approach = []
    battery = {}
    ranks = []
    policy = MODES[draw(len(MODES))]
    if family=="mixed":
        fleet = 2+draw(FLEET-1)
        carrier = bool(i%2)
        parcel(2+draw(4),"urgent" if carrier else "normal",start=4)
        parcel(2+draw(4),"timed",heavy=draw(2),start=5)
        parcel(1+draw(4),"official",known=draw(130),start=11)
        if i%3:
            requests.append([2,1+draw(len(orders[1]["boxes"])),30+draw(310)])
        unit = [f"R{1+draw(fleet-1)}","U1","K1","A1","E1" if carrier else "K2","A2","U2","K8","A3"][draw(9)]
        duration = (18,79,210,599,600,601,710,-1)[draw(8)]
        if duration<0 and unit in ("U2","K8","A3"):
            duration = 630
        fail.append(ref.fail(unit,18+draw(154),duration))
        roads.append(ref.close(15+draw(62),30+draw(188),ROADS[draw(len(ROADS))]))
        if i%4==0:
            brief.append([fleet,40+draw(60),30+draw(96)])
        if i%5==0:
            labels = [["O03-001","mismatch" if i%2 else "unreadable"]]
        if i%7==1:
            edits.append(ref.edit.change(14,"drop",[2],2))
        elif i%7==2:
            edits.append(ref.edit.change(26,"class","official",2))
        elif i%7==3:
            edits.append(ref.edit.change(18,"cancel",[],2))
        else:
            edits.append(ref.edit.change(25,"due",2100+draw(300),2))
        battery = dict(start=[4680+draw(512)*80 for _ in range(fleet)])
        side = [wide.item(1,12,20,2500,52 if i%4==0 else None)]
    elif family=="tight":
        capacity = len(GRID.ISLANDS)*(1+i%2)
        parcel(capacity,"official",1200,True,capacity//len(GRID.ISLANDS),start=draw(90))
        for box in orders[0]["boxes"]:
            if box[3]==3 and GRID.heavy(box):
                box[2] = 180
        assert sum(map(GRID.heavy,orders[0]["boxes"]))==capacity//len(GRID.ISLANDS)
    elif family=="blocked":
        pool = (CROSSINGS,SERVICE,DOORWAYS)[i%3]
        site = pool[(i//3)%len(pool)]
        r,route = ref.faults.approach(site)
        start = len(route)-1
        approach = list(site)
        fail.append(ref.fail("R"+str(r),start,(75,350,600,601,-1)[draw(5)]))
        roads.append(ref.close(start,110+draw(170),ROADS[draw(len(ROADS))]))
        parcel(2+draw(3),start=start+2)
        parcel(2,"timed",start=start+4)
    elif family=="recall":
        n = 3+draw(6)
        parcel(n,start=7)
        moment = [2,45,100,155,210,300][draw(6)]
        count = n if i%2==0 else n//2+1
        requests = [[1,k,moment] for k in FLOW.orders.seeded_order(n,seed+40000)[:count]]
    elif family=="low":
        parcel(3+draw(4),"official",start=4)
        parcel(3+draw(3),"timed",start=8)
        battery = dict(start=[4680+(draw(450) if i%4 else 0) for _ in range(fleet)],
                       together=1+draw(3))
    elif family=="opposed":
        n = 3+i%4
        epoch = 650+draw(100)
        parcel(n,known=epoch,start=5)
        parcel(n,known=epoch,start=6)
        fail = [ref.fail(unit,epoch+2,length) for unit,length in (("A1",601),("A2",601),("A3",640))]
    elif family=="large":
        ranks = list(range(5*((i-1)%10)+1,5*((i-1)%10)+6))
        carrier = True
        elapsed = 0
        for k,rank in enumerate(ranks,1):
            rows = source[rank]
            arrival = FLOW.orders.seeded_order(len(rows),seed+k*310)
            times = [10*(elapsed+a) for a in arrival]
            orders.append(ref.cart.order(k,ref.cart.ranking.PILOT[k-1],times,0,rows,5400+1800*(k-1)))
            elapsed += len(rows)
        if elapsed>400:
            raise ValueError("Pilot exceeds cap")
        battery = dict(start=[5100+draw(512)*80 for _ in range(fleet)])
        brief = [[4,260+draw(90),45+draw(90)]]
        fail = [ref.fail("R1",50+draw(135),30+draw(120)),ref.fail("K3",220+draw(200),30+draw(120))]
        roads = [ref.close(200+draw(250),100+draw(90),ROADS[draw(len(ROADS))])]
        requests = [[2,1+draw(len(orders[1]["boxes"])),40+draw(250)]]
        edits = [ref.edit.change(210,"due",2700+draw(320),2)]
        labels = [["O04-001","mismatch"]]
        side = [wide.item(1,5,12,2400,50 if i%2 else None)]
    else:
        raise ValueError("Unknown family")
    return dict(family=family,index=i,seed=seed,orders=orders,asks=requests,edits=edits,vehicle=carrier,
                robots=fleet,slotCount=capacity,stops=brief,outages=fail,closures=roads,approach=approach,
                battery=battery,supply=policy,labels=labels,ranks=ranks or list(range(1,len(orders)+1)),side=side)


def mutate(parent,step):
    """Vary one arrival, interruption or request, preserving valid timestamps."""
    row = deepcopy(parent)
    seed = row["seed"]+4000000+step
    a,b,c,d = FLOW.orders.seeded_order(256,seed)[:4]
    order = a%len(row["orders"])
    item = row["orders"][order]
    j = b%len(item["boxes"])
    if step%3==0:
        entry = item["boxes"][j]
        lower = row["outages"][0]["startS"]+1 if row["approach"] else 0
        entry[-1] = max(lower,entry[-1]+(c%81)-40)
    elif step%3==1:
        stops = row["stops"]
        if stops:
            r = stops[b%len(stops)]
            r[1] = max(0,r[1]+c%65-32)
        else:
            candidates = [u for u in range(1,row["robots"]+1)
                          if all(x["unit"]!=f"R{u}" for x in row["outages"])]
            if candidates:
                stops.append([candidates[c%len(candidates)],max([40]+[x["startS"]+5 for x in row["outages"]])+b,d])
            else:
                row["outages"][0]["lengthS"] += 1
    else:
        ask = [order+1,j+1]
        if all(r[:2]!=ask for r in row["asks"]):
            row["asks"].append([*ask,max(item["knownS"],item["boxes"][j][-1])+c])
            row["asks"].sort(key=lambda x:x[2])
        else:
            current = next(r for r in row["asks"] if r[:2]==ask)
            current[2] = max(item["knownS"],current[2]+d%43-21)
            row["asks"].sort(key=lambda x:x[2])
    return row
