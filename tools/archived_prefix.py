"""Opt-in, read-only recovery of development ranks for historical comparisons."""
import ast
from io import BytesIO
import json
import os
import re
from zipfile import ZipFile

from freeze_p1 import members, read_json, require
import reference_orders as orders
import run_local as local

OPTION = "WAREHOUSE_ARCHIVE_PREFIX"
SPLIT = "aaa03108df2d06ff406b387a54e579a34d1c62acbbcaa1713d946b1a72832c01"
PREFLIGHT = "33d01c3f8dfcde211397a597a149021a28f638cb5add99942193426bf218a2d5"


def enabled():
    mode = os.environ.get(OPTION,"0")
    require(mode in ("0","1"),"Unknown archive prefix mode")
    return mode=="1"


def checked(path,digest):
    require(path.is_file() and path.resolve()==path,"Missing or redirected replay input")
    payload = path.read_bytes()
    require(local.sha(payload)==digest,"Replay input checksum mismatch")
    return payload


def contract(source):
    """Match the population preflight including its size, moments and eligibility checks."""
    values = {"DATA_BYTES","DATA_SHA256","IDS_SHA256","REQUIRED_COUNTS","BOX_COUNT_MOMENTS"}
    functions = {"preflight","tuning_reference","check_box_counts"}
    chosen = [ast.dump(t) for t in ast.parse(source).body
              if (isinstance(t,ast.FunctionDef) and t.name in functions) or
              (isinstance(t,ast.Assign) and isinstance(t.targets[0],ast.Name) and t.targets[0].id in values)]
    require(len(chosen)==len(values)+len(functions),"Incomplete archived preflight")
    return chosen


def receipt(version,stage,digest):
    """Bind prior checks to the immutable input and the exact validation logic."""
    root = local.ROOT
    payload = checked(root/"dist"/f"T2_{version}_{stage}_local_results.zip",digest)
    with ZipFile(BytesIO(payload)) as outer:
        names = members(outer)
        record, = [n for n in names if n.startswith("run-") and n.endswith(".json")]
        r = read_json(outer.read(record))
        require(r["stage"]==stage and r["codeVersion"]==version and r["local_dev_check"] is True and
                r["computeVersion"]==local.load_manifest()["stages"][stage]["computeVersion"] and
                r[stage.lower()+"_complete"] is True and r["matlab_exit"]==0 and r["reasons"]==[] and
                r["timed_out"] is False and r["inputSha256Before"]==r["inputSha256After"]==local.DATA_SHA256,
                "Unverified original population check")
        code = checked(root/"dist"/f"p1_code_{version}.zip",r["codeZipSha256"])
        with ZipFile(BytesIO(code)) as z:
            require(z.read("tools/reference_orders.py")==local.read_member("tools/reference_orders.py"),
                    "Eligibility implementation changed")
            if stage=="S7":
                require(contract(z.read("tools/run_local.py"))==contract(local.read_member("tools/run_local.py")),
                        "Historical population validation changed")
                return
        with ZipFile(BytesIO(outer.read(r["result_zip"]))) as inner:
            return inner.read("summary.json")


def field(raw,key):
    """Read a single field of the pinned S2 summary, without loading other groups."""
    require(key in local.REQUIRED_COUNTS or key in ("uniqueIds","gate1Ids"),"Unknown split field")
    found = list(re.finditer(b'"'+key.encode("ascii")+rb'"\s*:\s*',raw))
    require(len(found)==1,"Ambiguous split field")
    pos = found[0].end()
    end = raw.index(b"]",pos)+1 if raw[pos:pos+1]==b"[" else raw.index(b",",pos)
    return json.loads(raw[pos:end])


def gate_keys():
    # The successful v29 check also required the two rounded population moments.
    receipt("v29","S7",PREFLIGHT)
    split = receipt("v09","S2",SPLIT)
    require(all(local._number_equals(field(split,k),v) for k,v in local.REQUIRED_COUNTS.items()),
            "Archived population counts differ")
    ids = field(split,"uniqueIds")
    require(len(ids)==local.REQUIRED_COUNTS["uniqueCount"] and orders.ids_digest(ids)==local.IDS_SHA256,
            "Archived eligibility digest")
    permutation = orders.seeded_order(len(ids),orders.SEED)
    keys = [ids[i-1] for i in permutation[50:250]]
    require(keys==field(split,"gate1Ids") and len(keys)==len(set(keys))==200 and
            all(isinstance(k,str) and re.fullmatch("[0-9]{8}",k) for k in keys),"Historical gate ranks differ")
    return keys


def object_at(raw,key):
    """Locate an approved eight-digit key. Send only its object bytes to JSON."""
    require(isinstance(key,str) and re.fullmatch("[0-9]{8}",key),"Invalid gate key")
    hits = list(re.finditer(b'"'+key.encode("ascii")+rb'"\s*:\s*(?=\{)',raw))
    require(len(hits)==1,"Expected one historical order")
    start = hits[0].end()
    depth = 0
    quoted = False
    for token in re.compile(rb'\\.|[{}"]').finditer(raw,start):
        ch = token[0]
        if ch==b'"':
            quoted = not quoted
        elif not quoted and ch==b'{':
            depth += 1
        elif not quoted and ch==b'}':
            depth -= 1
            if depth==0:
                return read_json(raw[start:token.end()])
    raise ValueError("Unterminated historical order")


def selected(path,series):
    limits = {"gate1":(0,200),"gate":(0,60),"repeat":(60,120),"gate4":(120,200)}
    require(enabled() and series in limits,"Expected a historical gate replay")
    require(path==local.ROOT/"data"/"raw"/local.DATA_NAME and path.stat().st_size==local.DATA_BYTES,
            "Historical input path or size")
    start,stop = limits[series]
    keys = gate_keys()[start:stop]
    raw = checked(path,local.DATA_SHA256)
    records = {k:object_at(raw,k) for k in keys}
    counts,eligible = orders.select(records,orders.Rules())
    require(counts["unique"]==stop-start and eligible==sorted(keys),"Invalid historical gate records")
    print(f"Archived prefix verified. Only Gate 1 ranks {start+1} through {stop} decoded.")
    return records


def expected(path,stage,write):
    if not enabled():
        return local.preflight(path,stage)
    require(not write and stage in ("S6","S7"),"Prefix mode only supports read-only gate comparisons")
    records = selected(path,"gate1")
    if stage=="S7":
        return {"orders":[r["item_sequence"] for r in records.values()]}
    rows = []
    for rank,(key,r) in enumerate(records.items(),51):
        n = len(r["item_sequence"])
        _,flags = orders.recall(n,.03,100000+rank)
        rows.append(dict(orderId=key,boxCount=n,highRiskCount=sum(flags),
                         highRiskSequenceSum=sum(i for i,x in enumerate(flags,1) if x)))
    return {"orders":rows}
