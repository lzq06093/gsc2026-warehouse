"""Replay cancellation and terminal-approach witnesses independently of dispatch."""
import argparse
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

import audit_stall
import express_route as road
from freeze_p1 import require
from reference_orders import seeded_order
import reduce_stall
import stall_panel
import stress_cases as s

FIXTURE = s.FIXTURE.with_name("stress_reduced.json")
HASH = "36624bf7977e0d277301c9db48f4af9352f1cc320e735db5e77546e1e914e1fb"
IDS = (9070,16246,22777,24559,99652)
FIRST_SCAN = {9070:155,16246:152,22777:125,99652:133}
SEED = 268530000
SIZE = 1000


@lru_cache(maxsize=1)
def witnesses():
    raw = FIXTURE.read_bytes()
    require(sha256(raw).hexdigest()==HASH,"Regression controls changed")
    data = json.loads(raw)
    require(data["schema"]=="stress-reduced/1","Reduction schema")
    return {v["original"]["index"]:v for v in data["cases"]}


def spec(record):
    return {k:deepcopy(v) for k,v in record.items() if k not in ("reference","progress")}


def verify_examples():
    catalog = witnesses()
    require(tuple(catalog)==IDS,"Incomplete failure roster")
    for i,control in catalog.items():
        original = s.make("mixed",i)
        require(original==spec(control["original"]),"Input selection")
        reduced = spec(control["reduced"])
        before = control["before"]
        require(before["index"]==i and before["seed"]==original["seed"] and
                before["problem"]==("IndexError" if i==24559 else "limit"),"Original observation")
        require(len(list(reduce_stall.candidates(reduced)))==control["deletions"],"Deletion count")
        for key,value in [("original",original),("reduced",reduced)]:
            row = stall_panel.evidence(value)
            require(s.encode(control[key])==s.encode(row),"Regression trace changed")
            if i==24559:
                check_dock(row["reference"])
            else:
                check_interruption(value,row["reference"])
    return len(catalog)


def check_interruption(case,trace):
    """From request, feed, arm and deck records, establish conservation across an aborted placement."""
    orders = case["orders"]
    group,number,request = case["asks"][0]
    b = orders[group-1]["orderId"]+f"-{number:03d}"
    events = [str(row).split("|") for row in trace["events"]]
    signals = [e for e in events if e[2]=="RecallRequest" and e[4]==b and e[8]=="accepted"]
    require(len(signals)==1 and int(signals[0][1])==request,"Request witness")
    scans = [e for e in events if e[2]=="Scan" and e[4]==b and e[8]=="stack" and int(e[1])<request]
    require(len(scans)==1 and scans[0][7]==signals[0][7],"Committed feed")
    _,at,_,arm,_,p,_,feed,_ = scans[0]
    failures = [int(e[1]) for e in events if e[2]=="RobotFailure" and e[3]==arm
                and request<int(e[1])<int(at)+road.grid.CLOCK.place]
    require(len(failures)==1,"No interrupted placement")
    when = failures[0]
    deck = [str(z).split("|") for z in trace["decks"] if str(z).split("|")[1]==p]
    index = [j for j,z in enumerate(deck) if int(z[0])==when and z[2]=="removed"]
    require(len(index)==1 and index[0]>0,"Missing suffix removal")
    before,current = deck[index[0]-1],deck[index[0]]
    prior = [e[4] for e in events if e[2]=="Place" and e[5]==p and int(e[1])<when]
    names = [x.split(",")[0] for x in before[4:]]
    require(names[:len(prior)+1]==prior+[b] and int(current[3])==len(prior) and
            current[4:4+len(prior)]==before[4:4+len(prior)],"Built prefix or removed head")
    require(all(b not in [x.split(",")[0] for x in z.split("|")[4:]] for z in trace["decks"]
                if int(z.split("|")[0])>=when),"Returned carton still planned")
    require(not any(e[4]==b and e[2]=="Place" for e in events),"Returned carton placed")
    finish = [e for e in events if e[4]==b and (e[2]=="Sort" or e[2]=="Drop" and e[7]=="RET")]
    require(len(finish)==1 and int(finish[0][1])>when,"Physical return count")
    if finish[0][2]=="Sort":
        require(finish[0][3]==arm and any(e[2]=="Scan" and e[4]==b and e[7]==feed and e[8]=="recall"
                                         and when<int(e[1])<int(finish[0][1]) for e in events),"Missing return scan")
    else:
        require(any(e[2]=="Rescue" and e[3]==arm and when<int(e[1])<int(finish[0][1]) for e in events),
                "Missing assistance")
    reply = [q for q in trace["requests"] if q["boxId"]==b]
    require(len(reply)==1 and reply[0]["state"]=="Completed" and reply[0]["endedS"]==int(finish[0][1]),
            "Return clock")
    return finish[0][2]


