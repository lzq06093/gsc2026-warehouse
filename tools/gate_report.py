"""Verify S6 evidence, rebuild summaries or compare a rerun without writing."""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal, InvalidOperation
import io
import json
import math
from pathlib import Path
import re
from zipfile import BadZipFile, ZipFile

import archived_prefix
import freeze_p1
from freeze_p1 import require
from package_t1 import ROOT, FROZEN_SHA
import run_local as local

CSV = "p1_gate_runs.csv"
JSON = "p1_gate.json"
MD = "p1_gate.md"
HEADER = ["gateIndex", "configId", "pallets", "erc"]
SOURCE = ("codeVersion", "computeVersion", "frameworkVersion", "matlabVersion", "platform",
          "codeZipSha256", "resultBundleSha256", "dataSha256", "frozenSha256", "csvSha256", "simpleRule")


def csv_bytes(payload, proof):
    # Decode again as decimal to retain every ERC digit supplied by MATLAB.
    with ZipFile(io.BytesIO(payload)) as outer, ZipFile(io.BytesIO(outer.read(proof["result_zip"]))) as inner:
        summary = json.loads(inner.read("summary.json"), parse_float=Decimal)
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for i, probe in enumerate(summary["probes"][:-1], 1):
        d = probe["details"]
        for name, pallets, erc in zip(d["configId"], d["pallets"], d["erc"], strict=True):
            writer.writerow((i, name, int(pallets), erc))
    return buf.getvalue().encode("ascii")


def parse_csv(content, source, *, compare_stored=False):
    require(set(source) == set(SOURCE) and all(isinstance(v, str) and v for v in source.values()),
            "Invalid source record.")
    require(all(re.fullmatch("[0-9a-f]{64}", v) for k, v in source.items() if k.endswith("Sha256")),
            "Invalid source checksum.")
    require(source["simpleRule"] in ("B1", "B2"), "Invalid simple rule.")
    # Only the stored side of a cross-release comparison can have different provenance.
    # Always validate the candidate against its archive and each CSV against its own hash.
    if not compare_stored:
        require(source["frozenSha256"] == FROZEN_SHA, "Invalid frozen source.")
    require(local.sha(content) == source["csvSha256"], "CSV checksum mismatch.")
    records = list(csv.reader(io.StringIO(content.decode("ascii"), newline=""), strict=True))
    require(len(records) == 3401 and records[0] == HEADER, "Invalid CSV header or length.")
    labels = [r[1] for r in records[1:18]]
    catalog = list(local.reference_compare.LABELS)
    require(labels[0] == "B0" and len(set(labels)) == 17 and
            labels == sorted(labels, key=catalog.index) and all(
                labels[1+4*i+j].startswith(method+"-") for i, method in
                enumerate(local.reference_compare.FAMILIES) for j in range(4)), "Invalid columns.")
    rows = []
    for i in range(200):
        row = {"pallets": [], "erc": []}
        for j, name in enumerate(labels):
            index, setting, count, value = records[1+17*i+j]
            require(index == str(i+1) and setting == name and re.fullmatch(r"[1-9]\d*", count),
                    "Invalid CSV index, setting or count.")
            cost = Decimal(value)
            require(cost.is_finite() and cost >= 0 and math.isfinite(float(cost)), "Invalid ERC.")
            row["pallets"].append(int(count))
            # Reproduce the launcher's binary64 input while preserving all source digits in the CSV.
            row["erc"].append(float(cost))
        rows.append(row)
    return local.gate_table(rows), labels


def statistics(comparison):
    o = comparison["orders"]
    base = comparison["simpleMeanErc"]
    d = o["difference"]
    return dict(simplePallets=sum(o["simplePallets"]), proposalPallets=sum(o["proposalPallets"]),
                percentDifference=100*comparison["meanDifference"]/base if base else None,
                negative=sum(x < -1e-9 for x in d), equal=sum(abs(x) <= 1e-9 for x in d),
                positive=sum(x > 1e-9 for x in d))


def calculate(content, source, *, details=False, compare_stored=False):
    table, labels = parse_csv(content, source, compare_stored=compare_stored)
    comparisons = local.gate_comparisons(table, labels, source["simpleRule"], range(1, 201))
    # Only validated, zero-violation S6 rows may enter this CSV.
    gate = local.gate_conditions(comparisons, 0)
    baseline = dict(meanErc=float(sum(row[0][1] for row in table)/200),
                    totalPallets=sum(row[0][0] for row in table))
    compact = []
    for comparison in comparisons:
        detail = statistics(comparison)
        compact.append({k: v for k, v in comparison.items() if k != "orders"} | {"statistics": detail})
    report = dict(source=source, baseline=baseline, comparisons=compact, gate=gate)
    return (report, comparisons) if details else report


