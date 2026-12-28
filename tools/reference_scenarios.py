"""Independent E6 reader and two fixed proposal sources. No warehouse execution here."""
from __future__ import annotations

from itertools import combinations
from functools import lru_cache
from pathlib import Path
import json
import hashlib
import re

from reference_pallet import uniform
from freeze_p1 import require,unique_object
import reference_islands as grid
import stall_cases

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT/"docs"/"genai"
FAMILIES = ("recall","unreadable","stop","failure","closure","battery","urgent","change","heavy","oversize","supply")
POLICIES = ("fixed","oneway","twoway")
SOURCES = ("random","rule","ai")
KINDS = ("class","due","drop","cancel")
LEVELS = ("urgent","timed","official","normal")
UNITS = tuple(f"{s}{i}" for s,n in (("U",len(grid.DOORS)),("K",len(grid.ISLANDS)),("A",len(grid.STATIONS)),("E",1))
              for i in range(1,n+1))
JOBS = [f"{s}{i:02d}" for i in range(1,61) for s in SOURCES]
SCHEMA = FOLDER/"scenario_schema.json"
DIM = ((210,410),(160,290),(120,230))
SCHEMA_SHA = "fb9edcbd79e8b4544fb12e99fc078a763a0bcf64c512050bd9ade4284b91cee5"
HASHES = dict(ai="d4bb366b9456cbf9a872aff3273b203411bf47ac8f24cd96e622ee61d4f10af6",
              random="c24da06cef3fc72bab79613fdd38dc14448168dae3555e4ce89cf2c7c940ea17",rule="41c282bd24f5d116f8536438e10b0becc2d859e468c41fd01d9d3fdc55254bae")


def compact(d):
    return json.dumps(d,ensure_ascii=True,allow_nan=False,separators=(",",":"))


def file_bytes(panel):
    return ("[\n"+",\n".join(map(compact,panel))+"\n]\n").encode("ascii")


def schema_check(value,rule):
    if "const" in rule:
        return type(value) is int and value==rule["const"]
    if "oneOf" in rule:
        return sum(schema_check(value,member) for member in rule["oneOf"])==1
    kind = rule["type"]
    if kind=="integer":
        return type(value) is int and rule["minimum"]<=value<=rule["maximum"]
    if kind=="string":
        return (isinstance(value,str) and rule.get("minLength",0)<=len(value)<=rule.get("maxLength",300)
                and ("enum" not in rule or value in rule["enum"])
                and re.fullmatch(rule.get("pattern",".*"),value) is not None)
    if kind=="object":
        return (isinstance(value,dict) and set(value)==set(rule["required"]) and
                all(schema_check(v,rule["properties"][k]) for k,v in value.items()))
    if kind=="array":
        if not isinstance(value,list) or not rule["minItems"]<=len(value)<=rule["maxItems"]:
            return False
        if rule.get("uniqueItems") and len({compact(v) for v in value})!=len(value):
            return False
        if "prefixItems" in rule:
            return all(schema_check(v,test) for v,test in zip(value,rule["prefixItems"],strict=True))
        return all(schema_check(v,rule["items"]) for v in value)
    raise ValueError("Unsupported schema")


@lru_cache(maxsize=1)
def schema():
    bits = SCHEMA.read_bytes()
    require(hashlib.sha256(bits).hexdigest()==SCHEMA_SHA,"Changed admission schema")
    return json.loads(bits,object_pairs_hook=unique_object)


def validate(s):
    require(schema_check(s,schema()) and s["why"].strip(),"format")
    shape = s["sizeMm"]
    require(all(x<=y for x,y in zip(shape[::2],shape[1::2])),"interval")
    m = s["boxes"]
    notice = 300 if s["mode"]=="stock" else 0
    valid = {(j,b) for j,n in enumerate(m,1) for b in range(1,n+1)}
    for group in ("recalls","unreadable","heavy"):
        addresses = {(a,b) for a,b,*_ in s[group]}
        require(addresses<=valid and len(addresses)==len(s[group]),"target")
    require(all(o<=len(m) for o in s["urgent"]),"target")
    require(all(t>=notice for _,_,t in s["recalls"]),"notice")
    for change in s["changes"]:
        j,t,k,v = (change[key] for key in ("order","timeS","kind","value"))
        require(j<=len(m),"target")
        require(t>=notice,"notice")
        require((k=="class" and 1<=v<=4) or (k=="cancel" and v==0) or
                (k=="drop" and (j,v) in valid) or k=="due","change")
    fleet = {f"R{i}" for i in range(1,s["fleet"]+1)}
    active = fleet|set(UNITS)
    recent = {}
    for i,t,w in sorted(s["stops"],key=lambda a:a[1]):
        r = "R"+str(i)
        require(r in fleet,"unit")
        require(t>recent.get(r,-1),"overlap")
        recent[r]=t+w
    expired = set()
    resume = {}
    for fault in sorted(s["failures"],key=lambda a:a["startS"]):
        u,t,w = (fault[k] for k in ("unit","startS","lengthS"))
        require(u in active,"unit")
        require(u not in recent and t>=resume.get(u,-1),"overlap")
        resume[u] = t+w if w>0 else float("inf")
        if w<0 or u.startswith("R") and w>600:
            expired.add(u)
    require(all(any(u.startswith(p) for u in active-expired) for p in "RUA"),"fleet")
    require(not s["heavy"] or not expired.intersection({"K8","A3","U2"}),"heavy")
    return s


def decode(text):
    try:
        data = json.loads(text,object_pairs_hook=unique_object)
    except (ValueError,TypeError) as ex:
        raise ValueError("format") from ex
    return validate(data)