def check_dock(trace):
    """The dock is passed at 140. An actual final approach follows the reassignment."""
    steps = [tuple(map(int,m.split("|"))) for m in trace["report"]["expressCart"]["moves"]]
    dock = road.DOCK
    target = [(140-road.STEP,*dock),(140,*min(road.NEXT[dock])),(140+road.STEP,*dock)]
    require(steps[-3:]==target,"Physical return leg")
    arrivals = [int(e.split("|")[1]) for e in trace["events"] if "|CartBack|E1|" in e]
    require(arrivals==[140+2*road.STEP],"Return leg arrival")
    paths = [audit_stall.ref.track(j,line) for j,line in enumerate(trace["tracks"],1)]
    occupied = road.area(dock)|road.area(target[1][1:])
    require(all(road.grid.at(track,t) not in occupied for track in paths for t in range(140,arrivals[0]+1)),
            "Occupied return path")


@lru_cache(maxsize=1)
def schedule():
    """Resolve duplicate input tuples before any simulation by walking the same permutation."""
    seen = set()
    groups = []
    for number in range(1,SIZE+1):
        r = seeded_order(700,SEED+number)
        i = tuple(FIRST_SCAN)[(number-1)%len(FIRST_SCAN)]
        offset = 1+r[0]%(road.grid.CLOCK.place-2)
        request = FIRST_SCAN[i]+offset
        failure = request+1+r[1]%(road.grid.CLOCK.place-1-offset)
        first = (599,600,601,-1)[((number-1)//20)%4] if number%5==0 else r[2]
        for length in (first,*r[3:],*r[:3]):
            key = (i,request,failure,length)
            if i==16246 and (length==-1 or length>600):
                continue
            if key not in seen:
                seen.add(key)
                groups.append(key)
                break
    require(len(seen)==SIZE,"Distinct perturbations")
    return tuple(groups)


def shake(number):
    """Alter only the request time and the onset and duration of one outbound outage."""
    require(type(number) is int and 1<=number<=SIZE,"Perturbation number")
    i,request,failure,length = schedule()[number-1]
    row = spec(witnesses()[i]["reduced"])
    row["asks"][0][2] = request
    row["outages"][0].update(startS=failure,lengthS=length)
    return row


def anchors(number):
    # A local reservation test starts after the completed part of the disrupted leg.
    seed = SEED+2000+number
    stream = seeded_order(96,seed)
    dock = road.OUT if number%2 else road.DOCK
    holds = []
    tracks = {}
    closed = set()
    for j,p in enumerate(sorted(road.NEXT[dock]),1):
        sign = 1 if p[0]>dock[0] else -1
        guard = min(road.area(p)-road.area(dock))
        release = guard[0]+sign,guard[1]
        require(release in road.grid.NEAR[guard] and release not in road.area(p),"Blocking track")
        mode = stream[j]%6
        count = 2+stream[j+2]%40
        locked = mode==1
        if locked:
            closed.add(guard)
        tracks[j] = ([guard]*count+([release] if mode!=0 else []))
        holds.append(dict(position=list(guard),release=list(release),until=count,stay=mode==0,locked=locked))
    path = road.final_approach(dock,road.STEP,tracks,closed)
    return dict(seed=seed,goal=list(dock),holds=holds,
                path=[] if path is None else [[when,*pos] for when,pos in path])


def export(dest):
    require(dest.resolve()==dest and (s.search.ROOT/"out") in dest.parents and not dest.exists(),"Fresh control file")
    with dest.open("xb") as f:
        for i in range(1,SIZE+1):
            case = shake(i)
            x = stall_panel.evidence(case)
            check_interruption(case,x["reference"])
            x.update(number=i,perturbation=SEED+i,anchor=anchors(i))
            f.write(s.encode(x)+b"\n")
            if i%100==0:
                print("Export",i,flush=True)


def compare(source,observed):
    counts = Counter()
    totals = Counter()
    cases = set()
    with source.open("rb") as inputs,observed.open("rb") as observations:
        for i,(raw,actual) in enumerate(zip(inputs,observations,strict=True),1):
            x,y = json.loads(raw),json.loads(actual)
            case = shake(i)
            require(x["number"]==y["number"]==i and x["perturbation"]==SEED+i and
                    all(x[k]==v for k,v in case.items()),"Perturbation inputs")
            require(x["anchor"]==anchors(i) and y["path"]==x["anchor"]["path"],"Approach control")
            counts["route" if y["path"] else "retry"] += 1
            cases.add(s.digest(case))
            counts[check_interruption(case,x["reference"])] += 1
            totals.update(audit_stall.compare(y["data"],x))
    require(sum(counts[k] for k in ("route","retry"))==len(cases)==SIZE,"Extra coverage")
    print("Targeted",SIZE,"distinct interruption inputs",len(cases),dict(counts),dict(totals))


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write",type=Path)
    mode.add_argument("--compare",nargs=2,type=Path)
    args = cli.parse_args()
    if args.write:
        export(args.write.absolute())
    else:
        compare(*args.compare)
