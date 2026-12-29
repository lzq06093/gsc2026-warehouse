"""Paired, deterministic island experiments. All records are synthetic."""
import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re

from freeze_p1 import require, unique_object
import reference_islands as model
from reference_orders import seeded_order
from reference_scene import reconstruct


FIX = Path(__file__).resolve().parents[1]/"tests"/"fixtures"/"properties.json"
KINDS = ("rename", "clock", "spare", "due", "labels")
SERIES = 200
N = SERIES*len(KINDS)
FIELDS = ("events", "jobs", "decks", "tracks", "requests", "problems", "arm", "report")
SEED = 2027600000
SLOTS = tuple(model.SLOTS)


def wire(obj):
    return json.dumps(obj, ensure_ascii=True, allow_nan=False, separators=(",", ":")).encode("ascii")


def read(blob):
    return json.loads(blob, object_pairs_hook=unique_object)


def order(oid, due, known, boxes):
    return dict(orderId=oid, dueS=due, knownS=known, boxes=boxes)


def incident(i):
    """One distinct population member. Course and handling rules are never selected by outcomes."""
    require(type(i) is int and 1 <= i <= N, "Case index")
    p = seeded_order(512, SEED+i)
    j, kind = (i-1)//len(KINDS)+1, KINDS[(i-1) % len(KINDS)]
    robots = 1+p[0] % len(model.HOMES)
    size = 2 if kind == "due" else 1+p[1] % 2
    nums = [2+x % 3 for x in p[2:2+size]]
    if kind == "labels":
        nums[0] = 4
    stock = kind == "spare" or j % 4 == 0
    recalled = not stock and j % 3 == 0 and kind != "labels"
    count = sum(nums)
    first, gap = 10+p[4] % 60, 3+p[5] % 16
    arrivals = iter(first+gap*v for v in sorted(range(count), key=lambda k: p[30+k]))
    slots = len(model.ISLANDS)+p[6] % (len(SLOTS)-len(model.ISLANDS))
    if kind == "spare" and j in (1, 2):
        slots = (len(model.ISLANDS), len(SLOTS)-1)[j-1]
    stops = [[1+p[7] % robots, first+p[8] % 100, 1+p[9] % 105]] if j % 2 == 0 else []
    a = dict(name=f"properties-{i:04}", robots=robots, slotCount=slots, stops=stops,
             recalls=[["C1-001", 3]] if recalled else [], labels=[], orders=[], pallets=[], arm=[])
    t = model.CLOCK.truck
    for h, num in enumerate(nums):
        oid = "C"+str(h+1)
        due = t-p[10+h] if kind == "due" else t+(p[10+h]-250)
        known = 400+p[12+h] % 300 if stock else 1+h
        boxes = []
        poses = []
        for k in range(1, num+1):
            u = 60+16*h+4*(k-1)
            boxes.append([260+p[u] % 21, 180+p[u+1] % 21, 150+p[u+2] % 31, 1+p[u+3] % 4, next(arrivals)])
            if not (recalled and h == 0 and k == 1):
                poses.append([k, 290*len(poses), 0, 0, 0])
        a["orders"].append(order(oid, due, known, boxes))
        a["pallets"].append(dict(palletId=oid+"-P01", boxes=poses))
    if kind == "labels":
        a["labels"] = [["C1-001", "mismatch"], ["C1-003", "unreadable"]]
    elif j % 5 == 0 and (not recalled or nums[0] > 2):
        a["labels"] = [["C1-002", "mismatch" if j % 10 else "unreadable"]]
    amount = {"clock": t*(1+(j-1) % 3), "due": 1+p[14]}.get(kind, 1)
    return kind, amount, a


def names(case):
    cycles = {}
    for item in case["orders"]:
        oid, n = item["orderId"], len(item["boxes"])
        for k in range(1, n+1):
            cycles[f"{oid}-{k:03}"] = f"{oid}-{k % n+1:03}"
    return cycles


