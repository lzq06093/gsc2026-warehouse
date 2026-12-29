"""Fixed-supply pilot controls. No-argument mode reads only the synthetic example."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from freeze_p1 import require
import reference_flow_experiments as ref

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT/"tests"/"fixtures"/"capacity.json"
RACK = ref.grid.RACK
TIMES = (30, 36, RACK, 48, 54, 60)
SETTINGS = tuple(product(range(3,len(ref.grid.HOMES)+1),range(2,ref.grid.FEED_COUNT+1),TIMES))
SIZES = {"synthetic":1000, "tuning":10*len(SETTINGS)}
FIELDS = ("endS","shipS","sealS","lateS","waitS","emptyS","busyS","rackOps","rackBusyS",
          "peakRackS","jobs","events","pallets","held","shipped")


def local_path(path):
    out = ROOT/"out"
    p = Path(path).absolute()
    require(p.resolve()==p and out.resolve()==out and out in p.parents,"Local output path required")
    return p


def tuning(path):
    p = local_path(path)
    require(p.is_file() and p.name=="pilot_tuning.json","Tuning input name")
    raw = p.read_bytes()
    require(sha256(raw).hexdigest()==ref.pallet.TUNING_SHA,"Tuning digest")
    batch = json.loads(raw)
    require(batch["label"]=="pilot" and batch["group"]=="tuning" and
            [o["rank"] for o in batch["orders"]]==list(range(1,51)),"Tuning group")
    return {o["rank"]:tuple(tuple(b[:4]) for b in o["boxes"]) for o in batch["orders"]}


def design(group,index):
    require(group in SIZES and type(index) is int and 1<=index<=SIZES[group],"Case identity")
    if group=="tuning":
        g,i = divmod(index-1,len(SETTINGS))
        v = ref.recipe("S16",g+1)
        v[3],v[5],seconds = SETTINGS[i]
    else:
        v = ref.recipe("S16",1)
        v[9] = 2027570000+index
        draws = ref.draw(512,v[9])
        v[3] = 3+draws[0]%(len(ref.grid.HOMES)-2)
        v[5] = 2+draws[1]%(ref.grid.FEED_COUNT-1)
        seconds = TIMES[draws[2]%len(TIMES)]
        v[6] = int(index%2==0)
    return dict(label="pilot",group=group,index=index,control=v,rackS=seconds)


def synthetic(index):
    seq = iter(ref.draw(512,design("synthetic",index)["control"][9]+30))
    source = {}
    for j in range(1,6):
        n = 1+next(seq)%3
        source[j] = tuple((500+next(seq)%101,340+next(seq)%61,100+next(seq)%121,2+next(seq)%6)
                          for _ in range(n))
    return source


def identity(spec,input_sha):
    label = "|".join(str(spec[key]) for key in ("label","group","index","rackS"))
    return sha256((label+"|"+input_sha).encode("ascii")).hexdigest()


def run(group,index,source):
    spec = design(group,index)
    v = spec["control"]
    item,plan,swaps,asks = ref.build_input(source,v)
    require(not swaps and not asks and item["supply"]=="fixed","Only the fixed control")
    item["pilotRackS"] = spec["rackS"]
    ranks = plan["ranks"]
    key = ref.gate.stamp(item,plan,ranks,[ref.gate.pipe(*v)])
    reply = dict(spec=spec,caseSha=identity(spec,key),status="ok")
    fault = ref.gate.fault
    try:
        result = ref.flow.build(source,v[0],"rehearsal",prepared=(item,plan),fixed=[],shuffle=ranks,
                                zone=fault.cart.ranking.heavy.Zone,priority=fault.edit.policies(item["orders"]))
    except ValueError as exc:
        if str(exc)!="rap:WarehouseStalled":
            raise
        return dict(reply,status="stalled")
    result.update(status="ok",inputSha=key)
    reply["trace"] = result
    return reply


def summary(row):
    d = row["trace"]
    require(row["status"]=="ok" and not d["calls"],"Expected ordinary run")
    r = d["report"]
    stats = ref.gate.flow.items(r["rackArms"])
    import supply_report
    usage = supply_report.metrics(dict(d,report=dict(r,priority=dict(admissions=r["heavyZone"]["admissions"]))))
    counts = [x["busyS"] for x in stats]
    orders = r["orders"]
    return [r["endS"],max(o["shippedS"] or 0 for o in orders),max(o["closedS"] or 0 for o in orders),
            sum(o["lateS"] or 0 for o in orders),usage["waitS"],usage["emptyS"],sum(r["busyS"]),
            sum(counts)//row["spec"]["rackS"],sum(counts),max(counts),len(d["jobs"]),len(d["events"]),
            sum(o["pallets"] for o in orders),sum(o["held"] for o in orders),sum(o["shipped"] for o in orders)]


def example():
    cases = []
    for i in (1,2,17,1000):
        x = run("synthetic",i,synthetic(i))
        cases.append(dict(spec=x["spec"],caseSha=x["caseSha"],metrics=summary(x)))
    return ref.pallet.encoded(dict(label="pilot",fields=FIELDS,cases=cases,
        boundaries=[design("tuning",i) for i in [1,6,7,147,150,151,1500]]))


def save_batch(task):
    folder,group,indices,source = task
    start = perf_counter()
    failures = []
    for i in indices:
        try:
            row = run(group,i,synthetic(i) if group=="synthetic" else source)
            b = ref.pallet.encoded(row)
            p = folder/f"{i:04d}.json"
            with p.open("xb") as h:
                h.write(b)
        except Exception as exc:
            failures.append([i,type(exc).__name__,str(exc)[:200]])
    return indices[0],indices[-1],round(perf_counter()-start,3),failures


def export(dest,group,manifest,workers):
    require(1<=workers<=8 and group in SIZES,"Worker limit or group")
    folder = local_path(dest)
    require((group=="tuning")==bool(manifest),"Manifest for tuning only")
    data = tuning(manifest) if manifest else {}
    folder.mkdir(parents=True,exist_ok=False)
    size = 25 if group=="synthetic" else 15
    jobs = []
    for i in range(1,SIZES[group]+1,size):
        g = design(group,i)["control"][0]
        subset = {k:data[k] for k in range(g*5-4,g*5+1)} if data else {}
        jobs.append((folder,group,range(i,i+size),subset))
    problems = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for lo,hi,elapsed,faults in pool.map(save_batch,jobs):
            print("pilot",group,lo,hi,elapsed,len(faults),flush=True)
            problems.extend(faults)
    require(not problems,"Control errors "+str(problems[:5]))
    print("pilot independent references",group,SIZES[group])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--export",type=Path)
    cli.add_argument("--group",choices=SIZES,default="synthetic")
    cli.add_argument("--manifest",type=Path)
    cli.add_argument("--workers",type=int,default=6)
    args = cli.parse_args()
    if args.export:
        export(args.export,args.group,args.manifest,args.workers)
    else:
        require(not args.manifest and args.group=="synthetic","No private data in fixture mode")
        require(FIXTURE.read_bytes()==example(),"Capacity examples changed")
        print("pilot capacity design",len(SETTINGS),"settings in ten groups. Synthetic controls agree.")


if __name__=="__main__":
    main()
