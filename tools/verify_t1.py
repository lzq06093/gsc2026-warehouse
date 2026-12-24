"""Offline contract and packaging checks. These do not execute MATLAB."""
from __future__ import annotations

from contextlib import redirect_stdout
from copy import deepcopy
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

import package_t1
import run_local
import windows_job
from package_t1 import (ROOT, FILES, RELEASE, ZIP_TIME, build_bytes,
                        missing_matlab_files, read_member, verify)
from transitions import BOX, PALLET, FIXTURE, reference


def read(path):
    return read_member(path).decode("utf-8")


def quoted(text):
    return re.findall(r'"([^"]+)"', text)


def constant(name):
    match = re.search(rf"^c\.(?:stages\(1\)\.)?{name}\s*=\s*([^;]+);", read("src/+rap/config.m"), re.M)
    if not match:
        raise AssertionError("Missing constant " + name)
    return match[1].replace("...", "")


def destinations(body, recall):
    # Parse the small explicit switch table. No MATLAB expression evaluation.
    result = {}
    for item in re.split(r"(?m)^\s*case\s+", body)[1:]:
        names, statements = item.split("\n", 1)
        options = re.findall(r"targets = ([^;\n]+);", statements)
        if not options:
            raise AssertionError(names)
        if len(options) > 1:
            if "if duringRecall" not in statements or len(options) != 2:
                raise AssertionError(statements)
        targets = quoted(options[-1 if recall else 0])
        if len(targets) != len(set(targets)):
            raise AssertionError(targets)
        for name in quoted(names):
            if name in result:
                raise AssertionError(name)
            result[name] = targets
    return result


def matrix(entity, recall=False):
    code = read("src/+rap/nextStates.m")
    _, pallets, boxes = code.split("switch state")
    states = PALLET if entity == "pallet" else BOX
    actual = destinations(pallets if entity == "pallet" else boxes, recall)
    if set(actual) != set(states) or any(set(d) - set(states) for d in actual.values()):
        raise AssertionError("Bad states in switch table")
    return [[dst in actual[src] for dst in states] for src in states]


def check_delimiters(source, path):
    """Check this project's line-local MATLAB literals, comments and bracket pairs."""
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for number, line in enumerate(source.splitlines(), 1):
        quote = None
        i = 0
        while i < len(line):
            ch = line[i]
            if quote is not None:
                if ch == quote:
                    if line[i + 1:i + 2] == quote:
                        i += 1
                    else:
                        quote = None
            elif ch == "%" or line.startswith("...", i):
                break
            elif ch == "'" and i and (line[i-1].isalnum() or line[i-1] in "_)]}."):
                pass  # Postfix transpose, including .'
            elif ch in ("'", '"'):
                quote = ch
            elif ch in "([{":
                stack.append((ch, number, i + 1))
            elif ch in pairs:
                if not stack or stack[-1][0] != pairs[ch]:
                    raise AssertionError(f"{path}:{number}:{i+1}: mismatched {ch}")
                stack.pop()
            i += 1
        if quote is not None:
            raise AssertionError(f"{path}:{number}: unclosed quote {quote}")
    if stack:
        ch, number, column = stack[-1]
        raise AssertionError(f"{path}:{number}:{column}: unclosed {ch}")


def scratch(label):
    folder = ROOT / "out"
    if folder.resolve() != folder:
        raise ValueError("Redirected scratch directory")
    folder.mkdir(exist_ok=True)
    return TemporaryDirectory(dir=folder, prefix=f"checks-{label}-")


def check_methods(source, filename):
    blocks = re.findall(r"(?ms)^    methods \(Test\)\n(.*?)^    end$", source)
    names = []
    for block in blocks:
        found = re.findall(r"(?ms)^        function (\w+)\(tc\)\n(.*?)^        end$", block)
        if len(found) != len(re.findall(r"(?m)^\s*function\b", block)):
            raise AssertionError(f"{filename}: unexpected test signature or indentation")
        for name, body in found:
            body = re.sub(r"(?ms)^\s*%\{\s*$.*?^\s*%\}\s*$", "", body)
            if re.search(r"(?im)^\s*(?:for|try|switch|if|while|return)\b|assume", body):
                raise AssertionError(f"{filename}/{name}: disallowed test control flow")
            assertions = re.findall(
                r"(?m)^[ \t]*tc\.(?:verify|assert)(?:True|False|Equal|NotEqual|Empty|NotEmpty|"
                r"Error|GreaterThanOrEqual|GreaterThan|LessThan|Class|Size|NumElements)"
                r"\s*\((.*)$", body)
            if not any(a.strip() and not re.fullmatch(
                    r"\s*(?:true|false|0|1)?\s*\)\s*;?\s*(?:%.*)?", a) for a in assertions):
                raise AssertionError(f"{filename}/{name}: missing test assertion")
            names.append(name)
    return names


