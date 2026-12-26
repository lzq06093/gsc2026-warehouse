"""Side-by-side load pilot and fixed gate replay. Keep gate-three artifacts immutable."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import re

import flow_report
import reference_heavy as h
import reference_flow_gate as flow
import run_local as local
from freeze_p1 import require

ROOT = local.ROOT
BASELINE = ROOT/"results"/"p3_flow.json"
HASH = "5c6231813a2c56515f8ad9c9f05690bdd5d8c7f24b8212a8e4f786c1c045b230"
OUTPUTS = ("p3_heavy.json", "p3_heavy.md")


def fixed(row):
    return [[flow.PLACES.index(q["wanted"])+1, flow.PLACES.index(q["actual"])+1, q["box"],
             q["startS"], q["endS"], q["timeS"], q["candidates"], q["selected"]] for q in row["recalls"]]


def base():
    require(local.file_digest(BASELINE) == HASH, "Gate 3 report changed.")
    return json.loads(BASELINE.read_bytes())["rows"]


def near(source):
    selected = {rank for rank, rows in source.items() if any(h.classify(b)[1] for b in rows)}
    for rank in sorted(selected):
        closest = sorted(set(source)-selected, key=lambda i: (abs(i-rank), i))[:4]
        require(len(closest) == 4, "Insufficient nearest orders.")
        yield rank, sorted([rank, *closest])


def tasks(folder):
    path = ROOT/"data"/"raw"/local.DATA_NAME
    gate = flow.dataset(path, "gate")
    gate.update(flow.dataset(path, "repeat"))
    pilots = flow.dataset(path, "rehearsal")
    for group, source in (("rehearsal", pilots), ("gate", gate)):
        for target, ranks in near(source):
            selection = {k: source[k] for k in ranks}
            yield folder, f"{group}-{target:03d}", selection, ranks, group, 2, []
    for row in base():
        ranks = flow.rank_list(row["index"], "gate")
        yield folder, "f%02d" % row["index"], {k: gate[k] for k in ranks}, ranks, "gate", row["index"], fixed(row)


def model(task):
    folder, name, source, ranks, group, scenario, choices, enabled = task
    temporary = flow.rank_list(scenario, group)
    prepared, plan = flow.inputs(dict(zip(temporary, (source[r] for r in ranks), strict=True)), scenario, group)
    if not name.startswith("f"):
        require(len(plan["ranks"]) == 5, "Pilot order cap.")
        plan["ranks"] = ranks
    selected = plan["ranks"]
    marked = [any(h.classify(b)[1] for b in source[k]) for k in selected]
    orders = {f"O{j:02d}" for j, v in enumerate(marked, 1) if v}
    durations = {order["orderId"]: 0 for order in prepared["orders"]}

    def service(arm, owner, seconds):
        if arm == h.ARM:
            durations[owner] += seconds

    reference = flow.build(source, scenario, group, prepared=(prepared, plan), fixed=choices,
                           zone=h.Zone if enabled else None, service=service)
    ordinary = sum(count for key, count in durations.items() if key not in orders)
    require(sum(durations.values()) == reference["report"]["arms"][h.ARM-1]["busyS"], "Unattributed busy time.")
    reference["heavyControl"] = dict(mask=marked, ordinaryS=ordinary)
    suffix = "on" if enabled else "off"
    with (folder/(name+"-"+suffix+".json")).open("x", encoding="ascii", newline="\n") as f:
        json.dump(reference, f, separators=(",", ":"), allow_nan=False)
    return name, suffix, len(reference["events"]), len(reference["jobs"])


def prepare(folder):
    folder.mkdir(exist_ok=False, parents=True)
    jobs = list(tasks(folder))
    with ProcessPoolExecutor(max_workers=6) as pool:
        for label, state, events, trips in pool.map(model, [(*j, enabled) for j in jobs for enabled in (False, True)]):
            print(f"{label} {state} events={events} jobs={trips}", flush=True)
    require(local.file_digest(ROOT/"data"/"raw"/local.DATA_NAME) == local.DATA_SHA256, "Input changed.")


def summarize(data, expected, tag, enabled):
    d = h.check(data, expected, fixed=True)
    mask = expected["heavyControl"]["mask"]
    ordinary = expected["heavyControl"]["ordinaryS"]
    report = d["report"]
    busy = report["arms"][h.ARM-1]["busyS"]
    if enabled:
        zone = report["heavyZone"]
        require(mask == zone["heavyOrders"] and ordinary == zone["ordinaryS"], "Service attribution.")
    starts = {}
    for record in d["events"]:
        _, t, kind, _, b, *_ = record.split("|")
        if kind == "Place":
            starts.setdefault(b.split("-")[0], int(t))
    entries, past = [], 0
    for rank, is_big, o in zip(d["plan"]["ranks"], mask, report["orders"], strict=True):
        arrivals = d["arrivals"][past:past+o["boxes"]]
        past += o["boxes"]
        first = starts.get(o["orderId"])
        ready = max(d["plan"]["knownS"], max(arrivals))
        entries.append(dict(rank=rank, heavy=is_big, readyS=ready, releaseS=o["releaseS"],
                            firstPlacedS=first, waitS=max(0, first-ready) if first is not None else None,
                            closedS=o["closedS"], shippedS=o["shippedS"], state=o["state"]))
    return dict(orders=entries, endS=report["endS"], events=len(d["events"]), trips=len(d["jobs"]),
                eventHash=flow_report.digest(d["events"]), jobHash=flow_report.digest(d["jobs"]),
                deckHash=flow_report.digest(d["decks"]), trackHash=flow_report.digest(d["tracks"]),
                rejected=sum(bool(x) for x in d["rejected"]), manual=sum(x["withHuman"] for x in report["orders"]),
                armBusyS=busy, utilization=round(busy/report["endS"], 9), ordinaryS=ordinary,
                ordinaryShare=round(ordinary/busy, 9) if busy else None, checks=d["conditions"],
                topDown=sum(bool(x.get("topDown")) for x in d["calls"]),
                returned=report["recalls"]["completed"], steps=sum(
                    len(flow.items(x["steps"])) for x in d["calls"] if x.get("topDown")))


def match(refs, dirs):
    found = {}
    for path in dirs:
        for file in path.glob("*.json"):
            require(file.name not in found, "Duplicated local result.")
            found[file.name] = file
    files = {p.name for p in refs.glob("*.json")}
    require(files == set(found), "Incomplete result set.")
    names = sorted({n.rsplit("-", 1)[0] for n in files})
    require({n for n in names if n.startswith("f")} == {f"f{k:02d}" for k in range(1, 21)}, "Gate coverage.")
    require(all(re.fullmatch(r"f\d\d|(?:rehearsal|gate)-\d{3}", n) for n in names), "Unexpected run.")
    baseline = base()
    rows = []
    for tag in names:
        result = dict(case=tag)
        for mode in ("off", "on"):
            key = f"{tag}-{mode}.json"
            d = json.loads(found[key].read_bytes())
            control = json.loads((refs/key).read_bytes())
            result[mode] = summarize(d, control, tag, mode=="on")
            if tag.startswith("f"):
                original = baseline[int(tag[1:])-1]
                require(d["plan"]["ranks"] == original["ranks"] and flow.matrix(d["choices"]) == fixed(original),
                        f"{tag} fixed requests changed.")
                if mode == "off":
                    for name, plural in (("event","events"), ("job","jobs"), ("deck","decks"), ("track","tracks")):
                        require(result[mode][name+"Hash"] == original[plural+"Sha256"], f"{tag} old {name} records changed.")
        rows.append(result)
    return rows


def render(rows):
    doc = dict(schema="heavy/1", baselineSha256=HASH, official=False, rows=rows)
    md = ["# Heavy-zone pilot | Local only", "",
          "The input contains very few heavy boxes. This describes the tested schedules only. "
          "The model checks static payload and torque. Large-arm reach and collisions are unverified.",
          "Each pilot pairs one heavy order with its four closest ordinary ranks in the same group. "
          "The fixed f cases reuse the original gate requests. Overlapping groups count occurrences.",
          "", "## Service by case", "",
          "| Case | Mode | Intake rejected | Other manual boxes | Arm 3 busy | Ordinary share of busy time | "
          "Top-down calls | Completed requests | Failed checks |",
          "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for r in rows:
        for mode in ("off", "on"):
            a = r[mode]
            share = a["ordinaryShare"]
            text = "idle" if share is None else f"{share:.2%}"
            failed = " ".join(str(k) for k, check in enumerate(a["checks"], 1) if not check)
            md.append(f"| {r['case']} | {mode} | {a['rejected']} | {a['manual']} | {a['utilization']:.2%} | "
                      f"{text} | {a['topDown']} | {a['returned']} | {failed or '-'} |")
    md.extend(["", "## Order clocks in seconds", "",
               "The wait ends at first placement and begins at the later of order notice or last arrival. "
               "Ordinary work excludes every task on an order containing a heavy box, including exchanges.",
               "", "| Case | Rank | Heavy | Wait off / on | Closed off / on | Shipped off / on |",
               "|---|---:|---|---:|---:|---:|"])
    for r in rows:
        for a,b in zip(r["off"]["orders"], r["on"]["orders"], strict=True):
            require((a["rank"],a["heavy"]) == (b["rank"],b["heavy"]), "Pairing differs.")
            col = [f"{a[k]} / {b[k]}" for k in ("waitS", "closedS", "shippedS")]
            md.append(f"| {r['case']} | {a['rank']} | {'yes' if a['heavy'] else 'no'} | "+" | ".join(col)+" |")
    return ((json.dumps(doc, separators=(",", ":"))+"\n").encode("ascii"), ("\n".join(md)+"\n").encode("ascii"))


def report(refs, dirs, write):
    values = match(refs, dirs)
    evidence = render(values)
    paths = [ROOT/"results"/p for p in OUTPUTS]
    require(all(p.resolve() == p for p in paths) and all(len(b)<=131072 for b in evidence), "Report path/size.")
    if write:
        require(not any(p.exists() for p in paths), "Report exists.")
    for path, raw in zip(paths, evidence, strict=True):
        if write:
            with path.open("xb") as f:
                f.write(raw)
        else:
            require(path.read_bytes() == raw, f"Mismatch: {path.name}")
    gate = [r for r in values if r["case"].startswith("f")]
    passed = sum(all(r["on"]["checks"]) and r["off"]["rejected"] >= r["on"]["rejected"] for r in gate)
    print(f"Gate records identical with option off: {len(gate)}. Enabled checks and intake: {passed}/20.")
    for group, rows in (("fixed", gate), ("pilot", [r for r in values if r not in gate])):
        for key in ("off", "on"):
            fields = ("rejected", "manual", "armBusyS", "ordinaryS", "topDown", "steps", "returned", "events", "trips")
            print(group, key, len(rows), {k: sum(r[key][k] for r in rows) for k in fields})


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare", type=Path)
    mode.add_argument("--compare", nargs="+", type=Path)
    mode.add_argument("--write", nargs="+", type=Path)
    args = cli.parse_args()
    if args.prepare:
        prepare(args.prepare)
    else:
        paths = args.compare or args.write
        report(paths[0], paths[1:], bool(args.write))


if __name__ == "__main__":
    main()
