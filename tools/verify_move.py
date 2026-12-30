"""Offline checks for the single-transfer motion contract and its oracle."""
from collections import Counter
from hashlib import sha256
import json
from math import dist
import re
import unittest

import package_t1 as pkg
import reference_arm as geom
import reference_move as ref


class MoveChecks(unittest.TestCase):
    def test_scope_and_collector(self):
        spec = pkg.load_manifest()
        functions = ("recallStation", "loadMargin", "armPosture", "poseGap",
                     "jointLeg", "lineLeg", "planMove")
        members = {"src/+rap/"+n+".m" for n in functions}
        additions = members | {"tests/moveTest.m", "tests/fixtures/move_expected.json"}
        self.assertTrue(additions <= set(spec["stages"]["S1"]["files"]))
        for key, stage in spec["stages"].items():
            self.assertNotIn("tools/film_move.m", stage["files"])
            if key not in ("S1", "S7", "S8", "S9", "S10", "S13", "S14", "S15", "S16", "S17", "S18"):
                self.assertFalse(additions & set(stage["files"]))
        self.assertTrue({"tools/film_move.m", "tools/reference_move.py", "tools/verify_move.py",
                         "docs/motion_planning.md", "docs/review_v63.md"} <= set(pkg.FILES))
        for path in members | {"tests/moveTest.m", "tools/film_move.m"}:
            code = pkg.read_member(path).decode()
            self.assertNotRegex(code, r"(?i)\b(?:loadrobot|rigidBody\w*|armTree|rand|randn|rng|randperm|"
                                      r"randi|RandStream|loadBedBpp|tuningOrders|gateOrders|applyEvent|checkPlan)\b")
        film = pkg.read_member("tools/film_move.m")
        for item in (b"rap.planMove(", b"rap.drawCell(", b"VideoWriter(", b"'MPEG-4'", b"FrameRate = 30"):
            self.assertIn(item, film)
        self.assertIn(b"rap.armShapes(", pkg.read_member("src/+rap/poseGap.m"))
        self.assertNotIn(b"rap.armClearance(", pkg.read_member("src/+rap/poseGap.m"))

    def test_reviewed_geometry_and_arm_suite(self):
        frozen = {
            "armModel": "31c3cc5815b2612f18768d476604a744590b9e4bccf6f978c38454176e0f05a9",
            "armForward": "4f23129664a47e86d6fba774392ef3bbbc5ce85ed52dbe5a50d31b219b3d2997",
            "armInverse": "67179f844f2d65c9ae37de37d337e91edb26541b8822010e89ed7f5cfbc39ed5",
            "armShapes": "47cc3c60e05dd28873aa339475f0f2d3286210d5bdcf736683328816bf420965",
            "armClearance": "f674575b46d586211573cb0b3661d115b2a011982f3917f9601fe57260d862d6",
            "segmentBox": "78c7afdcfcb0beb27dc7e87eb7fc618ebb46607a261da656a42ab57d791f6203",
            "segmentPair": "856666079b99fb3a9883e11f522c994d9689f1bcfb7b5a76a604d59e30674922",
            "rectangleOverlap": "1b514e0012fc85cf83d3da434215ab5c2eb72587bf710adedb5443ccd021680f",
            "recallStation": "303614aec8b03cfcefdfbb4bbbc297d14aa85437ce61b4ca8c47f4bbcf84c08e",
        }
        for name, digest in frozen.items():
            self.assertEqual(sha256(pkg.read_member("src/+rap/"+name+".m")).hexdigest(), digest, name)
        test = pkg.read_member("tests/armTest.m")
        old = re.sub(rb"(?ms)^        function fixedDrawingLimits\(tc\)\n.*?(?=^        function drawings)", b"", test)
        old = re.sub(rb"(?ms)^function file = limitFile\(folder\)\n.*?(?=^function result = checkFlanges)", b"", old)
        self.assertEqual(sha256(old).hexdigest(), "5317164d51833014774f3b8bb537ea56f60bcd8c0e2b3a45b3b2cc4b7dba1289")

    def test_fixed_and_dense(self):
        raw = pkg.read_member("tests/fixtures/move_expected.json")
        self.assertLessEqual(len(raw), 128*1024)
        self.assertEqual(raw, ref.expected_bytes())
        cases = json.loads(raw)["fixed"]
        self.assertEqual([c["answer"]["reason"] for c in cases],
                         ["", "", "", "heavy", "covered", "pick", "reach", "place", "approach", "carry"])
        for c, (route, z, yaw, link, held) in zip(cases[:3], (
                ([0, 1], [700, 500], [90, -90], 111.3, 49.956715),
                ([0, 2], [500, 500], [-90, 180], 111.3, 50),
                ([0, 1], [1200, 600], [90, -90], 89.716004, 30.785252)), strict=True):
            a = c["answer"]
            self.assertEqual((a["route"], a["flangeZMm"], a["yawDeg"]), (route, z, yaw))
            self.assertAlmostEqual(a["linkMm"], link, delta=1e-6)
            self.assertAlmostEqual(a["heldMm"], held, delta=1e-6)
            self.assertEqual(len(c["samples"]), 6)
            self.assertTrue(all(n > 1 for n in c["samples"]))

    def test_random_moves(self):
        cases = json.loads(pkg.read_member("tests/fixtures/move_expected.json"))["moves"]
        self.assertGreaterEqual(len(cases), 40)
        counts = Counter(c["answer"]["reason"] or "success" for c in cases)
        self.assertGreaterEqual(counts["success"], 25)
        types = set()
        for c in cases:
            a = c["answer"]
            if a["reason"]:
                self.assertFalse(c["samples"])
                continue
            start, end = c["source"], c["dest"]
            label = "fromBuffer" if start[1] < 0 else "toBuffer" if end[1] <= ref.BUFFER[1]+ref.FIXED[1][4] else "return"
            types.add((label, start[3:5] != end[3:5]))
            self.assertEqual(len(c["samples"]), 6)
            self.assertTrue(all(n >= 2 for n in c["samples"]))
            self.assertEqual(a["lengths"], [4 if a["route"][0] else 2, 2, 2, 4 if a["route"][1] else 2, 2, 2])
            self.assertEqual(len(a["angles"]), sum(a["lengths"]))
            self.assertGreaterEqual(a["linkMm"], ref.LINK)
            self.assertGreaterEqual(a["heldMm"], ref.HELD)
        self.assertEqual(types, {(label, turn) for label in ("fromBuffer", "toBuffer", "return")
                                 for turn in (True, False)})

    def test_posture_and_gap_inventory(self):
        fixture = json.loads(pkg.read_member("tests/fixtures/move_expected.json"))
        self.assertGreaterEqual(len(fixture["postures"]), 200)
        for row in fixture["postures"]:
            q = ref.posture(row[:3], row[3])
            self.assertIsNotNone(q)
            p, x, _, z = geom.forward("UR20", q)[-1]
            self.assertLessEqual(dist(geom.add(ref.BASE, p), row[:3]), 1e-6)
            self.assertLessEqual(dist(x, (*geom.trig(row[3]), 0)), 1e-9)
            self.assertLessEqual(dist(z, (0, 0, -1)), 1e-9)
        queries = fixture["gaps"]
        self.assertGreaterEqual(len(queries), 100)
        large = [x for x in queries if len(x["obstacles"]) >= 40]
        self.assertGreaterEqual(len(large), 30)
        self.assertEqual({bool(x["load"]) for x in large}, {True, False})
        self.assertEqual({bool(x["load"]) for x in queries if not x["obstacles"]}, {True, False})

    def test_independent_pose_sample(self):
        obstacles = ref.FIXED+[(600, 0, 0, 600, 400, 200)]
        for z, yaw, load in [(450, 0, (600, 400, 200)), (700, 90, (400, 600, 200))]:
            q = ref.posture((300, 200, z), yaw)
            matrices = geom.clearance(q, ref.BASE, ref.TOOL, load, [0, 0], 0, obstacles)
            exact = [min(v) for v in matrices[:3]]+[-max(matrices[3])]
            for actual, expected in zip(ref.gaps(q, load, obstacles, True), exact, strict=True):
                self.assertAlmostEqual(actual, expected, delta=1e-9)
        for w, h, value in [(12, 200, 2.9805), (14.84, 300, -.8030), (20, 100, -4.3395)]:
            self.assertAlmostEqual(ref.margin(w, h), value, delta=1e-4)
