"""Replay both authenticated E4 archives and write a separate four-policy pilot file."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path

import audit_pilots as audit
import pallet_report as earlier
import reference_repair as repair
from freeze_p1 import read_json, require

pallet = repair.pallet
ORIGINAL = pallet.ROOT/"results"/"p5_e4_pilot.csv"
TARGET = ORIGINAL.with_name("p5_e4_ample_pilot.csv")
OLD_HASH = "0e6d0a4f3b4581506a1bdb2cc7b22bda4db5a01ddb6f7db05a31aadc712f903b"
METRICS = ("moves", "seconds", "added", "manual", "minMarginMm", "restoreFailed")


def compare_original(old, new):
    """Check all three original traces, durations, stability, samples and surveys."""
    for result, updated in zip(old, new, strict=True):
        require({k:v for k,v in updated.items() if k!="cases"}==
                {k:v for k,v in result.items() if k!="cases"}, "Original survey or pallet selection changed")
        for initial, full in zip(audit.seq(result["cases"]), audit.seq(updated["cases"]), strict=True):
            require(set(full["plans"])==set(repair.EXPANDED), "Four strategies required")
            restored = dict(full,plans={k:full["plans"][k] for k in repair.ROLES})
            require(restored==initial, "Original E4 request or trajectory changed")


def rows(results,timing,roles):
    header = ["configColumn","pallets","ineligibleDecks","removals","differences","detail"]
    header.extend(name+"_"+role for name in repair.QUESTIONS for role in ("request",*roles))
    if roles==repair.EXPANDED:
        header.extend(["available","localAmplePairs","localRebuildPairs","ampleRebuildPairs",
                       *(k+"Handoffs" for k in roles)])
    entries = []
    for r, wall in zip(results,timing,strict=True):
        different = [row for row in r["survey"] if row[4]!=row[5]]
        line = [wall,r["column"],r["pallets"],r["skipped"],len(r["survey"]),r["disagree"],
                "|".join(earlier.cell(x) for x in different)]
        cases = {q["code"]:q for q in audit.seq(r["cases"])}
        for index in range(1,len(repair.QUESTIONS)+1):
            if index not in cases:
                line.extend(["unavailable"]*(1+len(roles)))
                continue
            case = cases[index]
            line.append(earlier.cell([case["deck"],*audit.seq(case["ids"])]))
            for role in roles:
                line.append(earlier.cell(case["plans"][role][k] for k in METRICS))
        if roles==repair.EXPANDED:
            plans = [q["plans"] for q in cases.values()]
            line.append(len(plans))
            for first,second in (("local","rebuildAmple"),("local","rebuild"),("rebuildAmple","rebuild")):
                line.append(sum(not (q[first]["manual"] or q[second]["manual"]) for q in plans))
            line.extend(sum(q[k]["manual"] for q in plans) for k in roles)
        entries.append(line)
    return earlier.csv_file(header,entries)


def comparisons(results):
    counts = Counter()
    exceptions = []
    for rank,r in enumerate(results,1):
        for case in audit.seq(r["cases"]):
            plans = case["plans"]
            first, second = plans["rebuildAmple"],plans["rebuild"]
            counts["available"] += 1
            for key in repair.EXPANDED:
                counts[key+"Manual"] += plans[key]["manual"]
                counts[key+"Moves"] += plans[key]["moves"]
            if not (first["manual"] or second["manual"]):
                counts["both"] += 1
                if first["moves"]>second["moves"]:
                    exceptions.append(dict(rank=rank,code=case["code"],deck=case["deck"],
                                           rebuild=second["moves"],rebuildAmple=first["moves"]))
    return counts,exceptions


def verify(folder):
    require(folder==folder.resolve() and folder.is_dir(),"Expected a private reference folder")
    require(ORIGINAL.resolve()==ORIGINAL and pallet.local.file_digest(ORIGINAL)==OLD_HASH,
            "Original E4 pilot digest")
    items = pallet.tuning()
    require(pallet.local.sha(pallet.manifest(items))==pallet.TUNING_SHA, "Only authenticated tuning orders")
    counts = list(map(len,items.values()))
    prior, prior_times, _ = earlier.archived("S13",counts)
    current, measured, metadata = earlier.archived("S13",counts,ample=True)
    compare_original(prior,current)
    require(rows(current,prior_times,repair.ROLES)==ORIGINAL.read_bytes(), "Original pilot CSV differs")
    records, selected = [], []
    digests = sha256()
    for rank,boxes in items.items():
        path = folder/f"r{rank:02d}.json"
        require(path.resolve()==path and path.is_file(),"Missing independent reference")
        data = path.read_bytes()
        digests.update(len(data).to_bytes(8,"big")+data)
        witness = read_json(data)
        record = witness["record"]
        require(witness["label"]=="pilot" and record["rank"]==rank and not witness["removals"], "Witness rank")
        require(set(witness["checks"])<={str(x["code"]) for x in record["cases"]}, "Unused E4 control")
        records.append(record)
        selected.extend((rank,int(code)) for code in witness["checks"])
        audit.repairs(current[rank-1],boxes,witness,ample=True)
    expected, _ = repair.schedule(records)
    require(len(expected)==100 and sorted(expected)==sorted(selected), "Incomplete E4 controls")
    selection = folder/"selection.json"
    require(selection.resolve()==selection and selection.read_bytes()==pallet.encoded(
            dict(label="pilot",seed=20274681,trials=expected)), "E4 selection changed")
    detail, longer = comparisons(current)
    print("pilot E4",metadata["stamp"],"checkpoints",len(current),"independent",len(selected),
          "SHA-256",digests.hexdigest())
    print("pilot",dict(detail),"additional moves on complete pairs",longer)
    return rows(current,measured,repair.EXPANDED)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--compare",type=Path)
    mode.add_argument("--write",type=Path)
    args = cli.parse_args()
    result = verify((args.compare or args.write).absolute())
    require(len(result)<=131072 and TARGET.resolve()==TARGET, "Unsafe pilot output")
    if args.write:
        with TARGET.open("xb") as f:
            require(f.write(result)==len(result), "Incomplete pilot output")
    require(TARGET.read_bytes()==result, "Ample pilot CSV changed")
    print(TARGET.name,sha256(result).hexdigest())


if __name__=="__main__":
    main()