class LocalReview(unittest.TestCase):
    def test_reference(self):
        self.assertEqual(json.loads(FIXTURE.read_text(encoding="utf-8")), reference())

    def test_automatic_box_pairs(self):
        pairs = matrix("box")
        self.assertEqual(pairs, reference()["automaticBox"])
        self.assertEqual(sum(sum(row) for row in pairs), 14)
        self.assertEqual(quoted(constant("boxStates")), list(BOX))

    def test_pallet_pairs(self):
        self.assertEqual(matrix("pallet"), reference()["normalPallet"])
        self.assertEqual(matrix("pallet", True), reference()["recallPallet"])
        self.assertEqual(quoted(constant("palletStates")), list(PALLET))

    def test_numeric_contract(self):
        self.assertEqual(constant("palletSizeMm"), "[1200 800]")
        self.assertEqual(constant("horizontalRotationsDeg"), "[0 90]")
        for name, expected in dict(maxHeightMm=1500, maxWeightKg=1000,
                                   minSupportRatio=.8, toleranceMm=1e-6,
                                   sessionSeconds=600, stageSeconds=1800).items():
            self.assertEqual(float(constant(name)), expected)

    def test_schema_coverage(self):
        expected = set("""boxId orderId sellerId productId lotId lengthMm widthMm
            heightMm weightKg allowedRotationsDeg destination deadlineS fragile
            fragileUnknown maxLoadKg uprightOnly uprightOnlyUnknown valuable
            valuableUnknown storageConditions recallProbability isSyntheticRecall
            isHighRisk recallState state positionMm robotId palletId""".split())
        test = read("tests/contractsTest.m")
        example = test.split("function b = exampleBox()", 1)[1].split("\nend", 1)[0]
        probe = read("src/+rap/probeS1.m")
        timing = probe.split("function info = boxTiming()", 1)[1].split("boxes = repmat", 1)[0]
        for origin, sample in (("exampleBox", example), ("boxTiming", timing)):
            with self.subTest(origin=origin):
                fields = sample.split("b = struct(", 1)[1].split(");", 1)[0]
                self.assertCountEqual(re.findall(r"'(\w+)'\s*,", fields), expected)
        validator = read("src/+rap/validateBox.m")
        for key in expected:
            self.assertIn('"' + key.removesuffix("Unknown") + '"', validator)
        self.assertIn('flag = key + "Unknown"', validator)
        self.assertIn("x >= 0 && x < 1", validator)
        self.assertIn("isfinite(x)", validator)
        self.assertEqual(len(set(quoted(constant("eventTypes")))), 11)
        self.assertEqual(len(set(quoted(constant("recallStates")))), 5)

    def test_matlab_manifest(self):
        self.assertEqual(missing_matlab_files(), [])
        self.assertIn("src/+rap/readTextFile.m", FILES)
        self.assertIn("@rap.readTextFile", read("src/+rap/readMemory.m"))

    def test_entry_and_s1(self):
        entry = read("START_HERE.m")
        checks = read("src/+rap/probeS1.m")
        self.assertIn(f'value = "{RELEASE}";', read("src/+rap/codeVersion.m"))
        self.assertIn("[c.codeVersion,versions] = rap.codeVersion();", read("src/+rap/config.m"))
        self.assertEqual(constant("name"), '"S1"')
        self.assertEqual(constant("computeVersion"), "versions.S1")
        self.assertEqual(constant("probe"), "@rap.probeS1")
        self.assertEqual(list(run_local.JUDGES), ["S1"])
        self.assertTrue(entry.startswith("function START_HERE(stageName)"))
        self.assertIn("rap.dispatchStage(root,stageName,rap.config())", entry)
        self.assertIn("rap.runStage(root,stage.probe", read("src/+rap/dispatchStage.m"))
        jobs = quoted(constant("jobs"))
        self.assertEqual(jobs, ["environment", "memory", "integerSolver", "statistics",
                                "image", "tests", "simulink"])
        self.assertEqual(jobs, list(run_local.JOBS))
        self.assertEqual(jobs, re.findall(r'case "(\w+)"', checks))
        self.assertEqual(quoted(constant("optionalProbes")), ["memory", "simulink"])
        for token in ("rap.readMemory()", "intlinprog(", "normcdf(", "exportgraphics(",
                      "imread(", "load_system('simulink')", "close_system('simulink',0)",
                      "[transcript, results] = evalc('run(suite)');"):
            self.assertIn(token, checks)
        self.assertNotIn("probeArray", checks)
        for name in ("contractsTest", "recoveryTest"):
            self.assertIn(f"'{name}.m'", checks)

    def test_test_inventory(self):
        counts = []
        for filename in ("tests/contractsTest.m", "tests/recoveryTest.m"):
            code = read(filename)
            names = check_methods(code, filename)
            self.assertTrue(names)
            self.assertEqual(len(set(names)), len(names))
            if filename == "tests/recoveryTest.m":
                self.assertIn("memoryRecordHasCommonFields", names)
                self.assertIn("summaryNamesPlatform", names)
            counts.append(len(names))
        self.assertGreaterEqual(counts[0], 27)
        self.assertGreaterEqual(counts[1], 46)
        self.assertEqual(sum(counts), run_local.expected_tests())

    def test_empty_or_commented_assertions_rejected(self):
        for body in ("", "% tc.verifyTrue(x);", "x = 'tc.verifyTrue(x)';", "tc.verifyTrue(true);",
                     "%{\n            tc.verifyEqual(x,y);\n            %}"):
            code = ("    methods (Test)\n        function fake(tc)\n            "
                    + body + "\n        end\n    end\n")
            with self.subTest(body=body), self.assertRaisesRegex(AssertionError, "fake"):
                check_methods(code, "fixture")

    def test_version_binding(self):
        versions = package_t1.stage_versions()
        self.assertEqual(list(versions), ["S1"])
        real = package_t1.read_member
        for path in ("src/+rap/solverResult.m", "tests/contractsTest.m"):
            def changed(name):
                return real(name) + (b"% changed\n" if name == path else b"")
            with self.subTest(path=path), patch.object(package_t1, "read_member", changed):
                with self.assertRaisesRegex(ValueError, "S1.*computeVersion"):
                    package_t1.stage_versions()
        self.assertTrue(Path(ROOT, "stage_versions.json").is_file())

    def test_platform_independent_entry(self):
        entry = read("START_HERE.m")
        for path in ("START_HERE.m", "src/+rap/probeS1.m"):
            self.assertNotRegex(read(path), r"(?i)\b(?:ispc|ismac|isunix)\b")
        self.assertGreater(entry.index("rap:IncompleteStage"), entry.index("rap.dispatchStage("))
        self.assertIn('summary.status ~= "COMPLETE"', entry)
        self.assertIn("'platform',computer", read("src/+rap/runStage.m"))
        self.assertIn("summary.platform", read("src/+rap/runStage.m"))
        self.assertIn("nargin == 0 && ispc", read("src/+rap/readMemory.m"))
        self.assertIn("tools/run_local.py", FILES)
        self.assertIn("docs/review_v05.md", FILES)
        self.assertNotIn("docs/review_v04.md", FILES)
        self.assertNotIn("docs/review_v03.md", FILES)

    def test_rejects_carriage_returns(self):
        with scratch("text") as folder:
            base = Path(folder).resolve()
            self.assertEqual(base.parent, ROOT / "out")
            member = "example.m"
            with patch.object(package_t1, "ROOT", base):
                for raw in (b"one\r\ntwo\n", b"one\rtwo"):
                    with self.subTest(raw=raw):
                        (base / member).write_bytes(raw)
                        with self.assertRaisesRegex(ValueError, r"Carriage return.*example\.m"):
                            read_member(member)
                        self.assertEqual((base / member).read_bytes(), raw)

    def test_matlab_delimiters(self):
        for path in FILES:
            if path.endswith(".m"):
                with self.subTest(path=path):
                    check_delimiters(read(path), path)

    def test_delimiter_checker_itself(self):
        check_delimiters("x = [f('a''b)', \"c%d\") ...\n 2]; % )\ny = x';", "valid")
        for damaged in ("f(x", "f(x]", "f('x)", 's = "unfinished', "x = {1 2];"):
            with self.assertRaises(AssertionError):
                check_delimiters(damaged, "broken")

    def test_matlab_block_balance(self):
        # Only block balance and file naming. This is not a MATLAB syntax check.
        start = re.compile(r"^(classdef|methods|properties|function|if|for|while|try|switch)\b")
        for path in FILES:
            if not path.endswith(".m"):
                continue
            code = read(path)
            name = path.rsplit("/", 1)[-1][:-2]
            self.assertRegex(code.splitlines()[0], rf"\b{name}\b")
            stack = []
            for n, line in enumerate(code.splitlines(), 1):
                line = line.strip()
                if start.match(line):
                    stack.append(n)
                if line == "end":
                    self.assertTrue(stack, (path, n))
                    stack.pop()
            self.assertFalse(stack, (path, stack))

    def test_t1_boundary(self):
        for member in FILES:
            if member.endswith(".m"):
                code = read(member)
                self.assertNotRegex(code, r"(?i)OnlineOnly|WindowsOnly")
                self.assertNotRegex(code, r"\b(?:parfor|parpool|mex|codegen|system|webwrite|"
                                    r"webread|new_system|sim|rng|loadBedBpp|splitOrders)\b")
                self.assertNotIn("bed-bpp_v1", code)
                self.assertNotRegex(code, r"[A-Z]:[\\/]")
                if not member.endswith("probeS1.m"):
                    self.assertNotRegex(code, r"\b(?:load_system|close_system|bdIsLoaded)\(")

    def test_code_zip_in_memory(self):
        payload = build_bytes()
        self.assertEqual(payload, build_bytes())
        verify(payload)
        with zipfile.ZipFile(io.BytesIO(payload)) as z:
            self.assertEqual(RELEASE, "v05")
            self.assertEqual(ZIP_TIME[RELEASE], (2026, 12, 24, 12, 34, 0))
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v04"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v02"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v03"])
            self.assertTrue(all(i.date_time == ZIP_TIME[RELEASE] for i in z.infolist()))
            self.assertIn("START_HERE.m", z.namelist())
            self.assertEqual(len(z.namelist()), len(set(z.namelist())))
            for item in z.namelist():
                self.assertNotRegex(item, r"(^[/.]|\\|:|\.\.|^data/|^out/|^inbox/|^dist/|"
                                    r"^AGENTS\.md|bed-bpp_v1\.json|\.mat$|\.zip$)")
                self.assertEqual(z.read(item), (ROOT / item).read_bytes())


