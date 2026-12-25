"""Verify an S6 bundle or reproduce provisional summaries from the anonymous CSV."""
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


def parse_csv(content, source):
    require(set(source) == set(SOURCE) and all(isinstance(v, str) and v for v in source.values()),
            "Invalid source record.")
    require(all(re.fullmatch("[0-9a-f]{64}", v) for k, v in source.items() if k.endswith("Sha256")),
            "Invalid source checksum.")
    require(source["simpleRule"] in ("B1", "B2") and source["frozenSha256"] == FROZEN_SHA,
            "Invalid frozen source.")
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


def calculate(content, source):
    table, labels = parse_csv(content, source)
    comparisons = local.gate_comparisons(table, labels, source["simpleRule"], range(1, 201))
    # Only validated, zero-violation S6 rows may enter this CSV.
    gate = local.gate_conditions(comparisons, 0)
    baseline = dict(meanErc=float(sum(row[0][1] for row in table)/200),
                    totalPallets=sum(row[0][0] for row in table))
    compact = []
    for comparison in comparisons:
        detail = statistics(comparison)
        compact.append({k: v for k, v in comparison.items() if k != "orders"} | {"statistics": detail})
    return dict(source=source, baseline=baseline, comparisons=compact, gate=gate)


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


def bundle_files(bundle, write):
    payload = Path(bundle).read_bytes()
    proof, summary = freeze_p1.verified_result(payload, "S6", write=write)
    expected = local.preflight(ROOT/"data"/"raw"/local.DATA_NAME, "S6")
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
    report = calculate(content, source)
    require(report["gate"] == gate, "CSV and run conditions differ.")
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
    return "Verified S6 and checked report files."


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--bundle", type=Path)
    mode.add_argument("--rebuild", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    try:
        print(report_files(args.bundle, args.write))
    except (OSError, BadZipFile, ValueError, KeyError, TypeError, IndexError, RuntimeError,
            ArithmeticError, csv.Error, InvalidOperation) as exc:
        parser.exit(1, f"Report rejected ({type(exc).__name__}): {exc}\n")


def synthetic_checks(scratch, tuning_fixture, batch_double, dependency_fixture):
    """Offline scenarios for verify_t1. No external orders, launcher or MATLAB process."""
    from contextlib import contextmanager, redirect_stdout
    from copy import deepcopy
    import unittest
    from unittest.mock import patch
    import package_t1 as package
    import windows_job

    def example(cost=1.5, over=0):
        summary, _ = tuning_fixture("S4")
        template = summary["probes"][0]
        version = package.load_manifest()["stages"]["S6"]["computeVersion"]
        summary.update(stage="S6", computeVersion=version, attempted=201, probes=[],
                       resultZip=summary["resultZip"].replace("_S4_", "_S6_"))
        labels, simple = local.gate_catalog()
        expected = {"orders": []}
        rows = []

        def append(name, details):
            summary["probes"].append(dict(template, name=name, attemptId=name, details=details,
                                          stage="S6", computeVersion=version))

        for i in range(1, 201):
            _, flags = local.reference_orders.recall(24, 0.03, 100050+i)
            identity = dict(orderId=f"synthetic-gate-{i}", boxCount=24, highRiskCount=sum(flags),
                            highRiskSequenceSum=sum(k for k, value in enumerate(flags, 1) if value))
            expected["orders"].append(identity)
            counts = [2]*17
            if i <= over:
                counts[1:9] = [1]*8
            row = dict(identity, configId=labels.copy(), pallets=counts, issueCounts=[0]*17,
                       seconds=[0.01]*17, erc=[2.0]+[1.0]*8+[0.75]*4+[cost]*4)
            rows.append(row)
            append(f"o{i:03d}", row)
        ids = [r["orderId"] for r in rows]
        comparisons = local.gate_comparisons(local.gate_table(rows), labels, simple, ids)
        append("compare", {"comparisons": comparisons})
        return summary, expected

    @contextmanager
    def launched(stage, summary, expected):
        with scratch("synthetic-gate") as folder:
            base = Path(folder).resolve()
            exe = base/"matlab.exe"
            exe.write_bytes(b"synthetic")
            source = base/"data"/"raw"/local.DATA_NAME
            source.parent.mkdir(parents=True)
            source.write_bytes(b"synthetic")
            api = batch_double(summary)
            with patch.dict(globals(), ROOT=base), patch.object(local, "ROOT", base), \
                    patch.object(freeze_p1, "ROOT", base), patch.object(local, "windows_host", return_value=True), \
                    patch.object(local, "preflight", return_value=expected) as preflight, \
                    patch.object(local, "DATA_SHA256", local.file_digest(source)), \
                    patch.object(windows_job, "WindowsAPI", return_value=api), redirect_stdout(io.StringIO()):
                rc = local.main(["--exe", str(exe), "--stage", stage, "--timeout-seconds", "1500"])
                preflight.assert_called_once_with(source, stage)
                bundle = base/"dist"/f"T2_{package.RELEASE}_{stage}_local_results.zip"
                yield rc, base, bundle, preflight

    def zip_bytes(items):
        data = io.BytesIO()
        with ZipFile(data, "w") as z:
            for k, v in items.items():
                z.writestr(k, v)
        return data.getvalue()

    def historical(bundle, stage):
        # Simulate a prior release with precisely the same computation and framework.
        prior = f"v{int(package.RELEASE[1:])-1:02d}"
        with ZipFile(io.BytesIO(package.build_bytes())) as archive:
            code = {n: archive.read(n) for n in archive.namelist()}
        key = "src/+rap/codeVersion.m"
        code[key] = code[key].replace(package.RELEASE.encode(), prior.encode())
        name = bundle.parent/f"p1_code_{prior}.zip"
        name.write_bytes(zip_bytes(code))
        with ZipFile(bundle) as z:
            outer = {n: z.read(n) for n in z.namelist()}
        run_key = next(n for n in outer if n.endswith(".json"))
        proof = json.loads(outer[run_key])
        original = proof["result_zip"]
        changed = original.replace(package.RELEASE, prior)
        with ZipFile(io.BytesIO(outer.pop(original))) as z:
            inner = {n: z.read(n) for n in z.namelist()}
        summary = json.loads(inner["summary.json"])
        for item in [summary, *summary["probes"]]:
            item["codeVersion"] = prior
        summary["resultZip"] = changed
        inner["summary.json"] = json.dumps(summary).encode()
        outer[changed] = zip_bytes(inner)
        proof.update(result_zip=changed, codeVersion=prior, codeZipSha256=local.file_digest(name))
        outer[run_key] = json.dumps(proof).encode()
        outer["SHA256SUMS.txt"] = "".join(local.sha(v)+"  "+k+"\n" for k, v in outer.items()
                                             if k != "SHA256SUMS.txt").encode()
        out = bundle.parent/f"prior-{stage}.zip"
        out.write_bytes(zip_bytes(outer))
        return out, prior, name, code

    class GateChecks(unittest.TestCase):
        def test_reader_and_manifest(self):
            spec = package.load_manifest()["stages"]
            self.assertEqual(list(spec), ["S1", "S2", "S4", "S5", "S6"])
            self.assertEqual([spec[s]["computeVersion"] for s in ("S2", "S4", "S5")],
                             ["c9c8fe0401de9e053", "c5e9d1b5c89c3b5f4", "ce242df384a857d65"])
            self.assertIn(package.FROZEN, spec["S1"]["files"])
            self.assertIn("tests/gateRunTest.m", spec["S1"]["files"])
            self.assertEqual(package.dependency_errors("S6", spec["S6"]), [])
            spec["S6"]["files"].remove(package.FROZEN)
            self.assertIn("S6: frozen settings omitted", package.dependency_errors("S6", spec["S6"]))
            read = package.read_member
            with patch.object(package, "read_member",
                              lambda path: read(path)+(b" " if path == package.FROZEN else b"")):
                with self.assertRaisesRegex(ValueError, "frozen settings differ"):
                    package.stage_versions()
            src = read("src/+rap/gateOrders.m").decode()
            self.assertEqual(package.gate_source_errors(src), [])
            for a, b in (("groups.gate1", "groups.tuning"), ("groups.gate1", "groups.final"),
                         (",0.03)", ",0.04)"), ("shuffledIndex(k)", "shuffledIndex(k)+1")):
                self.assertTrue(package.gate_source_errors(src.replace(a, b)))
            with dependency_fixture() as f:
                f.write("src/+rap/shared.m", "rap.gateOrders(1);\n")
                f.refresh()
                with self.assertRaisesRegex(ValueError, "forbidden gate reader"):
                    package.stage_versions()

        def test_invalid_evidence(self):
            original, expected = example()
            self.assertTrue(local.judge_s6(original, package.RELEASE, expected)["local_dev_check"])
            _, wrong = local.reference_orders.recall(24, 0.03, 100052)
            shifted = sum(i for i, x in enumerate(wrong, 1) if x)
            self.assertNotEqual(shifted, expected["orders"][0]["highRiskSequenceSum"])
            for fault in ("short", "extra", "swap", "tuning", "shift", "field", "omit", "issues", "null",
                          "count", "reuse", "setting", "tied", "upper", "over", "reverse", "order",
                          "time", "flag", "results", "missing", "summary", "checkpoint", "comparison"):
                with self.subTest(fault=fault):
                    s = deepcopy(original)
                    probes = s["probes"]
                    row = probes[0]["details"]
                    values = probes[-1]["details"]["comparisons"]
                    main = values[0]
                    orders = main["orders"]
                    if fault == "short":
                        probes.pop(11)
                    elif fault == "extra":
                        probes.insert(3, probes[0])
                    elif fault == "swap":
                        probes[0]["details"], probes[1]["details"] = probes[1]["details"], row
                    elif fault == "tuning":
                        row["orderId"] = "fixture-1"
                    elif fault == "shift":
                        row["highRiskSequenceSum"] = shifted
                    elif fault == "field":
                        row["extra"] = 1
                    elif fault == "omit":
                        del row["seconds"]
                    elif fault == "issues":
                        row["issueCounts"][4] = 1
                    elif fault == "null":
                        row["erc"][3] = None
                    elif fault == "count":
                        row["pallets"][0] = 0
                    elif fault == "reuse":
                        s["reused"] = 1
                    elif fault == "setting":
                        row["configId"].reverse()
                    elif fault == "tied":
                        self.assertEqual(orders["proposalConfigId"][0], row["configId"][13])
                        orders["proposalConfigId"][0] = row["configId"][14]
                    elif fault == "upper":
                        main["bootstrapHigh"] += 2e-9
                    elif fault == "over":
                        main["overLimitCount"] += 1
                    elif fault == "reverse":
                        orders["difference"][0] *= -1
                    elif fault == "order":
                        values.reverse()
                    elif fault == "time":
                        row["seconds"][7] = 0
                    elif fault == "flag":
                        orders["overLimit"][0] = True
                    elif fault == "results":
                        orders["extra"] = 0
                    elif fault == "missing":
                        del main["bootstrapLow"]
                    elif fault == "summary":
                        s["unknown"] = True
                    elif fault == "checkpoint":
                        del probes[0]["attemptId"]
                    elif fault == "comparison":
                        probes[-1]["details"]["extra"] = 1
                    v = local.judge_s6(s, package.RELEASE, expected)
                    self.assertFalse(v["local_dev_check"])
                    self.assertNotIn("gate", v)

        def test_decision_boundaries(self):
            for cost, over, below, within in ((1.5, 0, False, True), (1, 0, False, True),
                                              (0.5, 4, True, True), (0.5, 5, True, False),
                                              (0.99999999999, 0, True, True)):
                with self.subTest(cost=cost, over=over):
                    s, expected = example(cost, over)
                    v = local.judge_s6(s, package.RELEASE, expected)
                    self.assertTrue(v["local_dev_check"])
                    g = v["gate"]
                    self.assertEqual(g["violations"], 0)
                    self.assertEqual(g["looseOverLimitCount"], over)
                    self.assertIs(g["overLimitWithinFour"], within)
                    self.assertIs(g["differenceBelowZero"], below)
                    self.assertIs(g["conditions2to4"], below and within)
                    if cost == 1:
                        self.assertEqual(g["looseBootstrapHigh"], 0.0)
                    if cost == 0.99999999999:
                        self.assertEqual(json.loads(fixed_json(g))["looseBootstrapHigh"], 0.0)
                        self.assertLess(g["looseBootstrapHigh"], 0.0)

        def test_provisional_report_and_rebuild(self):
            s, expected = example(1.5251234567890124)
            with launched("S6", s, expected) as (rc, root, bundle, before):
                self.assertEqual(rc, 0)
                with ZipFile(bundle) as z:
                    items = {n: z.read(n) for n in z.namelist()}
                    run_key = next(n for n in items if n.endswith(".json"))
                    proof = json.loads(items[run_key])
                self.assertTrue(proof["local_dev_check"])
                self.assertFalse(proof["gate"]["conditions2to4"])
                self.assertGreater(proof["gate"]["looseBootstrapHigh"], 0)
                dest = root/"results"
                for fault in ("checksum", "verdict", "gate"):
                    changed = deepcopy(proof)
                    if fault == "verdict":
                        changed["local_dev_check"] = False
                    if fault == "gate":
                        changed["gate"]["conditions2to4"] = True
                    invalid = dict(items)
                    invalid[run_key] = json.dumps(changed).encode()+b" "
                    if fault != "checksum":
                        invalid["SHA256SUMS.txt"] = "".join(local.sha(v)+"  "+k+"\n"
                            for k, v in invalid.items() if k != "SHA256SUMS.txt").encode()
                    damaged = root/(fault+".zip")
                    damaged.write_bytes(zip_bytes(invalid))
                    with self.assertRaises(ValueError):
                        report_files(damaged, True)
                    self.assertFalse(dest.exists())
                cli = ["--bundle", str(bundle)]
                main(cli)
                self.assertFalse(dest.exists())
                main(cli+["--write"])
                files = {p.name: p.read_bytes() for p in dest.iterdir()}
                self.assertEqual(set(files), {CSV, JSON, MD})
                main(cli+["--write"])
                main(cli)
                self.assertEqual(files, {p.name: p.read_bytes() for p in dest.iterdir()})
                for r in expected["orders"]:
                    self.assertNotIn(r["orderId"].encode(), b"".join(files.values()))
                rows = files[CSV].splitlines(keepends=True)
                self.assertEqual(len(rows), 3401)
                self.assertEqual(rows[0], b"gateIndex,configId,pallets,erc\n")
                self.assertEqual(rows[14], b"1,M1R-3,2,1.5251234567890124\n")
                report = json.loads(files[JSON])
                self.assertEqual(report["baseline"], dict(meanErc=2.0, totalPallets=400))
                self.assertEqual(len(report["comparisons"]), 4)
                stats = report["comparisons"][0]["statistics"]
                self.assertEqual(stats, dict(simplePallets=400, proposalPallets=400,
                                             percentDifference=52.5123456789, negative=0,
                                             equal=0, positive=200))
                self.assertIn(b'"meanDifference": 0.5251234568', files[JSON])
                for phrase in ("synthetic recall probabilities", "3%", "loose | M1R", "loose | M1 |",
                               "tight | M1R", "tight | M1 |", "Only loose M1R", "Provisional",
                               "GitHub Actions", "same 200 orders", "reproducibility", "no new evidence",
                               "0.5251", "False"):
                    self.assertIn(phrase, files[MD].decode())
                with patch.object(local, "preflight", side_effect=AssertionError("input read")), \
                        patch.object(freeze_p1, "verified_result", side_effect=AssertionError("ZIP read")), \
                        patch.object(local, "gate_catalog", side_effect=AssertionError("settings read")):
                    main(["--rebuild"])
                for invalid in (rows[0]+rows[1].replace(b",2,", b",3,")+b"".join(rows[2:]),
                                b"".join(rows[:-1]), b"".join([rows[0], rows[2], rows[1], *rows[3:]])):
                    self.assertNotEqual(invalid, files[CSV])
                    (dest/CSV).write_bytes(invalid)
                    with self.assertRaises(ValueError):
                        report_files()
                (dest/CSV).write_bytes(files[CSV])
                for name in (MD, JSON, CSV):
                    (dest/name).write_bytes(b"keep")
                    with self.assertRaises(ValueError):
                        report_files(bundle, True)
                    self.assertEqual((dest/name).read_bytes(), b"keep")
                    (dest/name).write_bytes(files[name])
                (dest/MD).write_bytes(files[MD]+b" ")
                with self.assertRaises(ValueError):
                    report_files()
                (dest/MD).write_bytes(files[MD])
                (dest/JSON).write_bytes(files[JSON]+b" ")
                with self.assertRaises(ValueError):
                    report_files()

        def test_reference_statistics(self):
            stats = statistics(dict(simpleMeanErc=0.0, meanDifference=0.25,
                                    orders=dict(simplePallets=[1]*5, proposalPallets=[2]*5,
                                                difference=[-2e-9, -1e-9, 0, 1e-9, 2e-9])))
            self.assertEqual(stats, dict(simplePallets=5, proposalPallets=10, percentDifference=None,
                                         negative=1, equal=3, positive=1))

        def test_archive_compatibility(self):
            for stage, args in (("S5", tuning_fixture("S5")), ("S6", example())):
                with self.subTest(stage=stage), launched(stage, *args) as (rc, root, bundle, before):
                    self.assertEqual(rc, 0)
                    old, prior, name, code = historical(bundle, stage)
                    check = freeze_p1.freeze if stage == "S5" else report_files
                    self.assertIn("Verified", check(old))
                    with self.assertRaises(ValueError):
                        check(old, True)
                    self.assertFalse((root/"config"/"frozen_p1.json").exists())
                    self.assertFalse((root/"results").exists())
                    name.write_bytes(name.read_bytes()+b"!")
                    with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                        check(old)
                    manifest = package.load_manifest()
                    for fault in ("input", "computation", "framework"):
                        broken = code.copy()
                        if fault == "input":
                            member = manifest["stages"][stage]["files"][0]
                            broken[member] += b" "
                        else:
                            spec = deepcopy(manifest)
                            if fault == "computation":
                                spec["stages"][stage]["computeVersion"] = "changed"
                            else:
                                spec["framework"]["version"] = "changed"
                            broken["stage_versions.json"] = json.dumps(spec).encode()
                        name.write_bytes(zip_bytes(broken))
                        with self.assertRaisesRegex(ValueError, "dependency mismatch|framework mismatch"):
                            freeze_p1.verify_code(local.file_digest(name), prior, stage)

    return GateChecks


if __name__ == "__main__":
    main()
