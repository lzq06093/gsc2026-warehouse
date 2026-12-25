"""Offline contract and packaging checks. These do not execute MATLAB."""
from __future__ import annotations

from contextlib import contextmanager, redirect_stdout
from copy import deepcopy
import hashlib
import ast
import ctypes as ct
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
import reference_orders
import reference_packing as packing
import reference_erc as erc
import reference_methods as methods
import reference_small as small
import reference_compare as comparison
import freeze_p1
import verify_gate
from verify_move import MoveChecks
from verify_run import RunChecks
from verify_arm import ArmChecks
from verify_safety import SafetyChecks
from verify_recall import RecallChecks, boundary_code
import run_local
import windows_job
from package_t1 import (ROOT, FILES, RELEASE, ZIP_TIME, build_bytes,
                        missing_source_files, read_member, verify)
from transitions import BOX, PALLET, FIXTURE, reference


def read(path):
    return read_member(path).decode("utf-8")


def quoted(text):
    return re.findall(r'"([^"]+)"', text)


def check_documentation():
    for member in FILES:
        if member.endswith(".md") and re.search(r"\?{3,}", read(member)):
            raise ValueError(f"{member}: consecutive question marks in documentation")
    guide = "docs/computation_versions.md"
    anchor = "updating-computation-versions"
    if f"({guide}#{anchor})" not in read("README.md"):
        raise ValueError(f"README.md: missing version update link to {guide}#{anchor}")
    if not re.search(r"(?m)^## Updating computation versions$", read(guide)):
        raise ValueError(f"{guide}: missing heading for #{anchor}")


def constant(name):
    settings = {"name", "jobs", "optionalProbes", "sessionSeconds", "reserveSeconds",
                "stageSeconds", "probe"}
    origin = "src/+rap/stageS1.m" if name in settings else "src/+rap/config.m"
    match = re.search(rf"^(?:c|stage)\.{name}\s*=\s*([^;]+);", read(origin), re.M)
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
        self.assertEqual(sum(sum(row) for row in pairs), 13)
        self.assertFalse(any(row[BOX.index("Held")] for row in pairs))
        self.assertEqual([b for b, allowed in zip(BOX, pairs[BOX.index("Loaded")]) if allowed], ["Shipped"])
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
        self.assertEqual(missing_source_files(), [])
        self.assertIn("src/+rap/readTextFile.m", FILES)
        self.assertIn("@rap.readTextFile", read("src/+rap/readMemory.m"))

    def test_entry_and_s1(self):
        entry = read("START_HERE.m")
        checks = read("src/+rap/probeS1.m")
        self.assertIn(f'value = "{RELEASE}";', read("src/+rap/codeVersion.m"))
        self.assertIn("[c.codeVersion,versions] = rap.codeVersion();", read("src/+rap/stageRegistry.m"))
        self.assertEqual(constant("name"), '"S1"')
        self.assertIn("c.stages(1).computeVersion = versions.S1;", read("src/+rap/stageRegistry.m"))
        self.assertEqual(constant("probe"), "@rap.probeS1")
        self.assertEqual(list(run_local.JUDGES), ["S1", "S2", "S4", "S5", "S6"])
        self.assertTrue(entry.startswith("function START_HERE(stageName)"))
        self.assertIn("rap.dispatchStage(root,stageName,rap.stageRegistry())", entry)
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
        for name in ("contractsTest", "recoveryTest", "dataTest", "packingTest", "ercTest", "methodsTest",
                     "smallExactTest", "compareTest", "stageRunTest", "gateRunTest", "recallTest", "safetyTest", "armTest", "moveTest", "runTest"):
            self.assertIn(f"'{name}.m'", checks)
            variable = "methodsSuite" if name == "methodsTest" else "runSuite" if name == "runTest" else name.removesuffix("Test")
            self.assertIn(f"reshape({variable},1,[])", checks)
            self.assertIn(f"isempty({variable})", checks)

    def test_test_inventory(self):
        counts = []
        for filename in ("tests/contractsTest.m", "tests/recoveryTest.m", "tests/dataTest.m",
                         "tests/packingTest.m", "tests/ercTest.m", "tests/methodsTest.m",
                         "tests/smallExactTest.m", "tests/compareTest.m", "tests/stageRunTest.m",
                         "tests/gateRunTest.m", "tests/recallTest.m", "tests/safetyTest.m", "tests/armTest.m", "tests/moveTest.m", "tests/runTest.m"):
            code = read(filename)
            names = check_methods(code, filename)
            self.assertTrue(names)
            self.assertEqual(len(set(names)), len(names))
            if filename == "tests/recoveryTest.m":
                self.assertIn("memoryRecordHasCommonFields", names)
                self.assertIn("summaryNamesPlatform", names)
            counts.append(len(names))
        self.assertEqual(counts[0], 44)
        order_names = """orderAcceptsRowOfBoxes orderAcceptsColumnOfBoxes
            orderRejectsNonScalarInput orderRequiresEveryField orderRejectsWrongFieldTypes
            orderIdRejectsBlankAndMissing orderDestinationMayBeMissing
            orderRejectsOtherSchemaVersion orderRejectsEmptyBoxes orderRejectsBoxMatrix
            orderRejectsDuplicateBoxIds orderRejectsMissingBoxId orderRejectsForeignOrderId
            orderReportsBoxPosition orderAcceptsUnknownLogicals orderReportsAllProblems noEntryToHeld""".split()
        self.assertTrue(set(order_names).issubset(check_methods(
            read("tests/contractsTest.m"), "tests/contractsTest.m")))
        self.assertGreaterEqual(counts[1], 50)
        # Preserve all earlier suite counts after subtracting the five new cases.
        self.assertEqual(counts[:10], [44, 50, 31, 31, 17, 15, 10, 14, 9, 6])
        earlier = [n-added for n, added in zip(counts[:10], (1, 0, 3, 0, 1, 0, 0, 0, 0, 0), strict=True)]
        for end, total in enumerate((43, 93, 121, 152, 168, 183, 193, 207, 216, 222), 1):
            self.assertEqual(sum(earlier[:end]), total)
        self.assertEqual(sum(counts[:10]), 227)
        self.assertGreaterEqual(counts[10], 14)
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
        self.assertEqual(list(versions), ["S1", "S2", "S4", "S5", "S6"])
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
        self.assertIn("docs/review_v23.md", FILES)
        self.assertNotIn("docs/review_v22.md", FILES)
        self.assertNotIn("docs/review_v21.md", FILES)
        self.assertNotIn("docs/review_v20.md", FILES)
        self.assertNotIn("docs/review_v19.md", FILES)
        self.assertNotIn("docs/review_v18.md", FILES)
        self.assertNotIn("docs/review_v17.md", FILES)
        for name in ("docs/limitations.md", "tools/gate_reference.py", "tools/verify_gate.py"):
            self.assertIn(name, FILES)
        self.assertNotIn("docs/review_v16.md", FILES)
        self.assertNotIn("docs/review_v15.md", FILES)
        self.assertNotIn("docs/review_v14.md", FILES)
        self.assertNotIn("docs/review_v13.md", FILES)
        self.assertNotIn("docs/review_v12.md", FILES)
        self.assertNotIn("docs/review_v11.md", FILES)
        self.assertNotIn("docs/review_v10.md", FILES)
        self.assertNotIn("docs/review_v09.md", FILES)
        self.assertNotIn("docs/review_v08.md", FILES)
        self.assertNotIn("docs/review_v07.md", FILES)
        self.assertIn("docs/computation_versions.md", FILES)
        self.assertNotIn("docs/review_v06.md", FILES)
        self.assertNotIn("docs/review_v05.md", FILES)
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

    def test_documentation_integrity(self):
        check_documentation()

    def test_documentation_damage_rejected(self):
        original = read
        for member in FILES:
            if not member.endswith(".md"):
                continue
            def damaged(path):
                return original(path) + ("\n???\n" if path == member else "")
            with self.subTest(member=member), patch(__name__ + ".read", damaged):
                with self.assertRaisesRegex(ValueError, re.escape(member)):
                    check_documentation()
        for member, old, new in (
                ("docs/computation_versions.md", "## Updating computation versions", "## Renamed heading"),
                ("README.md", "#updating-computation-versions", "#broken-anchor")):
            def damaged(path):
                text = original(path)
                return text.replace(old, new) if path == member else text
            with self.subTest(member=member), patch(__name__ + ".read", damaged):
                with self.assertRaisesRegex(ValueError, re.escape(member)):
                    check_documentation()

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
        self.assertEqual(package_t1.sampling_errors(), [])
        for member in FILES:
            if member.endswith(".m"):
                code = read(member)
                self.assertNotRegex(code, r"(?i)OnlineOnly|WindowsOnly")
                self.assertNotRegex(boundary_code(member, code), r"\b(?:parfor|parpool|mex|codegen|system|webwrite|"
                                    r"webread|new_system|sim|rng)\b")
                if member not in ("src/+rap/probeS2.m", "src/+rap/tuningOrders.m", "src/+rap/gateOrders.m"):
                    self.assertNotIn("bed-bpp_v1", code)
                self.assertNotRegex(code, r"[A-Z]:[\\/]")
                if not member.endswith("probeS1.m"):
                    self.assertNotRegex(code, r"\b(?:load_system|close_system|bdIsLoaded)\(")

    def test_code_zip_in_memory(self):
        payload = build_bytes()
        self.assertEqual(payload, build_bytes())
        verify(payload)
        with zipfile.ZipFile(io.BytesIO(payload)) as z:
            self.assertEqual(RELEASE, "v23")
            self.assertEqual(ZIP_TIME[RELEASE], (2027, 1, 8, 12, 0, 0))
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v21"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v20"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v19"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v18"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v17"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v16"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v15"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v14"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v13"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v12"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v11"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v10"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v09"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v08"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v07"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v06"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v05"])
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v01"])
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


class DependencyFixture:
    """Small complete project, existing only inside a disposable scratch directory."""
    def __init__(self, root):
        self.root = root
        self.files = list(package_t1.FRAMEWORK_FILES) + list(sorted(package_t1.LABEL_FILES))
        self.files += ["stage_versions.json", "tests/fixtures/input.json", "README.md", "tools/tool.py"]
        self.manifest = {"framework": {"version": "pending", "sha256": "pending",
                                        "files": list(package_t1.FRAMEWORK_FILES)}, "stages": {}}
        for member in self.files:
            self.write(member, "% fixture\n" if member.endswith(".m") else "fixture\n")
        self.add_file("src/+rap/shared.m", "function shared()\nend\n")
        for name in ("S1", "S2", "S3"):
            self.add_stage(name)

    def write(self, member, text):
        file = self.root / member
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8", newline="\n")

    def add_file(self, member, text):
        self.files.append(member)
        self.write(member, text)

    def add_stage(self, name):
        own = f"src/+rap/own{name}.m"
        self.add_file(own, f"function own{name}()\nrap.shared();\nend\n")
        entry = f"src/+rap/stage{name}.m"
        self.add_file(entry, f'''function stage = stage{name}()
stage.name = "{name}";
stage.jobs = "job";
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 600;
stage.reserveSeconds = 120;
stage.stageSeconds = 1800;
stage.probe = @rap.own{name};
end
''')
        self.manifest["stages"][name] = {"revision": 1, "computeVersion": "pending",
                                          "sha256": "pending",
                                          "files": sorted([entry, own, "src/+rap/shared.m"])}

    def refresh(self):
        self.manifest["stages"]["S1"]["files"] = package_t1.computation_files()
        versions = package_t1.computed_versions(self.manifest)
        self.manifest["framework"].update(versions["framework"])
        for name, values in versions["stages"].items():
            self.manifest["stages"][name].update(values)
        self.save()
        self.write("src/+rap/codeVersion.m", package_t1.code_version_text(self.manifest))
        self.write("src/+rap/stageRegistry.m", package_t1.stage_registry_text(self.manifest))

    def save(self):
        self.write("stage_versions.json", json.dumps(self.manifest, indent=2) + "\n")

    def labels(self):
        versions = package_t1.computed_versions(self.manifest)
        return {"framework": versions["framework"]["version"],
                **{n: v["computeVersion"] for n, v in versions["stages"].items()}}

    def change(self, member):
        file = self.root / member
        self.write(member, file.read_text(encoding="utf-8") + "\n% changed\n")


@contextmanager
def dependency_fixture():
    with scratch("dependencies") as folder:
        root = Path(folder).resolve()
        fixture = DependencyFixture(root)
        with patch.object(package_t1, "ROOT", root), patch.object(package_t1, "FILES", fixture.files):
            fixture.refresh()
            package_t1.stage_versions()  # Every scenario starts from a valid project.
            yield fixture