def changed(kind, value, a):
    b = deepcopy(a)
    if kind == "rename":
        # The independent engine derives identifiers from row positions.
        # Move the whole physical row. Coordinates stay with the original carton.
        labels = names(a)
        for item in b["orders"]:
            rows = item["boxes"]
            item["boxes"] = rows[-1:]+rows[:-1]
        for p in b["pallets"]:
            owner = p["palletId"].split("-P")[0]
            for box in p["boxes"]:
                box[0] = int(labels[f"{owner}-{box[0]:03}"][-3:])
        for entry in b["recalls"]+b["labels"]:
            entry[0] = labels[entry[0]]
    elif kind == "clock":
        require(value > 0 and value % model.CLOCK.truck == 0, "Shift period")
        for item in b["orders"]:
            item["knownS"] += value
            item["dueS"] += value
            for row in item["boxes"]:
                row[4] += value
        for row in b["recalls"]+b["stops"]:
            row[1] += value
    elif kind == "spare":
        b["slotCount"] += 1
    elif kind == "due":
        for item in b["orders"]:
            item["dueS"] += value
    elif kind == "labels":
        b["labels"].reverse()
    else:
        raise ValueError("Property kind")
    return b


def evidence(case):
    return {k: deepcopy(case[k]) for k in FIELDS}


def renamed(case):
    result = evidence(case)
    catalog = names(case)
    for k, line in enumerate(result["events"]):
        fields = line.split("|")
        if fields[4]:
            fields[4] = catalog[fields[4]]
        result["events"][k] = "|".join(fields)
    for x in result["jobs"]:
        x[2] = catalog[x[2]]
    for x in result["requests"]+result["problems"]:
        x[0] = catalog[x[0]]
    for _, deck, _, _, layout in result["decks"]:
        parent = deck.split("-P")[0]
        for pos in layout:
            pos[0] = int(catalog[f"{parent}-{pos[0]:03}"][-3:])
    return result


def shift(case, seconds, *, anchored):
    """Predict every emitted event, including IDs, from the unshifted record alone."""
    result = evidence(case)
    gap = model.CLOCK.truck
    cycles = seconds//gap if anchored else 0
    first = len(case["orders"])+sum(len(o["boxes"]) for o in case["orders"])+1
    initial = first+2*len(case["stops"])+len(case["recalls"])
    events = []
    for k in range(cycles):
        close = gap*(k+1)
        ready = initial+2*k if k else first
        events.append(f"{ready}|{close-model.CLOCK.window}|TruckReady||||||")
        events.append(f"{initial+2*k+1}|{close}|Depart||||||")
    for row in result["events"]:
        seq, t, detail = row.split("|", 2)
        number = int(seq)
        if cycles and number == first:
            number = initial+2*cycles
        elif number > initial:
            number += 2*cycles
        events.append(f"{number}|{int(t)+seconds}|{detail}")
    result["events"] = events
    for robot, track in enumerate(result["tracks"]):
        rest = re.match(r"^(\d+)[.]", track)
        leading = int(rest[1]) if rest else 0
        result["tracks"][robot] = f"{leading+seconds}."+track[rest.end() if rest else 0:]
    for row in result["jobs"]:
        row[5:8] = [v+seconds for v in row[5:8]]
    for row in result["requests"]:
        row[1] += seconds
        if row[4] is not None:
            row[4] += seconds
    for row in result["problems"]:
        row[2] += seconds
    for row in result["decks"]:
        row[0] += seconds
    summary = result["report"]
    summary["endS"] += seconds
    summary["events"] += 2*cycles
    for item in summary["orders"]:
        for key in ("releaseS", "closedS", "shippedS", "dueS"):
            if item[key] is not None:
                item[key] += seconds
    return result


def expect(kind, amount, original):
    if kind == "clock":
        return shift(original, amount, anchored=True)
    if kind == "rename":
        return renamed(original)
    out = evidence(original)
    if kind == "due":
        for item in out["report"]["orders"]:
            item["dueS"] += amount
            if item["shippedS"] is not None:
                item["lateS"] = max(0, item["shippedS"]-item["dueS"])
    return out


def summarize(kind, amount, a, b):
    require(kind in KINDS and type(amount) is int and amount > 0, "Property")
    require(not a["arm"] and not b["arm"], "Unexpected extraction")
    inputs = {k: a[k] for k in model.INPUTS}
    require({k: b[k] for k in model.INPUTS} == changed(kind, amount, inputs), "Input change")
    if kind == "spare":
        extra = SLOTS[a["slotCount"]]
        require(all(x.split("|")[7] != extra for x in b["events"]), "Extra slot used")
    expected = expect(kind, amount, a)
    for key in FIELDS:
        require(expected[key] == b[key], f"{kind} mismatch in {key}")
    same = kind != "clock" or shift(a, amount, anchored=False) == evidence(b)
    x, y = a["report"], b["report"]
    return [int(same), int(expected == evidence(b)), x["events"], y["events"], x["jobs"], y["jobs"],
            x["endS"], y["endS"], sum(o["lateS"] or 0 for o in x["orders"]),
            sum(o["lateS"] or 0 for o in y["orders"]), len(a["requests"]), len(a["problems"]),
            sum(z["shelved"] for z in x["rackArms"])]


