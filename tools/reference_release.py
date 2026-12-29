"""Recreate the synthetic walkthroughs from the physical inputs and event scripts."""
from __future__ import annotations

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

import reference_cell as cell
import reference_erc as risk
import reference_faults as fault
import reference_gate4 as gate
import reference_orders as orders
import reference_packing as packing
import reference_run as recall
from freeze_p1 import require, read_json

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT/"tests"/"fixtures"
INPUTS = ((700,620,240,4),(660,580,190,3))
NAMES = ("pallet","warehouse","bargain","cell")


def stable(value):
    return (json.dumps(value,separators=(",",":"),allow_nan=False)+"\n").encode("ascii")


def pallet():
    design, _ = packing.place_order(INPUTS, (1,2))
    rows = []
    for rec,box in zip(design["placements"],INPUTS,strict=True):
        require(rec["rotationDeg"]==0,"Unexpected example rotation")
        rows.append([*rec["xyzMm"],*box])
    require(len(design["pallets"])==1 and rows[1][2]==rows[0][5],"Two-box stack")
    probs, high = orders.recall(2,.03,100001)
    require(high==[True,False],"Synthetic probability order")
    value = risk.cost([Fraction(2,35)],Fraction(1,350))
    require(abs(float(value)-probs[0]*(1-probs[1]))<1e-15,"Unit rehandle cost")
    result,_ = recall.run(rows,[1])
    require(result["status"]=="done" and result["added"]==0 and not result["failures"],"Pallet completion")
    moves = [s for s in result["steps"] if s["box"]]
    return dict(boxes=INPUTS,probability=probs,erc=float(value),rows=rows,
                actions=[s["kind"] for s in result["steps"]],lifts=[s["box"] for s in moves],
                targets=[s["dest"] for s in moves])