def plan_checker_dependencies():
    """Follow all package references, including handles and local subfunctions."""
    pending = ["checkPlan"]
    visited = set()
    while pending:
        name = pending.pop()
        if name in visited:
            continue
        visited.add(name)
        path = f"src/+rap/{name}.m"
        if path not in FILES:
            raise ValueError(f"Unlisted audit dependency: {path}")
        code = package_t1.mask_matlab(read(path))
        if re.search(r"\b(?:packPallet|packOrder|supportPolygon|candidates)\b", code, re.I):
            raise ValueError(f"Placement dependency in {path}")
        if re.search(r"\b(?:eval|evalc|evalin|feval|str2func|import|run|builtin|dispatch|"
                     r"cellfun|arrayfun|structfun)\b|\brap\s*\.\s*\(", code, re.I):
            raise ValueError(f"Indirect dispatch in {path}")
        pending.extend(re.findall(r"\brap\s*\.\s*(\w+)", code))
    return visited


def check_exact_options(source):
    # Inspect the actual options assignment and its use, ignoring comments.
    active = package_t1.mask_matlab(source)
    start = re.search(r"(?m)^options\s*=\s*optimoptions\(", active)
    if not start:
        raise ValueError("Missing integer solver options")
    end = active.index(";", start.end())
    options = re.sub(r"\.\.\.[^\n]*\n", "", source[start.end():end])
    if not re.match(r"\s*'intlinprog'\s*,", options):
        raise ValueError("Wrong solver")
    for name, value in (("RelativeGapTolerance", "0"), ("AbsoluteGapTolerance", "1e-9"),
                        ("ConstraintTolerance", "1e-9")):
        values = re.findall(rf"'{name}'\s*,\s*([^,\s)]+)", options)
        if values != [value]:
            raise ValueError(f"Missing or incorrect {name}")
    tail = active[end:]
    if re.search(r"\boptions(?:\.\w+)?\s*=", tail) or not re.search(
            r"\bintlinprog\([^;]*,\s*options\s*\);", tail):
        raise ValueError("Unverified options passed to intlinprog")


class ComparisonChecks(unittest.TestCase):
    def test_eighth_suite_and_dependencies(self):
        spec = package_t1.load_manifest()
        self.assertEqual(list(spec["stages"]), ["S1", "S2", "S4", "S5", "S6"])
        self.assertEqual(spec["framework"]["version"], "fb74aeca1d133477c")
        self.assertEqual(spec["stages"]["S2"]["computeVersion"], "c9c8fe0401de9e053")
        names = ("gateSettings", "pickPlan", "tuneSettings", "comparePlans", "bootstrapMean", "tInterval")
        additions = [f"src/+rap/{name}.m" for name in names]+[
            "tests/compareTest.m", "tests/fixtures/compare_expected.json"]
        for path in additions:
            self.assertIn(path, FILES)
            self.assertIn(path, spec["stages"]["S1"]["files"])
            self.assertNotIn(path, spec["stages"]["S2"]["files"])
        self.assertIn("tools/reference_compare.py", FILES)
        for member in FILES:
            if member.startswith("src/") and member.endswith(".m"):
                self.assertNotRegex(read(member), r"(?i)\b(?:tinv|prctile|quantile|bootci|rand|randi|randn|"
                                                  r"randperm|rng|RandStream)\b")
        source = read("tests/compareTest.m")
        expected = """constants handSelection fourOrderExample formulaTuning formulaComparisons
            firstGroupAndSimpleTie seededTables syntheticEndToEnd sharedDrawsAndStream constantAndTwoRows
            invalidRunLabels invalidRunValues missingTunedColumns invalidDifferences""".split()
        self.assertTrue(set(expected).issubset(check_methods(source, "tests/compareTest.m")))
        for token in ("V15_COMPARE", "rap.runConfig(", "rap.seededOrder(", "methods_expected.json"):
            self.assertIn(token, source)
        self.assertEqual(read("src/+rap/comparePlans.m").count("rap.bootstrapMean("), 1)
        self.assertIn("betaincinv(", read("src/+rap/tInterval.m"))
        self.assertNotIn("rap.runConfig(", read("src/+rap/tuneSettings.m"))

    def test_reference_bytes_and_reconstruction(self):
        raw = read_member("tests/fixtures/compare_expected.json")
        self.assertLessEqual(len(raw), 128*1024)
        self.assertEqual(raw, comparison.expected_bytes())
        fixture = json.loads(raw)
        self.assertEqual(fixture["draws"], [4, 2, 3, 3, 2, 3, 2, 2, 2, 3, 2, 2])
        self.assertGreaterEqual(len(fixture["tuning"]), 20)
        self.assertGreaterEqual(len(fixture["comparisons"]), 8)
        self.assertEqual(len(comparison.COMBINATIONS), 70)
        self.assertEqual(len(comparison.synthetic_orders()), 10)
        self.assertEqual(len(fixture["integratedCompare"]["selections"]), 10)
        self.assertEqual(len({x["seed"] for x in fixture["tuning"]}), len(fixture["tuning"]))
        self.assertEqual(len({x["seed"] for x in fixture["comparisons"]}), len(fixture["comparisons"]))
        for item in fixture["tuning"]:
            self.assertEqual(set(item), {"seed", "answer"})
            rows = comparison.seeded_table(item["seed"])
            self.assertTrue(2 <= len(rows) <= 50)
            self.assertLessEqual(len({e for r in rows for _, e in r}), 6)
            answer = item["answer"]
            self.assertEqual(len(answer["allMeans"]), 4)
            for j, means in enumerate(answer["allMeans"]):
                self.assertEqual(len(means), 70)
                self.assertEqual(means.count(min(means)), answer["tiedCount"][j])
                self.assertAlmostEqual(min(means)/answer["units"], answer["meanErc"][j], delta=1e-9)
        counts = set()
        for item in fixture["comparisons"]:
            self.assertEqual(set(item), {"seed", "tuningSeed", "answer"})
            rows = comparison.seeded_table(item["seed"])
            self.assertTrue(2 <= len(rows) <= 200)
            counts.add(len(rows))
            answer = item["answer"]
            self.assertEqual(len(answer["summary"]), 4)
            self.assertEqual(len(answer["selections"]), len(rows))
            self.assertTrue(all(len(r) == 12 for r in answer["selections"]))
        self.assertIn(200, counts)

    def test_worked_comparisons(self):
        data = comparison.fixtures()
        four = data["four"]
        self.assertAlmostEqual(four["summary"][0][2], -0.075, delta=1e-9)
        self.assertAlmostEqual(four["summary"][2][2], -0.025, delta=1e-9)
        self.assertEqual([x[2] for x in four["selections"]], [0, 1, 0, 0])
        self.assertEqual(data["formulaTune"]["simpleRule"], "B2")
        self.assertEqual(data["formulaTune"]["tiedCount"], [1, 1, 5, 1])
        self.assertEqual(data["formulaTune"]["meanErc"], [0.3375, 0.2855, 0.3935, 0.299])
        for row, difference in zip(data["formulaCompare"]["summary"],
                                   (0.140573770, 0.225409836, 0.081557377, 0.159016393), strict=True):
            self.assertAlmostEqual(row[2], difference, delta=1e-9)
            self.assertEqual(row[-1], 2)
        self.assertAlmostEqual(comparison.critical(2), 12.7062047361747, delta=1e-9)
        self.assertAlmostEqual(comparison.critical(4), 3.182446305284, delta=1e-9)

    def test_each_incorrect_rule_changes_an_answer(self):
        wrong = comparison.mutation_witnesses()
        self.assertEqual(set(wrong), {"no_limit", "wrong_budget", "over_erc", "ignore_pallet_tie",
                                      "omit_base", "tight_tuning", "individual", "last_group",
                                      "reverse", "population", "endpoint", "no_warmup"})
        for name, changed in wrong.items():
            self.assertTrue(changed, name)


class SmallChecks(unittest.TestCase):
    def test_precision_and_solver_use(self):
        source = read("src/+rap/smallExact.m")
        check_exact_options(source)
        for name in ("RelativeGapTolerance", "AbsoluteGapTolerance", "ConstraintTolerance"):
            broken = re.sub(rf"'{name}',[^,)]+", f"'{name}',1e-4", source)
            with self.subTest(setting=name), self.assertRaisesRegex(ValueError, name):
                check_exact_options(broken)
        with self.assertRaises(ValueError):
            check_exact_options(source.replace(",[],options);", ",[],[]);"))
        for token in ("rap.blockers(", "rap.erc(", "rap:SmallExactInput", "rap:ExactSolver"):
            self.assertIn(token, source)
        self.assertNotIn("rap.supportPolygon", source)
        compare = read("src/+rap/compareSmall.m")
        for token in ("rap.runConfig(", "rap.smallExact(", "rap:ExactBound", "palletCount == 1"):
            self.assertIn(token, compare)

    def test_fixed_sample_and_release(self):
        path = "tests/fixtures/small_expected.json"
        spec = package_t1.load_manifest()["stages"]
        self.assertEqual(list(spec), ["S1", "S2", "S4", "S5", "S6"])
        for name in ("src/+rap/smallExact.m", "src/+rap/compareSmall.m", "tests/smallExactTest.m", path):
            self.assertIn(name, FILES)
            self.assertIn(name, spec["S1"]["files"])
            self.assertNotIn(name, spec["S2"]["files"])
        self.assertIn("tools/reference_small.py", FILES)
        payload = read_member(path)
        self.assertLessEqual(len(payload), 128*1024)
        self.assertEqual(payload, small.expected_bytes())
        self.assertEqual(hashlib.sha256(payload).hexdigest(),
                         "5b75c10da6ff23abaeb54484207476ac8a83ec469f5f1d3e71fd1ef582405134")
        cases = json.loads(payload)["cases"]
        self.assertEqual(small.SEED, 20270901)
        self.assertEqual([len(c["boxes"]) for c in cases], [3]*5+[4]*7+[5]*8+[6]*10)
        # Replay the single stream and verify every skipped draw, without solving.
        stream = iter(reference_orders.seeded_order(30000, 20270901))
        draw = 0
        for i, c in enumerate(cases, 1):
            self.assertEqual(c["caseId"], i)
            while draw < c["draw"]:
                draw += 1
                trial = []
                for _ in c["boxes"]:
                    a, b, h, r = (next(stream)-1 for _ in range(4))
                    trial.append([1+a % 3, 1+b % 2, 1+h % 2, 20 if r % 10 < 3 else 1])
                mixed = len({b[3] for b in trial}) > 1
                volume = sum(x*y*z for x, y, z, _ in trial)
                self.assertEqual(mixed and 12 <= volume <= 30, draw == c["draw"])
            self.assertEqual(trial, c["boxes"])
            if c["configId"]:
                self.assertEqual(c["status"], "optimal")
                self.assertAlmostEqual(c["methodErc"]-c["exactErc"], c["gap"], delta=1e-12)
                self.assertGreaterEqual(c["gap"], 0)
            else:
                self.assertIsNone(c["gap"])
                self.assertIsNone(c["methodErc"])

    def test_exhaustive_worked_values(self):
        worked = small.worked()
        self.assertEqual([small.exhaustive(b) for b in worked],
                         [small.F("0.008"), small.F("0.090528182"), None, small.F("0.5244")])
        self.assertEqual([small.comparison(b) for b in worked],
                         [("M1R-3", small.F("0.008")), ("M1R-3", small.F("0.090528182")),
                          ("", None), ("B0", small.F("0.646"))])
        self.assertEqual(list(small.method_runs(worked[-1]))[-6:],
                         [(f"M1R-{j}", 2, small.F("0.16")) for j in range(3, 9)])

    def test_small_mutation_witnesses(self):
        witnesses = small.mutation_witnesses()
        self.assertEqual(set(witnesses), {"no_support", "full_support", "half_support", "direct",
                                          "omit_own", "four_layers", "no_turn"})
        for name, case in witnesses.items():
            self.assertIsNotNone(case, name)

    def test_small_suite(self):
        path = "tests/smallExactTest.m"
        text = read(path)
        required = """twoFullLayers fiveFullLayers sixFullLayers excludeCheaperTwoPalletPlans
            singleBoxAndTurnRestrictions weightLimit invalidSmallOrders invalidTimeLimits
            threeThroughFiveBoxes sixBoxes""".split()
        self.assertTrue(set(required).issubset(check_methods(text, path)))
        for token in ("V14_SMALL_GAP", "compareCases(tc.Cases,1:20)", "compareCases(tc.Cases,21:30)",
                      "rap.compareSmall(order,30)", "exact.seconds"):
            self.assertIn(token, text)


