"""Read only sealed tuning or E7 order windows from the authenticated source."""
import json
import re

from freeze_p1 import require
import reference_orders as orders
import reference_pallet as pallet
import run_local as local

INDEX = local.ROOT/"ci"/"selection.json"
DIGEST = "f4bc14b746ab8fb884350fcea9bb46828145f3380d606484984978d57db21ace"


def inventory():
    require(INDEX.is_file() and INDEX.resolve()==INDEX,"Missing reviewed windows")
    buf = INDEX.read_bytes()
    require(local.sha(buf)==DIGEST,"Changed input windows")
    q = json.loads(buf)
    h = q["history"]
    spans = sorted(q["tuning"]+h["spans"])
    require(q["schema"]=="reviewed-windows/1" and q["file"]==local.DATA_SHA256 and
            len(q["tuning"])==50 and len(h["spans"])==len(h["ranks"])==15 and
            all(0<=a<b<=local.DATA_BYTES for a,b in spans) and
            all(b<c for (_,b),(c,_) in zip(spans,spans[1:])),"Input window coverage")
    return q


def selected(raw,group):
    require(len(raw)==local.DATA_BYTES and local.sha(raw)==local.DATA_SHA256,"Unverified source bytes")
    require(group in ("tuning","history"),"Unknown reviewed group")
    q = inventory()
    tune = group=="tuning"
    spans = q["tuning"] if tune else q["history"]["spans"]
    ranks = range(1,51) if tune else q["history"]["ranks"]
    expected = pallet.frozen()["orderIdsSha256"] if tune else q["history"]["keysDigest"]
    entries = [raw[a:b] for a,b in spans]
    keys,starts = [],[]
    for blob in entries:
        head = re.match(rb'"([0-9]{8})"\s*:\s*(?=\{)',blob)
        require(head and blob.endswith(b"}"),"Order window boundary")
        keys.append(head[1].decode("ascii"))
        starts.append(head.end())
    require(len(set(keys))==len(spans) and orders.ids_digest(keys)==expected,"Unexpected ordered keys")
    result = {}
    for rank,blob,at in zip(ranks,entries,starts,strict=True):
        boxes = json.loads(blob[at:])["item_sequence"]
        groups = {}
        rows = []
        for i in range(1,len(boxes)+1):
            obj = boxes[str(i)]
            dims = orders.dimensions(obj)
            require(obj["sequence"]==i and all(int(x)==x for x in dims),"Unexpected carton sequence")
            rows.append([*map(int,dims),obj["weight/kg"],groups.setdefault(obj["article"],len(groups)+1)])
        result[rank] = rows
    return result


def tuning(raw):
    payload = pallet.manifest(selected(raw,"tuning"))
    require(local.sha(payload)==pallet.TUNING_SHA,"Changed tuning projection")
    return payload