def floor(mode):
    require(mode in ("fixed","twoway"),"Walkthrough method")
    t = fault.faults.sim.CLOCK
    times = [i*t.arrival_gap for i in range(1,9)]
    sizes = [(598,390,150+i,3) for i in range(5)]
    a = fault.cart.order(1,"normal",times[:5],t.window+t.window//3,sizes,t.first_due)
    b = fault.cart.order(2,"normal",times[5:],due=t.first_due)
    fail = fault.fail("R1",times[4]+t.arrival_gap//2,t.load+t.swap)
    request = (6,2*t.load+t.arrival_gap//2)
    r = fault.run(52,[a,b],[fail],recalls=[request],power=(3,{}),supply=mode)
    return dict(r,supply=mode)


def examples():
    a = cell.synthetic("A")
    sample = {k:a[k] for k in ("grips","releases","samples","rows","timeS","outcome")}
    return dict(schema="synthetic-review/1",pallet=pallet(),fixed=floor("fixed"),
                twoway=floor("twoway"),cell=sample)


def overview():
    # v45 synthetic group one, full B20 script. No archived layouts or real orders.
    case = gate.small_trial(50)
    require(case["name"]=="b20" and case["number"]==len(gate.gen.NAMES),"Synthetic B20 position")
    return case


def check_order(keys):
    pending = [1,2]
    held = []
    returned = []
    for box,kind in keys:
        if kind=="Buffer":
            require(pending and pending[-1]==box==2 and not held,"Buffer requires the upper carton")
            held.append(pending.pop())
        elif kind=="Extract":
            require(pending==[1] and held==[2] and box==1,"Obstructed recall")
            returned.append(pending.pop())
        elif kind=="PlaceBack":
            require(not pending and returned==[1] and held==[box] and box==2,"Invalid restoration")
            pending.append(held.pop())
        else:
            raise ValueError("Unrecognized transfer")
    require(pending==[2] and not held and returned==[1],"Missing final custody")


def validate(demo,replay):
    require(demo["schema"]=="synthetic-review/1","Wrong example schema")
    p = demo["pallet"]
    require(p["rows"]==[[0,0,0,*INPUTS[0]],[0,0,INPUTS[0][2],*INPUTS[1]]],"Stack geometry")
    numeric(p["probability"],[2/35,1/350],"Assigned probabilities")
    require(abs(p["erc"]-float(Fraction(2*349,35*350)))<1e-12,"Expected rehandles")
    time = demo["cell"]
    require(time["outcome"]=="done" and time["grips"]==time["releases"]==1 and
            time["samples"]==7044 and abs(time["timeS"]-7044*cell.DT)<1e-9,"One-transfer timing")
    require(p["actions"][-2:]==["Home","Close"],"Return and close")
    check_order(list(zip(p["lifts"],p["actions"][:-2],strict=True)))
    require(p["targets"][-1]==[0,0,0,*INPUTS[1][:3]],"Restore to pallet")
    left,right = demo["fixed"],demo["twoway"]
    require(left["supply"]=="fixed" and right["supply"]=="twoway","Treatment identity")
    for key in ("orders","outages","robots","battery","vehicle","closures","edits"):
        require(left[key]==right[key],"Different floor input "+key)
    require(left["reference"]["choices"]==right["reference"]["choices"],"Different recall")
    for trial in (left,right):
        q = trial["reference"]
        require(len(q["requests"])==1 and q["requests"][0]["state"]=="Completed","Unserved recall")
        require(len(trial["outages"])==1,"Expected one vehicle failure")
        incident, = trial["outages"]
        start = incident["startS"]
        end = start+incident["lengthS"]
        require(start<=q["requests"][0]["timeS"]<end,"Missing failure overlap")
        r = q["report"]["orders"]
        require(sum(z["shipped"] for z in r)==7 and sum(z["returned"] for z in r)==1,"Carton count")
        ev = [e.split("|") for e in q["events"]]
        require(len({e[0] for e in ev})==len(ev) and all(int(x[1])<=int(y[1]) for x,y in zip(ev,ev[1:])),
                "Event order")
        request, = q["requests"]
        target = request["boxId"]
        require([(e[4],int(e[1])) for e in ev if e[2]=="RecallRequest"]==[(target,request["timeS"])],
                "Target at request")
        require([(e[4],int(e[1])) for e in ev if e[2]=="Drop" and e[7]=="RET"]==[(target,request["endedS"])]
                and not any(e[4]==target and e[2]=="Place" for e in ev),"Target return")
        require([int(e[1]) for e in ev if e[2]=="Depart"]==[1800] and all(x["shippedS"]==1800 for x in r),
                "Departure clock")
        for order in r:
            require([int(e[1]) for e in ev if e[2]=="Place" and e[8]=="closed" and
                     e[5].startswith(order["orderId"]+"-")]==[order["closedS"]],"Last placement")
        issued = {(e[2],e[3],int(e[1])) for e in ev}
        require({("RobotFailure","R1",start),("RobotRecovery","R1",end)}<=issued,"Outage record")
    require(not left["reference"].get("bargains") and right["reference"]["bargains"],"Negotiation control")
    r = replay["reference"]
    kinds = {e.split("|")[2] for e in r["events"]}
    require({"CartGo","CartSwap","CartBack","RecallRequest","RobotFailure","RobotRecovery"}<=kinds,
            "Missing B20 scene")
    require([(int(e[1]),e[2]) for e in (row.split("|") for row in r["events"]) if e[3]=="E1"]==
            [(160,"Collect"),(180,"Collect"),(200,"Collect"),(242,"CartGo"),(272,"CartSwap"),
             (306,"CartBack"),(332,"Convey")],"Express cart timeline")
    require([(e[0],e[1]) for e in r["side"]["log"] if e[2]==1 and e[1] in (1,8,12,13)]==
            [(99,8),(118,12),(129,1),(148,13),(178,8),(183,12),(213,13)],"Committed delivery")
    require(r["method"]=="twoway" and len(r["side"]["items"])==4 and len(r["requests"])==3,"B20 scope")


# Model seconds at consecutive editorial marks. Intervals are in screen seconds.
CUTS = {
    "aisle": ([2,3,5,2,2,3,2,3,1], [60,69,99,118,129,148,178,183,213,231]),
    "cart": ([2,2,2,2,2,2,3,2,5,1], [130,140,160,180,200,212,224,242,272,306,332]),
    "overview": ([12,9,5,6,2,2,5,6,5,5,8,8,5,5,5,5,3,3,2,2,2,4,3,1,2,4],
                 [0,70,129,160,200,208,212,242,272,306,332,392,459,512,572,632,732,
                  812,932,1200,1260,1320,1500,1800,3000,3060,3600])}


def film_time(shot,index):
    """Integer frame to exact rational time, including the final one-second hold."""
    require(shot in CUTS and type(index) is int and 0<=index<(120 if shot=="overview" else 24)*30,"Frame range")
    intervals,seconds = CUTS[shot]
    require(1+len(intervals)==len(seconds),"Shot layout")
    start = 0
    for i,length in enumerate(intervals):
        stop = start+30*length
        if index<stop:
            return seconds[i]+Fraction(index-start,stop-start)*(seconds[i+1]-seconds[i]),i+1
        start = stop
    return Fraction(seconds[-1]),len(seconds)


def custody(side,second):
    """Locate each load by the last physical transfer. A booking never moves stock."""
    pos = []
    reported = 0
    outside = 0
    for j in range(1,len(side["items"])+1):
        rows = [v for v in side["log"] if v[2]==j and v[0]<=second]
        latest = next((v for v in reversed(rows) if v[1] in {4,5,8,13,17,18}),None)
        where = 0
        if latest:
            where = 13 if latest[1]==8 else latest[4]
        outside += int(not where and any(v[1]==3 for v in rows))
        reported += int(where not in (8,12) and any(v[1]==1 for v in rows))
        pos.append(where)
    return [*[pos.count(j) for j in range(1,10)],pos.count(13),reported,outside,pos.count(11)]


def center(legs,second):
    """Integrate the specified velocity profile across elapsed seconds of each leg."""
    end = legs[0][3]
    for start,finish,_,a,_,b,_,kind,ramp,t in legs:
        if second<start:
            break
        u = min(second,finish)-start
        require(abs(end-a)<1e-7 and 0<ramp<=t and kind in (1,2),"Aisle continuity")
        if kind==2:
            u = min(ramp,u)
            fraction = (2*ramp-u)*u/(ramp*ramp)
        else:
            rise = min(ramp,u)
            cruise = min(max(u-ramp,0),t-2*ramp)
            braking = max(0,u-t+ramp)
            distance = rise*rise/2+ramp*cruise+braking*(ramp-braking/2)
            fraction = distance/(ramp*(t-ramp))
        end = a+(b-a)*fraction
    return end


def check_ticks(rows,side):
    require(rows["seconds"]==list(range(side["endS"]+1)),"Tick grid")
    loaded = []
    keys = ("reported","load","asks","outside","shipped")
    require(all(len(rows[k])==len(rows["seconds"]) for k in keys),"Aisle evidence length")
    for t in rows["seconds"]:
        expected = custody(side,t)
        got = [*rows["reported"][t],*(rows[k][t] for k in keys[1:])]
        require(got==expected,"Aisle custody at "+str(t))
        if got[9]:
            loaded.append(t)
    require(loaded==rows["different"],"Old projection differences")
    return len(loaded)


def check_time(actual,exact):
    # The current tick determines physical custody. Its integer part has no tolerance.
    require(type(actual) in (int,float) and abs(actual-float(exact))<1e-9,"Presentation time")
    require(int(actual//1)==exact//1 and (exact.denominator!=1 or actual==exact),"Presentation tick")


def frames(shot,model):
    n = 3600 if shot=="overview" else 720
    require(len(model)==n,"Frame count")
    for k,t in enumerate(model):
        check_time(t,film_time(shot,k)[0])


def rack_transfer():
    """Obtain both grip and release clocks by independently scheduling the four sides."""
    import reference_rack as rack
    previous = rack.POSES[0]
    elapsed = 0.
    pickups, releases = [], []
    for col,level,belt in ((6,1,1),(2,5,3)):
        posture = rack.slot_pose(col,level)
        elapsed += rack.seconds(rack.changes(previous,posture))
        previous = posture
        source, target = (col,level,0),(0,0,belt)
        if col==6:
            source,target = target,source
        def duration(place,loaded):
            return rack.seconds(rack.route(*place,posture,240,loaded))
        elapsed += duration(source,False)+.25
        pickups.append(elapsed)
        elapsed += duration(source,True)+duration(target,True)
        releases.append(elapsed)
        elapsed += .4+duration(target,False)
    return elapsed,pickups,releases


def transfers():
    """Replay the actual synthetic withdrawal in the independent servo model."""
    script = []
    result,_ = recall.run(pallet()["rows"],[1],trace=script)
    require(result["status"]=="done","Failed physical control")
    turns,steps = [],[]
    for action,path in script:
        legs = []
        if path:
            names = ("rise","home")[-len(path["legs"]):] if action["kind"]=="Home" else cell.LEGS
            if "yawDeg" in path:
                u,v = path["yawDeg"]
                turns.append(v-u)
            for name,points in zip(names,path["legs"],strict=True):
                kind = "line" if name in ("descend","lift","lower","retreat","rise") else "joint"
                legs.append(dict(kind=kind,name=name,qDeg=points))
        steps.append(dict(legs=legs))
    record = cell.episode(cell.table(steps),stride=1)
    require(record["outcome"]=="done" and record["grips"]==record["releases"]==3,"Complete grip sequence")
    events = {0:[],1:[]}
    last = 0
    for tick,_,_,sensed,*_ in record["trace"]:
        if last != sensed:
            events[sensed].append(tick*cell.DT)
            last = sensed
    return record["samples"],turns,events[1],events[0]


def numeric(actual,expected,label):
    require(len(actual)==len(expected) and all(type(v) in (int,float) and abs(v-u)<1e-9
            for v,u in zip(actual,expected)),label)


def show_clock(shot,times,details,replay):
    if shot in CUTS:
        frames(shot,times)
        require(details==dict(inputSha=replay["inputSha"],source="B20 rehearsal",mainEvents=len(replay["events"]),
                sideEvents=len(replay["side"]["log"]),boxCount=len(replay["ids"]),requestCount=len(replay["requests"]),
                matched=True,script=replay["script"]),"Source evidence for "+shot)
    elif shot=="rack":
        end,pickup,drop = rack_transfer()
        require(details["source"]=="synthetic rack island one" and details["sizeMm"]==[560,400,240]
                and details["kg"]==6,"Storage load")
        numeric(details["pickupS"],pickup,"Storage grip clock")
        numeric(details["placementS"],drop,"Storage release clock")
        n = 1+int(end*15)
        numeric(times,[i*end/(n-1) for i in range(n)],"Storage playback")
    else:
        require(shot=="cell" and details["source"]=="Simulink two-carton walkthrough","Workcell identity")
        n,turns,on,off = transfers()
        require(details["ticks"]==n and details["grips"]==3 and details["poses"]>0 and
                details["stepS"]==cell.DT and abs(details["durationS"]-n*cell.DT)<1e-9,"Controller horizon")
        require(details["turnDeg"]==turns and details["labels"]==["Buffer","Extract","PlaceBack","Home","Close"],
                "Handling directions")
        numeric(details["gripS"],on,"Controller grip times")
        numeric(details["releaseS"],off,"Controller release times")
        gaps = details["endpointErrorMm"]
        require(len(gaps)==3 and all(0<=x<1 for x in gaps) and 0<=details["jointDeltaDeg"]<=1e-9,"Pose error")
        ticks = [int(Fraction(n*j,689)+Fraction(1,2)) for j in range(690)]+[n]*30
        numeric(times,[tick*cell.DT for tick in ticks],"Controller playback")


def auxiliary(folder,logs,count=1000):
    import reference_weak_spots as weak
    require(len(logs)==len({q.resolve() for q in logs}),"Repeated partitions")
    weak.small_check(folder,logs,count)
    side = overview()["reference"]["side"]
    n = 0
    peak = 0
    for path in logs:
        with path.open("rb") as file:
            for line in file:
                item = read_json(line)
                i = item["attempt"]
                seed = orders.seeded_order(60,202752000+i)[:3]
                pts = item["view"]
                require(len(pts)==9,"Frame roster")
                for j,(shot,length) in enumerate((("overview",3600),("cart",720),("aisle",720))):
                    for k,value in enumerate(seed):
                        index = (value-1)*(length//60)+i%10
                        row = pts[j*3+k]
                        t,chapter = film_time(shot,index)
                        require(row[:2]==[j+1,index] and row[3]==chapter,"Shot sampling grid")
                        check_time(row[2],t)
                        require(row[5:]==custody(side,t),"Sampled physical owner")
                        delta = abs(center(side["legs"],float(t))-row[4])
                        require(delta<1e-7,"Carrier displacement")
                        peak = max(peak,delta)
                        n += 1
    require(n==9*count,"All display clocks")
    print("Independent visual replay",n,"samples, maximum displacement difference",peak,"mm")


def compare():
    checks = [(FIXTURES/"walkthrough.json",examples()),(FIXTURES/"walkthrough_b20.json",overview())]
    for path,derived in checks:
        require(stable(derived)==path.read_bytes(),"Different synthetic input or history "+path.name)
        print(path.name,len(path.read_bytes()),sha256(path.read_bytes()).hexdigest())
    demo,replay = [read_json(x.read_bytes()) for x,_ in checks]
    validate(demo,replay)
    for k in ("fixed","twoway"):
        history = demo[k]["reference"]
        print(k,len(history["events"]),len(history["jobs"]),history["requests"][0]["endedS"],
              max(o["closedS"] for o in history["report"]["orders"]))
    n,turns,on,off = transfers()
    print("Workcell ticks",n,"turns",turns,"grip",on,"release",off)
    print("Rack duration, pick and place",rack_transfer())
    print("Synthetic walkthroughs matched, including all B20 events.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--compare",type=Path)
    cli.add_argument("--logs",type=Path,nargs="+")
    args = cli.parse_args()
    compare()
    if args.compare:
        require(args.logs,"Specify both observed files")
        auxiliary(args.compare,args.logs)
    else:
        require(not args.logs,"Missing control folder")


if __name__=="__main__":
    main()
