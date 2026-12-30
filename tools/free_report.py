"""Join the v64 tuning-only trial with the immutable original and ample controls."""
import argparse
from collections import Counter
import csv
import io
from pathlib import Path
from statistics import fmean,median

import ample_report as ample
import audit_free
import audit_pilots as audit
from freeze_p1 import read_json,require
import pallet_report as archive
import reference_repair as repair
import repair_stops

TARGET = ample.TARGET.with_name("p5_e4_free_pilot.csv")
PROOF = "8bdb92d9428e44abca1b074ba31c1286333905f42fe2eed55c784c6aeb679e1d"
CLASSES = (*repair.QUESTIONS,"all")
METHODS = (*repair.EXPANDED,"rebuildFree")
COUNT_FIELDS = ("n","r","bound","charged","difference")
STOPS = tuple(k+"_"+field for k in METHODS for field in ("stage","reason"))
EXTRA = ("rebuildFree",*COUNT_FIELDS,*STOPS)
BOUNDS = (-29.306122,-48.571429,-46.448980,-37.240000,-29.,-37.36,-37.952862)
PAIRS = ((32,17,-325.902334,-338.643980),(24,25,-567.910707,-539.227277),
         (32,17,-590.005313,-608.290921),(26,24,-386.874311,-387.750870),
         (24,26,-336.381628,-353.261517),(27,23,-424.380488,-439.814733))


def older(old,new):
    require({k:v for k,v in old.items() if k!="cases"}=={k:v for k,v in new.items() if k!="cases"},
            "Pallet selection or full removal survey changed")
    require(len(audit.seq(old["cases"]))==len(audit.seq(new["cases"])),"Request count changed")


def compatible(old,current):
    require({k:old[k] for k in ("code","deck","ids")}=={k:current[k] for k in ("code","deck","ids")},
            "Changed E4 request")
    for name in repair.ROLES:
        require(current["plans"][name]==old["plans"][name],name+" changed from v62")
    free = current["plans"]["rebuildFree"]
    for role in ("rebuild","rebuildAmple"):
        require(old["plans"][role]["manual"] or not free["manual"],"Lost completed "+role)


def diagnose(rows,order,ids,old,new):
    stop = {}
    for name in ("rebuild","rebuildAmple"):
        plan = old["plans"][name]
        stop[name] = repair_stops.diagnose(rows,order,ids,plan,remote=name=="rebuildAmple")
    for name in ("local","restore"):
        plan = new["plans"][name]
        stop[name] = ("local",new["localReason"]) if plan["manual"] else ("none","none")
    free = new["plans"]["rebuildFree"]
    stop["rebuildFree"] = free["stage"],free["reason"]
    return stop


def summarize(data):
    output = []
    require(len({(a["rank"],a["code"]) for a in data})==len(data)==297,"Missing or repeated E4 case")
    for j,name in enumerate(CLASSES,1):
        group = [v for v in data if v["code"]==j or j==7]
        moves = [v["comparison"]["difference"] for v in group]
        counts = sum(x<0 for x in moves),moves.count(0),sum(x>0 for x in moves)
        duration = {}
        stops = {}
        for k in METHODS:
            reasons = Counter("/".join(v['stop'][k]) for v in group if v["plans"][k]["manual"])
            stops[k] = dict(sorted(reasons.items()))
            times = [v["plans"]["local"]["seconds"]-v["plans"][k]["seconds"] for v in group
                     if not (v["plans"]["local"]["manual"] or v["plans"][k]["manual"])]
            duration[k] = dict(pairs=len(times),handoffs=sum(reasons.values()),mean=fmean(times) if times else None,
                               median=median(times) if times else None)
        item = dict(name=name,n=len(group),counts=counts,mean=fmean(moves),time=duration,stops=stops)
        output.append(item)
        print("pilot",name,len(group),"moves",item["mean"],counts,"local vs free",duration["rebuildFree"],
              "stop reasons",stops)
    return output


def controls(data,views):
    failures = []
    for j,q in enumerate(views):
        n = (49,49,49,50,50,50,297)[j]
        tied = int(j in (4,6))
        if not (q["n"]==n and q["counts"]==(n-tied,tied,0) and abs(q["mean"]-BOUNDS[j])<=1e-6):
            failures.append((q["name"],"movement"))
        if j<6:
            pairs,handoffs,mean,mid = PAIRS[j]
            t = q["time"]["rebuildFree"]
            if not (t["pairs"]==pairs and t["handoffs"]==handoffs and
                    abs(t["mean"]-mean)<=1e-5 and abs(t["median"]-mid)<=1e-5):
                failures.append((q["name"],"time"))
    if failures:
        for v in data:
            if any(a in ("all",CLASSES[v["code"]-1]) for a,_ in failures):
                print("Check rank, type, pallet",v["rank"],v["code"],v["deck"],v["comparison"],
                      v["stop"]["rebuildFree"],v["plans"]["local"]["seconds"],v["plans"]["rebuildFree"]["seconds"])
        raise ValueError("Independent control mismatch "+str(failures))
    require([(v["rank"],v["code"]) for v in data if v["comparison"]["difference"]==0]==[(38,5)],"Tie identity")
    all_rows = views[-1]
    require(not all_rows["stops"]["local"] and all_rows["time"]["rebuildFree"]["handoffs"]==132 and
            all(key.startswith("refill/") for key in all_rows["stops"]["rebuildFree"]),"Free handoff stages")
    require(all_rows["stops"]["rebuildAmple"]=={"unload/pick":140,"refill/place":15,"refill/approach":13},
            "Archived refusal diagnosis")


