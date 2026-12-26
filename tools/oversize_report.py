"""Compare two thousand synthetic aisle histories and preserve an illustrative report."""
import argparse
from pathlib import Path

import reference_oversize as ref
from freeze_p1 import require, read_json
from package_t1 import ROOT

DEST = ROOT/"results"/"p3_oversize.md"


def review(file):
    observed = {}
    with file.open("rb") as source:
        for line in source:
            row = read_json(line)
            i = row["index"]
            require(type(i) is int and i not in observed and 1 <= i <= 2010, "Invalid synthetic run ID")
            observed[i] = row
    require(len(observed) == 2010, "Expected 2010 groups")
    examples = []
    totals = dict(items=0, events=0, legs=0, diverted=0, braking=0, returned=0, sent=0, rejected=0, late=0)
    for i,row in sorted(observed.items()):
        trial = i>2000
        items = ref.generated(i-2000 if trial else i, trial)
        expected = ref.simulate(items)
        for key in ("endS", "busyS", "log", "items"):
            actual = row[key]
            if key == "items" and len(items) == 1 and actual and type(actual[0]) is int:
                actual = [actual]
            require(actual == expected[key], f"Mismatch in group {i}: {key}")
        legs = row["legs"]
        if len(expected["legs"]) == 1 and not isinstance(legs[0], list):
            legs = [legs]
        require(len(legs) == len(expected["legs"]) and all(
            len(a) == len(b) and all(abs(x-y) <= 1e-7 for x,y in zip(a,b))
            for a,b in zip(legs,expected["legs"])), f"Mismatch in group {i}: vehicle")
        require(row["issues"] == [], f"Audit rejected group {i}")
        if trial:
            examples.append((items, expected))
        else:
            totals["items"] += len(items)
            totals["events"] += len(expected["log"])
            totals["legs"] += len(legs)
            for key,code in (("diverted",ref.REDIRECT), ("braking",ref.BRAKE), ("late",ref.LATE)):
                totals[key] += sum(x[1]==code for x in expected["log"])
            for key,code in (("returned",ref.RETURNS), ("sent",ref.SENT), ("rejected",ref.HUMAN)):
                totals[key] += sum(x[0]==code for x in expected["items"])
    require(totals["items"] == totals["returned"]+totals["sent"]+totals["rejected"], "Stock discrepancy")
    print("Matched 2000 synthetic histories and 10 synthetic report groups.", totals)
    return examples


def report(groups):
    text = ["# Dedicated aisle | Synthetic pilot", "",
            "All 300 items are synthetic. These times describe an illustrative model, with one independent cart. "
            "They do not measure a physical installation. Busy time includes handling, braking and empty travel.",
            "A manual count includes rejected goods and late recall requests. Late requests do not stop the truck.",
            "", "| Group | End (s) | Cart busy (s) | Utilization | Shipped | Returned | Rejected | Late | Manual |",
            "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k, (_,run) in enumerate(groups,1):
        busy, end = run["busyS"], run["endS"]
        counts = [sum(s[0]==code for s in run["items"]) for code in (ref.SENT, ref.RETURNS, ref.HUMAN)]
        late = sum(e[1]==ref.LATE for e in run["log"])
        manual = sum(s[5] for s in run["items"])
        text.append(f"| {k} | {end} | {busy} | {busy/end:.2%} | {counts[0]} | {counts[1]} | {counts[2]} | "
                    f"{late} | {manual} |")
    text.extend(["", "## Per-item results in seconds", "",
                 "Exit is truck departure, return deposit, or manual rejection. A rejected item exits immediately.",
                 "", "| Group | Item | Arrival | Wait outside | Exit | Elapsed | Destination | Manual |",
                 "|---:|---|---:|---:|---:|---:|---|---|"])
    for k, (items,run) in enumerate(groups,1):
        for item,s in zip(items,run["items"], strict=True):
            label = {ref.SENT: "shipped", ref.RETURNS: "returned", ref.HUMAN: "rejected"}[s[0]]
            arrival = item["arrivalS"]
            text.append(f"| {k} | {item['itemId']} | {arrival} | {s[2]} | {s[4]} | {s[4]-arrival} | "
                        f"{label} | {'yes' if s[5] else 'no'} |")
    return ("\n".join(text)+"\n").encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--write", type=Path)
    actions.add_argument("--compare", type=Path)
    args = parser.parse_args()
    result = report(review(args.write or args.compare))
    require(len(result)<=131072 and DEST.resolve()==DEST, "Bad result size or path")
    if args.write:
        with DEST.open("xb") as f:
            f.write(result)
        print("Synthetic report written")
    else:
        require(result == DEST.read_bytes(), "Report changed")
        print("Synthetic report identical")


if __name__ == "__main__":
    main()