def synthetic_summary(n):
    probes = {name: dict(name=name, status="passed", diagnostic="", details={})
              for name in run_local.JOBS}
    probes["environment"]["details"] = {
        "products": [{"Name": "MATLAB"}, {"Name": run_local.STATS}],
        "validationTiming": {"count": 1000, "invalid": 0},
    }
    probes["tests"]["details"] = dict(total=n, passed=n, failed=0, incomplete=0)
    return dict(codeVersion=RELEASE, stage="S1", status="COMPLETE", reused=0,
                computeVersion=package_t1.stage_versions()["S1"],
                platform="SYNTHETIC", matlabVersion="fixture", probes=list(probes.values()))


class DevelopmentChecks(unittest.TestCase):
    """All inputs are synthetic. No launcher or MATLAB process is used."""

    def setUp(self):
        self.n = run_local.expected_tests()
        self.base = synthetic_summary(self.n)

    def test_all_eleven_decisions(self):
        cases = [
            ("all pass", True),
            ("missing toolbox and normcdf", True),
            ("toolbox listed", False),
            ("unrelated statistics error", False),
            ("one test failed", False),
            ("too few tests", False),
            ("integer solver failed", False),
            ("invalid timing boxes", False),
            ("simulink unavailable", True),
            ("probe not run", False),
            ("reused check", False),
        ]
        for index, (case, expected) in enumerate(cases, 1):
            with self.subTest(row=index, case=case):
                summary = deepcopy(self.base)
                probes = {p["name"]: p for p in summary["probes"]}
                env = probes["environment"]["details"]
                tests = probes["tests"]["details"]
                if index in (2, 3, 4):
                    summary["status"] = "ERROR"
                    probes["statistics"].update(status="failed", diagnostic="Undefined normcdf")
                    if index != 3:
                        env["products"] = [{"Name": "MATLAB"}]
                    if index == 4:
                        probes["statistics"]["diagnostic"] = "Unexpected numerical error"
                elif index == 5:
                    summary["status"] = "ERROR"
                    probes["tests"]["status"] = "failed"
                    tests.update(passed=self.n-1, failed=1)
                elif index == 6:
                    tests.update(total=self.n-1, passed=self.n-1)
                elif index == 7:
                    summary["status"] = "ERROR"
                    probes["integerSolver"]["status"] = "failed"
                elif index == 8:
                    env["validationTiming"]["invalid"] = 1
                elif index == 9:
                    probes["simulink"]["status"] = "unavailable"
                elif index == 10:
                    summary["status"] = "CONTINUE"
                    summary["probes"][-1] = []
                elif index == 11:
                    summary["reused"] = 1
                result = run_local.judge(summary, RELEASE, self.n)
                self.assertIs(result["local_dev_check"], expected)
                self.assertEqual(bool(result["reasons"]), not expected)
                self.assertEqual(result["s1_complete"], summary["status"] == "COMPLETE")
                if index == 2:
                    self.assertEqual(result["missing_toolboxes"], [run_local.STATS])
                if index == 9:
                    self.assertEqual(result["optional"]["simulink"], "unavailable")

    def test_required_environment_and_image(self):
        for name in ("environment", "image"):
            with self.subTest(probe=name):
                s = deepcopy(self.base)
                next(row for row in s["probes"] if row["name"] == name)["status"] = "failed"
                verdict = run_local.judge(s, RELEASE, self.n)
                self.assertFalse(verdict["local_dev_check"])
                self.assertIn(name, " ".join(verdict["reasons"]))

    def test_missing_or_ambiguous_evidence(self):
        for value in (None, {}, [], "invalid"):
            self.assertFalse(run_local.judge(value, RELEASE, self.n)["local_dev_check"])
        for field, value in (("codeVersion", "v03"), ("stage", "S2"), ("reused", False),
                             ("reused", None), ("probes", None), ("probes", [{}])):
            with self.subTest(field=field, value=value):
                summary = dict(self.base, **{field: value})
                self.assertFalse(run_local.judge(summary, RELEASE, self.n)["local_dev_check"])
        s = deepcopy(self.base)
        s["probes"][-1] = s["probes"][0]
        self.assertFalse(run_local.judge(s, RELEASE, self.n)["local_dev_check"])
        for field, value in (("total", self.n + 1), ("passed", self.n - 1), ("failed", 1),
                             ("incomplete", 1), ("incomplete", False)):
            with self.subTest(count=field, value=value):
                s = deepcopy(self.base)
                s["probes"][5]["details"][field] = value
                self.assertFalse(run_local.judge(s, RELEASE, self.n)["local_dev_check"])
        s = deepcopy(self.base)
        s["probes"][0]["details"]["validationTiming"].pop("invalid")
        self.assertFalse(run_local.judge(s, RELEASE, self.n)["local_dev_check"])
        s["probes"][0]["details"]["validationTiming"]["invalid"] = False
        s["probes"][5]["details"]["incomplete"] = 1
        self.assertGreaterEqual(len(run_local.judge(s, RELEASE, self.n)["reasons"]), 2)

    def test_statistics_inventory_shapes(self):
        s = deepcopy(self.base)
        s["status"] = "ERROR"
        s["probes"][3].update(status="failed", diagnostic="Undefined normcdf")
        s["probes"][1]["status"] = "unavailable"
        env = s["probes"][0]["details"]
        del env["products"]
        self.assertFalse(run_local.judge(s, RELEASE, self.n)["local_dev_check"])
        for products in (None, [], {}, [{"Name": ""}], [{"Name": "MATLAB"}, None],
                         {"Name": run_local.STATS}, "unknown"):
            with self.subTest(products=products):
                env["products"] = products
                verdict = run_local.judge(s, RELEASE, self.n)
                self.assertFalse(verdict["local_dev_check"])
                self.assertFalse(verdict["missing_toolboxes"])
        env["products"] = {"Name": "MATLAB"}
        result = run_local.judge(s, RELEASE, self.n)
        self.assertTrue(result["local_dev_check"])
        self.assertFalse(result["s1_complete"])
        self.assertEqual(result["optional"]["memory"], "unavailable")

    def test_collect_synthetic_results(self):
        with scratch("collect") as folder:
            code = Path(folder).resolve()
            self.assertEqual(code.parent, ROOT / "out")
            self.assertTrue(run_local.collect_result(code, "S1", self.base["computeVersion"])[2])
            result = code / "results_v05_S1_SYNTHETIC_20261224_040000_000_JST.zip"
            result.write_bytes(b"corrupt input")
            self.assertTrue(run_local.collect_result(code, "S1", self.base["computeVersion"])[2])
            raw = json.dumps(self.base).encode()
            with zipfile.ZipFile(result, "w") as z:
                z.writestr("summary.json", raw)
            self.assertTrue(run_local.collect_result(code, "S1", self.base["computeVersion"])[2])
            saved = code / "out" / "S1" / self.base["computeVersion"] / "summary.json"
            saved.parent.mkdir(parents=True)
            saved.write_bytes(b"{}")
            self.assertTrue(run_local.collect_result(code, "S1", self.base["computeVersion"])[2])
            saved.write_bytes(raw)
            self.assertEqual(run_local.collect_result(code, "S1", self.base["computeVersion"]), (result, self.base, []))
            (code / "results_v05_S1_SYNTHETIC_20261224_040000_001_JST.zip").write_bytes(b"")
            self.assertTrue(run_local.collect_result(code, "S1", self.base["computeVersion"])[2])

    def test_evidence_pack_and_non_overwrite(self):
        with scratch("pack") as folder:
            base = Path(folder).resolve()
            self.assertEqual(base.parent, ROOT / "out")
            output = base / "bundles"
            log, record, result = base / "batch.log", base / "run.json", base / "result.zip"
            log.write_bytes(b"fixture log")
            record.write_text('{"official":false}', encoding="utf-8")
            with zipfile.ZipFile(result, "w") as z:
                z.writestr("summary.json", json.dumps(self.base))
            first = run_local.pack(output, result, record, log, "S1")
            self.assertEqual(first.name, "T2_v05_S1_local_results.zip")
            original = first.read_bytes()
            second = run_local.pack(output, None, record, log, "S1")
            self.assertEqual(second.name, "T2_v05_S1_local_results_2.zip")
            self.assertEqual(first.read_bytes(), original)
            for path, extra in ((first, result.name), (second, "NO_RESULT_ZIP.txt")):
                with self.subTest(bundle=path.name), zipfile.ZipFile(path) as z:
                    self.assertIsNone(z.testzip())
                    members = [log.name, record.name, extra]
                    self.assertCountEqual(z.namelist(), members + ["SHA256SUMS.txt"])
                    self.assertEqual(z.read(log.name), log.read_bytes())
                    self.assertEqual(z.read(record.name), record.read_bytes())
                    if path == first:
                        self.assertEqual(z.read(extra), result.read_bytes())
                    else:
                        self.assertTrue(z.read(extra).strip())
                    expected = [hashlib.sha256(z.read(n)).hexdigest() + "  " + n for n in members]
                    self.assertCountEqual(z.read("SHA256SUMS.txt").decode().splitlines(), expected)