def experiment(i, kind, amount, data):
    a, b = (read(wire(model.simulate(v))) for v in (data, changed(kind, amount, data)))
    return dict(index=i, kind=kind, value=amount, original=a, variant=b, facts=summarize(kind, amount, a, b))


def pair(i):
    return experiment(i, *incident(i))

def hand_case(*, stock=False, twin=False):
    boxes = [[280, 175, 120, 4, 10]]
    poses = [[1, 0, 0, 0, 0]]
    if twin:
        boxes += [[265, 168, 130, 5, 11]]
        poses += [[2, 290, 0, 0, 0]]
    return dict(name="property-hand", robots=len(boxes), slotCount=2 if twin else len(model.ISLANDS),
                stops=[], labels=[], recalls=[], arm=[], orders=[order("C1", 1600, 400 if stock else 1, boxes)],
                pallets=[dict(palletId="C1-P01", boxes=poses)])


def controls():
    one = hand_case()
    two = hand_case(stock=True, twin=True)
    data = [experiment(0, "clock", model.CLOCK.truck, one), experiment(0, "due", 350, one),
            experiment(0, "spare", 1, hand_case(stock=True)), experiment(0, "rename", 1, two)]
    base, shifted = data[0]["original"], data[0]["variant"]
    require([int(x.split("|")[1]) for x in base["events"]] ==
            [1, 10, 28, 38, 62, 64, 82, 112, 142, 1200, 1260, 1800], "Hand direct")
    require(shifted["events"][:2] == ["3|1200|TruckReady||||||", "4|1800|Depart||||||"] and
            shifted["report"]["orders"][0]["shippedS"] == 3600, "Hand calendar")
    require(data[1]["facts"][8:10] == [200, 0], "Hand lateness")
    require([int(x.split("|")[1]) for x in data[2]["original"]["events"]] ==
            [10, 28, 38, 51, 93, 400, 442, 458, 478, 480, 498, 528, 558, 1200, 1260, 1800], "Hand rack")
    require(data[3]["variant"]["jobs"][0][2] == "C1-002", "Hand ID")
    source = data[3]["original"]
    active = read(wire(model.simulate(changed("spare", 1, two))))
    require("12|111|Shelve|K2|C1-002|||K2-01-1|" in source["events"] and
            "12|102|Shelve|K3|C1-002|||K3-01-1|" in active["events"], "Active slot counterexample")
    try:
        summarize("spare", 1, source, active)
    except ValueError as exc:
        require(str(exc) == "Extra slot used", "Wrong boundary rejection")
    else:
        raise ValueError("Missing boundary rejection")
    late = hand_case(stock=True)
    late["orders"][0]["knownS"] = 1250
    delayed = experiment(0, "clock", model.CLOCK.truck*3, late)
    require(delayed["facts"][6:10] == [3600, 9000, 2000, 2000], "Two original cycles")
    return dict(schema="property-pairs/1", examples=data, active=active,
                panel=[pair(i) for i in (11, 17, 3, 4, 5)], lateShift=delayed)


def casebank():
    for i in range(1, N+1):
        yield pair(i)


def table(rows):
    count = {key: Counter() for key in KINDS}
    sets = set()
    for row in rows:
        i = row["index"]
        require(type(i) is int and 1 <= i <= N and i not in sets and
                row["kind"] == KINDS[(i-1) % len(KINDS)], "Panel index")
        sets.add(i)
        k = row["kind"]
        f = row["facts"]
        require(len(f) == 13 and all(type(x) is int and x >= 0 for x in f), "Fact vector")
        count[k].update(cases=1, literal=f[0], predicted=f[1], oldEvents=f[2], newEvents=f[3],
                        oldJobs=f[4], newJobs=f[5], lateBefore=f[8], lateAfter=f[9], recalls=f[10],
                        problems=f[11], shelved=f[12])
    require(len(sets) == N and all(c["cases"] == SERIES for c in count.values()), "Panel coverage")
    return count


