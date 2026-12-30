"""Offline station controls, independent checks and package boundaries."""
import ast
from copy import deepcopy
import hashlib
import json
from math import cos, dist, radians, sin
import sys
import tempfile
import unittest
from unittest.mock import patch

import package_t1 as pkg
import reference_rack as ref


class RackChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads(ref.FIXTURE.read_bytes())
        cls.actual = ref.recompute(cls.fixture)

    def test_controls(self):
        ref.compare(self.actual, self.fixture)
        self.assertEqual({k: len(v) for k, v in self.actual.items() if k != "schema"},
                         dict(rest=4, inverse=36, slots=110, lanes=32, changes=16,
                              moves=20, passes=4, scenes=5, gaps=57, loads=15))
        self.assertEqual(sum(x["qDeg"] is None for x in self.actual["inverse"]), 8)
        self.assertEqual({(x["column"], x["level"], x["loaded"]) for x in self.actual["slots"]},
                         set(ref.product(range(1, 12), range(1, 6), (True, False))))
        self.assertTrue(any(min(x["gapMm"]) < 0 for x in self.actual["gaps"]))
        self.assertFalse(any(not x["island8Only"] for x in self.actual["loads"] if min(x["marginNNmKg"]) < -1e-6))

    def test_write_and_detect(self):
        original = ref.FIXTURE.read_bytes()
        with tempfile.TemporaryDirectory(dir=pkg.ROOT/"out") as directory:
            file = ref.Path(directory)/"rack.json"
            data = deepcopy(self.fixture)
            data["slots"][0]["seconds"] += .1
            file.write_text(json.dumps(data), encoding="ascii")
            before = file.read_bytes()
            with patch.object(ref, "FIXTURE", file):
                with self.assertRaisesRegex(ValueError, "Mismatch"):
                    ref.main([])
                self.assertEqual(file.read_bytes(), before)
                ref.main(["--write"])
                ref.compare(self.actual, json.loads(file.read_bytes()))
                ref.main([])
        self.assertEqual(ref.FIXTURE.read_bytes(), original)

    def test_inverse_and_limits(self):
        for p in ref.POSES:
            for k in range(200):
                angle = radians(11*k)
                r = 430+3*k
                x, y = r*cos(angle), r*sin(angle)
                z, psi = 800+5*k, 91*k % 360-180
                q = ref.inverse((x, y), z, psi, p)
                self.assertIsNotNone(q)
                chain, tip, axis = ref.chain(q)
                self.assertLess(dist(chain[-1][0][:2], (x, y)), 1e-6)
                self.assertLess(abs(tip[2]-z), 1e-6)
                self.assertLess(dist(axis, (cos(radians(psi)), sin(radians(psi)), 0)), 1e-10)
        self.assertIsNone(ref.inverse((201, 0), 1100, 90, ref.POSES[0]))
        self.assertIsNone(ref.inverse((2500, 0), 1100, 90, ref.POSES[0]))

    def test_chords_and_timing(self):
        for x in self.actual["slots"]:
            p = ref.slot_pose(x["column"], x["level"])
            path = ref.route(x["column"], x["level"], 0, p, x["heightMm"], x["loaded"])
            for leg in path:
                for q in leg.q:
                    self.assertTrue(all(abs(a) <= (180 if i == 2 else 360) for i, a in enumerate(q)))
                if leg.straight:
                    self.assertEqual(leg.acceleration, 1200)
                    tips = [ref.chain(q)[1] for q in leg.q]
                    self.assertLessEqual(max(dist(a, b) for a, b in ref.pairwise(tips)), 10+1e-6)
                elif x["loaded"]:
                    self.assertLessEqual(ref.peak_acceleration(leg), 1.8)
            self.assertEqual(any(leg.label == "diagonal" for leg in path), x["column"] == 6)
        self.assertEqual(len(ref.changes(("low", 1), ("low", -1))), 3)
        slow = max(x["seconds"] for x in self.actual["moves"])
        self.assertAlmostEqual(slow, 41.144641, places=5)
        self.assertLessEqual(slow, 42)

    def test_surface_contact(self):
        for lane, pose in ref.product(range(1, 5), ref.POSES):
            world, table = ref.scene(0, 0, lane)
            q = ref.route(0, 0, lane, pose, 100, True)[-1].q[-1]
            self.assertAlmostEqual(ref.gaps(q, 100, world)[3], 0., places=6)
            self.assertAlmostEqual(ref.gaps(q, 100, world, table)[3], 10., places=6)
        for col in range(1, 12):
            world, shelf = ref.scene(col, 1, 0)
            q = ref.route(col, 1, 0, ref.slot_pose(col, 1), 430, True)[-1].q[-1]
            self.assertAlmostEqual(ref.gaps(q, 430, world)[3], 0., places=6)
            self.assertGreaterEqual(ref.gaps(q, 430, world, shelf)[3], 8.)

    def test_suction_boundaries(self):
        for dims, kg, i in [([110, 100, 400], 10.33, 0), ([600, 400, 150], 10.50, 1),
                            ([450, 300, 200], 13.70, 2)]:
            low, high = ref.load(dims, kg), ref.load(dims, kg+.01)
            self.assertGreater(low[0][i], 0.)
            self.assertLess(high[0][i], -1e-6)
            self.assertEqual((low[1], high[1]), (False, True))
            self.assertEqual(low, ref.load([dims[1], dims[0], dims[2]], kg))
        self.assertTrue(ref.load([400, 300, 99], 2)[1])
        self.assertFalse(ref.load([400, 300, 100], 2)[1])

    def test_scope(self):
        files = {"src/+rap/"+n+".m" for n in ("rackStation", "rackInverse", "rackScene", "rackGap",
                 "rackLeg", "rackPath", "rackLoad", "auditRack")}
        files |= {"tests/rackTest.m", "tests/fixtures/rack_expected.json"}
        external = "tools/check_rack.m"
        self.assertIn(external, pkg.MODEL_TOOLS)
        self.assertTrue(files | {external, "tools/verify_rack.py", "tools/reference_rack.py",
                                 "docs/rack_arm.md", "docs/review_v64.md"} <= set(pkg.FILES))
        for key, entry in pkg.load_manifest()["stages"].items():
            self.assertNotIn(external, entry["files"])
            if key == "S1":
                self.assertTrue(files <= set(entry["files"]))
            elif key not in ("S9","S10","S14","S15","S16","S17","S18"):
                self.assertTrue(files.isdisjoint(entry["files"]))
        for name in files | {external}:
            self.assertNotRegex(pkg.read_member(name).decode(),
                                r"(?i)data[/\\]raw|loadBedBpp|Simulink|\b(?:rand\w*|rng|sim|loadrobot)\s*\(")
        self.assertIn(b"rap.rackLoad(", pkg.read_member("src/+rap/openIslands.m"))
        self.assertNotIn(b"rackLoad", pkg.read_member("src/+rap/auditIslands.m"))
        tree = ast.parse(pkg.read_member("tools/reference_rack.py"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                self.assertIn(node.module, sys.stdlib_module_names)
            if isinstance(node, ast.Import):
                self.assertTrue(all(x.name in sys.stdlib_module_names for x in node.names))
        for path, expected in [
            ("islands_expected", "a4980c07600c71973828027e3f72b242470911af96c60e42caead3c2bfe96df7"),
            ("islands_more", "bf951df84eb143ddf622294e51f7d8a3a4719d55b3bf428884ada445940ee278"),
            ("rack_expected", "cca30bd7dd669aa7ae8f898401d7e12bfcf5eb0e4536e76df8b204e6537ea5c5"),
        ]:
            self.assertEqual(hashlib.sha256(pkg.read_member(f"tests/fixtures/{path}.json")).hexdigest(), expected)
