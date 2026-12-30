"""Rebuild the fixed recall gate from source data and compare local S7 evidence."""
from __future__ import annotations

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
import io
import json
import math
from pathlib import Path
from zipfile import BadZipFile

import archived_prefix
import freeze_p1
from freeze_p1 import require
import gate_report
import package_t1 as package
import reference_compare as compare
import reference_methods as methods
import reference_orders as orders
import reference_packing as packing
import reference_run as recall
import run_local as local
from verify_new_pallet import synthetic

ROOT = package.ROOT
CSV, JSON, MD = "p2_recall_runs.csv", "p2_recall.json", "p2_recall.md"
TIERS = ("lower", "middle", "upper")
KINDS = ("Buffer", "MakeRoom", "Shift", "Extract", "PlaceBack", "Home", "NewPallet", "Close", "Handover")
LEG_NAMES = ("approach", "descend", "lift", "carry", "lower", "retreat")
COUNTS = ("collisions", "unstable", "mismatches")
GAPS = ("linkMm", "linkHeldMm", "linkLinkMm", "carryMm", "verticalMm")
SETTINGS = {name: (round(theta*8), penalty) for name, method, theta, penalty, _ in methods.catalog()
            if method in ("B0", "B1", "M1R")}


def archived_runs():
    folder = ROOT/"results"
    raw = (folder/gate_report.CSV).read_bytes()
    source = freeze_p1.read_json((folder/gate_report.JSON).read_bytes())["source"]
    table, labels = gate_report.parse_csv(raw, source)
    require((labels, "B1") == local.gate_catalog() and source["simpleRule"] == "B1",
            "Unexpected reference catalog.")
    return table, labels


def drops(rows, size, mass, ancestors, delta):
    """Intersect the two footprint axes, using bit sets for transitive predecessors."""
    if mass > packing.WEIGHT:
        return []
    options = []
    for angle in ((0,) if size[0] == size[1] else (0, 90)):
        w, d = size[1::-1] if angle else size[:2]
        h = size[2]
        axes = []
        for k, span in enumerate((w, d)):
            intervals = []
            for x in packing.coordinates(rows, k, span, None):
                lengths = [min(x+span, b[k]+b[k+3])-max(x, b[k]) for b in rows]
                intervals.append((x, lengths, sum(1 << j for j, v in enumerate(lengths) if v > 0)))
            axes.append(intervals)
        for x, dx, xc in axes[0]:
            for y, dy, yc in axes[1]:
                mask = below = xc & yc
                top = area = 0
                while mask:
                    bit = mask & -mask
                    j = bit.bit_length()-1
                    mask ^= bit
                    below |= ancestors[j]
                    cap = rows[j][2]+rows[j][5]
                    if cap > top:
                        area = 0
                        top = cap
                    if cap == top:
                        area += dx[j]*dy[j]
                if top+h <= 1500 and (not top or area*5 >= 4*w*d):
                    score = top+h+delta(below)
                    options.append(((score, top, x+y, x, angle), (x, y, top, w, d, h), angle, below))
    return sorted(options)


def pack(boxes, risks, sequence, penalty):
    """Static top-down packing. No event enumeration or small-order size limit."""
    pallets = []
    costs = []
    while sequence:
        indices, rows, polys, masks, rotations, rest = [], [], [], [], [], []
        mass = 0
        for i in sequence:
            box = boxes[i-1]

            @lru_cache(maxsize=None)
            def charge(mask):
                probabilities = sorted(risks[t-1] for j, t in enumerate(indices) if mask & (1 << j))
                return (1-risks[i-1])*(1-math.prod(1-p for p in probabilities))

            candidates = drops(rows, box[:3], mass+box[3], masks,
                               (lambda mask: penalty*charge(mask)) if penalty else (lambda mask: 0))
            for _, b, angle, below in candidates:
                region, _, ok, _ = packing.support(rows, polys, b)
                if ok:
                    costs.append(charge(below))
                    indices.append(i)
                    rows.append(b)
                    polys.append(region)
                    masks.append(below)
                    rotations.append(angle)
                    mass += box[3]
                    break
            else:
                rest.append(i)
        require(bool(indices), "Cannot start a new pallet.")
        pallets.append([(i, b, r) for i, b, r in zip(indices, rows, rotations, strict=True)])
        sequence = rest
    return pallets, math.fsum(costs)


