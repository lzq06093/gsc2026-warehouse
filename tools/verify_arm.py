"""Offline evidence for nominal kinematics, deterministic fixtures and scope."""
import hashlib
import json
from math import dist
import unittest
from unittest.mock import patch

import package_t1 as pkg
import reference_arm as ref


class ArmChecks(unittest.TestCase):
    def test_model_and_scope(self):
        stage = pkg.load_manifest()["stages"]
        standalone = {"tools/armTree.m", "tools/check_arm_model.m", "tools/film_move.m", "tools/film_recall.m", "tools/show_cell.m", "tools/film_warehouse.m", "tools/compare_two_arms.m", "tools/compare_islands.m", "tools/check_rack.m", "tools/film_islands.m", "tools/film_rack.m", "tools/check_film.m", "tools/rehearse_gate3.m", "tools/compare_flow.m", "tools/film_gate3.m", "tools/check_gate3_heavy.m", "tools/compare_heavy.m", "tools/compare_oversize.m", "tools/check_priority.m", "tools/compare_priority.m", "tools/check_cart.m", "tools/compare_cart.m", "tools/compare_changes.m", "tools/compare_faults.m", "tools/compare_battery.m", "tools/check_battery.m", "tools/compare_supply.m", "tools/compare_supply_small.m", "tools/check_supply.m", "tools/compare_stall.m", "tools/compare_gate4.m", "tools/film_gate4.m", "tools/compare_pallet_pilots.m", "tools/compare_flow_pilots.m", "tools/compare_execution.m", "tools/film_execution.m", "tools/compare_weak.m", "tools/reduce_weak.m", "tools/compare_statistics.m", "tools/make_figures.m", "tools/compare_ci.m", "tools/ci_stage.m", "tools/compare_release.m", "tools/film_walkthrough.m", "tools/film_demo_cell.m", "tools/film_demo_floor.m", "tools/compare_stress.m", "tools/compare_witness.m", "tools/compare_capacity.m", "tools/film_orbit.m", "tools/compare_orbit.m", "tools/profile_scene.m", "tools/compare_speed.m", "tools/scene_baseline.m", "tools/replay_scene_archive.m", "tools/compare_scene_options.m", "tools/compare_properties.m", "tools/compare_cart_scan.m", "tools/compare_ample.m", "tools/compare_pools.m", "tools/compare_free.m", "tools/compare_all_rules.m", "tools/ci_ample.m", "tools/ci_history.m", "tools/ci_smoke.m", "tools/compare_ready.m", "tools/ci_display.m", "tools/compare_pack_search.m"}
        self.assertEqual(set(pkg.MODEL_TOOLS), standalone)
        self.assertTrue(standalone | {"docs/arm_model.md", "docs/review_v71.md",
                                      "tools/verify_arm.py", "tools/reference_arm.py"} <= set(pkg.FILES))
        with patch.object(pkg, "FILES", pkg.FILES+("tools/extra.m",)):
            self.assertIn("C1: file location not allowed: tools/extra.m", pkg.source_layout_errors())
        functions = ("armModel", "armForward", "armInverse", "armShapes", "armClearance",
                     "segmentBox", "segmentPair", "rectangleOverlap", "drawCell")
        core = {"src/+rap/"+f+".m" for f in functions}
        added = core | {"tests/armTest.m", "tests/fixtures/arm_expected.json",
                        "tests/fixtures/arm_cell_expected.json"}
        self.assertTrue(added <= set(stage["S1"]["files"]))
        for k, spec in stage.items():
            self.assertFalse(standalone & set(spec["files"]))
            if k not in ("S1", "S7", "S8", "S9", "S10", "S13", "S14", "S15", "S16", "S17", "S18"):
                self.assertFalse(added & set(spec["files"]))
        for name in core | {"tests/armTest.m"}:
            self.assertNotRegex(pkg.read_member(name).decode(),
                                r"(?i)\b(?:loadrobot|rigidBody\w*|armTree|check_arm_model|"
                                r"rand|randn|rng|randperm|randi|RandStream|loadBedBpp)\b")
        self.assertEqual(hashlib.sha256(pkg.read_member("src/+rap/armModel.m")).hexdigest(),
                         "31c3cc5815b2612f18768d476604a744590b9e4bccf6f978c38454176e0f05a9")
        for k in ("armClearance", "drawCell"):
            self.assertIn(b"rap.armShapes(", pkg.read_member("src/+rap/"+k+".m"))
        self.assertIn(b"setFixedTransform(", pkg.read_member("tools/armTree.m"))
        self.assertIn(b'loadrobot("universalUR10e"', pkg.read_member("tools/check_arm_model.m"))

    def test_tree_export_without_controls(self):
        script = pkg.read_member("tools/check_arm_model.m").decode("ascii")
        self.assertIn("renderTree(tree,fullfile(folder,'ur20_tree.png'));", script)
        render = script.split("function renderTree(tree,file)\n", 1)[1]
        self.assertIn("show(tree,", render)
        self.assertNotRegex(render, r"(?m)^\s*(?:try|catch|if|return)\b")
        self.assertIn("\nprint(fig,file,'-dpng','-r100','-noui');\n"
                      "info = imfinfo(file);\n"
                      "assert(info.Width == 1600 && info.Height == 1200);", render)

    def test_fixed_kinematics(self):
        for name, expected in [("UR20", [(0, 0, 500, 0, 0), (201, 0, 500, 0, 4),
                                         (1700, 0, -200, 0, 4), (1100, 300, -200, 35, 8)]),
                               ("UR10e", [(1100, 300, -200, 35, 4), (174.15, 0, 500, 0, 4),
                                          (700, -300, -300, -120, 8)])]:
            for x, y, z, yaw, count in expected:
                sols = ref.inverse(name, [x, y, z], yaw)
                self.assertEqual(len(sols), count)
                for q in sols:
                    p, axis, _, down = ref.forward(name, q)[-1]
                    self.assertLessEqual(dist(p, (x, y, z)), 1e-6)
                    self.assertLessEqual(dist(axis, (*ref.trig(yaw), 0)), 1e-9)
                    self.assertLessEqual(dist(down, (0, 0, -1)), 1e-9)

    def test_station_clearances(self):
        expected = [(295.555, 116.056, 518.884), (293.663, 115.898, 387.030),
                    (127.724, 29.021, 366.727), (239.794, 115.898, 289.468),
                    (295.555, 134.739, 387.030), (295.555, 134.717, 518.884),
                    (273.259, 134.739, 289.468), (55.100, 18.125, 366.727)]
        for angles, row in zip(ref.inverse("UR20", [-300, 600, -500], 0), expected, strict=True):
            values = ref.clearance(angles, [600, -400, 900], [150, 150, 200], [600, 400, 200],
                                   [0, 0], 0, [[0, 0, -150, 1200, 800, 150], [600, 0, 0, 600, 400, 200]])
            for got, target in zip(values[:3], row, strict=True):
                self.assertAlmostEqual(min(got), target, delta=1e-3)
            self.assertLessEqual(dist(values[3], [-200, -225, 0, 0]), 1e-6)

    def test_reproducible_geometry(self):
        fixtures = ref.fixtures()
        for name, expected in fixtures.items():
            self.assertLessEqual(len(expected), 128*1024)
            self.assertEqual(pkg.read_member("tests/fixtures/"+name), expected)
        geometry = json.loads(fixtures["arm_cell_expected.json"])
        for kind in ("boxes", "pairs", "rectangles"):
            self.assertGreaterEqual(len(geometry[kind]), 200)
        self.assertGreaterEqual(len(geometry["cells"]), 100)
        hits = set()
        for item in geometry["cells"]:
            n, m = len(item["obstacles"]), 1+bool(item["load"])
            v = item["values"]
            self.assertEqual(list(map(len, v)), [7*n, 5*m, 11, m*n])
            hits.add(min(min(a) for a in v[:3]) < 0 or max(v[3]) > 0)
        self.assertEqual(hits, {False, True})

    def test_pose_and_interpolation_coverage(self):
        data = json.loads(pkg.read_member("tests/fixtures/arm_expected.json"))
        for model, count, detail in [("UR20", 300, 100), ("UR10e", 100, 30)]:
            cases = data[model]
            self.assertGreaterEqual(len(cases["queries"]), count)
            self.assertGreaterEqual(len(cases["downward"]), count)
            self.assertGreaterEqual(len({t["index"] for t in cases["full"]}), detail)
            self.assertTrue({0, 4, 8} <= {c[4] for c in cases["queries"]})
            for t in cases["full"]:
                self.assertGreater(len(t["angles"]), 0)
                self.assertEqual(len(t["angles"]), cases["queries"][t["index"]-1][4])
        self.assertGreaterEqual(len(data["blends"]), 100)
        for row in data["blends"]:
            self.assertEqual(row[4], row[10])
            self.assertEqual(sum(row[1:4]), sum(row[7:10]))
            q = [a+(b-a)*row[12]/100 for a, b in zip(row[:6], row[6:12])]
            self.assertLessEqual(dist(ref.forward("UR20", q)[-1][3], (0, 0, -1)), 1e-9)
