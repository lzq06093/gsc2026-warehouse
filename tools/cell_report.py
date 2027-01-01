"""Reproduce S8 timing from the verified v29 regression of the second evaluation."""
from __future__ import annotations

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
import io
import json
import os
from pathlib import Path
from statistics import median
from zipfile import BadZipFile

import freeze_p1
from freeze_p1 import require
import package_t1 as pkg
import reference_cell as ref
import run_local as local

ROOT = pkg.ROOT
ROUTES = "T2_v29_S7_local_results.zip"
ROUTE_VERSION = "c1709230b687edfeb"
# The byte digest of the new ZIP is known only after S7. Pin the entire
# reviewed v25 payload independently, excluding only the two runtime fields.
DETAILS_DIGEST = "cb0e957f91934f5c1377c68f7cee8fbcc0da99be2d86a47ae738a4ee93320797"
CSV, JSON, MD = "p2_cell_runs.csv", "p2_cell.json", "p2_cell.md"
JOBS = tuple(f"c{i:02}" for i in range(1, 6))+tuple(f"r{i:02}" for i in range(1, 21))
TIERS = ("lower", "middle", "upper")
COUNTS = ("samples", "grips", "releases", "settleSamples", "gripSamples", "releaseSamples")
FIELDS = {*COUNTS, "timeS", "idealS", "outcome", "toolMm", "lateralMm", "speedRatio", "rowEnds", "finalDeg"}


def close(a, b, tolerance):
    return local.number(a) and local.number(b) and abs(a-b) <= tolerance


def route_digest():
    """Use the published S7 source, or its pre-publication checksum during regression."""
    report = ROOT/"results"/"p2_recall.json"
    pin = ROOT/"dist"/(ROUTES+".sha256")
    source = freeze_p1.read_json(report.read_bytes())["source"] if report.is_file() else {}
    if source.get("codeVersion") == "v29":
        require(source["computeVersion"] == ROUTE_VERSION, "Wrong S7 report computation.")
        digest = source["resultBundleSha256"]
        if pin.exists():
            require(pin.read_text(encoding="ascii").strip() == digest, "S7 archive registration differs.")
        return digest
    require(pin.resolve() == pin and pin.is_file(), "Missing pre-publication S7 checksum.")
    return pin.read_text(encoding="ascii").strip()