def write_bank(path):
    require(path.resolve().is_relative_to(FIX.parents[2]/"out") and not path.is_symlink(), "Local bank only")
    with path.open("xb") as f:
        for row in casebank():
            f.write(wire(row)+b"\n")


def job_lines(case):
    return ["|".join(str(v) for v in (kind, robot, box, *origin, *goal, *tail))
            for kind, robot, box, origin, goal, *tail in case["jobs"]]


def audit_projection(reference, observed):
    """Use the actual posted event stream and vehicle tracks. No simulation."""
    require(set(observed) == {"events", "jobs", "tracks"}, "Observation fields")
    require(observed["events"] == reference["events"], "Actual events")
    require(observed["jobs"] == job_lines(reference), "Actual jobs")
    require(observed["tracks"] == reference["tracks"], "Actual tracks")
    ticks = sorted({0, reference["report"]["endS"]} |
                   {int(row.split("|")[1]) for row in observed["events"]})
    hist = dict(reference, **observed, times=ticks, layout="islands")
    frames = reconstruct(hist)["scenes"]
    total = sum(len(row["boxes"]) for row in reference["orders"])
    for t, s in zip(ticks, frames, strict=True):
        require(s["timeS"] == t and sum(s["counts"]) == total, "Replay conservation")
        require(len({x[0] for x in s["boxes"]}) == len(s["boxes"]) ==
                total-s["counts"][0]-s["counts"][-1], "Replay identities")
    require(frames[-1]["counts"][-1] == sum(o["shipped"] for o in reference["report"]["orders"])
            and not frames[-1]["pending"], "Final ownership")
    return len(ticks)


def check_result(record, data):
    require(set(record) == {"index", "digest", "facts", "checked", "reserved", "original", "variant"},
            "Receipt fields")
    require(type(record["index"]) is int and record["index"] == data["index"] and
            record["digest"] == sha256(wire(data)).hexdigest(), "Run identity")
    require(record["checked"] is True, "Missing audit")
    require(record["reserved"] is False, "New slot reservation")
    facts = summarize(data["kind"], data["value"], data["original"], data["variant"])
    require(wire(record["facts"]) == wire(data["facts"]) == wire(facts), "MATLAB comparison")
    return sum(audit_projection(data[k], record[k]) for k in ("original", "variant"))


def read_bank(path, receipts, fresh):
    observations = 0
    with path.open("rb") as payload:
        for pos, source in enumerate(receipts):
            with source.open("rb") as records:
                for j in range(N//2):
                    i = 1+j+pos*(N//2)
                    line = payload.readline()
                    data = read(line)
                    require(line == wire(data)+b"\n" and data["index"] == i, f"Bank row {i}")
                    kind, value, base = incident(i)
                    require(kind == data["kind"] and value == data["value"] and
                            base == {k: data["original"][k] for k in model.INPUTS}, "Draw mismatch")
                    if fresh:
                        require(line == wire(pair(i))+b"\n", f"Fresh simulation {i}")
                    observations += check_result(read(records.readline()), data)
                    yield data
                require(not records.read(), "Extra receipts")
        require(not payload.read(), "Extra pairs")
    print("Independent replay clocks:", observations)


def main():
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--write-bank", type=Path)
    modes.add_argument("--audit", type=Path, nargs=3, metavar=("BANK", "FIRST", "SECOND"))
    modes.add_argument("--replay", type=Path, nargs=3, metavar=("BANK", "FIRST", "SECOND"))
    args = parser.parse_args()
    if not args.replay:
        require(FIX.read_bytes() == wire(controls())+b"\n", "Property examples changed")
        print("Four hand scenarios, five comparisons, one working-slot counterexample and five seeded pairs matched.")
    if args.write_bank:
        write_bank(args.write_bank)
        print("Wrote", N, "pairs")
        return
    paths = args.audit or args.replay
    rows = read_bank(paths[0], paths[1:], bool(args.audit)) if paths else casebank()
    summary = table(rows)
    require(wire(summary)+b"\n" == FIX.with_name("property_totals.json").read_bytes(), "Aggregate mismatch")
    for kind, totals in summary.items():
        print(kind, dict(totals))
    if args.audit:
        print("MATLAB evidence and fresh reference match.")
    elif args.replay:
        print("Read-only replay matched. No scheduler invoked.")
    else:
        print("Independent reference only.")


if __name__ == "__main__":
    main()