def chosen(row):
    # The frozen 17-column order has B0 at zero, B1 at 1..4 and M1R at 13..16.
    simple = compare.pick(row, (0, 1, 2, 3, 4), row[0][0]+1)[0]
    return simple, compare.pick(row, (0, 13, 14, 15, 16), row[simple][0])[0]


def compute(items, k, labels):
    n = len(items)
    boxes = []
    for j in range(1, n+1):
        item = items[str(j)]
        dims = orders.dimensions(item)
        require(all(int(x) == x for x in dims), "Expected integral gate dimensions.")
        boxes.append((*map(int, dims), item["weight/kg"]))
    _, flags = orders.recall(n, 0.03, 100050+k)
    low = 0.03*n/(n+19*sum(flags))
    risks = [20*low if high else low for high in flags]
    key = [(i, *b[:3], flags[i-1]) for i, b in enumerate(boxes, 1)]
    cache = {}
    layouts, scores = {}, {}
    for col in (0, 1, 2, 3, 4, 13, 14, 15, 16):
        theta, penalty = SETTINGS[labels[col]]
        seq = methods.loading(key, theta)
        if (seq, penalty) not in cache:
            cache[seq, penalty] = pack(boxes, risks, seq, penalty)
        layout, cost = cache[seq, penalty]
        layouts[col] = layout
        scores[col] = (len(layout), Fraction(str(cost)))
    return boxes, layouts, scores


def scene(source, index, table, labels):
    tier = TIERS[(index-1) % 3]
    skipped = 0
    for k in range(10*index-5, 10*index):
        boxes, plans, scores = compute(source[k-1], k, labels)
        legacy = table[k-1]
        for col, (count, cost) in scores.items():
            require(legacy[col][0] == count and abs(legacy[col][1]-cost) <= compare.TOL,
                    f"Order {k}, {labels[col]} differs from the archived run.")
        winners = chosen(scores)
        require(winners == chosen(legacy), f"Order {k}: selection differs from gate 1.")
        selected = winners[1]
        layout = plans[selected]
        options, positions = [], []
        for p, deck in enumerate(layout, 1):
            eligible = all(recall.motion.margin(boxes[i-1][3], b[5]) >= -1e-6 for i, b, _ in deck)
            skipped += not eligible
            rows = {i: b for i, b, _ in deck}
            for j, (i, b, angle) in enumerate(deck, 1):
                positions.append([p, j, i, *b[:3], angle])
                covers = len(recall.above(rows, i))
                layer = ("lower" if covers else None) if b[2] == 0 else ("middle" if covers else "upper")
                if eligible and layer == tier:
                    options.append((p, i, covers))
        if not options:
            continue
        p, i, covers = options[orders.seeded_order(len(options), 20270220+index)[0]-1]
        deck = layout[p-1]
        meta = dict(index=index, tier=tier, orderIndex=k, palletNumber=p, boxNumber=i,
                    configId=labels[selected], pallets=len(layout), boxesOnPallet=len(deck), blockers=covers, skipped=skipped)
        numbers = [j for j, _, _ in deck]
        start = [b+(boxes[j-1][3], angle) for j, b, angle in deck]
        return meta, positions, numbers, start, numbers.index(i)+1
    raise ValueError(f"No requested tier for scenario {index}.")


def projected(source, index, table, labels):
    meta, layout, numbers, rows, target = scene(source, index, table, labels)
    trace = []
    case, _ = recall.run(rows, [target], trace=trace)
    return projection(meta, layout, numbers, case, trace)


def control(index):
    case, trace = synthetic(index)
    numbers = list(range(1, len(case["rows"])+1))
    layout = [[1, i, i, *b[:3], 0] for i, b in enumerate(case["rows"], 1)]
    return projection(dict(index=index, label=case["name"]), layout, numbers, case, trace), case["audit"]


