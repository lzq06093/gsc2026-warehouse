"""Cross-check the v53 design and small synthetic inputs without opening any order file."""
from collections import Counter
from datetime import datetime, timedelta
from hashlib import sha256
import heapq
import json
import re

from freeze_p1 import require
import reference_orders
import reference_stall as progress
import stall_cases as original
import stall_panel
import stress_cases as cases

# Repeat the design independently of the batch runner.
NUMBERS = dict(mixed=100000,tight=30000,blocked=30000,recall=20000,low=10000,opposed=10000,large=2000)
STRATA = dict(mixed=600,tight=300,blocked=300,recall=300,low=245,opposed=250,large=5)
EXAMPLES = (("mixed",1,0),("tight",2,0),("blocked",3,0),("recall",4,0),("low",5,0),("opposed",3,0),
            ("opposed",3,2),("mixed",1,1),("recall",4,3),("mixed",100000,0))


def offset(family):
    return 253000000+200000*list(NUMBERS).index(family)


def check_plan(design):
    require(list(design["counts"].items())==list(NUMBERS.items()) and
            all(n==10*original.BUDGET[k] for k,n in NUMBERS.items()),"Case totals")
    require(design["origins"]=={k:offset(k) for k in NUMBERS} and design["draw"]==150000,
            "Family offsets")
    require(design["schema"]=="stall-extended/1" and design["starts"]==20 and
            design["sample"]==design["steps"]==200 and design["block"]==20,"Timing and walk design")
    require(stall_panel.COUNTS==STRATA and stall_panel.HIGHEST==200,"MATLAB panel design")
    require(design["pilot"]==cases.pilot.TUNING_SHA,"Pilot identity")
    for name,n in NUMBERS.items():
        require(n<150000 and offset(name)>max(original.SEEDS.values())+4100000,"Disjoint base seeds")


def fixture():
    check_plan(cases.design())
    values = []
    for name,i,j in EXAMPLES:
        spec = original.build(name,i,seed=offset(name)+i)
        if j:
            spec = original.mutate(spec,j)
        row = stall_panel.evidence(spec)
        require(not any(row["progress"]["flags"]),"Synthetic fixture progress")
        row.update(step=j)
        values.append(row)
    return cases.encode(dict(schema="stall-extended/1",cases=values))+b"\n"


def check_block(file,key):
    require(file.is_file() and file.resolve()==file,"Missing or redirected trial group")
    body = json.loads(file.read_bytes())
    block = body["data"]
    require(sha256(cases.encode(block)).hexdigest()==body["sha256"],"Group checksum")
    require(block["key"]==key and block["plan"]==cases.digest(cases.design()),"Group identity")
    a,b = (datetime.fromisoformat(block[k]) for k in ["started","ended"])
    require(a<=b and a.utcoffset()==b.utcoffset()==timedelta(hours=9),"JST interval")
    return block["rows"]


def check_trial(row,expected,step):
    require((row["family"],row["index"],row["step"],row["seed"])==
            (expected["family"],expected["index"],step,offset(expected["family"])+expected["index"]),
            "Wrong seed or trial")
    require(cases.digest(expected)==row["input"],"Trial ancestry")
    require(row["problem"]=="","Unresolved outcome")
    require(type(row["score"]) is int and 0<=row["score"]<progress.LIMIT and
            type(row["motion"]) is int and 0<=row["motion"]<progress.LIMIT and
            0<=row["at"]<=original.GRID.CLOCK.limit-row["score"],"Quiet or moving interval")
    counts = row["checked"]
    require(counts["exclusive"]==counts["ticks"]>0 and counts["home"]==progress.reachable()
            and counts["requests"]==len(expected["asks"]),"Premise counts")
    require(set(row["violated"])<={"feed"} and
            bool(row["violated"])==(row["blocked"]["episodes"]>0),"Unresolved premise")
    require(row["events"]>0 and row["jobs"]>=0 and re.fullmatch("[a-f0-9]{64}",row["digest"]),
            "Trace dimensions")


def best_first(rows,limit):
    """Collapse identical inputs and take the first occurrence in the prescribed ranking."""
    seen = {}
    for item in rows:
        record = -item["score"],item["family"],item["index"],item["step"]
        old = seen.get(item["input"])
        if old is not None:
            require(record[:3]==old[:3],"Identical input with conflicting outcome")
        seen[item["input"]] = min(record,old) if old else record
    return heapq.nsmallest(limit,seen.values())


def panel(rows):
    by_key = {(d["family"],d["index"],d["step"]):d for d in rows}
    require(len(by_key)==len(rows)==230000,"Attempt count")
    top = best_first(rows,200)
    require(len(top)==200,"Top panel size")
    result = [by_key[name,i,step] for _,name,i,step in top]
    # The key includes the seed. An unchanged directed proposal cannot displace
    # an identical base when tied, as step zero is sorted first.
    skip = {(name,i) for _,name,i,j in top if j==0}
    for fam,count in STRATA.items():
        permutation = reference_orders.seeded_order(NUMBERS[fam],offset(fam)+150000)
        indexes = [n for n in permutation if (fam,n) not in skip][:count]
        result.extend(by_key[fam,i,0] for i in indexes)
    require(len(set(x["input"] for x in result))==len(result)==2200,"Panel independence")
    require(Counter(x["family"] for x in result[200:])==STRATA,"Panel strata")
    return result


def main():
    from stress_witness import verify_examples
    require(fixture()==cases.FIXTURE.read_bytes(),"Small stress histories")
    print("Verified",verify_examples(),"original and reduced pairs after repair.")
    print("Checked",len(EXAMPLES),"synthetic histories and the expanded design.")
    print("Base",sum(NUMBERS.values()),"directed",7*20*200,"panel",sum(STRATA.values())+200)


if __name__=="__main__":
    main()