class BatchDouble:
    """Run the real timeout/handle logic without starting any OS processes."""

    def __init__(self, summary, timeout=False):
        self.summary = summary
        self.timeout = timeout
        self.job, self.process, self.thread, self.other = object(), object(), object(), object()
        self.events = []

    def new_job(self):
        return self.job

    def launch(self, cmd, cwd, env, log, flags):
        self.cmd, self.cwd, self.env, self.flags = cmd, cwd, env, flags
        self.log = Path(log.name)
        return self.process, self.thread

    def attach(self, job, process):
        self.events.append(("attach", job, process))

    def resume(self, thread):
        self.events.append(("resume", thread))
        if self.summary is None:
            return
        raw = json.dumps(self.summary).encode()
        folder = self.cwd / "out" / "S1" / self.summary["computeVersion"]
        folder.mkdir(parents=True)
        (folder / "summary.json").write_bytes(raw)
        result = self.cwd / f"results_{RELEASE}_S1_SYNTHETIC_20261224_123400_000_JST.zip"
        with zipfile.ZipFile(result, "w") as z:
            z.writestr("summary.json", raw)

    def wait(self, process, millis):
        self.events.append(("wait", process, millis))
        if self.timeout:
            return 124 if ("terminate", self.job) in self.events else None
        return 1 if self.summary is None or self.summary["status"] == "ERROR" else 0

    def terminate(self, job):
        self.events.append(("terminate", job))

    def abort_suspended(self, process, code):
        self.events.append(("abort", process, code))

    def close(self, handle):
        self.events.append(("close", handle))