def fixed_json(obj, indent=0):
    """Emit finite JSON numbers with ten fractional digits, including trailing zeros."""
    if isinstance(obj, (list, dict)):
        pad = " " * indent
        if isinstance(obj, dict):
            start, end = "{", "}"
            fields = [json.dumps(k)+": "+fixed_json(v, indent+2) for k, v in obj.items()]
        else:
            start, end = "[", "]"
            fields = [fixed_json(v, indent+2) for v in obj]
        return start+"\n"+",\n".join(pad+"  "+s for s in fields)+"\n"+pad+end
    if isinstance(obj, float):
        require(math.isfinite(obj), "Nonfinite report value.")
        return f"{obj:.10f}"
    return json.dumps(obj, allow_nan=False)


def markdown(report):
    b, g = report["baseline"], report["gate"]
    lines = ["# Provisional P1 gate results", "",
             "The 200 gate orders use synthetic recall probabilities with a mean recall rate of 3%.",
             "The simple rule is "+report["source"]["simpleRule"]+". Loose allows B0 plus one pallet. "
             "Tight allows B0's count. Each proposal receives the simple plan's actual count.",
             "Differences are proposal minus simple. Negative values favor the proposal.",
             "Only loose M1R determines conditions 2 through 4. S1 covers condition 1 separately.", "",
             "| Budget | Proposal | Simple mean ERC | Proposal mean ERC | Difference | Bootstrap 95% | t 95% | Over limit |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for c in report["comparisons"]:
        lines.append("| {budget} | {proposal} | {simpleMeanErc:.4f} | {proposalMeanErc:.4f} | "
                     "{meanDifference:.4f} | [{bootstrapLow:.4f}, {bootstrapHigh:.4f}] | "
                     "[{tLow:.4f}, {tHigh:.4f}] | {overLimitCount} |".format(**c))
    lines += ["", "## Reference statistics", "",
              f"B0 mean ERC was {b['meanErc']:.4f} across {b['totalPallets']} pallets.",
              "The percentage uses the simple mean as denominator and is undefined at zero. "
              "Absolute differences up to 1e-9 count as equal. These statistics do not affect the decision.", "",
              "| Budget | Proposal | Simple pallets | Proposal pallets | Difference (%) | Negative | Equal | Positive |",
              "|---|---|---:|---:|---:|---:|---:|---:|"]
    for c in report["comparisons"]:
        stats = c["statistics"]
        value = stats["percentDifference"]
        percent = "undefined" if value is None else f"{value:.4f}"
        lines.append(f"| {c['budget']} | {c['proposal']} | {stats['simplePallets']} | "
                     f"{stats['proposalPallets']} | {percent} | {stats['negative']} | "
                     f"{stats['equal']} | {stats['positive']} |")
    lines += ["", "## Provisional conditions for loose M1R", "",
              f"- Violations across 3,400 runs were {g['violations']}.",
              f"- Bootstrap upper endpoint {g['looseBootstrapHigh']:.4f} strictly below zero "
              f"({g['differenceBelowZero']}).",
              f"- Over-limit orders {g['looseOverLimitCount']} within four ({g['overLimitWithinFour']}).",
              f"- Conditions 2 through 4 met ({g['conditions2to4']}). Decisions use unrounded values.", "",
              "The formal check on GitHub Actions will recompute the same 200 orders. "
              "It can establish reproducibility only and provides no new evidence.", ""]
    return "\n".join(lines).encode("utf-8")


def summaries(report):
    return {JSON: (fixed_json(report)+"\n").encode("utf-8"), MD: markdown(report)}


def verified_calculation(bundle, write):
    payload = Path(bundle).read_bytes()
    proof, summary = freeze_p1.verified_result(payload, "S6", write=write)
    expected = archived_prefix.expected(ROOT/"data"/"raw"/local.DATA_NAME, "S6", write)
    version = proof["codeVersion"]
    verdict = local.judge_s6(summary, version, expected, checked_release=version)
    gate = proof.get("gate")
    require(verdict["local_dev_check"] and isinstance(gate, dict) and set(gate) == set(verdict["gate"])
            and all(local.equal_value(gate[k], v) for k, v in verdict["gate"].items()),
            "Independent S6 verification failed.")
    content = csv_bytes(payload, proof)
    source = dict(codeVersion=version, computeVersion=proof["computeVersion"],
                  frameworkVersion=summary["frameworkVersion"], matlabVersion=proof["matlabVersion"],
                  platform=proof["platform"], codeZipSha256=proof["codeZipSha256"],
                  resultBundleSha256=local.sha(payload), dataSha256=proof["inputSha256After"],
                  frozenSha256=FROZEN_SHA, csvSha256=local.sha(content), simpleRule=local.gate_catalog()[1])
    result = calculate(content, source, details=True)
    require(result[0]["gate"] == gate, "CSV and run conditions differ.")
    return content, result


def bundle_files(bundle, write):
    content, (report, _) = verified_calculation(bundle, write)
    return {CSV: content, **summaries(report)}


def report_files(bundle=None, write=False):
    folder = ROOT/"results"
    targets = [folder/n for n in (CSV, JSON, MD)]
    require(all(p.resolve() == p for p in targets), "Redirected result path.")
    if bundle is None:
        require(not write, "Rebuild is read-only.")
        source = freeze_p1.read_json((folder/JSON).read_bytes())["source"]
        outputs = summaries(calculate((folder/CSV).read_bytes(), source))
        require(all((folder/k).read_bytes() == v for k, v in outputs.items()), "Rebuild differs.")
        return "Rebuilt JSON and Markdown match byte for byte."
    outputs = bundle_files(bundle, write)
    for name, content in outputs.items():
        target = folder/name
        require(not target.exists() or target.read_bytes() == content, "Existing report differs.")
    if write:
        folder.mkdir(exist_ok=True)
        for name, content in outputs.items():
            target = folder/name
            if not target.exists():
                with target.open("xb") as stream:
                    stream.write(content)
            require(target.read_bytes() == content, "Written report differs.")
    missing = [p.name for p in targets if not p.is_file()]
    if missing:
        return "Verified S6 bundle. Missing report files: "+", ".join(missing)
    return "Verified S6 and checked report files."


def compare_measurements(saved, candidate):
    """Identify the first changed order before checking derived quantities."""
    left, right = (list(csv.reader(io.StringIO(b.decode("ascii")), strict=True))
                   for b in (saved, candidate))
    require(left and right and left[0] == right[0] == HEADER, "CSV header differs.")
    for k in range(1, 3401):
        index = (k-1)//17+1
        require(k < len(left) and k < len(right), f"Missing row at gateIndex {index}.")
        old, new = left[k], right[k]
        require(len(old) == len(new) == 4, f"Column count differs at gateIndex {index}.")
        where = f"gateIndex {index}, {new[1]}"
        for j in range(3):
            require(old[j] == new[j], f"{HEADER[j]} differs at {where}.")
        require(close_cost(old[3], new[3]), f"ERC differs at {where}.")
    require(len(left) == len(right) == 3401, "Extra row after gateIndex 200.")


def close_cost(a, b):
    x, y = Decimal(str(a)), Decimal(str(b))
    return x.is_finite() and y.is_finite() and abs(x-y) <= Decimal("1e-9")


def compare_calculations(saved, current):
    """Use unrounded values from both CSVs. Test discrete decisions independently."""
    a, b = saved
    x, y = current
    require(a["source"]["simpleRule"] == x["source"]["simpleRule"], "Simple rule differs.")
    require(a["baseline"]["totalPallets"] == x["baseline"]["totalPallets"], "B0 pallet total differs.")
    require(close_cost(a["baseline"]["meanErc"], x["baseline"]["meanErc"]), "B0 mean ERC differs.")
    for i, (old, new) in enumerate(zip(b, y, strict=True)):
        name = old["budget"]+" "+old["proposal"]
        for key in ("budget", "proposal", "simpleRule", "orderCount"):
            require(old[key] == new[key], f"{name} {key} differs.")
        for field, prev in old["orders"].items():
            for rank, (u, v) in enumerate(zip(prev, new["orders"][field], strict=True), 1):
                same = close_cost(u, v) if field in ("simpleErc", "proposalErc", "difference") else u == v
                require(same, f"{name} {field} differs at gateIndex {rank}.")
        for key in local.GATE_METRICS:
            require(close_cost(old[key], new[key]), f"{name} {key} differs.")
        require(old["overLimitCount"] == new["overLimitCount"], f"{name} over-limit count differs.")
        for key in ("negative", "equal", "positive", "simplePallets", "proposalPallets"):
            require(a["comparisons"][i]["statistics"][key] == x["comparisons"][i]["statistics"][key],
                    f"{name} {key} count differs.")
    for key, value in a["gate"].items():
        other = x["gate"][key]
        match = close_cost(value, other) if key == "looseBootstrapHigh" else value == other
        require(match, f"Gate condition {key} differs.")


def compare_bundle(bundle):
    current, observed = verified_calculation(bundle, write=False)
    folder = ROOT/"results"
    data = {}
    for name in (CSV, JSON, MD):
        path = folder/name
        require(path.resolve() == path and path.is_file(), f"Missing or redirected {name}.")
        data[name] = path.read_bytes()
    source = freeze_p1.read_json(data[JSON])["source"]
    for key in SOURCE:
        if key != "simpleRule":
            print(f"{key} stored={source[key]} bundle={observed[0]['source'][key]}")
    compare_measurements(data[CSV], current)
    stored = calculate(data[CSV], source, details=True, compare_stored=True)
    for name, regenerated in summaries(stored[0]).items():
        require(data[name] == regenerated, f"Stored {name} differs from its CSV reconstruction.")
    compare_calculations(stored, observed)
    return "Reproduced all four comparisons and gate conditions for 200 orders."


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--bundle", type=Path)
    mode.add_argument("--rebuild", action="store_true")
    mode.add_argument("--compare", type=Path, help="Verify a rerun and compare its measurements read-only")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.compare is not None:
            require(not args.write, "Comparison is read-only.")
            print(compare_bundle(args.compare))
        else:
            print(report_files(args.bundle, args.write))
    except (OSError, BadZipFile, ValueError, KeyError, TypeError, IndexError, RuntimeError,
            ArithmeticError, csv.Error, InvalidOperation) as exc:
        parser.exit(1, f"Report rejected ({type(exc).__name__}): {exc}\n")


if __name__ == "__main__":
    main()
