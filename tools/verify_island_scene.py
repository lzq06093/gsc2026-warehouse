"""Synthetic checks of the island projection and recorded camera timeline."""
import copy
import json
import unittest
from unittest.mock import patch

import make_film_case as film
import package_t1 as pkg
import reference_islands as ref
import reference_rack_film as clip
import reference_scene as scene


def project(case, times):
    return scene.reconstruct(dict(case, layout="islands", times=times))["scenes"]


class IslandSceneChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.history = film.film()["cases"][0]

    def test_film_history(self):
        run = self.history
        self.assertEqual(ref.fixture_bytes(dict(cases=[run])), film.FIX.read_bytes())
        self.assertEqual([len(o["boxes"]) for o in run["orders"]], [16]*4)
        self.assertEqual((run["robots"], run["slotCount"], len(run["events"]), len(run["jobs"])), (7, 440, 648, 125))
        self.assertEqual(run["stops"], [[3, 440, 90]])
        self.assertEqual([r[2] for r in run["requests"]], ["stored", "staged", "stacking"])
        self.assertTrue(all(r[3] == "Completed" for r in run["requests"]))
        self.assertEqual(sum(row.endswith("|passed") for row in run["events"]), 5)
        self.assertEqual(run["report"]["problems"]["unreadable"], 1)

    def test_all_samples(self):
        totals = []
        for path, cases, raw in scene.island_controls():
            self.assertEqual(scene.unpack(path.read_bytes()), raw)
            records = iter(map(json.loads, raw.splitlines()))
            count = 0
            for case in cases:
                name, times = next(records)
                self.assertEqual(name, case["name"])
                self.assertEqual(times, scene.sample_times(case))
                self.assertLessEqual(len(times), 80)
                count += len(times)
                n = sum(len(x["boxes"]) for x in case["orders"])
                for t in times:
                    s = next(records)
                    self.assertEqual(s["timeS"], t)
                    self.assertEqual(list(map(len, (s["doors"], s["racks"], s["arms"], s["belts"], s["counts"]))),
                                     [2, 8, 3, 18, 13])
                    self.assertEqual(sum(s["counts"]), n)
                    self.assertEqual(len(s["boxes"]), n-s["counts"][0]-s["counts"][-1])
                    lookup = dict(s["boxes"])
                    for belt, *queue in s["belts"]:
                        self.assertLessEqual(len(queue), ref.CAPACITY)
                        self.assertEqual(sorted(queue), sorted(k for k, place in lookup.items() if place == belt))
            self.assertIsNone(next(records, None))
            totals.append((len(cases), count))
        self.assertEqual(totals, [(10, 747), (11, 863)])

    def test_sparse(self):
        before = copy.deepcopy(self.history)
        times = [0, 49, 50, 63, 215, 293, 305, 384, 425, 426, 440, 529, 530, 910, 941, 1740, 1800]
        full = project(self.history, list(range(1801)))
        self.assertEqual(project(self.history, times), [full[t] for t in times])
        self.assertEqual(self.history, before)
        self.assertEqual(full[63]["belts"][0], ["B1", "AZ-008", "AZ-005"])
        self.assertEqual(full[293]["belts"][13], ["K4-OUT", "AZ-014"])
        self.assertEqual(full[305]["pending"], ["AZ-014", "AZ-006"])
        self.assertEqual(full[384]["racks"][6], ["pass", "BR-002", "K7-IN"])
        self.assertEqual(full[425]["racks"][6][0], "pass")
        self.assertNotEqual(full[426]["racks"][6][0], "pass")
        self.assertEqual(sum(s["robots"][2][3] for s in full), 90)
        self.assertEqual(full[-1]["counts"], [0]*9+[3, 1, 0, 60])

    def test_hand_checks(self):
        order = dict(orderId="ONE", knownS=0, dueS=5400, boxes=[[280, 190, 180, 2, 10]])
        data = dict(name="tiny", robots=1, slotCount=len(ref.SLOTS), stops=[], recalls=[], labels=[], arm=[],
                    orders=[order], pallets=[dict(palletId="ONE-P01", boxes=[[1, 0, 0, 0, 0]])])
        states = project(ref.simulate(data), [9, 10, 27, 28, 37, 38])
        self.assertEqual([s["counts"].index(1) for s in states], [0, 1, 1, 2, 2, 3])
        self.assertEqual([s["doors"][0][0] for s in states], ["idle", "unload", "unload", "idle", "idle", "idle"])
        rejected = copy.deepcopy(data)
        rejected["orders"][0]["boxes"][0][2] = 431
        rejected["pallets"] = []
        self.assertEqual(project(ref.simulate(rejected), [10])[0]["counts"][11], 1)
        states = project(ref.simulate(dict(data, robots=2, stops=[[1, 1, 5]])), [1, 5, 6])
        self.assertEqual([s["robots"][0][3] for s in states], [1, 1, 0])

    def test_mutations(self):
        # Change the actual interval, FIFO, pass and request logic in isolated module copies.
        times = [9, 27, 49, 50, 63, 92, 215, 293, 305, 384, 425, 426, 910, 941]
        source = pkg.read_member("tools/reference_scene.py").decode()
        good = project(self.history, times)
        for old, bad, field in [
                ("start <= scene", "start < scene", "doors"),
                ('< finish:', '<= finish:', "racks"),
                ("int(finish)-duration,", "int(finish)-duration-1,", "racks"),
                ("[name, *line]", "[name, *reversed(line)]", "belts"),
                ('"pass", arm+', '"retrieve", arm+', "racks"),
                ("at <= t and (end", "at < t and (end", "pending"),
                ("t < end)]", "t <= end)]", "pending"),
                ("index = 4\n        elif address", "index = 6\n        elif address", "counts")]:
            with self.subTest(change=bad):
                self.assertEqual(source.count(old), 1)
                child = dict(__name__="mutated", __file__=scene.__file__)
                exec(compile(source.replace(old, bad), "<mutation>", "exec"), child)
                with patch.object(scene, "reconstruct", child["reconstruct"]):
                    result = project(self.history, times)
                self.assertTrue(any(a[field] != b[field] for a, b in zip(good, result, strict=True)))

    def test_camera_timing(self):
        data = clip.controls()
        clip.rack.compare(data, json.loads(clip.FIX.read_bytes()))
        self.assertAlmostEqual(data["seconds"], 59.62409096577, places=7)
        self.assertEqual((data["frames"], data["fps"], data["speed"]), (1790, 30, 2))
        self.assertEqual(len(data["points"]), 150)
        for a, b in zip(data["points"], data["points"][1:]):
            self.assertLess(a[0], b[0])
            self.assertLessEqual(abs(a[5]), 180)

    def test_scope(self):
        files = {"src/+rap/"+n+".m" for n in ("warehouseScene", "sceneLayout", "drawWarehouse",
                 "drawIslands", "sceneLine", "auditIslandScene", "checkSceneSamples", "drawRack",
                 "rackClip", "rackFrame")}
        files |= {"tests/islandSceneTest.m"}
        files |= {"tests/fixtures/"+n+".json" for n in ("island_film", "island_scenes_1", "island_scenes_2", "rack_clip")}
        tools = {"tools/film_islands.m", "tools/film_rack.m", "tools/check_film.m", "tools/compare_islands.m"}
        self.assertTrue(tools <= set(pkg.MODEL_TOOLS))
        self.assertTrue(files | tools | {"tools/verify_island_scene.py", "tools/make_film_case.py",
                                         "tools/reference_rack_film.py", "docs/decisions.md"} <= set(pkg.FILES))
        for key, entry in pkg.load_manifest()["stages"].items():
            self.assertTrue(tools.isdisjoint(entry["files"]))
            if key == "S1":
                self.assertTrue(files <= set(entry["files"]))
            elif key in ("S2", "S4", "S5", "S6", "S7", "S8"):
                self.assertTrue(files.isdisjoint(entry["files"]))
        replay = pkg.read_member("src/+rap/auditIslandScene.m").decode()
        self.assertNotRegex(replay, "warehouseScene|applyWarehouse|runWarehouse|decideWarehouse|drawWarehouse")
        self.assertIn(b"rap.rackPath(", pkg.read_member("src/+rap/rackClip.m"))
        for file in ("tools/film_islands.m", "tools/film_rack.m"):
            self.assertIn(b"check_film(", pkg.read_member(file))
        self.assertIn(b"VideoReader(", pkg.read_member("tools/check_film.m"))
