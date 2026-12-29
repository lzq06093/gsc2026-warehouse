"""Validate an existing MATLAB film, its motion samples, and synthetic replay evidence."""
import argparse
import csv
from collections import Counter
from hashlib import sha256
from math import sin,cos,radians,hypot,dist,isfinite
from pathlib import Path

from freeze_p1 import require,read_json
import reference_move as vertical
import reference_orbit as ref
import release_report as media

CENTRES = tuple((x,y) for y in (5000,9000) for x in (2000,9000,13000,20000))
DOORS = ((4500,500,1450),(17500,500,1450))
ARMS = tuple((x,16000,1520) for x in (5000,11000,17000))


def overlaps(boxes):
    hits=[]
    for i,(x,y,z,t) in enumerate(boxes):
        if x is None:
            continue
        for j in range(i):
            u,v,h,r=boxes[j]
            if u is None or abs(z-h)>179.99 or abs(x-u)>340 or abs(y-v)>340:
                continue
            delta=radians(t-r)
            c,s=abs(cos(delta)),abs(sin(delta))
            if all(abs((x-u)*cos(f)+(y-v)*sin(f))<140*(1+c)+95*s-.01 and
                   abs((y-v)*cos(f)-(x-u)*sin(f))<95*(1+c)+140*s-.01 for f in (radians(t),radians(r))):
                hits.append((i+1,j+1))
    return hits


def vector(value):
    return value if isinstance(value,list) else [value]


def frame(k,f):
    raw,ids,batch,_ = ref.source()
    tick,unit = divmod(k,5)
    s = batch[tick]
    gold = ref.snapshot(k)
    t,az,el = gold["clock"]
    c = f["clock"]
    require((c["index"],c["fps"],c["frames"],c["tick"],c["orbit"])==
            (k,30,1080,390+tick,150<k<990) and
            dist((c["timeS"],c["azimuth"],c["elevation"],c["fraction"]),(t,az,el,unit/5))<1e-8,
            "Clock or camera")
    require(f["counts"]==s["counts"] and sum(f["counts"])==len(ids),"Ledger count")
    require(f["fleet"]==gold["fleet"],"Fleet position or state")
    numbers = {b:i for i,b in enumerate(ids,1)}
    require(f["riding"]==[numbers.get(x[2],0) for x in s["robots"]],"Carried identity")
    require(vector(f["pending"])==[numbers[b] for b in s["pending"]],"Recall visibility")
    boxes = f["boxes"]
    require(len(boxes)==len(ids) and all(len(b)==4 for b in boxes) and
            [ids[j] for j,b in enumerate(boxes) if b[0] is not None]==[a[0] for a in s["boxes"]],
            "Visible carton identities")
    require(all(b==[None]*4 or all(type(v) in (float,int) and isfinite(v) for v in b)
                and 0<=b[0]<=22000 and -700<=b[1]<=16800 and 89.99<=b[2]<=4400 for b in boxes),
            "Carton extent")
    require(not overlaps(boxes),"Carton overlap")
    q = f["q"]
    require(len(q)==13 and all(len(row)==6 and all(abs(x)<=(180 if j==2 else 360)+1e-7
            for j,x in enumerate(row)) for row in q),"Joint range")
    err = max(dist(a,b) for a,b in zip(q[:8],gold["q"],strict=True))
    require(err<1e-6,"Side joint")
    require(f["active"][:8]==[list(row) for row in zip(gold["active"],gold["loaded"])],"Rack ownership")
    held = 0
    for arm,(j,carry) in enumerate(f["active"][:8]):
        if not carry:
            continue
        _,flange,normal = ref.rack.chain(q[arm])
        x,y,z = [p+340*d for p,d in zip(flange,normal,strict=True)]
        sign = 1-2*(arm%2)
        u,v = CENTRES[arm]
        box = boxes[j-1]
        require(dist([u+sign*x,v+sign*y,z],box[:3])<1e-5 and
                dist((cos(radians(box[3])),sin(radians(box[3]))),(sign*normal[0],sign*normal[1]))<1e-6,
                "Side grip")
        held += 1
    require(len(f["active"])==13,"Station count")
    for actor,(j,carry) in enumerate(f["active"][8:]):
        base = (DOORS+ARMS)[actor]
        arm = s["doors"][actor] if actor<2 else s["arms"][actor-2]
        require(j==(numbers[arm[1]] if arm[0] in ("place","unload") else 0),"Vertical ownership")
        if j:
            event = "Unload" if actor<2 else "Place"
            finish, = (int(r.split("|")[1]) for r in raw["events"] if f"|{event}|" in r and r.split("|")[4]==ids[j-1])
            step = 5*(390+tick+18-finish)+unit
            require(int(35*90<=100*step<80*90)==carry,"Vertical transfer time")
        require(carry in (0,1) and (j or not carry),"Unowned grip")
        qr = q[actor+8]
        require(abs(qr[4]-90)<1e-7 and abs(sum(qr[1:4])+270)<1e-7,"Vertical orientation")
        if carry:
            pos = [x+y-z for x,y,z in zip(base,vertical.ends(qr)[-1],vertical.BASE,strict=True)]
            pos[2] -= 340
            require(dist(pos,boxes[j-1][:3])<1e-6,"Vertical grip")
            held += 1
    return err,held


