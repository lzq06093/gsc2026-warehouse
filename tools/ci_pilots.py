"""Compare current E2 and E4 decisions with the published pilot rows, never with copied clock values."""
from collections import Counter
import csv
from decimal import Decimal,InvalidOperation
import re

import audit_all_rules as all_rules
import audit_free
import audit_pilots as audit
import compare_platforms as cross
from freeze_p1 import require
import free_report as free
import reference_all_rules as rules
import reference_repair as repair
import repair_stops as stops
import run_local as local

ROOT = local.ROOT
CAPS = rules.prior.CAPS
METHODS = (*rules.pallet.LABELS,*rules.prior.NAMES,*rules.NAMES)
CLOCKS = ("M1R","M1RB","M1RB2")
METRICS = ("moves","seconds","added","manual","minMarginMm","restoreFailed")
AMPLIFIED = ("code","deck","ids","metrics","stage","reason")


def table(stem):
    f = ROOT/"results"/("p5_"+stem+"_pilot.csv")
    require(f.is_file() and f.resolve()==f,"Missing pilot comparison table")
    with f.open("r",encoding="ascii",newline="") as stream:
        reader = csv.DictReader(stream,strict=True)
        rows = list(reader)
        keys = reader.fieldnames
    require(keys and len(keys)==len(set(keys)) and len(rows)==50 and
            all(row["label"]=="pilot" and row["tuningRank"]==str(k) and None not in row and
                None not in row.values() for k,row in enumerate(rows,1)),"Pilot identity or rank sequence")
    return rows


class Row:
    """Consume each column once. An extra, reordered numeric component or absent cell is a failure."""
    def __init__(self,saved,stage,rank):
        self.data = dict(saved)
        self.stage = stage
        self.where = f"{stage} tuning rank {rank} "
        self.text("label","pilot")
        self.numbers("tuningRank",[rank])
        self.clock("computeSeconds")

    def take(self,key):
        require(key in self.data,self.where+key+" missing")
        return self.data.pop(key)

    def text(self,key,value):
        require(self.take(key)==value,self.where+key+" label")

    def clock(self,key):
        require(cross.valid_time(float(self.take(key))),self.where+key+" invalid wall time")

    def equal(self,tag,recorded,actual,unit):
        require(cross.finite(actual),tag+" nonnumeric")
        try:
            expected = Decimal(recorded)
        except InvalidOperation as ex:
            raise ValueError(tag+" invalid CSV value") from ex
        require(expected.is_finite(),tag+" nonfinite CSV value")
        if not unit:
            require(type(actual) is int and expected==actual,tag+" discrete decision")
            return
        metric = ("plans",unit) if unit=="seconds" else (unit,)
        tol = cross.tolerance(self.stage,metric,())
        require(tol>0 and abs(float(expected)-actual)<=tol,tag+" exceeds "+str(tol))

    def numbers(self,key,actual,units=()):
        self.vector(key,self.take(key),actual,units)

    def vector(self,key,source,actual,units):
        tokens = source.split("/")
        require(len(tokens)==len(actual),self.where+key+" width")
        for i,(v,w) in enumerate(zip(tokens,actual,strict=True)):
            self.equal(self.where+key+f"[{i+1}]",v,w,units[i] if i<len(units) else None)

    def groups(self,key,rows,units):
        src = self.take(key)
        tokens = src.split("|") if src else []
        require(len(rows)==len(tokens),self.where+key+" group count")
        for i,(v,w) in enumerate(zip(tokens,rows,strict=True),1):
            self.vector(key+f" row {i}",v,w,units)

    def close(self):
        require(not self.data,self.where+"unconsumed fields "+str(sorted(self.data)))


def e2(rank,result,source):
    """Address raw winners by frozen column. Compare all nine methods at each cap and rate."""
    for part in result["pools"]:
        pct = part["rate"]
        row = Row(source[pct][rank-1],"S12",rank)
        row.numbers("baseFill",[result["density"]],("density",))
        row.numbers("group",[result["stratum"]])
        front = [x[1:] for x in result["front"] if x[0]==pct]
        row.groups("frontier",front,(None,None,"erc",None))
        choices = [x[1:] for x in result["selection"] if x[0]==pct]
        choices += part["choices"]["picks"]+part["additional"]["picks"]
        for k,method,col,*selected in choices:
            fills = [f[3] for f in result["fill"] if f[:2]==[pct,col]]
            require(len(fills)==selected[0],"Incomplete choice fill")
            row.numbers(METHODS[method-1]+"_"+CAPS[k-1],[col,*selected,*fills],
                        [None,None,"erc",None,None,None,None,None]+["density"]*len(fills))
        for k in CLOCKS:
            row.clock(k+"Seconds")
        for idx,item in zip(("first","second","third"),part["timing"],strict=True):
            row.text(idx+"Timed",METHODS[item[1]-1])
        row.close()