def projection(meta, layout, numbers, case, trace):
    actions = []
    for step, plan in trace:
        pid = meta.get("palletNumber", 1) if step["pid"] == 1 else meta.get("pallets", 1)+step["pid"]-1
        item = dict(kind=step["kind"], boxNumber=0, fromMm=[], toMm=[], rotationDeg=[],
                    route=[], yawDeg=[], legs=[], palletNumber=pid, reason=step.get("reason", ""),
                    linkMm=[], riseToMm=[])
        if plan:
            item.update(linkMm=plan["linkMm"], route=plan["route"])
            home = step["kind"] == "Home"
            if home:
                if plan["riseToMm"] is not None:
                    item["riseToMm"] = plan["riseToMm"]
            else:
                item.update(boxNumber=numbers[step["box"]-1], fromMm=list(step["source"]),
                            toMm=list(step["dest"]), rotationDeg=step["rotation"], yawDeg=plan["yawDeg"])
            for j, path in enumerate(plan["legs"]):
                if home:
                    joint = j == len(plan["legs"])-1
                    name = "home" if joint else "rise"
                else:
                    joint, name = j in (0, 3), LEG_NAMES[j]
                item["legs"].append(dict(name=name, kind="joint" if joint else "line",
                                         loaded=not home and 2 <= j <= 4, qDeg=[list(q) for q in path]))
            if len(item["legs"]) == 1:
                item["legs"] = item["legs"][0]
        actions.append(item)
    counts = {kind: sum(a["kind"] == kind for a in actions) for kind in KINDS}
    return dict(scenario=meta, layout=layout, counts=counts, outcome=case["status"],
                finalDeg=case["final"], steps=actions, onNew=case["onNew"])


def same(a, b, tol=0):
    if isinstance(b, (list, tuple)):
        return isinstance(a, list) and len(a) == len(b) and all(same(x, y, tol) for x, y in zip(a, b))
    if isinstance(b, dict):
        return isinstance(a, dict) and set(a) == set(b) and all(same(a[k], v, tol) for k, v in b.items())
    if type(b) in (int, float):
        return local.number(a) and abs(a-b) <= tol
    return type(a) is type(b) and a == b


def check_run(d, expected):
    i = expected["scenario"]["index"]
    require(isinstance(d, dict) and set(d) == set(expected) | {"audit", "issues", "recallSeconds", "auditSeconds"},
            f"Scenario {i}: wrong fields.")
    for key in ("scenario", "layout", "counts", "outcome", "finalDeg", "onNew"):
        require(same(d[key], expected[key], 1e-6 if key == "finalDeg" else 0),
                f"Scenario {i}: {key} differs.")
    for key in ("recallSeconds", "auditSeconds"):
        require(local.number(d[key]) and d[key] >= 0, f"Scenario {i}: invalid time.")
    steps = d["steps"] if isinstance(d["steps"], list) else [d["steps"]]
    require(len(steps) == len(expected["steps"]), f"Scenario {i}: step count differs.")
    for n, (item, ref) in enumerate(zip(steps, expected["steps"], strict=True), 1):
        require(isinstance(item, dict) and set(item) == set(ref), f"Scenario {i}, step {n}: bad fields.")
        for key in ref:
            require(same(item[key], ref[key], 1e-6 if key in ("legs", "linkMm") else 0),
                    f"Scenario {i}, step {n}: {key} differs.")
    a = d["audit"]
    require(isinstance(a, dict) and set(a) == {"poses", *COUNTS, *GAPS}
            and all(type(a[k]) is int and a[k] >= 0 for k in ("poses", *COUNTS)),
            f"Scenario {i}: invalid audit totals.")
    moves = sum(t["kind"] in KINDS[:5] for t in steps)
    homes = d["counts"]["Home"]
    require(a["poses"] >= 12*moves+2*homes and a["collisions"] <= moves+homes and a["unstable"] <= 6*moves,
            f"Scenario {i}: impossible counts.")
    if moves or homes:
        require(all(local.number(a[k]) for k in GAPS), f"Scenario {i}: missing distances.")
        collision = (a["linkMm"] < 11 or min(a["linkHeldMm"], a["linkLinkMm"]) < 22
                     or a["carryMm"] > -11 or a["verticalMm"] > 1e-6)
        require(collision == bool(a["collisions"]), f"Scenario {i}: inconsistent margins.")
    else:
        require(a["poses"] == 0 and all(a[k] is None for k in GAPS), f"Scenario {i}: motion on idle.")
    issues = d["issues"] if isinstance(d["issues"], list) else [d["issues"]]
    require(bool(issues) == any(a[k] for k in COUNTS), f"Scenario {i}: inconsistent incident list.")
    for issue in issues:
        require(set(issue) == {"step", "quantity", "value"} and type(issue["step"]) is int
                and 1 <= issue["step"] <= len(steps) and isinstance(issue["quantity"], str)
                and local.number(issue["value"]), f"Scenario {i}: malformed incident.")


