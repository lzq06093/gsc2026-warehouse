"""Offline S6, reproduction and sensitivity tests loaded by verify_t1."""
from __future__ import annotations

import io
import json
from pathlib import Path
from zipfile import ZipFile

import freeze_p1
import gate_report
import gate_reference
import run_local as local
from gate_report import CSV, JSON, MD, fixed_json, main, report_files, statistics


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
            with patch.object(gate_report, "ROOT", base), patch.object(local, "ROOT", base), \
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
            self.assertEqual(list(spec), ["S1", "S2", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "S11", "S12", "S13", "S14", "S15", "S16", "S17", "S18", "S19"])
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


        def test_box_count_preflight_before_launch(self):
            self.assertEqual(local.BOX_COUNT_MOMENTS, (43, 14))
            # Counts 33 and 53 have sample SD sqrt(200), population SD 10.
            def document(a, b):
                return {str(n): {"item_sequence": [None]*n} for n in (a, b)}

            local.check_box_counts(document(33, 53))
            for counts, reason in [((34, 54), "mean"), ((31, 55), "sample standard deviation")]:
                with self.subTest(counts=counts), scratch("box-count") as folder:
                    base = Path(folder).resolve()
                    exe = base/"matlab.exe"
                    exe.write_bytes(b"fixture")
                    source = base/"data"/"raw"/local.DATA_NAME
                    source.parent.mkdir(parents=True)
                    raw = json.dumps(document(*counts)).encode()
                    source.write_bytes(raw)
                    with patch.object(local, "ROOT", base), patch.object(local, "DATA_BYTES", len(raw)), \
                            patch.object(local, "DATA_SHA256", local.sha(raw)), \
                            patch.object(local, "windows_host", return_value=True), \
                            patch.object(local, "run_batch") as batch, redirect_stdout(io.StringIO()):
                        with self.assertRaisesRegex(local.InputError, reason):
                            local.preflight(source, "S6")
                        self.assertEqual(local.main(["--exe", str(exe), "--stage", "S6"]), 1)
                        batch.assert_not_called()
                        run = next((base/"out"/"local").glob("*/run-*.json"))
                        self.assertIn(reason, json.loads(run.read_bytes())["reasons"][0])

        def test_comparison_mode(self):
            from contextlib import redirect_stderr
            s, expected = example(1.0)
            with launched("S6", s, expected) as (rc, root, bundle, _):
                self.assertEqual(rc, 0)
                dest = root/"results"
                missing = report_files(bundle)
                for name in (CSV, JSON, MD):
                    self.assertIn(name, missing)
                self.assertFalse(dest.exists())
                report_files(bundle, True)
                original = (dest/CSV).read_bytes()
                old = json.loads((dest/JSON).read_bytes())["source"]
                (dest/MD).unlink()
                self.assertIn(MD, report_files(bundle))

                def snapshot():
                    return {f.relative_to(root): (f.stat().st_mtime_ns, local.file_digest(f))
                            for f in root.rglob("*") if f.is_file()}

                def run_check(fault, message=None):
                    rows = [line.split(",") for line in original.decode().splitlines()]
                    if fault in ("small", "large"):
                        rows[6][3] = "1.0000000005" if fault == "small" else "1.000000002"
                    elif fault == "pallets":
                        rows[6][2] = "3"
                    elif fault == "choice":
                        # Each change is within tolerance but the first B1 option leaves the tie.
                        rows[2][3] = "1.0000000008"
                        rows[3][3] = "0.9999999995"
                    elif fault == "condition":
                        # All 200 differences still count as equal, yet the upper bound changes sign.
                        for i in range(200):
                            for j in range(14, 18):
                                rows[17*i+j][3] = "0.9999999995"
                    content = "".join(",".join(r)+"\n" for r in rows).encode()
                    source = dict(old, codeVersion="v00", platform="OTHER", matlabVersion="other",
                                  computeVersion="c0000", frameworkVersion="f0000",
                                  codeZipSha256="1"*64, resultBundleSha256="2"*64, dataSha256="3"*64,
                                  frozenSha256="4"*64, csvSha256=local.sha(content))
                    (dest/CSV).write_bytes(content)
                    report = gate_report.calculate(content, source, compare_stored=True)
                    for name, value in gate_report.summaries(report).items():
                        (dest/name).write_bytes(value)
                    before = snapshot()
                    stdout, stderr = io.StringIO(), io.StringIO()
                    with redirect_stdout(stdout), redirect_stderr(stderr):
                        if message is None:
                            main(["--compare", str(bundle)])
                            self.assertTrue(stdout.getvalue().splitlines()[-1].startswith("Reproduced"))
                            self.assertIn("stored=v00", stdout.getvalue())
                            self.assertIn("bundle="+package.RELEASE, stdout.getvalue())
                        else:
                            with self.assertRaises(SystemExit) as failure:
                                main(["--compare", str(bundle)])
                            self.assertEqual(failure.exception.code, 1)
                            self.assertIn(message, stderr.getvalue())
                    self.assertEqual(snapshot(), before)

                run_check("source")
                run_check("small")
                run_check("large", "ERC differs at gateIndex 1")
                run_check("pallets", "pallets differs at gateIndex 1")
                run_check("choice", "simpleConfigId differs at gateIndex 1")
                run_check("condition", "Gate condition")

        def test_post_hoc_reference(self):
            from contextlib import redirect_stderr
            s, _ = example()
            records = [",".join(gate_report.HEADER)]
            for i, probe in enumerate(s["probes"][:-1], 1):
                row = probe["details"]
                for j, label in enumerate(row["configId"]):
                    cost = row["erc"][j]+(i % 13)/100 if j > 8 else row["erc"][j]
                    records.append(f"{i},{label},2,{cost}")
            raw = ("\n".join(records)+"\n").encode()
            with scratch("sensitivity") as folder:
                root = Path(folder).resolve()
                dest = root/"results"
                dest.mkdir()
                source, target = dest/CSV, dest/"p1_gate_reference.json"
                source.write_bytes(raw)
                with patch.object(gate_reference, "ROOT", root), \
                        patch.object(gate_reference, "CSV_SHA256", local.sha(raw)):
                    gate_reference.check(True)
                    first = target.read_bytes()
                    gate_reference.check(True)
                    self.assertEqual(first, target.read_bytes())
                    result = json.loads(first)
                    self.assertEqual(result["seedPerComparison"], 20261225)
                    self.assertEqual(result["bootstrapResamples"], 20000)
                    self.assertFalse(result["usedForDecision"])
                    self.assertEqual(len(result["comparisons"]), 4)
                    for c in result["comparisons"]:
                        for k in ("percentile", "bca", "studentized"):
                            self.assertLess(c[k][0], c[k][1])
                    source.write_bytes(raw.replace(b",2,", b",3,", 1))
                    with self.assertRaisesRegex(ValueError, "checksum"):
                        gate_reference.check(True)
                    self.assertEqual(target.read_bytes(), first)
                    source.write_bytes(raw)
                    target.write_bytes(b"preserve")
                    with self.assertRaisesRegex(ValueError, "never overwritten"):
                        gate_reference.check(True)
                    self.assertEqual(target.read_bytes(), b"preserve")
                    const = [records[0]]+[r.rsplit(",", 1)[0]+",1" for r in records[1:]]
                    source.write_bytes(("\n".join(const)+"\n").encode())
                    error = io.StringIO()
                    with patch.object(gate_reference, "CSV_SHA256", local.file_digest(source)), \
                            redirect_stderr(error), self.assertRaises(SystemExit) as failure:
                        gate_reference.main([])
                    self.assertEqual(failure.exception.code, 1)
                    self.assertIn("Zero sample standard deviation", error.getvalue())

    return GateChecks