def common(a,b):
    """The current source replays the ample option in addition to the normal flexible run."""
    for k in ("column","pallets","skipped","disagree"):
        require(a[k]==b[k],"Different ample layout "+k)
    require(len(a["survey"])==len(b["survey"]),"Ample survey coverage")
    for left,right in zip(a["survey"],b["survey"],strict=True):
        require(left[:6]==right[:6] and abs(left[6]-right[6])<=cross.tolerance("S13",("maxMeanError",),()),
                "Different ample survey")
    for left,right in zip(audit.seq(a["cases"]),audit.seq(b["cases"]),strict=True):
        require(all(left[k]==right[k] for k in ("code","deck","ids")),"Different ample request")
        for policy in repair.ROLES:
            first,second=left["plans"][policy],right["plans"][policy]
            for k in METRICS:
                cross.inspect_value(first[k],second[k],"S13","Common "+policy+" "+k,Counter(),("plans",policy,k))


def companion(rank,boxes,primary,additional,inventory):
    """Only verified measured counts, durations and stops cross the worker boundary."""
    common(primary,additional)
    audit.repairs(additional,boxes,dict(record=inventory,checks={},removals=[]),ample=True)
    support=[]
    for q in audit.seq(additional["cases"]):
        deck=inventory["decks"][q["deck"]-1]
        rows=repair.values(boxes,deck)
        ids=audit.seq(q["ids"])
        policy=q["plans"]["rebuildAmple"]
        stage,reason=stops.diagnose(rows,[i for i,_,_ in deck],ids,policy,remote=True)
        support.append(dict(code=q["code"],deck=q["deck"],ids=ids,metrics=[policy[k] for k in METRICS],
                            stage=stage,reason=reason))
    return dict(rank=rank,cases=support)


def check_request(q,deck,boxes,item):
    ids=audit.seq(q["ids"])
    require(set(item)==set(AMPLIFIED) and [item[k] for k in ("code","deck","ids")]==[q["code"],q["deck"],ids]
            and len(item["metrics"])==len(METRICS),"Ample support identity")
    rows=repair.values(boxes,deck)
    audit_free.header(q,len(rows))
    plans=q["plans"]
    audit_free.replay(rows,ids,plans["rebuildFree"])
    for role in audit_free.ROLES:
        audit.timing(audit.table(plans[role]["trace"],8),audit.table(plans[role]["segments"],4))
    audit.repair_case(dict(q,plans={k:plans[k] for k in repair.ROLES}),rows)
    rebuilt=stops.diagnose(rows,[i for i,_,_ in deck],ids,plans["rebuild"],remote=False)
    c=plans["rebuildFree"]
    reasons={"rebuild":rebuilt,"rebuildAmple":(item["stage"],item["reason"]),
             "rebuildFree":(c["stage"],c["reason"])}
    for k in ("local","restore"):
        reasons[k]=("local",q["localReason"]) if plans[k]["manual"] else ("none","none")
    measurements={name:[obs[k] for k in METRICS] for name,obs in plans.items()}
    measurements["rebuildAmple"]=item["metrics"]
    return measurements,reasons


