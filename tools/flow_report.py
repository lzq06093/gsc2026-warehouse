"""Read-only S9 evidence checks and deterministic, rank-only gate-three reports."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import package_t1 as package
import run_local as local
import reference_flow_gate as ref
from freeze_p1 import members, read_json, require

ROOT = package.ROOT
RELEASE = ref.FLOW_RELEASE
COMPUTE = "c3b1eaf4a9f9d47c8"
FRAMEWORK = "fb74aeca1d133477c"
NAMES = [f"f{i:02d}" for i in range(1, 21)]+["gate"]
REPORTS = ("p3_flow_runs.csv", "p3_flow.json", "p3_flow.md")


def digest(lines):
    return local.sha(("".join(row+"\n" for row in lines)).encode("ascii"))


def validate(summary, version, computation, expected=None):
    require(isinstance(summary, dict) and set(summary) == local.SUMMARY_FIELDS
            and version == RELEASE == summary["codeVersion"] and summary["stage"] == "S9"
            and summary["frameworkVersion"] == FRAMEWORK and computation == COMPUTE == summary["computeVersion"]
            and summary["selectionMode"] == "explicit" and summary["status"] == "COMPLETE"
            and summary["reviewRequired"] is True and isinstance(summary["previousStagesComplete"], bool)
            and all(type(summary[k]) is int and summary[k] >= 0 for k in ("attempted", "reused", "remaining"))
            and summary["remaining"] == 0 and summary["attempted"]+summary["reused"] == len(NAMES)
            and all(local.number(summary[k]) and summary[k] >= 0 for k in ("priorSeconds", "secondsBeforeExport"))
            and all(isinstance(summary[k], str) and summary[k] for k in ("matlabVersion", "platform")),
            "Incomplete or incompatible S9 summary.")
    probes = summary["probes"]
    require(isinstance(probes, list) and len(probes) == len(NAMES), "Expected 20 flow cases and gate.")
    seen, checks = set(), []
    for i, (p, name) in enumerate(zip(probes, NAMES, strict=True), 1):
        require(isinstance(p, dict) and set(p) == local.RECORD_FIELDS and p["name"] == name
                and p["status"] == "passed" and p["halted"] is False and p["diagnostic"] == ""
                and local.number(p["seconds"]) and p["seconds"] >= 0 and type(p["interruptions"]) is int
                and p["interruptions"] in (0, 1) and isinstance(p["attemptId"], str)
                and p["attemptId"] and p["attemptId"] not in seen
                and all(p[k] == summary[k] for k in ("codeVersion", "computeVersion", "stage",
                                                     "frameworkVersion", "matlabVersion", "platform")),
                f"Invalid S9 checkpoint {name}.")
        seen.add(p["attemptId"])
        if name == "gate":
            break
        row = p["details"]
        require(set(row) == {"index", "series", "data", "stalled", "diagnostic", "matched", "difference"}
                and row["index"] == i and row["series"] == ref.SERIES
                and type(row["matched"]) is bool and type(row["stalled"]) is bool,
                f"Invalid scenario {i}.")
        if row["stalled"]:
            require(row["diagnostic"] and not row["matched"] and not row["data"], f"Invalid stall {i}")
            checks.append([False]*6)
            continue
        d = ref.normalized(row["data"])
        plan = d["plan"]
        require(plan["index"] == i and plan["series"] == ref.SERIES and plan["ranks"]
                and plan["ranks"]+plan["removed"] == ref.rank_list(i, ref.SERIES)
                and plan["desired"] == list(ref.targets(i))
                and plan["stock"] == (i in ref.STOCK) and row["diagnostic"] == ""
                and row["matched"] == (row["difference"] == ""), f"Scenario {i} protocol mismatch.")
        ids = [f"O{n:02d}-{b:03d}" for n, order in enumerate(d["report"]["orders"], 1)
               for b in range(1, order["boxes"]+1)]
        require(ids == d["ids"] and len(plan["ranks"]) == len(d["report"]["orders"])
                and len(ids) <= 400 and sorted(d["arrivals"]) == list(range(10, len(ids)*10+1, 10)),
                f"Scenario {i} input mismatch.")
        ref.replay(d)
        computed = ref.conditions(d, row["matched"])
        require(ref.packing.same(d["conditions"], computed), f"Scenario {i} conditions differ.")
        if expected is not None:
            control = read_json((expected/(name+".json")).read_bytes())
            changed = ref.difference(d, control)
            require(row["matched"] == (not changed) and (not changed or row["difference"].split(".")[0] == changed),
                    f"Scenario {i} external match flag differs.")
            if not changed:
                ref.compare(row["data"], control)
        checks.append(computed)
    failed = [s for s, vector in enumerate(checks, 1) if not all(vector)]
    gate = dict(series=ref.SERIES, checks=checks, conditions=[all(c) for c in zip(*checks)],
                qualified=not failed, failed=failed)
    observed = dict(probes[-1]["details"])
    observed["failed"] = ref.items(observed["failed"])
    require(ref.packing.same(observed, gate), "Invalid S9 verdict.")
    return gate


def code_check(proof):
    # Later warehouses may have another S9 computation. Validate the archived bytes.
    archive = ROOT/"dist"/f"p1_code_{RELEASE}.zip"
    require(archive.resolve() == archive and archive.is_file(), "Missing original S9 code archive.")
    payload = archive.read_bytes()
    require(local.sha(payload) == proof["codeZipSha256"], "S9 code checksum mismatch.")
    with ZipFile(io.BytesIO(payload)) as code:
        require(len(code.namelist()) == len(set(code.namelist())) and code.testzip() is None, "Bad code ZIP.")
        manifest = read_json(code.read("stage_versions.json"))
        require(code.read("src/+rap/codeVersion.m") == version_text(manifest), "Wrong version labels.")
        require(local.sha(code.read(package.FROZEN)) == package.FROZEN_SHA, "Frozen plan changed.")
        for spec, label in ((manifest["framework"], FRAMEWORK), (manifest["stages"]["S9"], COMPUTE)):
            h = hashlib.sha256()

            def add(x):
                h.update(len(x).to_bytes(8, "big"))
                h.update(x)

            if "revision" in spec:
                add(b"revision")
                add(str(spec["revision"]).encode("ascii"))
            for path in spec["files"]:
                add(path.encode("utf-8"))
                add(code.read(path))
            require(h.hexdigest() == spec["sha256"] and label == spec.get("computeVersion", spec.get("version"))
                    and h.hexdigest()[:16] == label[1:], "Archived S9 dependencies changed.")


def version_text(manifest):
    text = package.code_version_text(manifest)
    return text.replace('value = "'+package.RELEASE+'";', 'value = "'+RELEASE+'";').encode("ascii")


def open_bundle(bundle):
    require(bundle.resolve() == bundle.absolute() and bundle.is_file(), "Missing or redirected bundle.")
    with ZipFile(bundle) as outer:
        names = members(outer)
        require(len(names) == 4 and "SHA256SUMS.txt" in names, "Invalid S9 evidence members.")
        checks = outer.read("SHA256SUMS.txt").decode("ascii").splitlines()
        require(sorted(checks) == sorted(local.sha(outer.read(n))+"  "+n for n in names-{"SHA256SUMS.txt"}),
                "S9 checksum mismatch.")
        records = [n for n in names if n.startswith("run-") and n.endswith(".json")]
        require(len(records) == 1, "Missing S9 run.")
        proof = read_json(outer.read(records[0]))
        run, archive = proof["run_id"], proof["result_zip"]
        require(names == {f"run-{run}.json", f"batch-{run}.log", archive, "SHA256SUMS.txt"}
                and archive.startswith(f"results_{RELEASE}_S9_") and archive.endswith("_JST.zip"),
                "Run and archive identity mismatch.")
        require(proof["stage"] == "S9" and proof["computeVersion"] == COMPUTE and proof["codeVersion"] == RELEASE
                and proof["local_dev_check"] is True and proof["s9_complete"] is True
                and proof["timed_out"] is False and proof["official"] is False and proof["reasons"] == []
                and local._number_equals(proof["matlab_exit"], 0)
                and proof["inputSha256Before"] == proof["inputSha256After"] == local.DATA_SHA256,
                "Expected completed local S9 evidence with unchanged input.")
        code_check(proof)
        with ZipFile(io.BytesIO(outer.read(archive))) as inner:
            names = members(inner)
            require("summary.json" in names and local.DATA_NAME not in names, "Bad S9 result list.")
            summary = read_json(inner.read("summary.json"))
    require(summary["resultZip"] == archive and all(proof[k] == summary[k] for k in
            ("stage", "codeVersion", "computeVersion", "matlabVersion", "platform", "previousStagesComplete")),
            "Result and run metadata differ.")
    gate = validate(summary, RELEASE, COMPUTE)
    require(ref.packing.same(proof["gate"], gate), "S9 report disagrees with checkpoints.")
    return summary, gate


def rebuild(bundle):
    summary, gate = open_bundle(bundle)
    folder = ROOT/"out"/("flow-verify-"+local.now().strftime("%Y%m%d-%H%M%S-%f-JST"))
    ref.export(ref.dataset(ROOT/"data"/"raw"/local.DATA_NAME, ref.SERIES), ref.SERIES, folder)
    validate(summary, RELEASE, COMPUTE, folder)
    print(f"Independent S9 reconstruction checked. Qualified={gate['qualified']} failed={gate['failed']}")


def row_details(row):
    if row["stalled"]:
        return dict(index=row["index"], stalled=True, failed=[1, 2, 3, 4, 5, 6])
    d = ref.normalized(row["data"])
    plan, report, audits = d["plan"], d["report"], d["checks"]
    rejected = [dict(box=i+1, reason=reason) for i, reason in enumerate(d["rejected"]) if reason]
    picked = []
    for q, a in zip(d["choices"], d["requests"], strict=True):
        picked.append(dict(wanted=ref.PLACES[q[0]-1], actual=ref.PLACES[q[1]-1], box=q[2], startS=q[3],
                           endS=q[4], timeS=q[5], candidates=q[6], selected=q[7], state=a["state"],
                           waitS=None if a["endedS"] is None else a["endedS"]-a["timeS"]))
    end = report["endS"]
    busy = {group: [a["busyS"] for a in report[key]] for group, key in
            (("door", "doorArms"), ("rack", "rackArms"), ("station", "arms"))}
    busy["robot"] = report["busyS"]
    use = {key: [round(n/end, 9) for n in values] for key, values in busy.items()}
    facts = {k: audits[k] for k in ("lost", "duplicate", "collisions", "unstable", "mismatches", "poses",
                                    "replayed", "ticks", "firstBadS")}
    reject_codes = [i for i, x in enumerate(d["conditions"], 1) if not x]
    return dict(index=row["index"], mode="stock" if plan["stock"] else "through", ranks=plan["ranks"],
                dropped=plan["removed"], boxes=len(d["ids"]), endS=end, events=len(d["events"]), jobs=len(d["jobs"]),
                eventsSha256=digest(d["events"]), jobsSha256=digest(d["jobs"]), decksSha256=digest(d["decks"]),
                tracksSha256=digest(d["tracks"]), checks=d["conditions"], failed=reject_codes, audit=facts,
                rejected=rejected, recalls=picked, orders=[dict(rank=k, state=a["state"], lateS=a["lateS"],
                    shipped=a["shipped"], human=a["withHuman"]) for k, a in
                    zip(plan["ranks"], report["orders"], strict=True)], problems=report["problems"],
                extraPallets=report["recalls"]["extraPallets"], splits=report["recalls"]["splitPallets"],
                busyS=busy, utilization=use, difference=row["difference"], stalled=False)


def write_text(values):
    return " ".join(str(x) for x in values) or "-"


def documents(summary, gate):
    rows = [row_details(p["details"]) for p in summary["probes"][:-1]]
    content = dict(schema="flow/1", release=RELEASE, computeVersion=COMPUTE, official=False, gate=gate, rows=rows)
    stream = io.StringIO(newline="")
    fields = list(dict.fromkeys(k for row in rows for k in row))
    table = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    table.writeheader()
    for row in rows:
        table.writerow({k: json.dumps(v, separators=(",", ":")) if isinstance(v, (list, dict)) else v
                        for k, v in row.items()})
    result = "qualified" if gate["qualified"] else "not qualified"
    md = ["# Gate 3 | Local development", "", f"**{result}** at {RELEASE} / {COMPUTE}.",
          "Formal GitHub Actions evaluation is pending. These cases cannot rule out other stalls.",
          "Order numbers are gate ranks. Box numbers are 1-based indices within each scenario.",
          "Checks in order: completion, conservation, physical audit, recalls, ordinary service, agreement.",
          "", "| Case | Mode | Ranks | Omitted | Boxes | End (s) | Events | Trips | Failed checks |",
          "|---:|---|---|---|---:|---:|---:|---:|---|"]
    for row in rows:
        i = row["index"]
        if row["stalled"]:
            md.append(f"| {i} | stalled | - | - | - | - | - | - | all |")
            continue
        md.append(f"| {i} | {row['mode']} | {write_text(row['ranks'])} | {write_text(row['dropped'])} | "
                  f"{row['boxes']} | {row['endS']} | {row['events']} | {row['jobs']} | {write_text(row['failed'])} |")
    for r in rows:
        md.extend(["", f"## Case {r['index']}", ""])
        if r["stalled"]:
            md.append("Warehouse stalled. No completed ledger is available.")
            continue
        rejected = write_text(f"{a['box']} ({a['reason']})" for a in r["rejected"])
        md.extend([f"- Rejected at intake: {rejected}.",
                   "- Gate rank / state / seconds late: "+write_text(
                       f"{x['rank']}/{x['state']}/{x['lateS']}" for x in r["orders"])+".",
                   f"- Additional pallets: {r['extraPallets']}. Splits: {r['splits']}.",
                   "- Busy percentages in equipment order over the whole run"])
        for key, pct in r["utilization"].items():
            md.append(f"  - {key}: "+write_text(f"{100*x:.3f}" for x in pct))
        a = r["audit"]
        md.append(f"- Lost {a['lost']}, duplicates {a['duplicate']}, collisions {a['collisions']}, "
                  f"unstable {a['unstable']}, mismatches {a['mismatches']}. "
                  f"Replayed {a['replayed']} station calls and {a['poses']} poses.")
        for q in r["recalls"]:
            md.append(f"- Box {q['box']} at {q['timeS']} s, {q['wanted']} to {q['actual']}, "
                      f"{q['state']}, elapsed {q['waitS']} s.")
        if r["failed"]:
            md.append(f"- Failed conditions {r['failed']}. First recorded issue {a['firstBadS']}. "
                      f"External difference {r['difference'] or 'none'}.")
    return (stream.getvalue().encode("ascii"), (json.dumps(content, indent=2)+"\n").encode("ascii"),
            ("\n".join(md)+"\n").encode("ascii"))


def process(bundle, write):
    summary, gate = open_bundle(bundle)
    payloads = documents(summary, gate)
    paths = [ROOT/"results"/name for name in REPORTS]
    require(all(len(b) <= 131072 for b in payloads), "Report too large.")
    require(all(p.resolve() == p for p in paths), "Redirected report destination.")
    if write:
        require(not any(p.exists() for p in paths), "Never overwrite a flow report.")
        for path, raw in zip(paths, payloads, strict=True):
            with path.open("xb") as f:
                f.write(raw)
    else:
        for path, raw in zip(paths, payloads, strict=True):
            require(path.read_bytes() == raw, f"Report mismatch: {path.name}")
    print(f"S9 {RELEASE} {COMPUTE} reports={'written' if write else 'identical'} "
          f"qualified={gate['qualified']} failed={gate['failed']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", type=Path)
    mode.add_argument("--compare", type=Path)
    args = parser.parse_args()
    process(args.write or args.compare, args.write is not None)


if __name__ == "__main__":
    main()