class MethodChecks(unittest.TestCase):
    def test_methods_release_and_frozen_code(self):
        spec = package_t1.load_manifest()["stages"]
        self.assertEqual(list(spec), ["S1", "S2", "S4", "S5", "S6"])
        for path in ("src/+rap/boxOrder.m", "src/+rap/methodConfigs.m", "src/+rap/runConfig.m",
                     "tests/methodsTest.m", "tests/fixtures/methods_expected.json"):
            self.assertIn(path, FILES)
            self.assertIn(path, spec["S1"]["files"])
            self.assertNotIn(path, spec["S2"]["files"])
        self.assertIn("tools/reference_methods.py", FILES)
        frozen = {
            "src/+rap/packPallet.m": "8b3e90a7f4f8b2b34f1a1e2c5e14bb11e58a148dfbe3f8f1e5c6aa92d5f95889",
            "src/+rap/packOrder.m": "ffa38ca2cb46a49961996e1f33a8b82af41cff9ab297a642cf472a792668f16b",
            "src/+rap/blockers.m": "2b8ce8a27b5dd203bd982ec3acd4610d7e2e62df643f4dfcb1bf2ca9f24e444e",
            "src/+rap/erc.m": "edccb477c25782d6392ddf62d7cf6ab636a2cdc0e55303dbb20c6f36aab92d78",
            "src/+rap/rankCandidates.m": "443f21bda6d64c42775b77c3ee20a44a4ce85b3e151fa2ffb2a7d7aa6cdc7b54",
            "src/+rap/planErc.m": "4e68692c47f39ce185f0804ef22f71f02567d1a691d462406050710f14350ca8",
            "tests/ercTest.m": "aab793913aea75917167b42f1cbfed5465126733f4af610e062a29058539ea4c",
            "tests/fixtures/erc_expected.json": "750bca6420bdf713393734cef722e0fd45dd5615e89281925dbcc6c458248dcb",
        }
        for path, digest in frozen.items():
            self.assertEqual(hashlib.sha256(read_member(path)).hexdigest(), digest, path)
        source = read("tests/methodsTest.m")
        required = """fixedCatalog workedSequence halfUpAndMinimum baseCoordinates workedAllSettings
            referenceSequences referencePlans equivalentRowsAndZeroSettings labelsAndCustomNumbers
            columnAndLexicalIds singleBox invalidOrders invalidShares invalidConfigurations timedCatalog""".split()
        self.assertTrue(set(required).issubset(check_methods(source, "tests/methodsTest.m")))
        for token in ("V13_RUN_CONFIG", "timeCatalog(43,20261230)", "timeCatalog(90,20261231)",
                      "rap.assignRecall(n,0.03,100001)"):
            self.assertIn(token, source)
        runner = package_t1.mask_matlab(read("src/+rap/runConfig.m"))
        self.assertEqual(re.findall(r"\brap\.(\w+)\(", runner), ["boxOrder", "packOrder", "checkPlan", "planErc"])
        self.assertRegex(runner, r"cost = NaN;\s+if isempty\(issues\)\s+cost = rap\.planErc\(order,plan\);\s+end")
        self.assertIn("numel(issues)", runner)

    def test_all_ordering_witnesses(self):
        cases = methods.sequence_cases()
        self.assertGreaterEqual(len(cases), 30)
        counts = set()
        different_heights = identical_sizes = 0
        for case in cases:
            rows = case["rows"]
            n = len(rows)
            self.assertTrue(1 <= n <= 90)
            counts.add(sum(row[4] for row in rows))
            ids = [row[0] for row in rows]
            self.assertEqual(sorted(ids), list(range(1, n+1)))
            if n > 1:
                self.assertNotEqual(ids, sorted(ids))
            different_heights += any(a[1]*a[2] == b[1]*b[2] and a[3] != b[3] for a in rows for b in rows)
            identical_sizes += len({r[1:4] for r in rows}) < n
            self.assertEqual(len(case["sequences"]), 9)
            for sequence in case["sequences"]:
                self.assertEqual(sorted(sequence), sorted(ids))
        self.assertTrue({0, 1, 2, 3, 5, 14}.issubset(counts))
        self.assertGreaterEqual(min(different_heights, identical_sizes), 10)

    def test_all_nine_wrong_ordering_rules(self):
        results = methods.mutation_witnesses()
        self.assertEqual(set(results), {"volume", "ignore_height", "descending_id", "small_first",
                                        "floor", "no_minimum", "even", "reverse", "front"})
        for rule, changes in results.items():
            self.assertGreater(changes, 0, rule)

    def test_all_method_links_and_results(self):
        fixture = read_member("tests/fixtures/methods_expected.json")
        self.assertLessEqual(len(fixture), 128*1024)
        self.assertEqual(fixture, methods.expected_bytes())
        counts = methods.coverage()
        self.assertGreaterEqual(counts["orders"], 8)
        self.assertGreaterEqual(counts["short"], 6)
        self.assertGreaterEqual(counts["varied"], 6)
        self.assertGreaterEqual(counts["palletChanges"], 2)
        catalog = methods.catalog()
        self.assertEqual(len(catalog), 33)
        labels = ["B0"]+[f"{g}-{i}" for g in ("B1", "B2", "M1", "M1R") for i in range(1, 9)]
        self.assertEqual([c[0] for c in catalog], labels)
        for case in methods.order_cases():
            n = len(case["boxes"])
            self.assertTrue(5 <= n <= 40)
            self.assertEqual([link["configId"] for link in case["links"]], labels)
            targets = [link["planIndex"] for link in case["links"]]
            plans = case["plans"]
            self.assertEqual(set(targets), set(range(1, len(plans)+1)))
            self.assertEqual(targets[25:27], [targets[20], targets[24]])
            unique = {json.dumps((p["positions"], p["pallets"]), sort_keys=True) for p in plans}
            self.assertEqual(len(unique), len(plans))
            for plan in plans:
                self.assertEqual(sorted(row[0] for row in plan["positions"]), list(range(1, n+1)))
                self.assertTrue(all(len(row) == 7 for row in plan["positions"]))
                self.assertTrue(0 <= plan["erc"] <= n)


class ErcChecks(unittest.TestCase):
    def test_release_and_fifth_suite(self):
        manifest = package_t1.load_manifest()
        self.assertEqual(list(manifest["stages"]), ["S1", "S2", "S4", "S5", "S6"])
        self.assertEqual(manifest["framework"]["version"], "fb74aeca1d133477c")
        self.assertEqual(manifest["stages"]["S2"]["computeVersion"], "c9c8fe0401de9e053")
        for member in ("src/+rap/blockers.m", "src/+rap/erc.m", "src/+rap/planErc.m",
                       "src/+rap/rankCandidates.m", "tests/ercTest.m", "tests/fixtures/erc_expected.json"):
            self.assertIn(member, FILES)
            self.assertIn(member, manifest["stages"]["S1"]["files"])
            self.assertNotIn(member, manifest["stages"]["S2"]["files"])
        self.assertIn("tools/reference_erc.py", FILES)
        inventory = check_methods(read("tests/ercTest.m"), "tests/ercTest.m")
        required = """fourBoxExample interveningGap reverseRiskOrder sixCandidates scoreTieAndSwitch
            stabilityAfterRanking emptyAndTolerance enumerationAndPermutations allRankings rankingAcrossBlockBoundary weightedOrders
            previousPlansPreserved productOrderAndSharedPaths invalidProbabilities invalidRankInputs
            invalidWeightsAndPlan timedOrders""".split()
        self.assertTrue(set(required).issubset(inventory))
        self.assertIn("rap.checkPlan(order,plan)", read("src/+rap/planErc.m"))
        self.assertIn("rap.rankCandidates(", read("src/+rap/packPallet.m"))
        for token in ("V12_PACK_ORDER", "timeWeighted(43,20261230)", "timeWeighted(90,20261231)",
                      "rap.assignRecall(n,0.03,100001)", "[0 0;2000 0;0 100]"):
            self.assertIn(token, read("tests/ercTest.m"))

    def test_exact_reference_bytes_and_coverage(self):
        fixture = read_member("tests/fixtures/erc_expected.json")
        self.assertLessEqual(len(fixture), 128*1024)
        self.assertEqual(fixture, erc.expected_bytes())
        counts = erc.coverage()
        self.assertEqual(counts["graphs"], 50)
        for key, minimum in dict(indirect=15, gaps=15, rankings=12, indirectRanks=6, mixedRanks=6,
                                 orders=16, lambdaOnly=4, muOnly=4, both=4, lambdaChanged=4,
                                 muChanged=4, centerSkips=4, multi=3).items():
            self.assertGreaterEqual(counts[key], minimum, key)
        for case in erc.lift_cases():
            self.assertTrue(1 <= len(case["placed"]) <= 12)
            self.assertEqual(case["total"], sum(case["each"]))
            self.assertTrue(all(isinstance(x, erc.F) for x in case["each"]))
        for case in erc.rank_cases():
            self.assertTrue(1 <= len(case["rows"]) <= 100)
            self.assertCountEqual(case["rows"], case["ranked"])
            scores = case["score"]
            self.assertTrue(all(a == b or b-a > erc.F(1, 10**6) for a, b in zip(scores, scores[1:])))
        for case in erc.order_cases():
            self.assertTrue(1 <= len(case["boxes"]) <= 40)
            self.assertEqual(len(case["perPallet"]), len(case["plan"]["pallets"]))
            self.assertEqual(case["total"], sum(case["perPallet"]))
            self.assertEqual(packing.audit_plan(case["boxes"], case["plan"]), [])

    def test_all_ten_wrong_rules_change_outputs(self):
        witnesses = erc.mutation_witnesses()
        self.assertEqual(set(witnesses), {"direct", "contact", "reverse", "no_own", "addition",
                                          "direct_mixed", "same_flag", "swap", "lowest", "no_z"})
        for rule, changed in witnesses.items():
            with self.subTest(rule=rule):
                self.assertGreater(changed, 0)


