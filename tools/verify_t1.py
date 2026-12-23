"""Offline contract and packaging checks. These do not execute MATLAB."""
from __future__ import annotations

import io
import json
import re
import sys
import unittest
import zipfile

from package_t1 import (ROOT, FILES, RELEASE, ZIP_TIME, build_bytes,
                        missing_matlab_files, read_member, verify)
from transitions import BOX, PALLET, FIXTURE, reference


def read(path):
    return read_member(path).decode("utf-8")


def quoted(text):
    return re.findall(r'"([^"]+)"', text)


def constant(name):
    match = re.search(rf"^c\.{name}\s*=\s*([^;]+);", read("src/+rap/config.m"), re.M)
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
        self.assertEqual(constant("codeVersion"), f'"{RELEASE}"')
        self.assertTrue(entry.startswith("function START_HERE()"))
        self.assertIn("rap.runS1(root,@rap.probeS1)", entry)
        jobs = quoted(constant("s1Jobs"))
        self.assertEqual(jobs, ["environment", "memory", "integerSolver", "statistics",
                                "image", "tests", "simulink"])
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
            suite = code.split("methods (Test)\n", 1)[1].split("\n    end", 1)[0]
            names = re.findall(r"(?m)^        function (\w+)\(tc\)", suite)
            self.assertTrue(names)
            self.assertEqual(len(set(names)), len(names))
            self.assertNotRegex(suite, r"(?m)^\s*(?:for|try|switch|if|while)\b")
            self.assertNotIn("assume", suite.lower())
            counts.append(len(names))
        self.assertGreaterEqual(counts[0], 21)
        self.assertGreaterEqual(counts[1], 14)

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
            self.assertGreater(ZIP_TIME[RELEASE], ZIP_TIME["v02"])
            self.assertTrue(all(i.date_time == ZIP_TIME[RELEASE] for i in z.infolist()))
            self.assertIn("START_HERE.m", z.namelist())
            self.assertEqual(len(z.namelist()), len(set(z.namelist())))
            for item in z.namelist():
                self.assertNotRegex(item, r"(^[/.]|\\|:|\.\.|^data/|^out/|^inbox/|^dist/|"
                                    r"^AGENTS\.md|bed-bpp_v1\.json|\.mat$|\.zip$)")
                self.assertEqual(z.read(item), (ROOT / item).read_bytes())


if __name__ == "__main__":
    outcome = unittest.main(verbosity=2, exit=False).result
    print("Text-level checks only. MATLAB was not executed.", file=sys.stderr, flush=True)
    raise SystemExit(0 if outcome.wasSuccessful() else 1)