def verdict(rows):
    totals = {k: sum(d["audit"][k] for d in rows) for k in COUNTS}
    def closed(d):
        last = d["steps"][-1] if isinstance(d["steps"], list) else d["steps"]
        return d["outcome"] == "done" and last["kind"] == "Close"
    done = [sum(d["scenario"]["tier"] == tier and closed(d) for d in rows) for tier in TIERS]
    flags = [totals[k] == 0 for k in COUNTS]+[done[0] == 7]
    return dict(**totals, done=done, conditions=flags, qualified=all(flags))


def validate(summary, version, expected, *, release=package.RELEASE):
    manifest = package.load_manifest()
    require(isinstance(summary, dict) and set(summary) == local.SUMMARY_FIELDS
            and version == release == summary["codeVersion"] and summary["stage"] == "S7"
            and summary["frameworkVersion"] == manifest["framework"]["version"]
            and summary["computeVersion"] == manifest["stages"]["S7"]["computeVersion"]
            and summary["selectionMode"] == "explicit" and summary["status"] == "COMPLETE"
            and summary["reviewRequired"] is True and isinstance(summary["previousStagesComplete"], bool)
            and all(type(summary[k]) is int and summary[k] >= 0 for k in ("attempted", "reused", "remaining"))
            and summary["remaining"] == 0 and summary["attempted"]+summary["reused"] == 27
            and all(local.number(summary[k]) and summary[k] >= 0 for k in ("priorSeconds", "secondsBeforeExport"))
            and all(isinstance(summary[k], str) and summary[k] for k in ("matlabVersion", "platform")),
            "Incomplete or incompatible S7 summary.")
    probes = summary["probes"]
    require(isinstance(probes, list) and len(probes) == 27, "Expected six controls, twenty episodes and a gate.")
    seen = set()
    for i, p in enumerate(probes, 1):
        name = f"x{i:02d}" if i <= 6 else f"r{i-6:02d}" if i <= 26 else "gate"
        require(isinstance(p, dict) and set(p) == local.RECORD_FIELDS and p["name"] == name
                and p["status"] == "passed" and p["halted"] is False and p["diagnostic"] == ""
                and local.number(p["seconds"]) and p["seconds"] >= 0 and type(p["interruptions"]) is int
                and p["interruptions"] in (0, 1) and isinstance(p["attemptId"], str)
                and p["attemptId"] and p["attemptId"] not in seen
                and all(p[k] == summary[k] for k in ("codeVersion", "computeVersion", "stage",
                                                     "frameworkVersion", "matlabVersion", "platform")),
                f"Invalid S7 checkpoint {name}.")
        seen.add(p["attemptId"])
    source = expected["orders"]
    require(len(source) == 200, "Expected the gate partition.")
    table, labels = archived_runs()
    rows = [p["details"] for p in probes[6:-1]]
    def verify_control(i, result):
        case, audit = result
        actual = probes[i-1]["details"]
        check_run(actual, case)
        require(not actual["issues"] and same(actual["audit"], audit, 1e-5),
                f"Synthetic control {i}: audit differs.")

    if table is None:
        # In-memory test doubles have no P1 catalog and remain in the test process.
        for i in range(1, 7):
            verify_control(i, control(i))
        for i, d in enumerate(rows, 1):
            check_run(d, projected(source, i, table, labels))
    else:
        with ProcessPoolExecutor(max_workers=8) as pool:
            controls = [pool.submit(control, i) for i in range(1, 7)]
            scenes = [pool.submit(projected, source, i, table, labels) for i in range(1, 21)]
            for i, job in enumerate(controls, 1):
                verify_control(i, job.result())
            for d, job in zip(rows, scenes, strict=True):
                check_run(d, job.result())
    result = verdict(rows)
    require(same(probes[-1]["details"], result), "Gate conditions differ from checkpoints.")
    return result