def blank(source,seed):
    return dict(source=source,seed=seed,mode="through",boxes=[4,4,4],sizeMm=[235,345,175,230,120,190],
                gapS=3,fleet=4,supply="fixed",recalls=[],unreadable=[],stops=[],failures=[],closures=[],
                chargePct=100,urgent=[],changes=[],heavy=[],oversize=[],why="")


def interval(u,lo,hi):
    n = hi-lo+1
    rank = int(u*n*(n+1)/2)
    while rank>=n:
        rank-=n
        n-=1
        lo+=1
    return [lo,lo+rank]


def random_case(i):
    """Uniform finite field draws. Conflicts consume the attempt."""
    require(type(i) is int and 1<=i<=60,"attempt")
    u = [0,*uniform(72,2027490000+i)]
    def draw(k,a,b):
        return a+int(u[k]*(b-a+1))
    def sample(k,domain,count):
        available = list(domain)
        return [available.pop(draw(k+j,0,len(available)-1)) for j in range(count)]
    s = blank("random",draw(1,1,2000000000))
    s["mode"] = ("through","stock")[draw(2,0,1)]
    notice = 300 if s["mode"]=="stock" else 0
    orders = draw(3,1,4)
    s["boxes"] = [draw(k,1,8) for k in range(4,4+orders)]
    ids = [[j,b] for j,n in enumerate(s["boxes"],1) for b in range(1,n+1)]
    s["sizeMm"] = sum([interval(u[k],*pair) for k,pair in enumerate(DIM,8)],[])
    s["gapS"] = draw(11,1,9)
    s["fleet"] = draw(12,1,len(grid.HOMES))
    s["supply"] = POLICIES[draw(13,0,2)]
    s["chargePct"] = draw(14,10,100)
    n = len(ids)
    requests = sample(16,ids,draw(15,0,min(4,n)))
    s["recalls"] = [q+[draw(20+j,notice,1140)] for j,q in enumerate(requests)]
    s["unreadable"] = sample(25,ids,draw(24,0,min(2,n)))
    s["heavy"] = sample(28,ids,draw(27,0,min(2,n)))
    s["urgent"] = sample(31,range(1,orders+1),draw(30,0,min(2,orders)))
    r = s["fleet"]
    stops = sample(34,range(1,r+1),draw(33,0,min(2,r)))
    s["stops"] = [[a,draw(36+j,0,1140),draw(38+j,1,3600)] for j,a in enumerate(stops)]
    units = sample(41,[f"R{k}" for k in range(1,r+1)]+list(UNITS),draw(40,0,3))
    s["failures"] = [dict(unit=a,startS=draw(44+j,0,1140),lengthS=draw(47+j,0,3600) or -1)
                     for j,a in enumerate(units)]
    if draw(50,0,1):
        s["closures"] = [[draw(51,1,len(stall_cases.ROADS)),draw(53,0,1140),draw(52,1,3600)]]
    for j in range(draw(54,0,3)):
        order = draw(55+j,1,orders)
        kind = KINDS[draw(61+j,0,3)]
        a,b = dict(cancel=(0,0),due=(0,14400),drop=(1,s["boxes"][order-1]),**{"class":(1,4)})[kind]
        s["changes"].append(dict(order=order,timeS=draw(58+j,notice,1140),kind=kind,value=draw(64+j,a,b)))
    s["oversize"] = [[draw(68+j,0,300),draw(70+j,-1,1140)] for j in range(draw(67,0,2))]
    s["why"] = "Uniform field sample with no repair or redraw."
    return s


def rule_case(i):
    require(type(i) is int and 1<=i<=60,"attempt")
    s = blank("rule",202749600+i)
    pairs = list(combinations(FAMILIES,2))
    a,b = pairs[(i-1)%len(pairs)]
    t = 18+(i-1)%16
    for cur in (a,b):
        if cur=="recall":
            s["recalls"] = [[1,1,t]]
        if cur=="unreadable":
            s["unreadable"] = [[1,2]]
        if cur=="stop":
            s["stops"] = [[2,t,120]]
        if cur=="failure":
            s["failures"] = [dict(unit=("R1","U1","K1","A1","E1")[(i-1)%5],startS=t,lengthS=(599,600,601)[(i-1)%3])]
        if cur=="closure":
            s["closures"] = [[1+(i-1)%len(stall_cases.ROADS),t,300]]
        if cur=="battery":
            s["chargePct"] = 10
        if cur=="urgent":
            s["urgent"] = [1]
        if cur=="change":
            s["changes"] = [dict(order=1,timeS=t,kind="drop",value=3)]
        if cur=="heavy":
            s["heavy"] = [[2,1]]
        if cur=="oversize":
            s["oversize"] = [[t,-1]]
        if cur=="supply":
            s["supply"] = POLICIES[1+(i-1)%2]
    s["why"] = f"Pair {a} and {b} during the first minute."
    return s


def panels():
    out = {}
    require(hashlib.sha256(SCHEMA.read_bytes()).hexdigest()==SCHEMA_SHA,"Schema digest")
    for source in SOURCES:
        path = FOLDER/(source+"_scenarios.json")
        text = path.read_bytes()
        require(hashlib.sha256(text).hexdigest()==HASHES[source],"Changed proposal roster")
        rows = json.loads(text,object_pairs_hook=unique_object)
        require(len(rows)==60 and all(x["source"]==source for x in rows) and file_bytes(rows)==text,"Attempt count")
        if source!="ai":
            gen = random_case if source=="random" else rule_case
            require([gen(i) for i in range(1,61)]==rows,"Changed proposal generator")
        out[source] = rows
    return out


def main():
    for key,rows in panels().items():
        bad = []
        for i,s in enumerate(rows,1):
            try:
                decode(compact(s))
            except ValueError as ex:
                bad.append((i,str(ex)))
        print(key,len(rows),"invalid",bad)


if __name__=="__main__":
    main()