def route_details(summary):
    records = [{k: v for k, v in probe["details"].items() if k not in ("recallSeconds", "auditSeconds")}
               for probe in summary["probes"]]
    return local.sha(json.dumps(records, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def routes():
    """Only local regression may open the original v29 bundles."""
    require(os.environ.get("GITHUB_ACTIONS") != "true", "Hosted S8 requires the current S7 artifact.")
    payload = (ROOT/"dist"/ROUTES).read_bytes()
    require(local.sha(payload) == route_digest(), "Expected the reviewed second recall archive.")
    proof, summary = freeze_p1.verified_result(payload, "S7")
    require(proof["codeVersion"] == "v29" and summary["status"] == "COMPLETE"
            and proof["computeVersion"] == ROUTE_VERSION, "Wrong route release.")
    return reviewed_routes(summary)


def reviewed_routes(summary):
    """Pin the reviewed content independently of any archive and its runtime measurements."""
    require(route_details(summary) == DETAILS_DIGEST, "Regression differs from reviewed S7 details.")
    selected = summary["probes"][6:-1]
    require(len(selected) == 20 and all(p["name"] == JOBS[5+i] and p["status"] == "passed"
            for i, p in enumerate(selected)), "Invalid route inventory.")
    return [p["details"] for p in selected]


def reconstruct(d):
    rows = ref.table(d["steps"])
    result = ref.episode(rows)
    result.update(table=[[r.step, r.name, int(r.line), r.length, r.duration, r.action] for r in rows],
                  end=list(rows[-1].b), moves=sum(bool(t["boxNumber"]) for t in d["steps"]),
                  added=d["counts"]["NewPallet"], scenario=d["scenario"])
    return result


def control(index):
    case = ref.synthetic(ref.NAMES[index])
    case.update(scenario=dict(index=index+1, label=case["name"]),
                moves=sum(t[-1] == 1 for t in case["table"]), added=int(case["recall"] == "H"))
    return case


def within(report, expected):
    return (report["outcome"] == "done" and report["grips"] == report["releases"] == expected["moves"]
            and max(abs(x-y) for x, y in zip(report["finalDeg"], expected["end"], strict=True)) <= ref.P.settleDeg
            and report["toolMm"] <= 1 and report["lateralMm"] <= 0.5 and report["speedRatio"] < 1)


def check(d, expected, name):
    def test(ok, field):
        require(ok, f"{name} differs at {field}.")
    test(set(d) == {"scenario", "moves", "added", "matched", "report", "jointErrorDeg", "blocks",
                    "simSeconds", "loopSeconds", "trace", "leg", "segments"}, "record layout")
    for key in ("scenario", "moves", "added"):
        test(d[key] == expected[key], key)
    test(all(local.number(d[k]) and d[k] >= 0 for k in ("simSeconds", "loopSeconds", "jointErrorDeg"))
         and d["jointErrorDeg"] <= 1e-9, "loop comparison")
    b = d["blocks"]
    test(set(b) == {"top", "inclusive", "nonvirtual"} and all(type(n) is int for n in b.values())
         and 0 < b["top"] <= 14 and 0 < b["nonvirtual"] <= b["inclusive"] <= 1000, "model size")
    table = expected["table"]
    test(len(d["segments"]) == len(d["leg"]) == len(table), "row count")
    for i, (row, leg, target) in enumerate(zip(d["segments"], d["leg"], table, strict=True), 1):
        test(len(row) == 5 and [row[0], leg, row[1]] == target[:3] and row[4] == target[5]
             and close(row[2], target[3], 1e-5) and close(row[3], target[4], 1e-9), f"segment {i}")
    r = d["report"]
    test(set(r) == FIELDS and r["outcome"] == expected["outcome"], "outcome")
    for k in COUNTS:
        test(type(r[k]) is int and r[k] == expected[k], k)
    test(r["rowEnds"] == expected["rowEnds"] and all(x is None or type(x) is int for x in r["rowEnds"]),
         "completion samples")
    for k in ("timeS", "idealS", "toolMm", "lateralMm", "speedRatio"):
        test(close(r[k], expected[k], 1e-9 if k.endswith("S") else 1e-6), k)
    test(len(r["finalDeg"]) == 6 and all(close(x, y, 1e-5)
         for x, y in zip(r["finalDeg"], expected["finalDeg"])), "final joints")
    test(len(d["trace"]) == len(expected["trace"]), "trace size")
    for point, target in zip(d["trace"], expected["trace"], strict=True):
        test(len(point) == 10 and point[:4] == target[:4] and all(close(x, y, 1e-5)
             for x, y in zip(point[4:], target[4:])), "sample trace")
    control_job = name.startswith("c")
    test(d["matched"] is (control_job or within(r, expected)), "limit flags")


def validate(summary, version, *, release=pkg.RELEASE, verified_s7=None):
    m = pkg.load_manifest()
    require(isinstance(summary, dict) and set(summary) == local.SUMMARY_FIELDS
            and summary["codeVersion"] == version == release and summary["stage"] == "S8"
            and summary["status"] == "COMPLETE" and summary["selectionMode"] == "explicit"
            and summary["computeVersion"] == m["stages"]["S8"]["computeVersion"]
            and summary["frameworkVersion"] == m["framework"]["version"]
            and all(type(summary[k]) is int and summary[k] >= 0 for k in ("attempted", "reused", "remaining"))
            and summary["remaining"] == 0 and summary["attempted"]+summary["reused"] == len(JOBS)
            and summary["reviewRequired"] is True and type(summary["previousStagesComplete"]) is bool
            and all(local.number(summary[k]) and summary[k] >= 0 for k in ("priorSeconds", "secondsBeforeExport"))
            and all(isinstance(summary[k], str) and summary[k] for k in ("matlabVersion", "platform"))
            and len(summary["probes"]) == len(JOBS), "Incomplete or incompatible S8 evidence.")
    seen = set()
    for job, record in zip(JOBS, summary["probes"], strict=True):
        require(isinstance(record, dict) and set(record) == local.RECORD_FIELDS
                and record["status"] == "passed" and record["name"] == job and record["diagnostic"] == ""
                and record["halted"] is False and type(record["interruptions"]) is int
                and record["interruptions"] in (0, 1) and local.number(record["seconds"]) and record["seconds"] >= 0
                and all(record[k] == summary[k] for k in ("stage", "frameworkVersion", "computeVersion",
                                                        "codeVersion", "platform", "matlabVersion"))
                and isinstance(record["attemptId"], str) and record["attemptId"]
                and record["attemptId"] not in seen, "Invalid checkpoint "+job)
        seen.add(record["attemptId"])
    originals = routes() if verified_s7 is None else reviewed_routes(verified_s7)
    with ProcessPoolExecutor(max_workers=8) as pool:
        jobs = [pool.submit(control, i) for i in range(5)]
        jobs.extend(pool.submit(reconstruct, d) for d in originals)
        for item, future in zip(summary["probes"], jobs, strict=True):
            check(item["details"], future.result(), item["name"])


def public(d):
    r = d["report"]
    a = d["scenario"]
    return dict(index=a["index"], tier=a["tier"], orderIndex=a["orderIndex"], moves=d["moves"],
                added=d["added"], timeS=r["timeS"], idealS=r["idealS"],
                settleS=r["settleSamples"]*ref.DT, gripS=r["gripSamples"]*ref.DT,
                releaseS=r["releaseSamples"]*ref.DT, toolMm=r["toolMm"], lateralMm=r["lateralMm"],
                speedRatio=r["speedRatio"], outcome=r["outcome"], matched=d["matched"])


def aggregate(rows):
    result = {}
    for tier in TIERS:
        times = [x["timeS"] for x in rows if x["tier"] == tier]
        result[tier] = dict(shortest=min(times), median=median(times), longest=max(times))
    return result


def render(report):
    rows = report["runs"]
    stream = io.StringIO(newline="")
    w = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    csv_data = stream.getvalue().encode("ascii")
    report = dict(report, csvSha256=local.sha(csv_data))
    hits = sum(r["matched"] for r in rows)
    lines = ["# Simulated recall times in the UR20 cell", "",
             f"{hits} of {len(rows)} scenarios meet all model checks. This is a model check, not a new gate.", "",
             "Speeds are settings and servo response is assumed. No measured cycle times are available. "
             "Pallet exchange, transport robots, vision and computation are excluded. "
             "These twenty scenarios do not represent general performance.", "",
             "Time is in seconds. Each phase column counts time spent in that state. "
             "Ideal time sums the continuous profiles. Discrete motion rounds each profile up to a tick. "
             "Order is the rank within the 200 gate orders. Errors are in millimeters.", "",
             "| Tier | Shortest | Median | Longest |", "|---|---:|---:|---:|"]
    for tier, r in report["times"].items():
        lines.append(f"| {tier} | {r['shortest']:.3f} | {r['median']:.3f} | {r['longest']:.3f} |")
    lines += ["", "| Case | Tier | Order | Moves | Extra pallets | Time | Ideal | Settle | Grip | Release | "
              "Tool | Lateral | Speed ratio | Result |", "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for r in rows:
        lines.append(f"| {r['index']} | {r['tier']} | {r['orderIndex']} | {r['moves']} | {r['added']} | "
                     f"{r['timeS']:.3f} | {r['idealS']:.6f} | {r['settleS']:.3f} | {r['gripS']:.3f} | "
                     f"{r['releaseS']:.3f} | {r['toolMm']:.6f} | {r['lateralMm']:.6f} | "
                     f"{r['speedRatio']:.6f} | {'pass' if r['matched'] else 'review'} |")
    return {CSV: csv_data, JSON: (json.dumps(report, indent=2, allow_nan=False)+"\n").encode("ascii"),
            MD: ("\n".join(lines)+"\n").encode("ascii")}


def build_report(bundle, write=False):
    raw = Path(bundle).read_bytes()
    proof, summary = freeze_p1.verified_result(raw, "S8", write=write)
    validate(summary, proof["codeVersion"], release=proof["codeVersion"])
    rows = [public(x["details"]) for x in summary["probes"][5:]]
    require(proof.get("allWithinLimits") is all(x["matched"] for x in rows), "Inconsistent launcher checks.")
    source = dict(codeVersion=proof["codeVersion"], computeVersion=proof["computeVersion"],
                  codeZipSha256=proof["codeZipSha256"], resultSha256=local.sha(raw), routeSha256=route_digest(),
                  frameworkVersion=summary["frameworkVersion"], matlabVersion=proof["matlabVersion"])
    report = dict(schema="p2_cell/1", source=source, runs=rows, times=aggregate(rows))
    return report


def reports(bundle, write=False):
    report = build_report(bundle, write)
    rows = report["runs"]
    data = render(report)
    folder = ROOT/"results"
    require(folder.is_dir() and folder.resolve() == folder, "Invalid report folder.")
    for name, content in data.items():
        path = folder/name
        require(path.resolve() == path and len(content) <= 128*1024, "Invalid report file or size.")
        require(not path.exists() if write else path.is_file(), "Unexpected report state for "+name)
    if write:
        for name, content in data.items():
            with (folder/name).open("xb") as stream:
                stream.write(content)
    for name, content in data.items():
        require((folder/name).read_bytes() == content, "Reconstructed file differs: "+name)
    print("Reproduced five controls and twenty v29 trajectories, including every segment end sample.")
    print(f"Within limits: {sum(x['matched'] for x in rows)}/20.")
    print(json.dumps(report["times"]))


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--bundle", type=Path)
    mode.add_argument("--compare", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args(argv)
    if args.write and args.compare:
        cli.error("Comparison is read-only.")
    try:
        reports(args.bundle or args.compare, args.write)
    except (ValueError, OSError, KeyError, IndexError, TypeError, ArithmeticError, BadZipFile) as exc:
        cli.exit(1, f"Rejected S8 evidence: {exc}\n")


if __name__ == "__main__":
    main()