class PlanChecks(unittest.TestCase):
    def test_checker_independence(self):
        self.assertEqual(plan_checker_dependencies(), {"checkPlan", "config", "validateOrder", "validateBox"})
        original = read
        for target in ("checkPlan", "validateBox"):
            for call in ("rap.candidates(x)", "rap.supportPolygon(x)", "@rap.packPallet",
                         "rap.packOrder(x)", "feval(name,x)", "str2func(name)"):
                def damaged(path):
                    text = original(path)
                    return text + "\n" + call if path == f"src/+rap/{target}.m" else text
                with self.subTest(target=target, call=call), patch.dict(globals(), read=damaged):
                    with self.assertRaises(ValueError):
                        plan_checker_dependencies()

    def test_frozen_geometry_and_test_additions(self):
        frozen = {
            "src/+rap/candidates.m": "f204b0fe881a2f3fa6d35209d3a0e47ac846ef4d747601878909857b7d0b0797",
            "src/+rap/supportPolygon.m": "fdc913b4fa404704a4c51244e17cc76ec4aa70092ccf49dcb8a69fac7ff9195a",
            "tests/fixtures/packing_expected.json": "effbcf78305ee479ce041a282a8097dc7b8e84590b35f3b40c021bc8ed11c738",
            "src/+rap/probeS1.m": "9ee6a143c93d9f4f6d06a3d929f0544ff27822a551de4111bd57c5c5329485ae",
            "src/+rap/tuningOrders.m": "478c49e4c40588756d5bd52de1b3b464af38274f31ccaba5f55a9032a312a360",
            "src/+rap/gateSettings.m": "546069c408c5c09c68a78ff6f63bba0b7e69ae49c88eef9f51a29699066dc64c",
            "src/+rap/pickPlan.m": "75edef238c9d09f87dd3ed1f39f730c5c18f703b9b1795e9fa1e374b0aadf510",
            "src/+rap/tuneSettings.m": "f8322842d7cf239b2429913edcc8c3f9543440db6722741f4c8e75609835ab9a",
            "src/+rap/bootstrapMean.m": "c0f9bc0c0623a87ea6f6bc17e2ba9ea801553d015cd64a28fc1976def4cc8742",
            "src/+rap/tInterval.m": "4d5ed3d8c8eceeed2513708e3f7b23d77ab6e128f3fea98ad2480ab5307c4ca8",
            "src/+rap/comparePlans.m": "860169d3c93fa53d3cde3a1f56adaf2a1e86cf3b772e856230e86c31cf829952",
            "tests/compareTest.m": "6727a07b9b42f6d3e7140488bd70def73db551fb4cd72a235b153d0eb8fceaf6",
            "tests/fixtures/compare_expected.json": "c107db290015fd1c6c522d69b0df7d452a52c71ec368ac32b48856f08af9b95e",
            "src/+rap/smallExact.m": "fa27084807f206b819ee1c8c60c17f7b694d90f14bffe437df593214a0c59b42",
            "src/+rap/compareSmall.m": "4943948f7cc4e7d99787de539884e143b47ee56bb6cacb4ab018788df8cb0105",
            "tests/smallExactTest.m": "6f624ee54a02467fd46265afa8064720bc2376387031723827e330e451cdfd74",
            "tests/fixtures/small_expected.json": "5b75c10da6ff23abaeb54484207476ac8a83ec469f5f1d3e71fd1ef582405134",
            "src/+rap/boxOrder.m": "bb6797d0a57383c3a07138609c24d17895cf4d453dcf3a51769f2a81c31ac003",
            "src/+rap/methodConfigs.m": "7c14d4d0acc973eea458d97d25f19b7fad8be12feb84f78cd61ef48a177d9270",
            "src/+rap/runConfig.m": "434f291389982be22b8a0769e59c0f214848dbf7ec21ec6c0e2878d72e0b8d21",
            "tests/methodsTest.m": "80456a4dedfebf718a2beda1e5472bfa6287a735512f54252c6911840b57b8f0",
            "tests/fixtures/methods_expected.json": "2605f0e5a5bfd900fb5715869869fa6d9e3076ad84a1949e27da1deeb85d5ecd",
            "src/+rap/checkPlan.m": "058f73d2ef2139604902272b47ebbced31cccf90b5adeaabfe7f6971e300a5ec",
            "tests/packingTest.m": "3ca77bf90fdfeaa37d62d56913b1419a75298121e60eb02a12dd1ad1c2178a26",
            "tests/fixtures/plans_expected.json": "9284e8372ffe4d7b28ffab8d5941b7abe804faf92f3156772825fdc4b06be714",
        }
        for member, digest in frozen.items():
            self.assertEqual(hashlib.sha256(read_member(member)).hexdigest(), digest, member)
        path = "tests/packingTest.m"
        text = read(path)
        # Remove only the two additions to reconstruct the entire previous file.
        head, tail = text.split("\n        function sixIdenticalBoxes(tc)", 1)
        previous = head + tail[tail.index("    end\nend\n\nfunction entry = fixtureAt"):]
        previous = previous.split("\nfunction order = syntheticOrder(data)", 1)[0]
        self.assertEqual(hashlib.sha256(previous.encode()).hexdigest(),
                         "55413fe5aa2d08776a940c7b9dcd088f2e4ae9b126c2f559a5a28525c7763c4e")
        methods = check_methods(text, path)
        required = """sixIdenticalBoxes deferAndContinue massSplitsPallets skipUnbalancedPosition
            oversizedBoxIdentified invalidOrderAndLoadingSequence permittedTurnsAndSequentialWeight
            allReferenceOrders allDamagedPlans orderedViolationsAndPairs malformedRecordsDoNotAbort
            earlierSupportAndTolerance orderTiming independentDamageOnOnePallet diagonalCenterAudit""".split()
        self.assertTrue(set(required).issubset(methods))
        for token in ("V11_PACK_ORDER", "timeOrder(43,", "timeOrder(90,", "rap.checkPlan("):
            self.assertIn(token, text)

    def test_plan_reference_and_release(self):
        path = "tests/fixtures/plans_expected.json"
        spec = package_t1.load_manifest()["stages"]
        for name in (path, "src/+rap/packOrder.m", "src/+rap/packPallet.m", "src/+rap/checkPlan.m"):
            self.assertIn(name, FILES)
            self.assertIn(name, spec["S1"]["files"])
            self.assertNotIn(name, spec["S2"]["files"])
        data = read_member(path)
        self.assertLessEqual(len(data), 128*1024)
        self.assertEqual(data, packing.plan_bytes())
        good, bad = packing.plan_cases()
        self.assertGreaterEqual(len(good), 12)
        self.assertGreaterEqual(sum(len(g["plan"]["pallets"]) >= 2 for g in good), 4)
        self.assertGreaterEqual(sum(g["skipped"] > 0 for g in good), 4)
        for g in good:
            n = len(g["boxes"])
            self.assertTrue(1 <= n <= 40)
            self.assertEqual(sorted(g["sequence"]), list(range(1, n+1)))
            self.assertTrue(all(type(x) is int and x > 0 for b in g["boxes"] for x in b))
            self.assertEqual(packing.audit_plan(g["boxes"], g["plan"]), [])
        self.assertEqual(len(bad), len({b["name"] for b in bad}))

    def test_wrong_loading_decisions(self):
        good, _ = packing.plan_cases()
        self.assertEqual(packing.WRONG_PLACEMENTS, ("stop", "no_center", "second", "no_load", "reverse_rest"))
        for wrong in packing.WRONG_PLACEMENTS:
            with self.subTest(decision=wrong):
                self.assertTrue(any(packing.place_order(g["boxes"], g["sequence"], wrong)[0] != g["plan"]
                                    for g in good))

    def test_every_diagnostic_is_necessary(self):
        _, bad = packing.plan_cases()
        self.assertEqual(packing.CODES, ("record boxes pallets sequence rotation outside height weight "
                                         "overlap support balance order totals").split())
        for b in bad:
            self.assertEqual(packing.audit_plan(b["boxes"], b["plan"]), b["expected"], b["name"])
        for code in packing.CODES:
            with self.subTest(removed=code):
                cases = [b for b in bad if code in b["expected"]]
                self.assertGreaterEqual(len(cases), 2)
                self.assertTrue(any(not packing.audit_plan(b["boxes"], b["plan"], omit=code)
                                    for b in cases))


class PackingChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = packing.support_cases()
        cls.grids = [(args, packing.candidates(*args)) for args in packing.candidate_inputs()]

    def test_geometry_archive_and_frozen_versions(self):
        spec = package_t1.load_manifest()
        self.assertEqual(list(spec["stages"]), ["S1", "S2", "S4", "S5", "S6"])
        self.assertEqual(spec["framework"]["version"], "fb74aeca1d133477c")
        self.assertEqual(spec["stages"]["S2"]["computeVersion"], "c9c8fe0401de9e053")
        for member in ("src/+rap/candidates.m", "src/+rap/supportPolygon.m",
                       "tests/packingTest.m", "tests/fixtures/packing_expected.json"):
            self.assertIn(member, FILES)
            self.assertIn(member, spec["stages"]["S1"]["files"])
            self.assertNotIn(member, spec["stages"]["S2"]["files"])
        self.assertIn("tools/reference_packing.py", FILES)
        fixture = read_member("tests/fixtures/packing_expected.json")
        self.assertLessEqual(len(fixture), 128*1024)
        self.assertEqual(fixture, packing.expected_bytes())
        methods = check_methods(read("tests/packingTest.m"), "tests/packingTest.m")
        required = """inheritedOverhang diagonalSupport candidateCountsAndLeadingRows heightLimit
            noPlacedBoxes squareAngleAndDeferredStability supportAndContactThresholds
            centerClearanceAndDegenerateHull canonicalVertices exactSupportFixtures
            exactCandidateFixtures invalidSupportRows invalidPolygonInputs
            invalidCandidateGeometry invalidRotationsAndWeights candidateTimingNinety""".split()
        self.assertTrue(set(required).issubset(methods))
        self.assertIn("V10_CANDIDATES_90", read("tests/packingTest.m"))
        self.assertNotIn("rap.supportPolygon", read("src/+rap/candidates.m"))
        for member in ("src/+rap/candidates.m", "src/+rap/supportPolygon.m"):
            self.assertIn("rap.config()", read(member))
            self.assertIn("rap:PlacementInput", read(member))

    def test_support_coverage_and_output_format(self):
        self.assertGreaterEqual(len(self.cases), 60)
        counts = packing.coverage(self.cases)
        for category in ("pass", "area", "center", "both"):
            self.assertGreaterEqual(counts[category], 5)
        self.assertGreaterEqual(counts["diagonal"], 10)
        for index, (placed, box, poly, ratio, ok, stable) in enumerate(self.cases):
            with self.subTest(case=index):
                self.assertGreaterEqual(len({b[2] for b in (*placed, box)}), 3)
                self.assertTrue(all(type(x) is int for b in (*placed, box) for x in b))
                self.assertTrue(packing.clear_of_edges(box, poly))
                self.assertIsInstance(ratio, packing.F)
                self.assertEqual(ok, ratio >= packing.MINIMUM and stable)
                if poly:
                    self.assertGreaterEqual(len(poly), 3)
                    self.assertEqual(poly[0], min(poly))
                    self.assertTrue(all(packing.turn(poly[j-2], poly[j-1], poly[j]) > 0
                                        for j in range(len(poly))))

    def test_each_wrong_support_rule_changes_a_verdict(self):
        mutations = (dict(top_only=True), dict(direct_only=True), dict(center=False),
                     dict(ratio=False), dict(minimum=packing.F(79, 100)),
                     dict(minimum=packing.F(81, 100)), dict(strict=True))
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                wrong = packing.SupportRules(**mutation)
                self.assertTrue(any(
                    packing.support(p, packing.prefix_polygons(p), box, wrong)[2] != ok
                    for p, box, _, _, ok, _ in self.cases))

    def test_candidate_coverage_and_examples(self):
        self.assertGreaterEqual(len(self.grids), 20)
        self.assertEqual({len(args[0]) for args, _ in self.grids}, set(range(13)))
        self.assertTrue(any(not rows and args[3]+args[4] > packing.WEIGHT and
                            packing.candidates(*args, packing.CandidateRules(weight=False))
                            for args, rows in self.grids))
        self.assertTrue(any(not rows and packing.candidates(
            *args, packing.CandidateRules(height=packing.HEIGHT+1)) for args, rows in self.grids))
        for args, rows in self.grids:
            self.assertEqual(len(set(rows)), len(rows))
            self.assertTrue(all(type(x) is int for row in (*args[0], args[1]) for x in row))
        p = ((0, 0, 0, 600, 400, 200),)
        counts = [len(packing.candidates(p, size, (0, 90), 10, 5))
                  for size in ((600, 400, 200), (400, 400, 200), (300, 200, 150), (500, 300, 250))]
        self.assertEqual(counts, [8, 8, 32, 22])

    def test_each_wrong_candidate_rule_changes_the_list(self):
        mutations = [{axis: i} for axis in ("omit_x", "omit_y") for i in range(6)]
        mutations.extend((dict(lowest=True), dict(skip_quarter_turn=True), dict(height=1499),
                          dict(height=1501), dict(weight=False), dict(x_first=True),
                          dict(angle_key=False)))
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                wrong = packing.CandidateRules(**mutation)
                self.assertTrue(any(packing.candidates(*args, wrong) != rows
                                    for args, rows in self.grids))


