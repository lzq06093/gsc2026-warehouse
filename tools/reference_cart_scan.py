"""Reproducible express intake cases and independent event evidence checks."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import reference_faults as fault

cart = fault.cart
flow = fault.flow
grid = cart.road.grid
FIXTURE = cart.FIXTURE.with_name("cart_scan.json")
SEED = 2027610000
FIRST = "O01-001"
BAD = ["unreadable", "mismatch"]


def run(index, orders, bad, *, stops=(), recalls=(), edits=()):
    return fault.run(index, orders, stops, vehicle=True, labels=bad, recalls=recalls, edits=edits)


def controls():
    rush = cart.order(1, "urgent", [10, 20, 30])
    tiny = cart.order(1, "urgent", [10])
    next_up = cart.order(2, "urgent", [12], due=7200)
    large = cart.order(1, "urgent", list(range(10, 81, 10)), dims=[cart.BULK]*8)
    first = [[FIRST, BAD[0]]]
    last = [["O01-003", BAD[1]]]
    all_bad = [[f"O01-{k+1:03}", BAD[k % 2]] for k in range(3)]
    change = fault.edit.change
    fail = fault.fail
    return [
        run(1, [rush], first),
        run(2, [tiny], first),
        run(3, [tiny], first, recalls=[(1, 13)]),
        run(4, [tiny], first, stops=[fail(cart.road.ARM, 13, 17)]),
        run(5, [rush], last),
        run(6, [rush, next_up], all_bad),
        run(7, [rush], first, recalls=[(1, 16)]),
        run(8, [rush], first, recalls=[(1, 100)]),
        run(9, [rush], first, edits=[change(11, "drop", [1])]),
        run(10, [rush], first, edits=[change(17, "drop", [1])]),
        run(11, [large], [["O01-008", BAD[1]]]),
        run(12, [rush], first, stops=[fail(cart.road.ARM, 12, 25)], recalls=[(2, 24)],
            edits=[change(35, "due", 4000)]),
        run(13, [cart.order(1, "normal", [10, 15]), next_up], first),
        run(14, [rush], [[FIRST, BAD[1]]]),
        run(15, [tiny], first, recalls=[(1, 15)]),
        run(16, [rush], first, stops=[fail(cart.road.ARM, 11, 30), fail(cart.road.ARM, 44, 20)]),
        run(17, [rush], first, stops=[fail(cart.road.ID, 13, 10)]),
        run(18, [rush], first, recalls=[(1, 12)]),
        run(19, [rush], first, edits=[change(13, "cancel", [])]),
        run(20, [rush, cart.order(2, "normal", [3, 18])], first, recalls=[(4, 14), (1, 20), (5, 22)]),
        run(21, [rush], first, stops=[fail(cart.road.ARM, 15, 600)]),
        run(22, [rush], first, stops=[fail(cart.road.ARM, 13, 601)]),
        run(23, [rush], first, stops=[fail(cart.road.ARM, 19, 601)]),
        run(24, [cart.order(1, "urgent", [10, 11, 12])], first),
        run(25, [rush], first, stops=[fail("R7", 48, 20)]),
    ]


def random_case(index):
    # The seed controls input generation only. The common comparison loader
    # uses its legacy fixed-choice plan metadata. No adaptive sampling.
    draws = iter(flow.orders.seeded_order(512, SEED + index))

    def dims(n):
        return [(220+next(draws) % 90, 150+next(draws) % 65,
                 110+next(draws) % 55, 20 if next(draws) % 6 == 0 else 3) for _ in range(n)]

    first = 6+next(draws) % 25
    mode = index % 20
    n = 8 if mode in (4, 5, 16) else 3+next(draws) % 3
    sizes = [cart.BULK]*n if n==8 else dims(n)
    arrivals = [first]
    while len(arrivals) < n:
        arrivals.append(arrivals[-1]+1+next(draws) % 13)
    urgent = cart.order(1, "urgent", arrivals, 0, sizes, 1800)
    other = cart.order(2, "urgent" if index % 9 == 0 else "normal",
                       [first+4, first+15, first+27], 0, dims(3), 3600)
    labels = {1}
    if mode in (1, 5):
        labels = {n}
    elif mode in (2, 12):
        labels = set(range(1, n+1))
    elif mode in (3, 13, 14):
        labels.add(2+next(draws) % (n-1))
    elif mode in (18, 19):
        labels = set()
    problems = [[f"O01-{k:03}", BAD[next(draws) % len(BAD)]] for k in sorted(labels)]
    if index % 7 == 0 or mode == 19:
        problems.append(["O02-002", BAD[next(draws) % len(BAD)]])
    stops, edits, recalls = [], [], []
    if mode in (6, 7, 8, 11, 12, 13, 14, 16):
        offset = (1, 2, 3, 4, 5)[next(draws) % 5]
        stops = [fault.fail(cart.road.ARM, first+offset, 3+next(draws) % 115)]
    if mode in (6, 11, 12, 13, 16, 17):
        edits = [fault.edit.change(first+2, "due", 1900+next(draws))]
    if mode in (6, 11, 16):
        recalls = [(2, first+1+next(draws) % 5)]
    elif mode in (7, 9):
        recalls = [(1, first+1)]
    elif mode in (8, 10, 12, 13):
        recalls = [(1, first+150+next(draws) % 80)]
    elif mode in (14, 15):
        edits = [fault.edit.change(first+1+next(draws) % 4, "drop", [2])]
    elif mode == 17:
        recalls = [(n+1, first+2)]
    return run(index, [urgent, other], problems, stops=stops, edits=edits, recalls=recalls)


def fixture():
    return grid.json_bytes(dict(schema="express-intake/1", cases=controls()))

def audit(d):
    """Check input labels, observations and counts without scheduling or route search."""
    need = flow.require
    times = [s.split("|") for s in d["events"]]
    labels = {q["boxId"]: q["problem"] for q in d["labels"]}
    summary = d["report"]
    requests = d["requests"]
    calls = [(e[4], int(e[1])) for e in times if e[2]=="RecallRequest"]
    picks = [e[4] for e in times if e[2]=="Collect"]
    need(not set(picks).intersection(labels), "bad label collected")
    for line in d["decks"]:
        _, _, kind, _, *members = line.split("|")
        if kind=="collect":
            need(not any(m.split(",")[0] in labels for m in members), "bad label collected")
    need(calls==[(r["boxId"], r["timeS"]) for r in requests], "express problem recorded as recall")
    need(len(calls)==summary["recalls"]["accepted"], "express problem recorded as recall")
    attempts, dropped, physical = Counter(), {}, {}
    claimed = {r.split("|")[1] for r in summary["expressCart"]["claims"]}
    last, arrived, asked = -1, {}, set()
    for e in times:
        _, when, kind, actor, b, pid, _, where, outcome = e
        t = int(when)
        if kind=="BoxArrival":
            arrived[b] = t, where
        if kind=="RecallRequest":
            asked.add(b)
        if kind in ("Collect", "CartStay") or actor==cart.road.ARM and kind in ("Unload", "Scan"):
            duration = grid.SCAN + (0 if kind=="Scan" else grid.HANDLE)
            need(t-duration>=last, "express arm overlap")
            last = t
        if kind=="Scan" and actor==cart.road.ARM:
            need(b in labels and arrived[b][1]==where==grid.wh.PORTS[-1] and not pid
                 and b.split("-")[0] in claimed and arrived[b][0]<=t-grid.SCAN, "express scan source")
            attempts[b] += 1
            need(attempts[b]<=grid.TRIES, "express scan count")
            if b in asked:
                need(outcome=="recall", "express recall timing")
            elif outcome=="kept":
                need(any(s.endswith("|"+b+"|kept") for s in summary.get("changes",{}).get("records",[])),
                     "express withdrawal timing")
            elif attempts[b]<grid.TRIES:
                need(outcome=="again", "express scan count")
            else:
                need(outcome==labels[b], "express scan reason")
                dropped[b] = t
        if kind=="Drop" and where=="RET":
            need(b not in physical, "duplicate return")
            physical[b] = t
    for b in dropped:
        route = [e for e in times if e[4]==b and e[2] in ("Unload","Pick","Drop")]
        redirected = any(s.endswith("|"+cart.road.ARM+"|"+b+"|"+grid.wh.PORTS[0])
                         for s in summary.get("faults",{}).get("handling",[]))
        expected = grid.DOORS[0] if redirected else grid.DOORS[-1]
        need([e[2] for e in route]==["Unload","Pick","Drop"] and route[0][7]==expected
             and route[1][3]==route[2][3] and b in physical and int(route[0][1])>dropped[b]
             and not any(e[4]==b and (e[7]=="HOLD" or e[-1]=="handedToHuman") for e in times),
             "express problem return")
        for q in requests:
            if q["boxId"]==b:
                need(q["stage"]=="problem" and q["timeS"]>=dropped[b] and q["state"]=="Completed"
                     and q["endedS"]==max(physical[b], q["timeS"]), "express problem recorded as recall")
    sorted_labels = {e[4]: e[8] for e in times if e[2]=="Scan" and e[3].startswith("A") and e[8] in BAD}
    need(not sorted_labels.keys() & dropped.keys(), "second label decision")
    counts = Counter([labels[b] for b in dropped]+list(sorted_labels.values()))
    for code in BAD:
        need(summary["problems"][code]==counts[code], "express problem count")
    for o in summary["orders"]:
        prefix = o["orderId"]+"-"
        marked = {b for b in dropped.keys() | sorted_labels.keys() if b.startswith(prefix)}
        need(len(marked)==o["problems"] and sum(o[k] for k in
             ("held","returned","problems","withHuman","shipped"))+
             sum(b.startswith(prefix) for k in ("kept","dropped")
                 for b in summary.get("changes",{}).get(k, []))==o["boxes"], "express problem recorded as recall")
    tally = summary["expressCart"]
    need(tally["collected"]==len(picks), "express collection count")
    reads = sum(e[2] in ("Unload","CartStay","Collect") for e in times) + sum(attempts.values())
    need(tally["scanS"]==grid.SCAN*reads, "express scan time")
    return dropped


def compare(file, logs):
    refs = {row["index"]:row for row in map(json.loads, file.read_bytes().splitlines())}
    flow.require(sorted(refs)==list(range(1,1001)), "case count")
    totals = Counter()
    for path in logs:
        with path.open("rb") as stream:
            for obs in map(json.loads, stream):
                row = refs.pop(obs["index"])
                d = fault.check(obs["data"], row["reference"])
                flow.require(all(d["conditions"]) and d["faultChecks"]==fault.conditions(d)
                             and all(d["faultChecks"]), f"unclean history {row['index']}")
                dropped = audit(d)
                collected = d["report"]["expressCart"]
                owned = {s.split("|")[1] for s in collected["claims"]}
                flow.require(row["vehicle"] and "O01" in owned, "missing cart order")
                marked = {r["boxId"] for r in d["labels"] if r["boxId"].split("-")[0] in owned}
                group = [b for b in d["ids"] if b.startswith("O01-")]
                reads = [s for s in d["events"] if "|Scan|"+cart.road.ARM+"|" in s]
                totals.update(cases=1, events=len(d["events"]), jobs=len(d["jobs"]), reads=len(reads),
                              bad_orders=int(bool(marked)), first=int(group[0] in dropped), last=int(group[-1] in dropped),
                              all_bad=int(all(b in dropped for b in group)), rejected=len(dropped),
                              rejected_runs=int(bool(dropped)), pallets2=int(bool(dropped) and
                              sum("O01-P" in c for c in collected["cycles"])>=2),
                              recalls=int(bool(marked and d["requests"])), edits=int(bool(marked and row["edits"])),
                              faults=int(bool(marked and row["outages"])), mixed=int(bool(
                                  marked and d["requests"] and row["edits"] and row["outages"])))
    flow.require(not refs and totals["rejected_runs"]>=400 and all(totals[k]>0 for k in
                 ("first","last","all_bad","pallets2","recalls","edits","faults","mixed")), "missing coverage")
    print("Express scan histories match", dict(totals))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--batch", type=Path)
    mode.add_argument("--compare", nargs="+", type=Path)
    args = parser.parse_args()
    if args.batch:
        with args.batch.open("x", encoding="ascii", newline="\n") as out, ProcessPoolExecutor(6) as pool:
            for example in pool.map(random_case, range(1,1001), chunksize=4):
                print(json.dumps(example, separators=(",",":"), allow_nan=False), file=out)
        print(f"1000 express controls generated with seed {SEED} plus case number.")
    elif args.compare:
        compare(args.compare[0], args.compare[1:])
    else:
        result = fixture()
        flow.require(result==FIXTURE.read_bytes(), "changed express controls")
        for item in json.loads(result)["cases"]:
            audit(item["reference"])
        print("All 25 express intake controls matched and replayed.")


if __name__=="__main__":
    main()