class LauncherChecks(unittest.TestCase):
    def exercise(self, api, args, expected):
        with scratch("launcher") as folder:
            base = Path(folder).resolve()
            exe = base / "matlab.exe"
            exe.write_bytes(b"fixture")
            with (patch.object(run_local, "ROOT", base),
                  patch.object(windows_job, "WindowsAPI", return_value=api),
                  patch.object(run_local, "windows_host", return_value=True),
                  patch.dict(os.environ, MATLABPATH="must disappear"),
                  redirect_stdout(io.StringIO())):
                rc = run_local.main(["--exe", str(exe), *args])
            self.assertEqual(rc, expected)
            self.assertEqual(api.cmd, [str(exe), "-wait", "-sd", str(api.cwd),
                                       "-batch", "START_HERE('S1')"])
            self.assertEqual(api.flags & 0x08004004, 0x08004004)
            case = api.cwd.parent
            self.assertEqual(case.parent, base / "out" / "local")
            self.assertEqual(api.log.parent, case)
            self.assertNotIn("MATLABPATH", api.env)
            for key, target in (("TEMP", "tmp"), ("TMP", "tmp"), ("MATLAB_PREFDIR", "prefs")):
                self.assertEqual(Path(api.env[key]), case / target)
                self.assertTrue((case / target).is_dir())
            self.assertEqual(api.events[:2], [("attach", api.job, api.process),
                                             ("resume", api.thread)])
            self.assertEqual(api.events[-3:], [("close", api.thread), ("close", api.process),
                                              ("close", api.job)])
            self.assertFalse(any(api.other in event for event in api.events))
            records = list(case.glob("run-*.json"))
            self.assertEqual(len(records), 1)
            proof = json.loads(records[0].read_bytes())
            self.assertIs(proof["official"], False)
            self.assertEqual(proof["evidence"], "local development check")
            self.assertEqual(proof["stage"], "S1")
            self.assertIs(proof["local_dev_check"], expected == 0)
            self.assertEqual(proof["codeZipSha256"], hashlib.sha256(build_bytes()).hexdigest())
            with zipfile.ZipFile(base / "dist" / "T2_v05_S1_local_results.zip") as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(z.read(records[0].name), records[0].read_bytes())
                self.assertIn(api.log.name, z.namelist())
                self.assertIn(proof["result_zip"] or "NO_RESULT_ZIP.txt", z.namelist())
                self.assertIn("SHA256SUMS.txt", z.namelist())
            return proof

    def test_default_stage_and_missing_toolbox_exit_zero(self):
        s = synthetic_summary(run_local.expected_tests())
        s["status"] = "ERROR"
        s["probes"][0]["details"]["products"] = {"Name": "MATLAB"}
        s["probes"][3].update(status="failed", diagnostic="Missing normcdf")
        api = BatchDouble(s)
        proof = self.exercise(api, [], 0)
        self.assertFalse(proof["s1_complete"])
        self.assertEqual(proof["matlab_exit"], 1)
        self.assertFalse(proof["timed_out"])
        self.assertEqual(api.events[2:-3], [("wait", api.process, 1200000)])

    def test_failed_check_overrides_process_success(self):
        s = synthetic_summary(run_local.expected_tests())
        s["probes"][0]["details"]["validationTiming"]["invalid"] = 1
        api = BatchDouble(s)
        proof = self.exercise(api, ["--stage", "S1"], 1)
        self.assertEqual(proof["matlab_exit"], 0)
        self.assertTrue(proof["s1_complete"])
        self.assertTrue(proof["reasons"])

    def test_timeout_terminates_only_the_owned_job_and_retains_evidence(self):
        for s in (None, synthetic_summary(run_local.expected_tests())):
            with self.subTest(has_result=s is not None):
                api = BatchDouble(s, timeout=True)
                proof = self.exercise(api, ["--timeout-seconds", "3"], 1)
                self.assertEqual(api.events[2:-3], [("wait", api.process, 3000),
                                                    ("terminate", api.job),
                                                    ("wait", api.process, 10000)])
                self.assertTrue(proof["timed_out"])
                self.assertIn("timed out", " ".join(proof["reasons"]))
                self.assertEqual(proof["matlab_exit"], 124)


if __name__ == "__main__":
    outcome = unittest.main(verbosity=2, exit=False).result
    print("Text-level checks only. MATLAB was not executed.", file=sys.stderr, flush=True)
    raise SystemExit(0 if outcome.wasSuccessful() else 1)