class OrderChecks(unittest.TestCase):
    def test_frozen_suites_and_data_test_integration(self):
        suites = {
            "tests/dataTest.m": "c9097cc2be01bb4c854b910670cba6db543df4f8de115df6d4f0776ea6da6758",
            "tests/contractsTest.m": "53af4d68dc41b99fc806e1a02c706032568537543150227fc4ba0739892ca251",
            "tests/recoveryTest.m": "c3ae9767b04b8262f9a63d9a4ddabcb787338893d70c0cf18646b99af209156f",
        }
        for name, digest in suites.items():
            self.assertEqual(hashlib.sha256(read_member(name)).hexdigest(), digest, name)
        probe = read_member("src/+rap/probeS1.m")
        # Delimit by the next local function, since the collector has an inner if/end.
        outside, matched = re.subn(
            rb"(?ms)^function info = runProjectTests\(\)\n.*?(?=^function info = libraryCheck\(\))",
            b"", probe)
        self.assertEqual(matched, 1)
        self.assertEqual(hashlib.sha256(outside).hexdigest(),
                         "6439902417c7de3ed623363f6e642f6d581b6bd29d3d6aacbc42e827b9fcc2eb")
        self.assertIn(b"reshape(data,1,[])", probe)
        name = "tests/dataTest.m"
        methods = check_methods(read(name), name)
        self.assertEqual(len(methods), len(set(methods)))
        first = read_member(name).split(b"    methods (Test)\n", 1)[1]
        first = first.split(b"\n\n        function recallReferenceVectors(tc)", 1)[0]
        self.assertEqual(hashlib.sha256(first).hexdigest(),
                         "97c0456ef7563395ddfc90ecdd2a3c782d17c74af640a08ff1c9974f43375e9c")
        self.assertIn(b"reshape(packing,1,[])", probe)
        required = """allCompactColumnsMatchReference missingInput wrongByteCount
            missingBoxField invalidNumbers invalidText missingSequenceNumber truncatedJson emptyOrder duplicateOrderId
            keyAndSequenceDisagree invalidOrderIdAndKeyAliases singleOrderAndBox
            shuffleReferenceVectors invalidShuffleInputs defaultSettingsAndShortfall
            survivorsMatchReference groupsMatchReference groupsDisjointRanksConsecutive
            deterministicGroups noBoxPayload recallReferenceVectors recallKnownSelections
            recallSeedDeterminesPositions recallRejectsBadCountsAndSeeds recallRejectsBadMeans
            allSmallOrdersMatchCompactInput orderIdentifiersKeepLeadingZeros
            unknownMaterialFieldsStayUnknown shuffledRankSelectsNextSeed orderRequiresUniqueMatch""".split()
        self.assertTrue(set(required).issubset(methods))
        self.assertEqual(package_t1.load_manifest()["framework"]["version"], "fb74aeca1d133477c")
        for file in ("loadBedBpp", "sampling", "seededOrder", "splitOrders", "assignRecall",
                     "makeOrder", "stageS2", "probeS2"):
            self.assertIn(f"src/+rap/{file}.m", FILES)
        self.assertIn("tools/reference_orders.py", FILES)
        self.assertIn(name, FILES)

    def test_reference_bytes_and_fixture_scope(self):
        for file in ("orders_small.json", "split_cases.json", "orders_expected.json"):
            path = f"tests/fixtures/{file}"
            self.assertIn(path, FILES)
            self.assertLessEqual(len(read_member(path)), 128 * 1024)
        for file in ("orders_small.json", "split_cases.json"):
            doc = json.loads(read_member(f"tests/fixtures/{file}"))
            for order_id, row in doc.items():
                self.assertRegex(order_id, r"^9[0-9]{7}$")
                self.assertTrue(all(b["article"].startswith("sample-")
                                    for b in row["item_sequence"].values()))
        small = json.loads(read_member("tests/fixtures/orders_small.json"))
        self.assertIn(len(small), range(3, 6))
        self.assertNotEqual(list(small), sorted(small))
        self.assertLess(len({r["properties"]["id"] for r in small.values()}), len(small))
        self.assertTrue(any([b["sequence"] for b in r["item_sequence"].values()]
                            != list(range(1, len(r["item_sequence"]) + 1)) for r in small.values()))
        self.assertEqual(reference_orders.expected_bytes(),
                         read_member("tests/fixtures/orders_expected.json"))
        self.assertEqual(reference_orders.seeded_order(10, 20261230), [1,6,4,8,2,10,5,3,9,7])
        self.assertEqual(reference_orders.seeded_order(10, 1), [4,2,5,6,8,9,3,7,10,1])
        answer = json.loads(read_member("tests/fixtures/orders_expected.json"))
        groups = [answer["split"][k] for k in ("tuning", "gate1", "final")]
        ids = [v for g in groups for v in g["orderId"]]
        ranks = [v for g in groups for v in g["shuffledIndex"]]
        self.assertEqual([len(g["orderId"]) for g in groups], answer["groupSizes"])
        self.assertEqual(len(set(ids)), len(ids))
        self.assertEqual(ranks, list(range(1, len(ids)+1)))
        self.assertLessEqual(set(ids), set(answer["split"]["uniqueIds"]))

    def test_wrong_rules_change_the_answer(self):
        good = read_member("tests/fixtures/orders_expected.json")
        defaults = reference_orders.Rules()
        cases = {
            "use_property_id": [True], "file_order": [True], "any_target": [True],
            "minimum": [9, 11], "maximum": [89, 91], "height": [1499, 1501],
            "weight": [999, 1001], "long_side": [1199, 1201], "short_side": [799, 801],
            "rotation": [False], "deduplicate": [False], "normalize": [False],
            "sort_boxes": [False], "include_height": [False], "whole_mm": [True],
            "keep_largest": [True],
        }
        for key, values in cases.items():
            for value in values:
                with self.subTest(rule=key, wrong=value):
                    self.assertNotEqual(getattr(defaults, key), value)
                    bad = reference_orders.Rules(**{key: value})
                    self.assertNotEqual(good, reference_orders.expected_bytes(bad))

    def test_reject_each_random_function(self):
        for name in ("rand", "randn", "randi", "randperm", "rng", "RandStream"):
            with self.subTest(token=name), dependency_fixture() as fixture:
                member = "src/+rap/shared.m"
                fixture.write(member, f"function shared()\n{name}(1);\nend\n")
                fixture.refresh()
                with self.assertRaisesRegex(ValueError, rf"forbidden random function {name}\b"):
                    package_t1.stage_versions()

    def test_data_references_stay_local(self):
        for name, other in (("loadBedBpp", "splitOrders"), ("splitOrders", "loadBedBpp")):
            for file in ("START_HERE.m", "src/+rap/shared.m", "tests/otherTest.m",
                         f"src/+rap/{other}.m"):
                with self.subTest(name=name, file=file), dependency_fixture() as fixture:
                    if file not in fixture.files:
                        fixture.add_file(file, "")
                    fixture.write(file, f"rap.{name}();\n")
                    fixture.refresh()
                    with self.assertRaisesRegex(ValueError, f"forbidden reference to {name}"):
                        package_t1.stage_versions()



    def test_recall_grid_and_alternative_rules(self):
        answer = json.loads(read_member("tests/fixtures/orders_expected.json"))
        grid = answer["recall"]
        self.assertEqual(len(grid), 48)
        self.assertEqual({(r["n"], r["meanRate"], r["seed"]) for r in grid},
                         {(n, rate, seed) for n in (1, 3, 10, 30, 50, 70, 90, 123)
                          for rate in (0.01, 0.03, 0.10) for seed in (100001, 100250)})
        for case in grid:
            with self.subTest(n=case["n"], rate=case["meanRate"], seed=case["seed"]):
                n, p, flags = case["n"], case["probability"], case["isHighRisk"]
                self.assertEqual(len(p), n)
                self.assertEqual(len(flags), n)
                self.assertEqual(sum(flags), max(1, (15*n+50)//100))
                self.assertTrue(all(0 < x < 1 for x in p))
                self.assertAlmostEqual(sum(p)/n, case["meanRate"], delta=1e-12)
        for n, positions, low, high in [(1, [1], None, .03), (10, [6, 10], .00625, .125),
                                         (30, [14, 17, 22, 24, 30], .0072, .144)]:
            p, flags = reference_orders.recall(n, .03, 100001)
            self.assertEqual([j for j, v in enumerate(flags, 1) if v], positions)
            self.assertEqual(p, [high if j in positions else low for j in range(1, n+1)])
        for mutation in (dict(percent=14), dict(percent=16), dict(round_down=True),
                         dict(at_least_one=False), dict(ratio=19), dict(ratio=21),
                         dict(normalize=False), dict(from_end=True), dict(seed_offset=1)):
            with self.subTest(mutation=mutation):
                rules = reference_orders.RecallRules(**mutation)
                self.assertNotEqual(reference_orders.recall_cases(rules), grid)

    def test_s2_settings_and_output_boundary(self):
        s1 = read("src/+rap/stageS1.m")
        s2 = read("src/+rap/stageS2.m")
        fields = r"(?m)^stage\.(\w+)\s*="
        self.assertEqual(re.findall(fields, s2), re.findall(fields, s1))
        self.assertIn('stage.jobs = ["data" "recall"];', s2)
        self.assertIn('stage.optionalProbes = strings(1,0);', s2)
        self.assertIn('stage.probe = @rap.probeS2;', s2)
        for line in s1.splitlines():
            if "Seconds =" in line:
                self.assertIn(line, s2)
        probe = read("src/+rap/probeS2.m")
        self.assertIn("rap.loadBedBpp(file,78279099)", probe)
        self.assertIn("rap.splitOrders(orders)", probe)
        self.assertEqual(package_t1.probe_output_errors(probe), [])
        for damaged in (probe.replace("groups.gate1.orderId", "groups.final.orderId"),
                        probe.replace("ids(i),ranks(i)", "groups.final.orderId(i),ranks(i)"),
                        probe + "\ndetails.boxes = order.boxes;\n",
                        probe + "\nrecord.details = orders;\n",
                        probe + "\ndetails.tuningIds = orders.dimensionsMm;\n",
                        probe + "\ndetails.articles = orders.articles;\n"):
            self.assertTrue(package_t1.probe_output_errors(damaged))
        for member in ("src/+rap/shared.m", "START_HERE.m", "tests/dataTest.m"):
            with self.subTest(file=member), dependency_fixture() as fixture:
                if member not in fixture.files:
                    fixture.add_file(member, "")
                fixture.write(member, "% bed-bpp_v1.json\n")
                fixture.refresh()
                with self.assertRaisesRegex(ValueError, "dataset name outside probeS2"):
                    package_t1.stage_versions()


class DependencyChecks(unittest.TestCase):
    def test_c1_source_locations(self):
        for member in ("src/helper.m", "src/+rap/private/helper.m", "src/+data/helper.m",
                       "src/+rap/table.mat"):
            expected = f"C1: file location not allowed: {member}"
            with self.subTest(member=member), dependency_fixture() as f:
                f.write(member, "% invalid location\n")
                with self.assertRaises(ValueError) as caught:
                    package_t1.stage_versions()
                self.assertIn(expected, str(caught.exception).splitlines())
            with self.subTest(registered=member), dependency_fixture() as f:
                f.add_file(member, "% invalid location\n")
                f.refresh()
                for check in (package_t1.stage_versions, package_t1.build_bytes):
                    with self.assertRaises(ValueError) as caught:
                        check()
                    self.assertEqual(str(caught.exception), expected)

    def test_c1_root_member(self):
        with dependency_fixture() as f:
            f.add_file("helper.m", "function helper()\nend\n")
            f.refresh()
            with self.assertRaises(ValueError) as caught:
                package_t1.stage_versions()
            self.assertEqual(str(caught.exception), "C1: file location not allowed: helper.m")

    def test_c1_untracked_stage_helper(self):
        with dependency_fixture() as f:
            f.add_file("src/helper.m", "function helper()\nend\n")
            member = "src/+rap/ownS2.m"
            f.write(member, (f.root / member).read_text(encoding="utf-8") + "helper();\n")
            f.refresh()
            self.assertNotIn("src/helper.m", f.manifest["stages"]["S2"]["files"])
            with self.assertRaises(ValueError) as caught:
                package_t1.stage_versions()
            self.assertEqual(str(caught.exception), "C1: file location not allowed: src/helper.m")

    def test_c2_injected_concatenations(self):
        for expression, field in (("[boxes.fragile]", "fragile"),
                                  ("[order.boxes.valuable]", "valuable"),
                                  ("vertcat(b.uprightOnly)", "uprightOnly")):
            for member in ("src/+rap/ownS2.m", "START_HERE.m", "tests/sampleTest.m"):
                with self.subTest(expression=expression, member=member), dependency_fixture() as f:
                    if member not in f.files:
                        f.add_file(member, "function sampleTest()\nend\n")
                        f.refresh()
                        package_t1.stage_versions()
                    text = (f.root / member).read_text(encoding="utf-8")
                    f.write(member, text + "x = " + expression + ";\n")
                    f.refresh()
                    with self.assertRaises(ValueError) as caught:
                        package_t1.stage_versions()
                    self.assertEqual(str(caught.exception),
                        f"C2: {member}:{text.count(chr(10)) + 1}: direct concatenation of {field}")

    def test_c2_lexical_cases(self):
        positives = (("horzcat(b.fragile)", 1, "fragile"),
                     ("cat(1,b.fragile)", 1, "fragile"),
                     ("[boxes(idx).fragile]", 1, "fragile"),
                     ("[(b.valuable)]", 1, "valuable"),
                     ("x = [ ... ignored\n b.uprightOnly];", 2, "uprightOnly"),
                     ("x = b'; y = [b.valuable];", 1, "valuable"),
                     ("[b.fragile, y] = f();", 1, "fragile"),
                     ("[b.fragile(1)]", 1, "fragile"),
                     ("[b.fragile == true]", 1, "fragile"))
        for source, line, field in positives:
            with self.subTest(source=source):
                self.assertEqual(package_t1.flag_concatenations(source), [(line, field)])
                self.assertEqual(len(package_t1.mask_matlab(source)), len(source))
        negatives = ('["fragile" "valuable"]', "[b.fragileUnknown]", "{b.fragile}",
                     "[f(b.fragile) 1]", "% [b.fragile]\n", 'x = "[b.fragile]";',
                     "x = '[b.fragile]';", "x = 'a''[b.fragile]';",
                     "%{\n[b.fragile]\n%{\n[b.valuable]\n%}\n%}\n",
                     'x = "a""[b.fragile]";', "... [b.fragile]\n x = 1;")
        for source in negatives:
            with self.subTest(source=source):
                self.assertEqual(package_t1.flag_concatenations(source), [])
                self.assertEqual(len(package_t1.mask_matlab(source)), len(source))
        for member in FILES:
            if member.endswith(".m"):
                source = read(member)
                self.assertEqual(len(package_t1.mask_matlab(source)), len(source), member)

    def test_c3_document_characters(self):
        package_t1.stage_versions()
        real = package_t1.read_member
        for member in FILES:
            if not member.endswith(".md"):
                continue
            for char in ("\u4e2d", "\u3042", "\u30a2", "\u3002", "\uff0c"):
                def damaged(path):
                    return real(path) + (("\n" + char + "\n").encode("utf-8")
                                         if path == member else b"")
                with self.subTest(member=member, char=ascii(char)), patch.object(
                        package_t1, "read_member", damaged):
                    with self.assertRaises(ValueError) as caught:
                        package_t1.stage_versions()
                    self.assertEqual(str(caught.exception),
                        f"C3: {member}:{real(member).count(bytes([10])) + 2}: Chinese or Japanese character")

    def changes(self, fixture, before):
        after = fixture.labels()
        return {n for n in before if before[n] != after[n]}

    def test_chapter4_register_stage(self):
        with dependency_fixture() as f:
            before = f.labels()
            f.add_stage("S4")
            f.manifest["stages"]["S1"]["files"] = package_t1.computation_files()
            self.assertEqual(self.changes(f, before), {"S1"})
            self.assertEqual(set(f.labels()) - set(before), {"S4"})
            f.refresh()
            self.assertEqual(set(package_t1.stage_versions()), {"S1", "S2", "S3", "S4"})

    def test_chapter4_framework_only(self):
        for member in package_t1.FRAMEWORK_FILES:
            with self.subTest(member=member), dependency_fixture() as f:
                before = f.labels()
                f.change(member)
                self.assertEqual(self.changes(f, before), {"S1", "framework"})
                with self.assertRaises(ValueError) as caught:
                    package_t1.stage_versions()
                self.assertRegex(str(caught.exception), "S1.*computeVersion")
                self.assertRegex(str(caught.exception), "framework:.*version")
                f.refresh()
                package_t1.stage_versions()

    def test_chapter4_own_computation(self):
        with dependency_fixture() as f:
            before = f.labels()
            f.change("src/+rap/ownS2.m")
            self.assertEqual(self.changes(f, before), {"S1", "S2"})
            f.refresh()
            package_t1.stage_versions()

    def test_chapter4_shared_computation(self):
        with dependency_fixture() as f:
            before = f.labels()
            f.change("src/+rap/shared.m")
            self.assertEqual(self.changes(f, before), {"S1", "S2", "S3"})
            f.refresh()
            package_t1.stage_versions()

    def test_chapter4_omitted_dependency(self):
        with dependency_fixture() as f:
            f.manifest["stages"]["S2"]["files"].remove("src/+rap/shared.m")
            f.refresh()  # Even updated hashes cannot hide an incomplete closure.
            with self.assertRaisesRegex(ValueError, r"S2:.*src/\+rap/shared\.m"):
                package_t1.stage_versions()

    def test_chapter4_registry_extra_code(self):
        for mutation in (lambda text: text + "extra = 1;\n",
                         lambda text: text.replace("c.s1Jobs =", "extra = 1; c.s1Jobs ="),
                         lambda text: "%{\n" + text + "%}\n"):
            with dependency_fixture() as f:
                member = "src/+rap/stageRegistry.m"
                f.write(member, mutation((f.root / member).read_text(encoding="utf-8")))
                with self.assertRaisesRegex(ValueError, "stageRegistry.m"):
                    package_t1.stage_versions()

    def test_chapter4_revision(self):
        for name in ("S1", "S2"):
            with self.subTest(stage=name), dependency_fixture() as f:
                before = f.labels()
                f.manifest["stages"][name]["revision"] += 1
                self.assertEqual(self.changes(f, before), {name})
                f.refresh()
                package_t1.stage_versions()
        for value in (0, -1, True, 1.0, "1"):
            with self.subTest(value=value), dependency_fixture() as f:
                f.manifest["stages"]["S2"]["revision"] = value
                f.save()
                with self.assertRaisesRegex(ValueError, "S2: revision"):
                    package_t1.stage_versions()

    def test_chapter4_unlisted_fixture(self):
        with dependency_fixture() as f:
            f.write("tests/fixtures/unlisted.json", "{}\n")
            for check in (package_t1.stage_versions, package_t1.build_bytes):
                with self.assertRaisesRegex(ValueError, "tests/fixtures/unlisted.json"):
                    check()

    def test_chapter4_docs_and_python(self):
        for member in ("README.md", "tools/tool.py"):
            with self.subTest(member=member), dependency_fixture() as f:
                before = f.labels()
                f.change(member)
                self.assertEqual(self.changes(f, before), set())
                package_t1.stage_versions()

    def test_forbidden_and_unreachable_dependencies(self):
        for member in ("START_HERE.m", "src/+rap/codeVersion.m", "src/+rap/ownS3.m"):
            with self.subTest(member=member), dependency_fixture() as f:
                spec = f.manifest["stages"]["S2"]
                spec["files"] = sorted(spec["files"] + [member])
                f.refresh()
                with self.assertRaises(ValueError) as caught:
                    package_t1.stage_versions()
                self.assertIn("S2:", str(caught.exception))
                self.assertIn(member, str(caught.exception))

    def test_missing_case_and_dynamic_references(self):
        for text, expected in (("rap.missing();", "missing.m"),
                               ("rap.Shared();", "Shared.m"),
                               ("import rap.*", "dynamic"),
                               ("feval('x');", "dynamic"),
                               ("str2func('x');", "dynamic"),
                               ("eval('x');", "dynamic"),
                               ("evalc('x');", "dynamic"),
                               ("evalin('base','x');", "dynamic")):
            with self.subTest(text=text), dependency_fixture() as f:
                f.write("src/+rap/ownS2.m", "rap.shared();\n" + text + "\n")
                f.refresh()
                with self.assertRaises(ValueError) as caught:
                    package_t1.stage_versions()
                self.assertIn("S2:", str(caught.exception))
                self.assertIn(expected, str(caught.exception))

    def test_manifest_types_and_stage_contract(self):
        for action in (lambda m: m["stages"]["S2"].pop("files"),
                       lambda m: m["stages"]["S2"].update(files=True),
                       lambda m: m.update(framework=None),
                       lambda m: m.update(stages=[]),
                       lambda m: m["framework"].update(version=3),
                       lambda m: m["stages"].update(framework=m["stages"]["S2"])):
            with dependency_fixture() as f:
                action(f.manifest)
                f.save()
                with self.assertRaises(ValueError):
                    package_t1.stage_versions()
        for member, text, expected in (
                ("src/+rap/stageS2.m", 'stage.name = "wrong";\n', "S2:"),
                ("src/+rap/stageUnused.m", "% unregistered\n", "Unregistered stage"),
                ("src/+rap/codeVersion.m", "%{\nlabel = 1;\n%}\n", "codeVersion.m")):
            with dependency_fixture() as f:
                if member not in f.files:
                    f.add_file(member, text)
                else:
                    f.write(member, text)
                # Bind all content hashes without repairing the tested label or settings.
                f.manifest["stages"]["S1"]["files"] = package_t1.computation_files()
                versions = package_t1.computed_versions(f.manifest)
                f.manifest["framework"].update(versions["framework"])
                for name, values in versions["stages"].items():
                    f.manifest["stages"][name].update(values)
                f.save()
                with self.assertRaisesRegex(ValueError, expected):
                    package_t1.stage_versions()

    def test_windows_layout_and_manual_check_syntax(self):
        if ct.sizeof(ct.c_void_p) == 8:
            self.assertEqual(ct.sizeof(windows_job.JOBOBJECT_BASIC_LIMIT_INFORMATION), 64)
            self.assertEqual(ct.sizeof(windows_job.JOBOBJECT_EXTENDED_LIMIT_INFORMATION), 144)
        self.assertEqual(windows_job.JOBOBJECT_BASIC_LIMIT_INFORMATION.LimitFlags.offset, 16)
        ast.parse(read("tools/check_windows_job.py"), filename="tools/check_windows_job.py")
        self.assertEqual(set(run_local.JUDGES), set(package_t1.stage_versions()))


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
            result = code / f"results_{RELEASE}_S1_SYNTHETIC_20261224_040000_000_JST.zip"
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
            (code / f"results_{RELEASE}_S1_SYNTHETIC_20261224_040000_001_JST.zip").write_bytes(b"")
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
            self.assertEqual(first.name, f"T2_{RELEASE}_S1_local_results.zip")
            original = first.read_bytes()
            second = run_local.pack(output, None, record, log, "S1")
            self.assertEqual(second.name, f"T2_{RELEASE}_S1_local_results_2.zip")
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

    def kill_on_close(self, job, enabled):
        self.events.append(("kill_on_close", job, enabled))

    def launch(self, cmd, cwd, env, log, flags):
        self.events.append(("launch",))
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
        stage = self.cmd[-1].split("'")[1]
        folder = self.cwd / "out" / stage / self.summary["computeVersion"]
        folder.mkdir(parents=True)
        (folder / "summary.json").write_bytes(raw)
        result = self.cwd / f"results_{RELEASE}_{stage}_SYNTHETIC_20261224_123400_000_JST.zip"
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


class S2Checks(unittest.TestCase):
    """No raw inputs. Both the reference and launcher use disposable synthetic data."""

    @classmethod
    def setUpClass(cls):
        # Distinct footprints make 750 known eligible IDs without copying any real inputs.
        doc = {}
        for i in range(750):
            items = {str(j): {"sequence": j, "article": "sample-one", "length/mm": 300+i,
                              "width/mm": 180, "height/mm": 100, "weight/kg": 5}
                     for j in range(1, 11)}
            doc[str(92000000+i)] = {"properties": {"target": "euro-pallet"}, "item_sequence": items}
        with patch.object(reference_orders, "recall", wraps=reference_orders.recall) as generate:
            cls.expected = reference_orders.s2_answers(doc)
            cls.recall_seeds = [call.args[2] for call in generate.call_args_list]
        cls.version = package_t1.stage_versions()["S2"]
        cls.template = dict(codeVersion=RELEASE, computeVersion=cls.version, stage="S2",
                            status="COMPLETE", previousStagesComplete=False, reused=0,
                            probes=[dict(name=name, status="passed", details=dict(data, readSeconds=1.25))
                                    for name, data in cls.expected.items()])

    def setUp(self):
        self.s = deepcopy(self.template)

    def verdict(self):
        return run_local.judge(self.s, RELEASE, self.expected, "S2")

    def test_s2_oracle_and_prior_stage(self):
        self.assertEqual(self.recall_seeds, list(range(100001, 100251)))
        counts = self.expected["recall"]
        self.assertEqual(counts["checkedOrders"], 250)
        self.assertEqual(counts["checkedBoxes"], 2500)
        self.assertEqual(counts["highRiskCounts"], [2]*250)
        self.assertEqual(counts["highRiskSequenceSums"][0], 16)
        data = self.expected["data"]
        self.assertEqual([len(data[f]) for f in ("tuningIds", "gate1Ids", "finalIds")], [50, 200, 500])
        self.assertEqual(sorted(data["tuningIds"]+data["gate1Ids"]+data["finalIds"]), data["uniqueIds"])
        for prior in (False, True):
            self.s["previousStagesComplete"] = prior
            self.assertTrue(self.verdict()["local_dev_check"])
            self.assertIs(self.verdict()["previousStagesComplete"], prior)

    def test_s2_each_scalar_and_each_risk_entry(self):
        for row in self.s["probes"]:
            details = row["details"]
            for key, original in list(details.items()):
                if isinstance(original, list):
                    if key in ("highRiskCounts", "highRiskSequenceSums"):
                        for index in range(len(original)):
                            with self.subTest(key=key, index=index):
                                original[index] += 1
                                self.assertFalse(self.verdict()["local_dev_check"])
                                original[index] -= 1
                    else:
                        with self.subTest(ids=key):
                            details[key] = list(reversed(original))
                            self.assertFalse(self.verdict()["local_dev_check"])
                            details[key] = original
                else:
                    with self.subTest(probe=row["name"], scalar=key):
                        details[key] = 601 if key == "readSeconds" else original + 1
                        self.assertFalse(self.verdict()["local_dev_check"])
                        details[key] = original
                with self.subTest(missing=key):
                    del details[key]
                    self.assertFalse(self.verdict()["local_dev_check"])
                    details[key] = original
            details["unapproved"] = 1
            self.assertFalse(self.verdict()["local_dev_check"])
            del details["unapproved"]
        self.assertTrue(self.verdict()["local_dev_check"])

    def test_s2_reuse_missing_extra_and_malformed(self):
        rows = self.s["probes"]
        for field, value in (("reused", 1), ("reused", False), ("stage", "S1"),
                             ("status", "ERROR"), ("codeVersion", "v08"), ("probes", []),
                             ("probes", rows[:1]), ("probes", rows+[rows[0]]),
                             ("probes", [rows[0], rows[0]]), ("probes", [[], rows[1]])):
            with self.subTest(field=field):
                wrong = dict(self.s, **{field: value})
                self.assertFalse(run_local.judge_s2(wrong, RELEASE, self.expected)["local_dev_check"])
        for row in rows:
            row["status"] = "failed"
            self.assertFalse(self.verdict()["local_dev_check"])
            row["status"] = "passed"
        details = rows[1]["details"]
        for value in (-1, 1.01e-12, float("nan"), False, None):
            details["maxMeanError"] = value
            self.assertFalse(self.verdict()["local_dev_check"])
        details["maxMeanError"] = 1e-12
        self.assertTrue(self.verdict()["local_dev_check"])
        details["highRiskCounts"].pop()
        self.assertFalse(self.verdict()["local_dev_check"])

    def test_s2_link_and_copy(self):
        with scratch("stage-data") as folder:
            base = Path(folder).resolve()
            small = base / "synthetic.json"
            small.write_bytes(b'{"example":1}')
            with patch.object(run_local, "DATA_SHA256", run_local.file_digest(small)):
                linked, copied = base / "a", base / "b"
                linked.mkdir()
                copied.mkdir()
                self.assertEqual(run_local.stage_data(small, linked), "hardlink")
                with patch.object(Path, "hardlink_to", side_effect=OSError("fixture")):
                    self.assertEqual(run_local.stage_data(small, copied), "copy")
                for case in (linked, copied):
                    path = case / "p1_data" / run_local.DATA_NAME
                    self.assertEqual(path.samefile(small), case == linked)
                    self.assertEqual(path.read_bytes(), small.read_bytes())

    def exercise(self, *, fault="", timeout=False, change=False):
        with scratch("s2-launch") as folder:
            base = Path(folder).resolve()
            exe = base / "matlab.exe"
            exe.write_bytes(b"fixture")
            source = base / "data" / "raw" / run_local.DATA_NAME
            source.parent.mkdir(parents=True)
            raw = json.dumps({str(n): {"item_sequence": [None]*n} for n in (33, 53)}).encode()
            if fault != "missing":
                source.write_bytes(raw + b" " if fault == "size" else raw)
            digest = "0"*64 if fault == "digest" else hashlib.sha256(raw).hexdigest()
            counts = {k: self.expected["data"][k] for k in run_local.REQUIRED_COUNTS}
            if fault == "counts":
                counts["orderCount"] += 1
            id_hash = reference_orders.ids_digest(self.expected["data"]["uniqueIds"])
            api = BatchDouble(self.s, timeout=timeout)
            resume = api.resume

            def run_fixture(thread):
                self.assertEqual((api.cwd.parent/"p1_data"/run_local.DATA_NAME).read_bytes(), raw)
                resume(thread)
                if change:
                    source.write_bytes(b'{"fixture":2}')

            with (patch.object(run_local, "ROOT", base),
                  patch.object(run_local, "DATA_BYTES", len(raw)),
                  patch.object(run_local, "DATA_SHA256", digest),
                  patch.object(run_local, "REQUIRED_COUNTS", counts),
                  patch.object(run_local, "IDS_SHA256", "0"*64 if fault == "ids" else id_hash),
                  patch.object(reference_orders, "s2_answers", return_value=self.expected),
                  patch.object(run_local, "windows_host", return_value=True),
                  patch.object(windows_job, "WindowsAPI", return_value=api),
                  patch.object(api, "resume", side_effect=run_fixture),
                  redirect_stdout(io.StringIO())):
                rc = run_local.main(["--exe", str(exe), "--stage", "S2"])
            good = not (fault or timeout or change)
            self.assertEqual(rc, 0 if good else 1)
            if fault:
                self.assertEqual(api.events, [])
            else:
                self.assertEqual(api.cmd[-1], "START_HERE('S2')")
            with zipfile.ZipFile(base / "dist" / f"T2_{RELEASE}_S2_local_results.zip") as z:
                self.assertIsNone(z.testzip())
                self.assertNotIn(run_local.DATA_NAME, z.namelist())
                proof = json.loads(z.read(next(f for f in z.namelist() if f.endswith(".json"))))
                self.assertIs(proof["official"], False)
                self.assertIs(proof["local_dev_check"], good)
                self.assertEqual(bool(proof["reasons"]), not good)
                self.assertIs(proof["timed_out"], timeout)
                if change:
                    self.assertNotEqual(proof["inputSha256Before"], proof["inputSha256After"])
                if good:
                    self.assertEqual(proof["inputSha256Before"], proof["inputSha256After"])
                    self.assertFalse(proof["previousStagesComplete"])

    def test_s2_invalid_input_never_launches(self):
        for fault in ("missing", "size", "digest", "counts", "ids"):
            with self.subTest(fault=fault):
                self.exercise(fault=fault)

    def test_s2_launcher_success_timeout_and_changed_source(self):
        self.exercise()
        self.exercise(timeout=True)
        self.exercise(change=True)


def tuning_fixture(stage):
    prefix = 10 if stage == "S4" else 50
    spec = package_t1.load_manifest()
    shared = dict(codeVersion=RELEASE, stage=stage, computeVersion=spec["stages"][stage]["computeVersion"],
                  platform="SYNTHETIC", matlabVersion="fixture", frameworkVersion=spec["framework"]["version"])
    summary = dict(shared, selectionMode="explicit", previousStagesComplete=False, startedJST="fixture",
                   status="COMPLETE", attempted=prefix+int(stage == "S5"), reused=0, remaining=0,
                   reviewRequired=True, priorSeconds=0, logWarnings="", probes=[], secondsBeforeExport=1,
                   resultZip=f"results_{RELEASE}_{stage}_SYNTHETIC_20261224_123400_000_JST.zip")
    expected = {"orders": []}

    def append(name, details):
        summary["probes"].append(dict(shared, name=name, status="passed", diagnostic="", seconds=1,
                                      checkedJST="fixture", attemptId=name, interruptions=0,
                                      halted=False, details=details))

    for i, values in enumerate(comparison.formula(prefix), 1):
        size = 10+i
        _, flags = reference_orders.recall(size, 0.03, 100000+i)
        target = dict(orderId=f"fixture-{i}", boxCount=size, highRiskCount=sum(flags),
                      highRiskSequenceSum=sum(k for k, f in enumerate(flags, 1) if f))
        expected["orders"].append(target)
        details = dict(target, configId=list(comparison.LABELS), issueCounts=[0]*33, seconds=[0.1]*33)
        if stage == "S4":
            details.update(readSeconds=2 if i == 1 else 0)
        else:
            details.update(pallets=[x for x, _ in values], erc=[float(y) for _, y in values])
        append(f"o{i:02d}", details)
    if stage == "S5":
        answer = json.loads(read_member("tests/fixtures/compare_expected.json"))["formulaTune"]
        choices = [dict(method=family, configIds=answer["selected"][j], meanErc=answer["meanErc"][j],
                        tiedCount=answer["tiedCount"][j],
                        allMeans=[v/answer["units"] for v in answer["allMeans"][j]])
                   for j, family in enumerate(comparison.FAMILIES)]
        append("tune", dict(simpleRule=answer["simpleRule"], choices=choices))
    return summary, expected


class StageRunChecks(unittest.TestCase):
    def test_registration_and_reader_boundary(self):
        spec = package_t1.load_manifest()["stages"]
        self.assertEqual(list(spec), ["S1", "S2", "S4", "S5", "S6"])
        for stage in ("S4", "S5"):
            self.assertEqual(package_t1.dependency_errors(stage, spec[stage]), [])
            for name in ("runSettings", "tuningOrders", "runConfig", "stage"+stage, "probe"+stage):
                self.assertIn("src/+rap/"+name+".m", spec[stage]["files"])
        for name in ("tuneSettings", "collectRuns"):
            self.assertIn("src/+rap/"+name+".m", spec["S5"]["files"])
            self.assertNotIn("src/+rap/"+name+".m", spec["S4"]["files"])
        self.assertIn("tools/freeze_p1.py", FILES)
        self.assertIn("config/frozen_p1.json", FILES)
        self.assertIn("tools/gate_report.py", FILES)
        self.assertEqual(hashlib.sha256(read_member("tests/stageRunTest.m")).hexdigest(),
                         "ebc046328159384a111b5e8e4d2179ccd2a61b01b08ddaab196347a443c2cad2")
        f = "tests/stageRunTest.m"
        self.assertIn(f, spec["S1"]["files"])
        names = """registryAndBudgets settingsMatchPlans collectInInputOrder rejectUnusableRows timingProjection
                   tuneFormulaCheckpoints rejectMissingAndFailed rejectIncompatibleMetadata resumeAndCompareFresh"""
        self.assertTrue(set(names.split()).issubset(check_methods(read(f), f)))
        reader = read("src/+rap/tuningOrders.m")
        self.assertEqual(package_t1.tuning_source_errors(reader), [])
        for old, bad in (("groups.tuning", "groups.gate1"), ("groups.tuning", "groups.final"),
                         (",0.03)", ",0.01)"), ("shuffledIndex(k)", "shuffledIndex(k)+1")):
            self.assertTrue(package_t1.tuning_source_errors(reader.replace(old, bad)))
        for token in ("rap.loadBedBpp(file,1)", "rap.splitOrders(x)", "rap.tuningOrders(50)", "p1_data"):
            with dependency_fixture() as f:
                f.write("src/+rap/shared.m", token+";\n")
                f.refresh()
                with self.assertRaisesRegex(ValueError, "forbidden|dataset name"):
                    package_t1.stage_versions()

    def test_timing_boundaries(self):
        summary, expected = tuning_fixture("S4")
        for seconds, decision in ((3, "proceed"), (3.0000001, "review_speed_once"),
                                  (6, "review_speed_once"), (6.0000001, "stop"), (0.1, "proceed")):
            for probe in summary["probes"]:
                probe["details"]["seconds"] = [seconds]*33
            result = run_local.judge_s4(summary, RELEASE, expected)
            self.assertTrue(result["local_dev_check"], result)
            self.assertEqual(result["decision"], decision)
            self.assertEqual(result["maxSeconds"], seconds)
            self.assertAlmostEqual(result["meanSeconds"], seconds)
            self.assertAlmostEqual(result["estimatedS5Seconds"], seconds*1650+2)
            self.assertAlmostEqual(result["estimatedS5S6Hours"], seconds*5050/3600)
            self.assertEqual(result["s5MayNeedContinuation"], seconds*1650+2 > 400)
        summary["probes"][-1]["details"]["seconds"][-1] = 1
        result = run_local.judge_s4(summary, RELEASE, expected)
        self.assertAlmostEqual(result["meanSeconds"], (329*0.1+1)/330)
        self.assertEqual(result["maxSeconds"], 1)

    def test_reject_mutated_rows(self):
        for stage in ("S4", "S5"):
            summary, expected = tuning_fixture(stage)
            def judge(value):
                return run_local.judge(value, RELEASE, expected, stage)["local_dev_check"]
            self.assertTrue(judge(summary))
            probes = summary["probes"]
            for invalid in (None, dict(summary, reused=1), dict(summary, status="CONTINUE"),
                            dict(summary, probes=probes[1:]), dict(summary, probes=probes+[probes[0]]),
                            dict(summary, probes=[probes[1], probes[0]]+probes[2:])):
                self.assertFalse(judge(invalid))
            wrong = deepcopy(summary)
            wrong["probes"][0]["details"], wrong["probes"][1]["details"] = (
                wrong["probes"][1]["details"], wrong["probes"][0]["details"])
            self.assertFalse(judge(wrong))
            bad_fields = dict(orderId="different", highRiskCount=0, highRiskSequenceSum=-1, boxCount=0,
                              issueCounts=[0]*32+[1], seconds=[0.1]*32+[0], extra=1,
                              configId=list(reversed(comparison.LABELS)), pallets=[1]*32+[0],
                              erc=[0]*32+[None])
            if stage == "S4":
                bad_fields.update(readSeconds=-1)
            for key, value in bad_fields.items():
                with self.subTest(stage=stage, field=key):
                    wrong = deepcopy(summary)
                    wrong["probes"][0]["details"][key] = value
                    self.assertFalse(judge(wrong))
            for key in probes[0]["details"]:
                wrong = deepcopy(summary)
                del wrong["probes"][0]["details"][key]
                self.assertFalse(judge(wrong))
            for key, value in (("status", "failed"), ("stage", "S2"), ("platform", "other"),
                               ("computeVersion", "old"), ("extra", 1), ("name", "o02")):
                wrong = deepcopy(summary)
                wrong["probes"][0][key] = value
                self.assertFalse(judge(wrong))
            # Change only the shuffle rank used to assign risk.
            bad = deepcopy(summary)
            details = bad["probes"][0]["details"]
            _, high = reference_orders.recall(details["boxCount"], 0.03, 100002)
            shifted = sum(i for i, flag in enumerate(high, 1) if flag)
            self.assertNotEqual(shifted, details["highRiskSequenceSum"])
            details["highRiskSequenceSum"] = shifted
            self.assertFalse(judge(bad))

    def test_reject_mutated_tune(self):
        summary, expected = tuning_fixture("S5")
        for field, value in (("configIds", ["M1-2", "M1-6", "M1-7", "M1-8"]),
                             ("meanErc", 0.5), ("tiedCount", 1), ("method", "B1"),
                             ("allMeans", [0]*70), ("extra", True)):
            wrong = deepcopy(summary)
            choice = wrong["probes"][-1]["details"]["choices"][2]
            if field == "configIds":
                self.assertEqual(choice["allMeans"][comparison.COMBINATIONS.index((2, 6, 7, 8))],
                                 choice["meanErc"])
            choice[field] = value
            self.assertFalse(run_local.judge_s5(wrong, RELEASE, expected)["local_dev_check"])
        for key in ("simpleRule", "choices", "extra"):
            wrong = deepcopy(summary)
            wrong["probes"][-1]["details"][key] = "B1"
            self.assertFalse(run_local.judge_s5(wrong, RELEASE, expected)["local_dev_check"])

    def test_prefix_oracle(self):
        # Exercise the real preflight algorithm on disposable synthetic inputs.
        doc = {str(93000000+i): {"properties": {"target": "euro-pallet"},
               "item_sequence": {str(j): {"sequence": j, "article": "sample", "length/mm": 250+i,
                                "width/mm": 180, "height/mm": 100, "weight/kg": 5} for j in range(1, 11)}}
               for i in range(750)}
        payload = json.dumps(doc).encode()
        data = reference_orders.s2_answers(doc)["data"]
        expected_counts = {k: data[k] for k in run_local.REQUIRED_COUNTS}
        with scratch("prefix") as folder, patch.object(run_local, "DATA_BYTES", len(payload)), \
                patch.object(run_local, "BOX_COUNT_MOMENTS", (10, 0)), \
                patch.object(run_local, "DATA_SHA256", run_local.sha(payload)), \
                patch.object(run_local, "REQUIRED_COUNTS", expected_counts), \
                patch.object(run_local, "IDS_SHA256", reference_orders.ids_digest(data["uniqueIds"])), \
                patch.object(reference_orders, "s2_answers", side_effect=AssertionError("S2 called")):
            source = Path(folder).resolve()/"input.json"
            source.write_bytes(payload)
            for stage, count in (("S4", 10), ("S5", 50)):
                with patch.object(reference_orders, "recall", wraps=reference_orders.recall) as generate:
                    rows = run_local.preflight(source, stage)["orders"]
                self.assertEqual([r["orderId"] for r in rows], data["tuningIds"][:count])
                self.assertEqual([c.args[2] for c in generate.call_args_list], list(range(100001, 100001+count)))
                self.assertTrue(all(r["boxCount"] == 10 for r in rows))
            with patch.object(reference_orders, "recall", wraps=reference_orders.recall) as generate:
                rows = run_local.preflight(source, "S6")["orders"]
            self.assertEqual([r["orderId"] for r in rows], data["gate1Ids"])
            self.assertEqual([c.args[2] for c in generate.call_args_list], list(range(100051, 100251)))
            self.assertFalse(set(data["tuningIds"]) & {r["orderId"] for r in rows})
            source.write_bytes(payload[:-1]+b"!")
            with self.assertRaises(run_local.InputError):
                run_local.preflight(source, "S4")

    def test_launch_and_freeze_in_scratch(self):
        for stage in ("S4", "S5"):
            with self.subTest(stage=stage), scratch("synthetic-stage") as folder:
                base = Path(folder).resolve()
                summary, expected = tuning_fixture(stage)
                exe = base/"matlab.exe"
                exe.write_bytes(b"fixture")
                source = base/"data"/"raw"/run_local.DATA_NAME
                source.parent.mkdir(parents=True)
                raw = b'{"synthetic":true}'
                source.write_bytes(raw)
                api = BatchDouble(summary)
                with patch.object(run_local, "ROOT", base), patch.object(freeze_p1, "ROOT", base), \
                        patch.object(run_local, "DATA_SHA256", run_local.sha(raw)), \
                        patch.object(run_local, "preflight", return_value=expected) as before, \
                        patch.object(run_local, "windows_host", return_value=True), \
                        patch.object(windows_job, "WindowsAPI", return_value=api), redirect_stdout(io.StringIO()):
                    rc = run_local.main(["--exe", str(exe), "--stage", stage])
                    self.assertEqual(rc, 0)
                    before.assert_called_once_with(source, stage)
                    self.assertEqual(api.cmd[-1], f"START_HERE('{stage}')")
                    self.assertEqual((api.cwd.parent/"p1_data"/source.name).read_bytes(), raw)
                    bundle = base/"dist"/f"T2_{RELEASE}_{stage}_local_results.zip"
                    with zipfile.ZipFile(bundle) as z:
                        items = {name: z.read(name) for name in z.namelist()}
                    key = next(k for k in items if k.endswith(".json"))
                    proof = json.loads(items[key])
                    self.assertEqual(proof["inputSha256Before"], run_local.sha(raw))
                    self.assertEqual(proof["inputSha256After"], run_local.sha(raw))
                    if stage == "S4":
                        with self.assertRaises(ValueError):
                            freeze_p1.freeze(bundle, True)
                        continue
                    self.exercise_freeze(base, bundle, items, key, expected)

    def exercise_freeze(self, base, bundle, items, key, expected):
        destination = base/"config"/"frozen_p1.json"
        cli = ["--bundle", str(bundle)]
        freeze_p1.main(cli)
        self.assertFalse(destination.exists())
        freeze_p1.main(cli+["--write"])
        first = destination.read_bytes()
        frozen = json.loads(first)
        self.assertEqual(list(frozen), """schema codeVersion codeZipSha256 computeVersion matlabVersion platform
            resultBundleSha256 dataSha256 orderCount orderIdsSha256 meanRecallRate recallLabel palletLimit
            simpleRule methods""".split())
        self.assertEqual(frozen["schema"], "frozen_p1/1")
        self.assertEqual(frozen["orderCount"], 50)
        self.assertEqual(frozen["resultBundleSha256"], run_local.file_digest(bundle))
        self.assertEqual(frozen["dataSha256"], run_local.DATA_SHA256)
        self.assertEqual(frozen["meanRecallRate"], 0.03)
        self.assertEqual(frozen["recallLabel"], "synthetic recall probabilities")
        self.assertEqual(frozen["palletLimit"], "B0 pallets + 1")
        self.assertEqual(frozen["simpleRule"], "B2")
        self.assertEqual([m["tiedCount"] for m in frozen["methods"]], [1, 1, 5, 1])
        self.assertEqual([m["method"] for m in frozen["methods"]], list(comparison.FAMILIES))
        self.assertTrue(all(list(m) == ["method", "configIds", "meanErc", "tiedCount"]
                            for m in frozen["methods"]))
        ids = [r["orderId"] for r in expected["orders"]]
        self.assertEqual(frozen["orderIdsSha256"], reference_orders.ids_digest(ids))
        self.assertFalse(any(name.encode() in first for name in ids))
        freeze_p1.main(cli+["--write"])
        freeze_p1.main(cli)
        self.assertEqual(destination.read_bytes(), first)
        proof = json.loads(items[key])
        for change in ("checksum", "verdict", "reference"):
            data = items.copy()
            if change == "checksum":
                data[key] += b" "
            elif change == "verdict":
                data[key] = json.dumps(dict(proof, local_dev_check=False)).encode()
                data["SHA256SUMS.txt"] = "".join(run_local.sha(v)+"  "+k+"\n"
                    for k, v in data.items() if k != "SHA256SUMS.txt").encode()
            else:
                expected["orders"][0]["highRiskSequenceSum"] += 1
            bad = base/(change+".zip")
            with zipfile.ZipFile(bad, "x") as z:
                for k, v in data.items():
                    z.writestr(k, v)
            with self.assertRaises(ValueError):
                freeze_p1.frozen_bytes(bad)
        expected["orders"][0]["highRiskSequenceSum"] -= 1
        destination.write_bytes(b"keep this synthetic file")
        for write in (True, False):
            with self.assertRaises(ValueError):
                freeze_p1.freeze(bundle, write)
            self.assertEqual(destination.read_bytes(), b"keep this synthetic file")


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
            self.assertEqual(api.events[:4], [("kill_on_close", api.job, True), ("launch",),
                                             ("attach", api.job, api.process),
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
            with zipfile.ZipFile(base / "dist" / f"T2_{RELEASE}_S1_local_results.zip") as z:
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
        self.assertEqual(api.events[4:-3], [("wait", api.process, 1200000),
                                                 ("kill_on_close", api.job, False)])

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
                self.assertEqual(api.events[4:-3], [("wait", api.process, 3000),
                                                    ("terminate", api.job),
                                                    ("wait", api.process, 10000)])
                self.assertTrue(proof["timed_out"])
                self.assertIn("timed out", " ".join(proof["reasons"]))
                self.assertEqual(proof["matlab_exit"], 124)


    def test_setting_failure_prevents_launch(self):
        api = BatchDouble(None)
        with scratch("setting") as folder, open(Path(folder) / "log.txt", "wb") as log:
            with patch.object(windows_job, "WindowsAPI", return_value=api), \
                    patch.object(api, "kill_on_close", side_effect=OSError("fixture")):
                with self.assertRaises(OSError):
                    windows_job.run_batch(["unused"], folder, {}, log, 1)
        self.assertEqual(api.events, [("close", api.job)])

    def test_wait_interrupt_keeps_kill_on_close(self):
        api = BatchDouble(None)
        with scratch("interrupt") as folder, open(Path(folder) / "log.txt", "wb") as log:
            with patch.object(windows_job, "WindowsAPI", return_value=api), \
                    patch.object(api, "wait", side_effect=KeyboardInterrupt):
                with self.assertRaises(KeyboardInterrupt):
                    windows_job.run_batch(["unused"], folder, {}, log, 1)
        self.assertEqual(api.events, [("kill_on_close", api.job, True), ("launch",),
                                     ("attach", api.job, api.process), ("resume", api.thread),
                                     ("close", api.thread), ("close", api.process), ("close", api.job)])

    def test_clear_failure_retains_exit_and_logs(self):
        api = BatchDouble(None)
        original = api.kill_on_close

        def setting(job, enabled):
            original(job, enabled)
            if not enabled:
                raise OSError("fixture")

        with scratch("clear") as folder:
            file = Path(folder) / "log.txt"
            with file.open("wb") as log, \
                    patch.object(windows_job, "WindowsAPI", return_value=api), \
                    patch.object(api, "kill_on_close", side_effect=setting):
                self.assertEqual(windows_job.run_batch(["unused"], folder, {}, log, 1), (1, False))
            self.assertIn("Could not clear KILL_ON_JOB_CLOSE", file.read_text())
        self.assertEqual(api.events[-4:], [("kill_on_close", api.job, False),
                                          ("close", api.thread), ("close", api.process), ("close", api.job)])

    def test_attach_interrupt_aborts_suspended_process(self):
        api = BatchDouble(None)
        with scratch("attach") as folder, open(Path(folder) / "log.txt", "wb") as log:
            with patch.object(windows_job, "WindowsAPI", return_value=api), \
                    patch.object(api, "attach", side_effect=KeyboardInterrupt):
                with self.assertRaises(KeyboardInterrupt):
                    windows_job.run_batch(["unused"], folder, {}, log, 1)
        self.assertEqual(api.events, [("kill_on_close", api.job, True), ("launch",),
                                     ("abort", api.process, 1), ("close", api.thread),
                                     ("close", api.process), ("close", api.job)])


GateChecks = verify_gate.synthetic_checks(scratch, tuning_fixture, BatchDouble, dependency_fixture)


if __name__ == "__main__":
    outcome = unittest.main(verbosity=2, exit=False).result
    print("Text-level checks only. MATLAB was not executed.", file=sys.stderr, flush=True)
    raise SystemExit(0 if outcome.wasSuccessful() else 1)