def public_row(d):
    # No original order identifiers, dimensions, placements or motion coordinates.
    return dict(**d["scenario"], outcome=d["outcome"], onNew=d["onNew"], **d["counts"], **d["audit"],
                recallSeconds=d["recallSeconds"], auditSeconds=d["auditSeconds"])


def render(report):
    rows, result = report["runs"], report["gate"]
    table = io.StringIO(newline="")
    writer = csv.DictWriter(table, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    csv_data = table.getvalue().encode("ascii")
    report = dict(report, csvSha256=local.sha(csv_data))
    brief = "qualified" if result["qualified"] else "not qualified"
    explanation = []
    if not result["conditions"][3]:
        lower = [f"Case {r['index']} ({r['outcome']})" for r in rows
                 if r["tier"] == "lower" and r["outcome"] != "done"]
        explanation = [f"Condition 4 failed. All seven lower cases must close automatically. "
                       f"Lower handoffs include {', '.join(lower)}.", ""]
    lines = ["# Gate 2, second local evaluation", "",
             "The [first evaluation](p2_recall_first.md) did not qualify. Lower case 4 ended in an "
             "arrange handoff (6/7). This evaluation adds home motion and automatic pallet exchange. "
             "It uses disjoint order ranks (10s-5 through 10s-1) and seed 20270220+s.", "",
             "A pallet is excluded if any box has a payload margin below -1e-6 kg. Overweight boxes "
             "are assumed to be diverted at intake.", "",
             f"Skipped pallets: {sum(r['skipped'] for r in rows)}. "
             f"Added pallets: {sum(r['NewPallet'] for r in rows)}. "
             f"Boxes left on added pallets: {sum(r['onNew'] for r in rows)}.", "",
             f"**Gate 2 is {brief}** in this preliminary local run. Repeat the formal decision in GitHub Actions.",
             "", *explanation,
             "A fixed pseudorandom permutation selects the requested box within each eligible tier. "
             "Order numbers are ranks within the 200 gate orders. Each run requests one box.", "",
             "| Case | Tier | Order | Config | Pallet | Box | Above | Moves | Skipped pallets | Added pallets | Boxes on new | Outcome | Poses | Collisions | Unstable | Mismatches |",
             "|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|"]
    for r in rows:
        n = sum(r[k] for k in KINDS[:5])
        result_text = "Close" if r["outcome"] == "done" else "Handover ("+r["outcome"]+")"
        lines.append(f"| {r['index']} | {r['tier']} | {r['orderIndex']} | {r['configId']} | "
                     f"{r['palletNumber']} | {r['boxNumber']} | {r['blockers']} | {n} | "
                     f"{r['skipped']} | {r['NewPallet']} | {r['onNew']} | {result_text} | "
                     f"{r['poses']} | {r['collisions']} | {r['unstable']} | {r['mismatches']} |")
    lo, mid, hi = result["done"]
    lines += ["", "## Automatic completion", "", f"Lower {lo}/7, middle {mid}/7, upper {hi}/6.", "",
              "## Prespecified conditions", ""]
    for name, ok in zip([f"Collision count {result['collisions']} (required 0)",
                         f"Unstable surface count {result['unstable']} (required 0)",
                         f"Replay mismatch count {result['mismatches']} (required 0)",
                         f"Automatic lower completions {lo}/7 (required 7/7)"], result["conditions"], strict=True):
        lines.append(f"- {name} - {'pass' if ok else 'fail'}")
    lines += ["", "## Handoffs", ""]
    reasons = {"heavy": "payload margin below the allowed threshold",
               "buffer": "no available move to retrieve a stored request",
               "access": "no eligible access move succeeded",
               "arrange": "the greedy rebuild search found no full sequence",
               "attempts": "the rebuild retry limit was reached",
               "home": "no safe return to home",
               "gate": "the static pallet check refused a proposed move"}
    events = [f"- Case {r['index']} ({r['outcome']}) - {reasons[r['outcome']]}."
              for r in rows if r["outcome"] != "done"]
    lines += events or ["No handoffs."]
    lines += ["", "The audit uses nominal geometry. These results describe the selected scenarios only."]
    return {CSV: csv_data, JSON: (json.dumps(report, indent=2, allow_nan=False)+"\n").encode("ascii"),
            MD: ("\n".join(lines)+"\n").encode("ascii")}


def verified(bundle, write=False):
    payload = Path(bundle).read_bytes()
    proof, summary = freeze_p1.verified_result(payload, "S7", write=write)
    expected = archived_prefix.expected(ROOT/"data"/"raw"/local.DATA_NAME, "S7", write)
    version = proof["codeVersion"]
    gate = validate(summary, version, expected, release=version)
    require(same(proof.get("gate"), gate), "Launch verdict disagrees with the archive.")
    source = dict(codeVersion=version, computeVersion=proof["computeVersion"],
                  frameworkVersion=summary["frameworkVersion"], matlabVersion=proof["matlabVersion"],
                  platform=proof["platform"], codeZipSha256=proof["codeZipSha256"],
                  resultBundleSha256=local.sha(payload), dataSha256=proof["inputSha256After"],
                  frozenSha256=package.FROZEN_SHA,
                  gateCsvSha256=local.sha((ROOT/"results"/gate_report.CSV).read_bytes()))
    return dict(schema="p2_recall/2", evaluation=2, firstQualified=False, source=source, gate=gate,
                added=sum(p["details"]["counts"]["NewPallet"] for p in summary["probes"][6:-1]),
                skipped=sum(p["details"]["scenario"]["skipped"] for p in summary["probes"][6:-1]),
                onNew=sum(p["details"]["onNew"] for p in summary["probes"][6:-1]),
                runs=[public_row(p["details"]) for p in summary["probes"][6:-1]])


def reports(bundle, write=False, compare_only=False):
    require(not (write and compare_only), "Comparison is read-only.")
    folder = ROOT/"results"
    require(folder.resolve() == folder and folder.is_dir(), "Invalid results directory.")
    report = verified(bundle, write)
    files = render(report)
    for name, data in files.items():
        p = folder/name
        require(p.resolve() == p and len(data) <= 128*1024, "Invalid report location or size.")
        if write:
            require(not p.exists(), f"Refusing to overwrite {name}.")
        else:
            require(p.is_file(), f"Missing {name}.")
    if write:
        for name, data in files.items():
            with (folder/name).open("xb") as stream:
                stream.write(data)
    saved = {name: (folder/name).read_bytes() for name in files}
    if compare_only:
        old = freeze_p1.read_json(saved[JSON])
        require(saved == render(old), "Stored report files disagree.")
        for key, value in report["source"].items():
            print(f"{key} stored={old['source'][key]} bundle={value}")
        if report["source"]["resultBundleSha256"] == old["source"]["resultBundleSha256"]:
            require(saved == files, "Report differs from the same evidence.")
        else:
            for key in ("computeVersion", "frameworkVersion", "dataSha256", "frozenSha256", "gateCsvSha256"):
                require(report["source"][key] == old["source"][key], "Incompatible rerun.")
            require(same(old["gate"], report["gate"]), "Gate changed.")
            for earlier, now in zip(old["runs"], report["runs"], strict=True):
                require(set(earlier) == set(now), "Row fields changed.")
                for key in now:
                    if key not in ("recallSeconds", "auditSeconds"):
                        require(same(earlier[key], now[key], 1e-5 if key in GAPS else 0),
                                f"Scenario {now['index']}: {key} changed.")
    else:
        require(saved == files, "Written reports differ from the evidence.")
    print("Reproduced 6 controls, 20 scenarios, layouts, motion sequences and all four conditions.")
    print("Preliminary local gate 2:", "qualified" if report["gate"]["qualified"] else "not qualified")
    print(json.dumps(report["gate"]))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--bundle", type=Path)
    mode.add_argument("--compare", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    try:
        reports(args.compare or args.bundle, args.write, args.compare is not None)
    except (OSError, ValueError, TypeError, KeyError, IndexError, ArithmeticError, BadZipFile, csv.Error) as exc:
        parser.exit(1, f"Report rejected ({type(exc).__name__}): {exc}\n")


if __name__ == "__main__":
    main()