def render(data,previous,seconds):
    source = csv.DictReader(io.StringIO(previous.decode("ascii")),strict=True)
    fields = list(source.fieldnames[3:])
    fields.extend(k+"_"+t for k in repair.QUESTIONS for t in EXTRA)
    fields.extend(("localFreePairs","rebuildFreeHandoffs"))
    lookup = {(v["rank"],v["code"]):v for v in data}
    entries = []
    for rank,(row,wall) in enumerate(zip(source,seconds,strict=True),1):
        require(int(row["tuningRank"])==rank and row["label"]=="pilot","Original tuning rank")
        line = [wall,*[row[k] for k in source.fieldnames[3:]]]
        pairs = manual = 0
        for code,key in enumerate(repair.QUESTIONS,1):
            observation = lookup.pop((rank,code),None)
            if row[key+"_request"]=="unavailable":
                require(observation is None,"Unexpected request")
                line.extend(["unavailable"]*len(EXTRA))
                continue
            require(observation is not None,"Dropped E4 request")
            free = observation["plans"]["rebuildFree"]
            pairs += int(not (observation["plans"]["local"]["manual"] or free["manual"]))
            manual += free["manual"]
            line.append(archive.cell(free[k] for k in ample.METRICS))
            line.extend(observation["comparison"][field] for field in COUNT_FIELDS)
            line.extend(value for k in METHODS for value in observation["stop"][k])
        entries.append([*line,pairs,manual])
    require(not lookup,"Unserialized request")
    return archive.csv_file(fields,entries)


def verify(folder):
    require(folder==folder.resolve() and folder.is_dir(),"Private reference required")
    items = repair.pallet.tuning()
    require(archive.local.sha(repair.pallet.manifest(items))==repair.pallet.TUNING_SHA,"Tuning only")
    counts = list(map(len,items.values()))
    prior,old_times,meta = archive.archived("S13",counts,ample=True)
    require(meta['bundle']==PROOF and ample.TARGET.resolve()==ample.TARGET and
            ample.rows(prior,old_times,repair.EXPANDED)==ample.TARGET.read_bytes(),"Prior E4 evidence changed")
    current,times,info = archive.archived("S13",counts,free=True)
    require(ample.rows(current,old_times,repair.ROLES)==ample.rows(prior,old_times,repair.ROLES),
            "Earlier three strategies differ")
    records = []
    errors = []
    for rank,(earlier,full) in enumerate(zip(prior,current,strict=True),1):
        file = folder/f"r{rank:02d}.json"
        require(file.resolve()==file and file.is_file(),"Missing tuning witness")
        witness = read_json(file.read_bytes())
        rec = witness["record"]
        require(set(witness)=={"label","record","checks"} and witness["label"]=="pilot" and rec["rank"]==rank
                and set(witness["checks"])=={str(t["code"]) for t in rec["cases"]},"Witness labels or controls")
        audit.repairs(earlier,items[rank],dict(record=rec,checks={},removals=[]),ample=True)
        older(earlier,full)
        for old,new in zip(audit.seq(earlier["cases"]),audit.seq(full["cases"]),strict=True):
            code,d = old["code"],old["deck"]
            try:
                compatible(old,new)
                deck = rec["decks"][d-1]
                rows = repair.values(items[rank],deck)
                ids = audit.seq(old["ids"])
                audit_free.header(new,len(rows))
                audit_free.replay(rows,ids,new["plans"]["rebuildFree"],witness["checks"][str(code)])
                stop = diagnose(rows,[i for i,_,_ in deck],ids,old,new)
                plans = dict(old["plans"],rebuildFree=new["plans"]["rebuildFree"])
                records.append(dict(rank=rank,code=code,deck=d,stop=stop,plans=plans,comparison=new["comparison"]))
            except (ValueError,KeyError,IndexError,AssertionError) as err:
                errors.append((rank,code,d,str(err)))
    require(not errors,"E4 mismatch by rank, class, deck and field "+str(errors))
    views = summarize(records)
    controls(records,views)
    print("pilot E4",info["stamp"],"checkpoints",len(current),"independent free trials",len(records),
          "old plans identical",3*len(records))
    return render(records,ample.TARGET.read_bytes(),times)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write",type=Path)
    mode.add_argument("--compare",type=Path)
    args = parser.parse_args()
    body = verify((args.compare or args.write).absolute())
    require(TARGET.resolve()==TARGET and 0<len(body)<=131072,"Unsafe output")
    if args.write:
        with TARGET.open("xb") as f:
            require(f.write(body)==len(body),"Incomplete pilot table")
    require(TARGET.is_file() and TARGET.read_bytes()==body,"Changed free pilot report")
    print(TARGET.name,archive.local.sha(body))


if __name__=="__main__":
    main()
