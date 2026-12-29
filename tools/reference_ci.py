"""Independent job partition and receipt-order checks. No host services are involved."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from freeze_p1 import read_json,require
from reference_orders import seeded_order

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT/"tests"/"fixtures"/"ci.json"
EXAMPLES = ((1,1,1,False),(2,1,1,True),(7,3,1,False),(7,3,2,False),(7,3,3,False),
            (8,3,1,True),(8,3,3,True),(21,8,4,True),(51,15,15,True),(257,256,256,True))


def partitions(count,parts,has_verdict):
    require(type(count) is int and 1<=count<=1000000 and type(parts) is int and type(has_verdict) is bool
            and 1<=parts<=min(256,count-int(has_verdict)),"Partition parameters")
    terminal = count if parts>1 and has_verdict else None
    slots = [[] for _ in range(parts)]
    for i in range(1,count+1):
        if i!=terminal:
            slots[(i-1)%parts].append(i)
    return slots,terminal


def names(stage):
    if stage=="S1":
        return "environment memory integerSolver statistics image tests simulink".split()
    if stage=="S2":
        return ["data","recall"]
    if stage in ("S4","S5"):
        return [f"o{i:02d}" for i in range(1,11 if stage=="S4" else 51)]+([] if stage=="S4" else ["tune"])
    if stage=="S6":
        return [f"o{i:03d}" for i in range(1,201)]+["compare"]
    if stage in ("S7","S8"):
        prefix = [f"x{i:02d}" for i in range(1,7)] if stage=="S7" else [f"c{i:02d}" for i in range(1,6)]
        return prefix+[f"r{i:02d}" for i in range(1,21)]+(["gate"] if stage=="S7" else [])
    if stage=="S9":
        return [f"f{i:02d}" for i in range(1,21)]+["gate"]
    if stage=="S10":
        return [f"a{i:02d}_{k}" for i in range(1,11) for k in ("fixed","oneway","twoway")]+[
                f"b{i:02d}" for i in range(1,21)]+["gate"]
    if stage in ("S11","S12","S13"):
        return [f"o{i:03d}" for i in range(1,51)]
    if stage in ("S14","S15","S16"):
        return [f"w{i:03d}" for i in range(1,1+dict(S14=360,S15=280,S16=10)[stage])]
    if stage=="S17":
        return ["s01","s02","s03","s04","g02","g05","g17"]
    if stage=="S18":
        return [f"{kind}{i:02d}" for i in range(1,61) for kind in ("random","rule","ai")]
    raise ValueError("Unregistered verification stage")


def jobs(stage,parts):
    roster = names(stage)
    blocks,terminal = partitions(len(roster),parts,stage in ("S9","S10"))
    return [[roster[i-1] for i in v] for v in blocks],[] if terminal is None else [roster[terminal-1]]


def check_order(roster,groups,final):
    require(groups and len(roster)==len(set(roster)) and all(groups),"Empty or duplicate roster")
    require(final==(["gate"] if len(groups)>1 and roster[-1:]==["gate"] else []),"Verdict dispatch")
    raw = [x for line in groups for x in line]+final
    require(Counter(raw)==Counter(roster),"Incomplete checkpoint union")
    for i,block in enumerate(groups):
        require(all(name==roster[i+j*len(groups)] for j,name in enumerate(block)),"Checkpoint order")


def fixture():
    checks = []
    for n,m,k,flag in EXAMPLES:
        matrix,last = partitions(n,m,flag)
        checks.append(dict(count=n,parts=m,part=k,verdict=flag,indices=matrix[k-1],
                           terminal=[] if last is None else [last]))
    return (json.dumps(checks,separators=(",",":"))+"\n").encode("ascii")


def check_small(folder,files,limit=1000):
    import reference_weak_spots as w
    require(files and len({p.resolve() for p in files})==len(files),"Duplicate comparison paths")
    w.small_check(folder,files,limit)
    stats = Counter()
    for fname in files:
        with fname.open("rb") as f:
            for line in f:
                row = read_json(line)
                i = row["attempt"]
                c = read_json((folder/f"control{i:04d}.json").read_bytes())
                n = len(w.flow.items(c["challenge"]["reference"]["events"]))
                parts = min(n,seeded_order(16,202751000+i)[0])
                use = i%2==0
                expected,terminal = partitions(n+int(use),parts,use)
                proof = row["partition"]
                require(set(proof)=={"parts","count","groups","terminal"} and
                        proof["count"]==n and proof["parts"]==parts,"Schedule identity")
                require(proof["terminal"]==([] if terminal is None else terminal),"Final checkpoint")
                nameset = [f"p{j:05d}" for j in range(1,n+1)]+(["gate"] if use else [])
                blocks = [v if isinstance(v,list) else [v] for v in proof["groups"]]
                require([[nameset[k-1] for k in g] for g in expected]==blocks,"Partition mismatch")
                check_order(nameset,blocks,["gate"] if terminal else [])
                stats.update(warehouses=1,events=n,parts=parts,terminals=int(bool(terminal)))
    print("Verified worker partitions",dict(stats))


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--compare",type=Path)
    cli.add_argument("--logs",type=Path,nargs="+")
    args = cli.parse_args()
    require(FIXTURE.read_bytes()==fixture(),"Partition fixture")
    if args.compare:
        check_small(args.compare,args.logs)
    else:
        print("Ten partition examples including the 256-worker boundary matched.")


if __name__=="__main__":
    main()
