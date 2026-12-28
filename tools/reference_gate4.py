"""Independent gate-four trials. Evaluation inputs require an explicit frozen stage."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import math
from pathlib import Path
import time

import gate4_cases as gen
from freeze_p1 import require

flow = gen.flow
ROOT = flow.local.ROOT
FIXTURE = flow.FIXTURE.with_name("gate4.json")
SERIES = "gate"
ACTIVE = "repeat"
RELEASE = "v45"


def encode(value):
    return json.dumps(value,separators=(",",":"),allow_nan=False)


def small(group):
    source = {}
    for rank in range(1,51):
        v = iter(gen.rng(50,202745000+100*group+rank))
        n = 3+next(v)%3
        source[rank] = tuple((226+next(v),150+next(v),120+next(v),2+next(v)%4) for _ in range(n))
    return source


def trial(args):
    name,series,source,path = args
    started = time.perf_counter()
    data = gen.compute(name,series,source)
    content = encode(data)
    with (path/(name+".json")).open("x",encoding="ascii",newline="\n") as f:
        f.write(content+"\n")
    return name,len(data["events"]),len(data["jobs"]),len(data["calls"]),round(time.perf_counter()-started,3)


def export(source,series,dest,workers=8):
    require(1<=workers<=12 and not dest.exists() and dest.resolve()==dest,"Fresh local reference directory required")
    dest.mkdir(parents=True)
    with ProcessPoolExecutor(workers) as pool:
        jobs = {}
        for name in gen.NAMES:
            ranks = gen.identity(name,series)[2]
            inputs = {k:source[k] for k in ranks}
            jobs[pool.submit(trial,(name,series,inputs,dest))] = name
        errors = []
        for job in as_completed(jobs):
            try:
                name,events,trips,calls,sec = job.result()
                print(series,name,events,trips,calls,sec,flush=True)
            except Exception as exc:
                errors.append(jobs[job])
                print("ERROR",jobs[job],type(exc).__name__,str(exc)[:240],flush=True)
        require(not errors,"Failed reference cases "+str(errors))


def small_trial(number,series="rehearsal"):
    group,slot = divmod(number-1,len(gen.NAMES))
    name = gen.NAMES[slot]
    source = small(group+1)
    ranks = gen.identity(name,series)[2]
    if series=="practice" and name[:3] in {"a01","a02","b04","b06","b07","b09","b11","b15","b18"}:
        # Exercise every screening class. Keep the draw and job script intact.
        cases = ((915,330,330,4),(250,200,175,350),(280,209,157,74))
        n = 1+group%3
        source[ranks[0]] = cases[:n]+source[ranks[0]][n:]
    r = gen.compute(name,series,source)
    return dict(number=number,name=name,ranks=ranks,boxes=[source[i] for i in ranks],reference=r)


def batch(dest,series="rehearsal"):
    from functools import partial
    require(series in gen.TUNING,"Synthetic trials only")
    with dest.open("x",encoding="ascii",newline="\n") as file, ProcessPoolExecutor(8) as pool:
        for row in pool.map(partial(small_trial,series=series),range(1,1001),chunksize=2):
            print(encode(row),file=file)
            if row["number"]%100==0:
                print("Generated",row["number"],flush=True)


CONTROL_GROUPS = ((1,2,3,19),(32,35,45,48,49,500))


def fixture(part=0):
    rows = [small_trial(i) for i in CONTROL_GROUPS[part]]
    return (encode(dict(schema="gate4/1",cases=rows))+"\n").encode("ascii")


def transfer_fixture():
    rows = [small_trial(i,"practice") for i in (1,36,45,48,136)]
    return (encode(dict(schema="gate4/transfer",cases=rows))+"\n").encode("ascii")


def braking_fixture():
    return (encode(small_trial(545,"practice"))+"\n").encode("ascii")


def comparison(data,control):
    import gate4_audit as audit
    row = data["row"]
    d = audit.check(row,control)
    facts,edit_only = audit.evidence(d)
    require(all(facts),f"Case {data['number']} failed checks {facts}")
    require(row["equal"] and (not row["name"].startswith("a") or
            len(row["repeat"])==2 and row["repeat"][0]==row["repeat"][1]),"Repeat mismatch")
    return dict(events=len(d["events"]),jobs=len(d["jobs"]),calls=len(d["calls"]),
                requests=len(d["requests"]),late=sum(q["stage"] in ("loaded","shipped") for q in d["requests"]),
                reductions=int(not edit_only),diverted=len(audit.seq(d.get("side",{}).get("sentAsItem",[]))))


def compare(reference,outputs):
    from collections import Counter
    import gate4_audit as audit
    real = reference.is_dir()
    total = 50 if real else 1000
    sources = ([json.loads((reference/(name+".json")).read_bytes()) for name in gen.NAMES] if real else
               [r["reference"] for r in map(json.loads,reference.read_bytes().splitlines())])
    require(len(sources)==total,"Sample count")
    observed = {}
    gates = {}
    stats = Counter()
    timing = []
    for file in outputs:
        with file.open("rb") as stream:
            for obj in map(json.loads,stream):
                k = obj["number"]
                require(1<=k<=total and k not in observed and "error" not in obj,"Missing or duplicate result")
                require(obj["row"]["name"]==gen.NAMES[(k-1)%50],"Wrong trial")
                stats.update(comparison(obj,sources[k-1]))
                observed[k] = obj["row"]
                if "group" in obj:
                    gates[k] = obj["group"]
                timing.append(obj["seconds"])
    require(sorted(observed)==list(range(1,total+1)),"Incomplete evidence")
    for first in range(1,total+1,50):
        result = audit.verdict([observed[n] for n in range(first,first+50)])
        require(result["qualified"],"Failed comparison "+str(result["failed"]))
        if not real:
            require(gates.get(first+49)==result,"Aggregate verdict mismatch in group "+str(first))
    print("Rehearsal" if real else "Synthetic",len(observed),dict(stats),"maxJobSeconds",max(timing))


def baseline(reference,outputs):
    """Bind both disabled and heavy-enabled independent regressions to v35 and v36."""
    import heavy_report as heavy
    from hashlib import sha256
    prior = json.loads((ROOT/"results"/"p3_heavy.json").read_bytes())
    old = {row["case"]:row for row in prior["rows"]}
    controls = heavy.base()
    matches = {}
    for folder in outputs:
        for path in sorted(folder.glob("f??-*.json")):
            tag,mode = path.stem.split("-")
            require(tag in old and mode in ("off","on") and path.name not in matches,"Repeated gate-three input")
            raw = json.loads(path.read_bytes())
            target = json.loads((reference/path.name).read_bytes())
            original = controls[int(tag[1:])-1]
            check = heavy.summarize(raw,target,tag,mode=="on")
            require(raw["plan"]["ranks"]==original["ranks"] and flow.matrix(raw["choices"])==heavy.fixed(original),
                    "Regression demand changed")
            require(all(check["checks"]) and check==old[tag][mode],"Prior heavy report changed "+path.name)
            if mode=="off":
                require(all(check[k+"Hash"]==original[k+"sSha256"] for k in ("event","job","deck","track")),
                        "Prior flow changed")
            matches[path.name] = [check[k+"Hash"] for k in ("event","job","deck","track")]
    require(len(matches)==40,"Expected 20 pairs")
    signature = sha256(encode(dict(sorted(matches.items()))).encode("ascii")).hexdigest()
    result = dict(cases=20,disabled=80,heavy=80,digest=signature)
    require(result==prior_certificate(),"Gate-three comparison certificate")
    return result


def prior_certificate():
    import heavy_report as heavy
    from hashlib import sha256
    baseline = heavy.base()
    records = json.loads((ROOT/"results"/"p3_heavy.json").read_bytes())["rows"]
    items = {}
    for a in records:
        tag = a["case"]
        if not tag.startswith("f"):
            continue
        original = baseline[int(tag[1:])-1]
        for mode in ("on","off"):
            hashes = [a[mode][k+"Hash"] for k in ("event","job","deck","track")]
            require(all(a[mode]["checks"]),"Expected clean historical record")
            if mode=="off":
                require(hashes==[original[k+"sSha256"] for k in ("event","job","deck","track")],"Unmatched history")
            items[tag+"-"+mode+".json"] = hashes
    require(len(items)==40,"Expected 40 fixed histories")
    return dict(cases=20,disabled=80,heavy=80,
                digest=sha256(encode(dict(sorted(items.items()))).encode("ascii")).hexdigest())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--rehearse",type=Path)
    mode.add_argument("--batch",type=Path)
    mode.add_argument("--practice",type=Path)
    mode.add_argument("--practice-batch",type=Path)
    mode.add_argument("--compare",nargs="+",type=Path)
    mode.add_argument("--baseline",nargs="+",type=Path)
    mode.add_argument("--bundle",type=Path)
    args = cli.parse_args()
    if args.rehearse or args.practice:
        raw = ROOT/"data"/"raw"/flow.local.DATA_NAME
        purpose = "practice" if args.practice else "rehearsal"
        export(gen.dataset(raw,purpose),purpose,(args.rehearse or args.practice).absolute())
        require(flow.local.file_digest(raw)==flow.local.DATA_SHA256,"Tuning integrity")
    elif args.batch or args.practice_batch:
        batch(args.batch or args.practice_batch,"practice" if args.practice_batch else "rehearsal")
    elif args.compare:
        compare(args.compare[0],args.compare[1:])
    elif args.baseline:
        dest,reference,*paths = args.baseline
        answer = baseline(reference,paths)
        with dest.open("x",encoding="ascii",newline="\n") as f:
            print(encode(answer),file=f)
        print(answer)
    elif args.bundle:
        import exception_report
        exception_report.rebuild(args.bundle)
    else:
        require(fixture()==FIXTURE.read_bytes() and fixture(1)==FIXTURE.with_name("gate4_b.json").read_bytes(),
                "Gate-four synthetic controls")
        require(transfer_fixture()==FIXTURE.with_name("gate4_transfer.json").read_bytes(),"Aisle transfers")
        require(braking_fixture()==FIXTURE.with_name("gate4_brake.json").read_bytes(),"Interrupted transfer")
        print("Gate-four synthetic reference matched.")


if __name__=="__main__":
    main()
