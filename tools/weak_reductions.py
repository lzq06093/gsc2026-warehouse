"""Reproduce v44 deletions on the sealed E6 population and verify each minimized receipt."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path

import reference_weak_spots as ref
import reference_scenarios as sc
from freeze_p1 import read_json,require

FIXTURE = ref.FIXTURE.with_name("e6_minimized.json")


def reduced_row(s,index,path):
    """Use the original v44 deletion enumerator in Python, including rank retention."""
    row = ref.translate(s,index)
    for j in path:
        children = list(ref.reduce_stall.candidates(row))
        require(type(j) is int and 1<=j<=len(children),"Reduction index")
        row = children[j-1]
    return row


def exposure(row,s):
    """Rebuild the exception indicators from the explicit remaining physical input."""
    fleet = row["orders"]
    heavy = [[i,j] for i,o in enumerate(fleet,1) for j,b in enumerate(o["boxes"],1) if b[3]==20]
    urgent = [i for i,o in enumerate(fleet,1) if o["class"]=="urgent"]
    roads = [[sc.stall_cases.ROADS.index(tuple(x["cells"][0]))+1,x["startS"],x["lengthS"]]
             for x in row["closures"]]
    return dict(s,boxes=[len(o["boxes"]) for o in fleet],recalls=row["asks"],heavy=heavy,
                unreadable=row["labels"],changes=row["edits"],urgent=urgent,stops=row["stops"],
                closures=roads,failures=row["outages"],oversize=[[x["arrivalS"],x["recallS"]]
                for x in row["side"]])


def reduced_evidence(s,item):
    indices = ref.flow.items(item["path"])
    row = reduced_row(s,int(item["name"][-2:]),indices)
    ex = exposure(row,s)
    physical = [b for o in row["orders"] for b in o["boxes"]]
    require(ref.flow.matrix(item["physical"])==physical and ref.flow.items(item["boxes"])==ex["boxes"] and
            ref.flow.items(item["ranks"])==row["ranks"],"Deletion changed surviving rows")
    require(item["last"]==len(list(ref.reduce_stall.candidates(row))) and
            item["attempts"]==sum(indices)+item["last"],"No deletion fixed point receipt")
    return row,ex


def reduced_check(s,item,control):
    _,script = reduced_evidence(s,item)
    observation = dict(valid=True,rejection="",outcome=item["result"])
    counts = Counter()
    ref.compare_record(script,observation,control,counts)
    return counts


def reduced_keys(path):
    result = {}
    for name in sorted(path.glob("*.json")):
        require(name.resolve()==name and name.stem in sc.JOBS,"Unexpected reproduction file")
        item = read_json(name.read_bytes())
        require(item["name"]==name.stem and item["key"] not in result,"Repeated reduction")
        result[item["key"]]=item
    return result

def timing(row,s):
    """Independent duration-only search, separate from the complete final checks.

    A matched duration candidate must still have the same incident families and
    location. Any engine error in this auxiliary search is recorded, never a hit.
    """
    pair = [ref.trial(t) for t in (ref.nominal(row),row)]
    if any(t["problem"] for t in pair):
        return dict(issue=[t["problem"] for t in pair],key="")
    b,a = [t["reference"] for t in pair]
    base,end = [max(x["report"]["endS"],x.get("side",{}).get("endS",0)) for x in (b,a)]
    quiet = a["progress"]["quietS"]
    stalled = any(any(x["progress"]["flags"]) for x in (b,a))
    key = ""
    if base>0 and end>=2*base and quiet<1800 and not stalled:
        where = "oversize" if end>a["report"]["endS"] else "warehouse"
        key = "double|"+where+"|"+ref.family(exposure(row,s),end)
    return dict(baseS=base,finishS=end,quietS=quiet,stall=stalled,key=key)


def search(entry):
    proposal,job,key = entry
    row = ref.translate(proposal,int(job[-2:]))
    steps,observations = [],[]
    outcome = timing(row,proposal)
    require(outcome["key"]==key,"Independent source duration "+job)
    while True:
        count = 0
        for i,item in enumerate(ref.reduce_stall.candidates(row),1):
            count+=1
            candidate = timing(item,proposal)
            observations.append(candidate)
            if candidate["key"]==key:
                steps.append(i)
                row,outcome = item,candidate
                break
        else:
            break
    return dict(name=job,key=key,path=steps,last=count,attempts=len(observations),
                boxes=[len(o["boxes"]) for o in row["orders"]],ranks=row["ranks"],
                physical=[b for o in row["orders"] for b in o["boxes"]],
                timing=outcome,observations=observations)


def job_list(paths):
    jobs = []
    inputs = sc.panels()
    for f in paths:
        with f.open("rb") as stream:
            for line in stream:
                record = read_json(line)
                name = record["name"]
                require(name in sc.JOBS and record["level"]==1 and record["key"].startswith("double|"),
                        "Duration observations only")
                jobs.append((inputs[name[:-2]][int(name[-2:])-1],name,record["key"]))
    require(jobs and len({k for _,_,k in jobs})==len(jobs) and len({n for _,n,_ in jobs})==len(jobs),
            "First appearances of distinct groups")
    return jobs


def export(paths,folder):
    require(folder.resolve()==folder and not folder.exists(),"Fresh reduction destination")
    jobs = job_list(paths)
    folder.mkdir(parents=True)
    with ProcessPoolExecutor(6) as pool:
        for x in pool.map(search,jobs):
            with (folder/(x["name"]+".json")).open("x",encoding="ascii",newline="\n") as f:
                print(sc.compact(x),file=f)
            print(x["name"],"attempted",x["attempts"],"last",x["last"],"path",x["path"],
                  "exceptions",sum(bool(r.get("issue")) for r in x["observations"]),flush=True)


def paths_match(s,m,p):
    """Match deletion order, physical survivors and the independent final no-hit pass."""
    require(m["key"]==p["key"] and m["name"]==p["name"],"Cause mismatch")
    x,_ = reduced_evidence(s,m)
    y,_ = reduced_evidence(s,p)
    require(x==y and ref.flow.items(m["path"])==p["path"] and m["last"]==p["last"] and
            m["attempts"]==p["attempts"]==len(p["observations"]),"Different elimination order "+m["name"])
    end = 0
    for jump in p["path"]:
        require(all(a["key"]!=p["key"] for a in p["observations"][end:end+jump-1]),"Skipped a preserving deletion")
        end+=jump
        require(p["observations"][end-1]["key"]==p["key"],"Claimed hit differs")
    require(all(a["key"]!=p["key"] for a in p["observations"][end:]),"Another deletion succeeded")
    g = m["result"]["grade"]
    require(g["key"]==m["key"] and g["level"]==1 and
            all(g[k]==p["timing"][k] for k in ("baseS","finishS","quietS","key")),"Different final timing")


def fixture(m,p):
    fields = ["name","key","path","last","attempts","boxes","ranks"]
    out = {k:ref.flow.items(m[k]) if k in ("path","boxes","ranks") else m[k] for k in fields}
    g = m["result"]["grade"]
    out.update(level=g["level"],baseS=g["baseS"],finishS=g["finishS"],
               searchSha=hashlib.sha256(sc.compact(p).encode("ascii")).hexdigest())
    return out


def witnesses(proofs,dest):
    """Prepare matching independent final logs outside the evidence-only reader."""
    require(dest.resolve()==dest and not dest.exists(),"Fresh witness destination")
    cases = reduced_keys(proofs)
    panel = sc.panels()
    dest.mkdir(parents=True)
    for item in cases.values():
        name = item["name"]
        source = panel[name[:-2]][int(name[-2:])-1]
        row,_ = reduced_evidence(source,item)
        control = dict(valid=True,rejection="",challenge=ref.trial(row),baseline=ref.trial(ref.nominal(row)))
        require(not control["challenge"]["problem"] and not control["baseline"]["problem"],"Witness error "+name)
        with (dest/(name+".json")).open("x",encoding="ascii",newline="\n") as f:
            print(sc.compact(control),file=f)
    print("Independent reduced pairs",len(cases))


def checked(manifest,matlab,python,controls):
    """One reduced witness for the first appearance of every duration signature."""
    panel = sc.panels()
    m,p = reduced_keys(matlab),reduced_keys(python)
    require(set(m)==set(p)==set(manifest),"Reduction coverage")
    require({f.name for f in controls.iterdir()}=={p[k]["name"]+".json" for k in p},"Reduced control inventory")
    total = Counter()
    cases = []
    for key in sorted(manifest,key=lambda x:sc.JOBS.index(manifest[x]["discoveries"][0])):
        job = manifest[key]["discoveries"][0]
        require(job==m[key]["name"] and manifest[key]["level"]==1,"Wrong representative")
        s = panel[job[:-2]][int(job[-2:])-1]
        paths_match(s,m[key],p[key])
        witness = controls/(job+".json")
        require(witness.resolve()==witness,"Reduced control path")
        total.update(reduced_check(s,m[key],read_json(witness.read_bytes())))
        total.update(attempts=m[key]["attempts"],final=m[key]["last"],deletions=len(p[key]["path"]),
                     searchExceptions=sum(bool(x.get("issue")) for x in p[key]["observations"]))
        cases.append(fixture(m[key],p[key]))
    return cases,dict(total)


def encoded(cases):
    return (sc.compact({"cases":cases})+"\n").encode("ascii")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--search",type=Path)
    mode.add_argument("--witnesses",type=Path)
    cli.add_argument("inputs",type=Path,nargs="+")
    args = cli.parse_args()
    if args.search:
        export(args.inputs,args.search.absolute())
    else:
        require(len(args.inputs)==1,"Supply the reduction proof folder")
        witnesses(args.inputs[0].absolute(),args.witnesses.absolute())


if __name__=="__main__":
    main()
