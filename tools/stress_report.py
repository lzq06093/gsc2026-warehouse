"""Audit every expanded search block and replay the selected histories without scheduling."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import chain
import json

from freeze_p1 import require
import audit_stall
import reference_stress as audit
import stall_cases
import stall_report as historical
import stress_cases as s
import stress_witness as repairs

BEFORE_SHA = "a4a087f77b9b4b2bcbe4d03e43ae34a89ba12c1f5584f72c4222463639fcc6e3"


def family_records(root,name):
    base = []
    keys = []
    for first in range(1,audit.NUMBERS[name]+1,200):
        last = first+199
        path = root/"base"/f"{name}-{first:06}-{last:06}.json"
        keys.append(path)
        rows = audit.check_block(path,[name,first,last])
        require(len(rows)==200,"Incomplete base group")
        for i,r in enumerate(rows,first):
            audit.check_trial(r,s.make(name,i),0)
            base.append(r)
    starts = sorted(base,key=lambda row:(-row["score"],row["index"]))[:20]
    proposals = []
    ancestry = {}
    peaks = []
    for r in starts:
        i = r["index"]
        source = s.make(name,i)
        kept = []
        score = r["score"]
        for first in range(1,201,20):
            end = first+19
            path = root/"walk"/f"{name}-{i:06}-{first:03}-{end:03}.json"
            keys.append(path)
            rows = audit.check_block(path,[name,i,first,end,score,kept])
            require(len(rows)==20,"Incomplete changes")
            for step,item in enumerate(rows,first):
                candidate = stall_cases.mutate(source,step)
                audit.check_trial(item,candidate,step)
                proposals.append(item)
                if score<item["score"]:
                    score = item["score"]
                    source = candidate
                    kept.append(step)
        peaks.append([i,r["score"],score,kept])
        ancestry[name,i] = kept
    counts = dict(family=name,offset=audit.offset(name),pilot=name=="large",base=historical.stats(base),
                  directed=historical.stats(proposals),changes=peaks,accepted=sum(len(c[3]) for c in peaks))
    return counts,keys,base,proposals,ancestry


def check_input(observed,selection,kept,n):
    name,i,step = selection["family"],selection["index"],selection["step"]
    spec = s.make(name,i)
    for j in kept.get((name,i),[]):
        if j<step:
            spec = stall_cases.mutate(spec,j)
    if step:
        spec = stall_cases.mutate(spec,step)
    require(s.digest(spec)==selection["input"],"Ancestry mismatch")
    if name=="large":
        spec["inputArrival"] = [box[-1] for row in spec["orders"] for box in row["boxes"]]
        for row in spec["orders"]:
            row["boxes"] = []
    require(observed["number"]==n and observed["step"]==step and
            all(observed[k]==v for k,v in spec.items()),"Materialized input changed")
    x = observed["reference"]
    p = observed["progress"]
    require(s.digest([x[k] for k in ["events","jobs","tracks","decks"]])==selection["digest"]
            and (len(x["events"]),len(x["jobs"]))==(selection["events"],selection["jobs"]),"Selected trace")
    require((p["quietS"],p["startS"],p["movingS"])==
            (selection["score"],selection["at"],selection["motion"]),"Progress mismatch")


def replay(root,panel,kept):
    totals = Counter()
    peak = None
    identity = []
    with (root/"selected.jsonl").open("rb") as data,(root/"observed.jsonl").open("rb") as readings:
        for n,(wanted,raw,obs) in enumerate(zip(panel,data,readings,strict=True),1):
            case = json.loads(raw)
            actual = json.loads(obs)
            require(actual["number"]==n and set(actual)=={"number","data"},"MATLAB identity or error")
            check_input(case,wanted,kept,n)
            totals.update(audit_stall.compare(actual["data"],case))
            key = [case["family"],case["index"],case["step"]]
            identity.append([*key,wanted["input"],wanted["score"]])
            if n==1:
                peak = dict(key=key,progress=case["progress"])
    return dict(size=len(panel),top=200,controls=audit.STRATA,totals=dict(totals),peak=peak,sha256=s.digest(identity))


def compare_before(before,after):
    """Only pre-existing failed attempts may have a changed receipt."""
    fields = ("family","index","seed","step","input")
    require(all(before[k]==after[k] for k in fields),"New search input differs")
    if not before["problem"]:
        require(s.encode(before)==s.encode(after),"Previously complete trial changed")
        return 0
    require(before["family"]=="mixed" and before["index"] in repairs.IDS and before["step"]==0,
            "Unregistered pre-change problem")
    control = repairs.witnesses()[before["index"]]
    require(all(before[k]==v for k,v in control["before"].items()) and not after["problem"],
            "Unverified repair")
    recovered = control["original"]["reference"]
    require(after["digest"]==s.digest([recovered[k] for k in ("events","jobs","tracks","decks")]),
            "Changed repaired history")
    return 1


def baseline(repeat):
    """Reconcile the complete pre-change census with the identical seed list on the repaired code."""
    start = s.OUTPUT.parent
    sources = [start/"v53-search"/"base",start/"v53-failures"/"pre-fix"]
    observed = [p.name for q in sources for p in q.glob("*.json")]
    require(len(observed)==len(set(observed))==1010,"Original inventory")
    checked = 0
    failed = []
    fingerprint = sha256()
    for name,n in audit.NUMBERS.items():
        for first in range(1,n+1,200):
            end = first+199
            key = [name,first,end]
            filename = f"{name}-{first:06}-{end:06}.json"
            original, = [q/filename for q in sources if (q/filename).is_file()]
            rows = audit.check_block(original,key)
            fresh = audit.check_block(repeat/"base"/filename,key)
            require(len(rows)==len(fresh)==200,"Comparison size")
            for j,(old,new) in enumerate(zip(rows,fresh,strict=True),first):
                require((old["family"],old["index"],old["step"])==(name,j,0),"Original identity")
                fingerprint.update(s.encode(old)+b"\n")
                if compare_before(old,new):
                    failed.append(j)
                checked += 1
    require(fingerprint.hexdigest()==BEFORE_SHA and checked==202000 and tuple(failed)==repairs.IDS,
            "Baseline replacement")
    return dict(sha256=BEFORE_SHA,count=checked,unchanged=checked-len(failed),limits=[j for j in failed if j!=24559],
                emptyReturn=[24559],deletionAttempts=sum(c["tried"] for c in repairs.witnesses().values()),
                finalNeighbors=sum(c["deletions"] for c in repairs.witnesses().values()))


def verify(root):
    audit.check_plan(s.design())
    require(root.resolve()==root,"Private evidence path")
    earlier = baseline(root)
    attempts,groups,paths,kept = [],[],set(),{}
    for name in audit.NUMBERS:
        entry,files,base,steps,updated = family_records(root,name)
        paths.update(files)
        groups.append(entry)
        kept.update(updated)
        attempts.extend(chain(base,steps))
        print(name,len(base),len(steps),"verified",flush=True)
    files = {p for sub in ["base","walk"] for p in (root/sub).glob("*.json")}
    require(len(paths)==2410 and files==paths,"Unexpected or omitted block")
    selected = audit.panel(attempts)
    control = replay(root,selected,kept)
    return dict(schema=s.SCHEMA,design=s.design(),before=earlier,families=groups,panel=control,unique=len({r["input"] for r in attempts}),
                thresholdS=audit.progress.LIMIT,limitS=stall_cases.GRID.CLOCK.limit,
                unresolved=["No proof of general progress for contending robots.",
                            "A needed head need not have immediate access to a feed slot."])


def render(data):
    p = data["panel"]
    gap = p["peak"]["progress"]
    key = p["peak"]["key"]
    lines = [
        "# Expanded warehouse progress search","",
        "This is a local stress test. The large family is a pilot on five-order groups drawn only from the "
        "fixed 50 tuning orders. All other inputs are synthetic. No final evaluation orders were used.","",
        "## Before the two corrections","",
        "The search found four horizon failures (mixed 9070, 16246, 22777, 99652) and one empty return route "
        "(mixed 24559). The first four interrupted an outbound placement with a pending request. The fifth "
        "stopped Python at second 140. MATLAB retried 131 times through 270, including the escalation. "
        "This was an observed prefix. No MATLAB horizon result is claimed for the fifth case.","",
        "The five reductions took 132 deletion attempts. None of the 64 remaining single deletions retained "
        "the associated failure. The full and reduced histories now complete in both programs. See the "
        "[interruption and terminal-approach analysis](../docs/progress_argument.md).","",
        "## After the corrections","",
        f"All {data['before']['count']} base input hashes matched the first census. The complete receipts "
        f"for the {data['before']['unchanged']} previously clean trials matched byte for byte.","",
        "The seven base counts are ten times the original counts. The first 200 cases per family are timing "
        "samples within those totals. Changes start from each family's twenty longest active gaps. Only a "
        "strict increase replaces the parent. An attempted change may reproduce an earlier case. "
        f"The 230000 attempts included {data['unique']} distinct input records when seed and case index are retained.","",
        "Gaps, motion and waits are in model seconds. The percentiles use nearest ranks. A delayed run had at "
        "least one head lacking simultaneous access to its own slot or a vacancy. This can occur without a stall.","",
        "| Family | Offset | Set | Attempts | Stalls | Median | P95 | Longest gap | Longest motion | Delayed | Longest wait |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for family in data["families"]:
        for tag in ("base","directed"):
            part = family[tag]
            values = [family["family"],family["offset"],tag]
            values.extend(part[k] for k in ["n","stalls","medianS","p95S","maxS","motionS","delayed","maxDelayS"])
            lines.append("| "+" | ".join(map(str,values))+" |")
    lines += ["",f"The longest active gap lasted {gap['quietS']} s from {gap['startS']} through the boundary "
              f"at {gap['endS']} in {key[0]} {key[1]}, step {key[2]}. Step zero denotes a base case.",
              "",f"MATLAB matched all {p['size']} selected histories including the 200 highest distinct inputs. "
              f"The independent replay checked {p['totals']['events']} events and {p['totals']['jobs']} jobs. "
              "The [data](p4_stall_extended.json) retain all histograms, accepted changes and the peak snapshot.",
              "","No further stall was detected within the repaired search. There is no general progress proof. The original "
              "[counterexample and correction](p4_stall.md) remain on record. Read the "
              "[progress argument](../docs/progress_argument.md) before interpreting the gaps."]
    return [s.encode(data)+b"\n",("\n".join(lines)+"\n").encode("ascii")]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--compare",action="store_true")
    mode.add_argument("--write",action="store_true")
    args = cli.parse_args()
    result = verify(s.OUTPUT)
    outputs = [s.search.ROOT/"results"/("p4_stall_extended."+x) for x in ["json","md"]]
    payload = render(result)
    require(all(p.resolve()==p and len(b)<=131072 for p,b in zip(outputs,payload,strict=True)),"Report output")
    if args.write:
        require(not any(p.exists() for p in outputs),"Existing expanded report")
    for path,blob in zip(outputs,payload,strict=True):
        if args.write:
            with path.open("xb") as dest:
                dest.write(blob)
        require(path.read_bytes()==blob,"Changed expanded report "+path.name)
    print("Pre-change census",result["before"])
    print("Verified",result["panel"]["size"],result["panel"]["totals"],"distinct inputs",result["unique"])
    print("Peak",result["panel"]["peak"]["key"],result["panel"]["peak"]["progress"]["quietS"])
    for item in result["families"]:
        print(item["family"],"base",item["base"]["n"],"directed",item["directed"]["n"],
              "stalls",item["base"]["stalls"]+item["directed"]["stalls"],"accepted",item["accepted"])


if __name__=="__main__":
    main()
