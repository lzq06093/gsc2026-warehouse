"""Recreate only three historical S9 projections inside the E7 job."""
import json

import ci_inputs as inputs
import ci_windows as windows
import ci_workflows as plan
from compare_platforms import read_json,valid_time
from freeze_p1 import require
import reference_execution as timed
import reference_flow_gate as gate
import run_local as local

REPORT = ("orderId","boxes","held","pallets","releaseS","closedS","shippedS","dueS","lateS",
          "state","returned","withHuman","shipped","departures","problems")
CASES = ("g02","g05","g17")


def independent(x):
    """Recover terminal locations and states from independent custody events in these three cases."""
    d = {k:x[k] for k in ("events","jobs","tracks","decks","ids")}
    final = {}
    for event in x["events"]:
        row = event.split("|")
        if row[2] in ("Place","Sort") or (row[2]=="Drop" and row[7]=="RET"):
            require(row[4] not in final,"Repeated terminal event")
            final[row[4]] = row[7]
    require(set(final)==set(x["ids"]),"Incomplete terminal history")
    d["where"] = [final[name] for name in x["ids"]]
    d["states"] = ["Returned" if m=="RET" or m.startswith("Q") else "Shipped" for m in d["where"]]
    r = x["report"]
    d["report"] = dict(endS=r["endS"],orders=[{k:item[k] for k in REPORT} for item in r["orders"]])
    return d


def mismatch(want,got,path):
    if type(want) is type(got):
        if isinstance(want,dict):
            for a,b in zip(want,got):
                if a!=b:
                    return path+"."+a+" (field order)"
                if timed.encoded(want[a])!=timed.encoded(got[b]):
                    return mismatch(want[a],got[b],path+"."+a)
            if len(want)!=len(got):
                tail=want if len(want)>len(got) else got
                return path+"."+list(tail)[min(len(want),len(got))]+" (field count)"
        elif isinstance(want,list):
            for i,(a,b) in enumerate(zip(want,got),1):
                if timed.encoded(a)!=timed.encoded(b):
                    return mismatch(a,b,f"{path}[{i}]")
            if len(want)!=len(got):
                return f"{path}[{min(len(want),len(got))+1}] (length)"
    return path


def compare_projection(key,reference,record):
    """Report the first mismatching field and byte without dumping records or carton IDs."""
    expected = independent(reference)
    want = timed.encoded(expected)
    spec = plan.benchmarks()["history"]["cases"][key]
    for field,digest in windows.inventory()["fields"][key].items():
        require(field in expected and local.sha(timed.encoded(expected[field]))==digest,
                f"{key}.{field}: independent projection differs from its sealed field")
    inputs.validate_bytes(want,spec)
    data = record["data"]
    for name in timed.SOURCE_KEYS:
        require(name in data,key+"."+name+" missing")
    actual = {name:data[name] for name in timed.SOURCE_KEYS}
    require(isinstance(data.get("report"),dict),key+".report missing")
    for name in timed.SOURCE_FIELDS:
        require(name in data["report"],key+".report."+name+" missing")
    actual["report"] = {name:data["report"][name] for name in timed.SOURCE_FIELDS}
    raw = timed.encoded(actual)
    if raw!=want:
        pos = next((i for i,(a,b) in enumerate(zip(want,raw)) if a!=b),min(len(want),len(raw)))
        raise ValueError(f"{mismatch(expected,actual,key)} first different byte {pos+1}, "
                         f"expected {len(want)} bytes, received {len(raw)}")
    require(record["matched"] is True and record["stalled"] is False and record["difference"]=="" and
            record["diagnostic"]=="" and record["index"]==int(key[1:]) and record["series"]=="gate" and
            isinstance(data["conditions"],list) and len(data["conditions"])==6 and
            all(v is True for v in data["conditions"]),key+" unverified S9 record")
    return inputs.validate_bytes(raw,spec)


def prepare(raw,work):
    """Only the v35 solver tree, rank-only cartons and three independent controls are staged."""
    code = inputs.stage_source(inputs.configuration("s9",1),work/"history")
    schedules = windows.selected(raw,"history")
    ranks = {i for k in timed.GATES for i in gate.rank_list(k,gate.SERIES)}
    require(set(schedules)==ranks and tuple(f"g{i:02d}" for i in timed.GATES)==CASES,
            "Changed E7 source roster")
    folder = code/"out"/"flow-reference"
    for i in timed.GATES:
        source = {j:tuple(tuple(box[:4]) for box in schedules[j]) for j in gate.rank_list(i,gate.SERIES)}
        ref = gate.build(source,i,gate.SERIES)
        inputs.fresh(folder/f"f{i:02d}.json",timed.encoded(ref))
    bank = [dict(rank=k,boxes=v) for k,v in schedules.items()]
    inputs.fresh(code/"out"/"selected.json",timed.encoded(bank))


def project(work):
    """Do not admit any projected input until all three v35 runs and digest checks succeed."""
    code = work/"history"/"p1"
    folder = code/"out"/"replay"
    members = {name+".json" for name in CASES}
    require(folder.is_dir() and folder.resolve()==folder and {p.name for p in folder.iterdir()}==members,
            "E7 replay requires exactly three new records")
    output = {}
    for key in CASES:
        src = folder/(key+".json")
        ref = code/"out"/"flow-reference"/("f"+key[1:]+".json")
        require(all(p.is_file() and p.resolve()==p for p in (src,ref)),key+" unsafe E7 path")
        record = read_json(src.read_bytes())
        require(record["status"]=="passed" and record["name"]=="f"+key[1:] and record["diagnostic"]==""
                and valid_time(record["seconds"]),key+" failed v35 probe")
        output[key] = compare_projection(key,read_json(ref.read_bytes()),record["details"])
    dest = work/"p1"/"warehouse-input"
    require(not dest.exists(),"Old E7 projections")
    for key,value in output.items():
        inputs.fresh(dest/(key+".json"),value)
        print("Regenerated",key,len(value),local.sha(value))