def replay(path):
    seen = Counter()
    peak = travel = 0
    last = None
    digest = sha256()
    with path.open("rb") as source:
        for k,record in enumerate(source):
            digest.update(record)
            f = read_json(record)
            try:
                err,held = frame(k,f)
            except ValueError as ex:
                raise ValueError(f"Frame {k} {ex}") from ex
            peak = max(err,peak)
            if last is not None:
                delta = max(dist(x[:3],y[:3]) for x,y in zip(f["boxes"],last,strict=True)
                            if x[0] is not None and y[0] is not None)
                require(delta<400,"Discontinuous carton position")
                travel = max(delta,travel)
            last = f["boxes"]
            seen.update(frames=1,angleChanges=int(150<k<=990),stopped=sum(x[3] for x in f["fleet"]),
                        trips=sum(int(x[0]>0) for x in f["active"][:8]),heldSamples=held,
                        cartons=sum(x[0] is not None for x in last))
    require(seen["frames"]==1080 and seen["angleChanges"]==840 and seen["stopped"]==450,"Incomplete orbit")
    print("Orbit",dict(seen),"max joint error",f"{peak:.5g}","max carton step mm",round(travel,3))
    print("No sampled carton overlap. Motion digest",digest.hexdigest())


def camera_rows(rows):
    require(len(rows)==1080 and all(len(a)==6 for a in rows),"Actual camera roster")
    for i,(l,t,r,b,az,el) in enumerate(rows):
        _,angle,elevation = ref.clock(i)
        require(0<l<r<1920 and 108<t<b<979 and r-l>1000 and b-t>600,"Cropping or overlay")
        require(abs((az-angle+180)%360-180)<1e-7 and abs(el-elevation)<1e-7,"Actual view")
    return [min(a[0] for a in rows),min(a[1] for a in rows),max(a[2] for a in rows),max(a[3] for a in rows)]


def compare(folder):
    p = folder/"warehouse_orbit.mp4"
    b = p.read_bytes()
    duration = media.inspect(b,1080)
    report = read_json(p.with_suffix(".mp4.json").read_bytes())
    media.decode_receipt(report,len(b),1080)
    require(abs(duration-36)<1e-4,"Clip duration")
    for name,size in [(f"frame{k:04d}.png",(1920,1080)) for k in ref.MARKS]+[("decoded.png",(1920,2160))]:
        buf = (folder/name).read_bytes()
        require(buf.startswith(b"\x89PNG\r\n\x1a\n") and media.unpack(buf,16,len(buf),"II")==size,
                "Frame dimensions")
    with (folder/"bounds.csv").open("r",encoding="ascii") as trace:
        field = camera_rows([list(map(float,row)) for row in csv.reader(trace)])
    print("Camera envelope",[round(a,3) for a in field])
    replay(folder/"frames.jsonl")
    print("MATLAB 3D synthetic source, silent H.264, 1920 x 1080, 30 fps,",round(duration,5),"s")
    print(len(b),"bytes",sha256(b).hexdigest(),"18 decoded samples")


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--compare",required=True,action="store_true")
    compare(ref.ROOT/"out"/"video_v58")
