"""Offline contract and packaging checks. These do not execute MATLAB."""
from __future__ import annotations

import io
import json
import re
import unittest
import zipfile

from package_t1 import ROOT, FILES, build_bytes, read_member, verify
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
            recallState state positionMm robotId palletId""".split())
        test = read("tests/contractsTest.m")
        example = test.split("function b = exampleBox()", 1)[1].split("\nend", 1)[0]
        self.assertEqual(set(re.findall(r"'(\w+)'", example)), expected)
        validator = read("src/+rap/validateBox.m")
        for key in expected:
            self.assertIn('"' + key.removesuffix("Unknown") + '"', validator)
        self.assertIn('flag = key + "Unknown"', validator)
        self.assertIn("x >= 0 && x < 1", validator)
        self.assertIn("isfinite(x)", validator)
        self.assertEqual(len(set(quoted(constant("eventTypes")))), 11)
        self.assertEqual(len(set(quoted(constant("recallStates")))), 5)

    def test_entry_and_s1(self):
        entry = read("START_HERE.m")
        checks = read("src/+rap/probeS1.m")
        self.assertIn('c.codeVersion = "v01";', read("src/+rap/config.m"))
        self.assertTrue(entry.startswith("function START_HERE()"))
        jobs = quoted(re.search(r"jobs = \[(.+)\];", entry)[1])
        self.assertEqual(jobs, ["environment", "memory", "integerSolver", "statistics",
                                "image", "tests", "simulink"])
        self.assertEqual(jobs, re.findall(r'case "(\w+)"', checks))
        for token in ("whos('probeArray')", "intlinprog(", "normcdf(", "exportgraphics(", "imread(",
                      "matlab.unittest.TestSuite.fromFile(", "load_system('simulink')",
                      "close_system('simulink',0)", '["simulink" "memory"]'):
            self.assertIn(token, checks)
        for token in ("Asia/Tokyo", "session_log.csv", "zip(tmp, members, folder)",
                      "movefile(tmp", 'status = "CONTINUE";', "errors.txt",
                      "summary.json", "c.reserveSeconds", "x.codeVersion == codeVersion"):
            self.assertIn(token, entry)

    def test_test_inventory(self):
        code = read("tests/contractsTest.m")
        suite = code.split("methods (Test)\n", 1)[1].split("\n    end", 1)[0]
        names = re.findall(r"(?m)^        function (\w+)\(tc\)", suite)
        self.assertEqual(len(names), 21)
        self.assertEqual(len(set(names)), len(names))
        self.assertNotRegex(suite, r"(?m)^\s*(?:for|try|switch|if|while)\b")
        self.assertNotIn("assume", suite.lower())

    def test_matlab_block_balance(self):
        # Only block balance and file naming. This is not a MATLAB syntax check.
        start = re.compile(r"^(classdef|methods|function|if|for|while|try|switch)\b")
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
            self.assertIn("START_HERE.m", z.namelist())
            self.assertEqual(len(z.namelist()), len(set(z.namelist())))
            for item in z.namelist():
                self.assertNotRegex(item, r"(^[/.]|\\|:|\.\.|^data/|^out/|^inbox/|^dist/|"
                                    r"^AGENTS\.md|bed-bpp_v1\.json|\.mat$|\.zip$)")
                self.assertEqual(z.read(item), (ROOT / item).read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