def e4(rank,boxes,rec,inventory,ample,saved):
    row=Row(saved,"S13",rank)
    survey=audit.survey(rec)
    decks=inventory["decks"]
    for field,number in (("configColumn",rec["column"]),("pallets",rec["pallets"]),
                         ("ineligibleDecks",rec["skipped"]),("removals",len(survey)),("differences",rec["disagree"])):
        row.numbers(field,[number])
    row.groups("detail",[x for x in survey if x[4]!=x[5]],(None,)*6+("maxMeanError",))
    require((rec["column"],rec["pallets"],rec["skipped"])==(inventory["column"],len(decks),inventory["skipped"])
            and len(survey)==len(boxes) and [tuple(v[:3]) for v in survey]==
            [(j,k,x[0]) for j,deck in enumerate(decks,1) for k,x in enumerate(deck,1)],"Initial E4 deck")
    cases=audit.seq(rec["cases"])
    require([dict(code=x["code"],deck=x["deck"],ids=audit.seq(x["ids"])) for x in cases]==inventory["cases"],
            row.where+"request selection")
    require(set(ample)=={"rank","cases"} and ample["rank"]==rank and len(ample["cases"])==len(cases),
            row.where+"ample request count")
    by_code={q["code"]:(q,other) for q,other in zip(cases,ample["cases"],strict=True)}
    flags=[]
    for code,category in enumerate(repair.QUESTIONS,1):
        key=category+"_"
        if code not in by_code:
            for k in ("request",*repair.EXPANDED,*free.EXTRA):
                row.text(key+k,"unavailable")
            continue
        q,other=by_code[code]
        row.numbers(key+"request",[q["deck"],*audit.seq(q["ids"])])
        metrics,reasons=check_request(q,decks[q["deck"]-1],boxes,other)
        flags.append({k:v[3] for k,v in metrics.items()})
        for k in free.METHODS:
            row.numbers(key+k,metrics[k],(None,"seconds",None,None,"minMarginMm",None))
            row.text(key+k+"_stage",reasons[k][0])
            row.text(key+k+"_reason",reasons[k][1])
        for k in free.COUNT_FIELDS:
            row.numbers(key+k,[q["comparison"][k]])
    row.numbers("available",[len(cases)])
    for first,second,label in (("local","rebuildAmple","localAmplePairs"),("local","rebuild","localRebuildPairs"),
                               ("rebuildAmple","rebuild","ampleRebuildPairs"),("local","rebuildFree","localFreePairs")):
        row.numbers(label,[sum(not (x[first] or x[second]) for x in flags)])
    for k in free.METHODS:
        row.numbers(k+"Handoffs",[sum(x[k] for x in flags)])
    row.close()
    return len(cases)


def verify(cfg,summary,code):
    require(cfg["key"] in ("s12-current","s13-current"),"Expected current E2 or E4")
    contents=(code/"out"/"pilot_tuning.json").read_bytes()
    require(local.sha(contents)==rules.pallet.TUNING_SHA,"Tuning-only pilot source")
    orders=cross.read_json(contents)["orders"]
    require(len(orders)==50 and all(o["rank"]==i for i,o in enumerate(orders,1)),"50 tuning orders")
    is_e2=cfg["key"]=="s12-current"
    saved={k:table(f"e2_all_{k:02d}") for k in rules.prior.RATES} if is_e2 else table("e4_free")
    selected=cfg["selected"]
    require([p["name"] for p in summary["probes"]]==selected,"Current pilot roster")
    extra=code/"out"/"ci-ample"
    if not is_e2:
        require(extra.is_dir() and extra.resolve()==extra and
                {p.name for p in extra.iterdir()}=={k+".json" for k in selected},"Ample worker coverage")
    support=[]
    count=0
    for p in summary["probes"]:
        key=p["name"]
        i=int(key[1:])
        d=p["details"]
        require(1<=i<=50 and key==f"o{i:03d}" and d["group"]=="tuning" and d["label"]=="pilot" and
                d["rank"]==i and d["experiment"]==("E2" if is_e2 else "E4"),"Current pilot identity")
        rec=d["result"]
        boxes=tuple(map(tuple,orders[i-1]["boxes"]))
        if is_e2:
            all_rules.measured(rec,i,len(boxes))
            e2(i,rec,saved)
            count+=len(rec["selection"])+sum(len(x["choices"]["picks"])+len(x["additional"]["picks"]) for x in rec["pools"])
        else:
            item=extra/(key+".json")
            require(item.is_file() and item.resolve()==item,"Unsafe ample evidence")
            inv=repair.inventory((i,boxes))
            sample=cross.read_json(item.read_bytes())
            if cfg["part"]:
                sample=companion(i,boxes,rec,sample,inv)
                support.append(sample)
            count+=e4(i,boxes,rec,inv,sample,saved[i-1])
    return dict(verifiedRows=len(selected),observations=count,**({"ample":support} if support else {}))
