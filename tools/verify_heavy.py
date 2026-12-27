"""Heavy load boundaries, independent fixtures and negative tests."""
import json
import unittest

import package_t1 as pkg
import reference_heavy as ref
import heavy_report as output
import run_local as local


class HeavyChecks(unittest.TestCase):
    def test_registrations(self):
        spec = pkg.load_manifest()["stages"]
        self.assertEqual(pkg.dependency_errors("S9", spec["S9"]), [])
        source = {"src/+rap/"+name+".m" for name in
                  ("heavyMap", "heavyFill", "bigArm", "bigArmLoad", "topDownArm", "auditTopDown", "flowRun")}
        self.assertTrue(source <= set(spec["S9"]["files"]))
        for name in ("S2", "S4", "S5", "S6", "S7", "S8"):
            self.assertTrue(source.isdisjoint(spec[name]["files"]))
        self.assertTrue({"tools/check_gate3_heavy.m", "tools/compare_heavy.m"} <= set(pkg.MODEL_TOOLS))
        self.assertTrue({"docs/heavy_zone.md", "docs/review_v41.md", "tests/heavyTest.m", "tests/fixtures/heavy.json",
                         "tools/heavy_report.py", "tools/reference_heavy.py", "tools/verify_heavy.py"} <= set(pkg.FILES))
        self.assertEqual(local.file_digest(ref.FIXTURE), "830d78b57d85c69d0312b17c972e533e77b0a862a8ad3b8614764f27f50d82d9")
        self.assertNotRegex(pkg.read_member("src/+rap/auditTopDown.m").decode(),
                            r"rap\.(topDownArm|blockers|openSpots|heavyFill|heavyMap|bigArmLoad)")
        self.assertIn("rap.forceBalance(", pkg.read_member("src/+rap/auditTopDown.m").decode())
        self.assertNotRegex(pkg.read_member("src/+rap/auditIslands.m").decode(),
                            r"rap\.(topDownArm|heavyFill|bookArm|beginTake|bigArmLoad|bigArm)\(")
        self.assertEqual(len(output.base()), 20)

    def test_load(self):
        self.assertAlmostEqual(ref.margins((300, 200, 150, 22))[0], 17.5)
        self.assertAlmostEqual(ref.margins((300, 200, 150, 22))[1], 53.455)
        w = (195.7/9.81-2.4)/0.55
        self.assertEqual(ref.classify((300, 200, 150, w)), ("", True))
        self.assertEqual(ref.classify((200, 300, 150, w+.0001)), ("bigArm", False))
        self.assertEqual(ref.classify((200, 300, 150, 3)), ("", False))
        self.assertEqual(ref.classify((200, 300, 150, 40)), ("bigArm", False))
        self.assertEqual(ref.classify((200, 300, 150, 251)), ("weight", False))
        self.assertEqual(ref.classify((200, 671, 150, 251)), ("size", False))
        self.assertEqual(ref.classify((200, 671, 0, 251)), ("invalid", False))

    def test_priority_and_fallback(self):
        self.assertEqual(ref.fixture(), ref.FIXTURE.read_bytes())
        q = ["H", "B", "C"]
        admissions = []
        for lane in ref.sim.STATIONS:
            p = ref.boarding(q, lane, lambda x: x == "H")
            admissions.append(p)
            q.remove(p)
        self.assertEqual(admissions, ["B", "C", "H"])
        self.assertEqual(ref.boarding(["B", "H", "C"], ref.ARM, lambda x: x == "H"), "H")
        self.assertEqual(ref.boarding(["B", "C"], ref.ARM, lambda x: False), "B")
        self.assertIsNone(ref.boarding(["H"], 1, lambda x: True))
        cases = json.loads(ref.FIXTURE.read_bytes())["cases"]
        self.assertEqual(cases[1]["reference"]["report"]["heavyZone"]["ordinaryS"], 70)
        extraction = cases[2]["reference"]["calls"][0]
        self.assertEqual((extraction["station"], extraction["palletId"]), (3, "O05-P01"))
        self.assertTrue(all(not s.get("legs") for s in extraction["steps"]))

    def test_column(self):
        layout = [[i+1, 0, 0, 150*i, 0] for i in range(5)]
        ok, clock, extracted, decks, trace, final = ref.top_down([(300, 200, 150, 22)]*5, layout, [1])
        self.assertTrue(ok)
        self.assertEqual((clock, extracted, final), (162, [(1, 90)], []))
        self.assertEqual([v["item"] for v in trace], [5, 4, 3, 2, 1, 2, 3, 4, 5])
        self.assertEqual(decks, [[[2, 0, 0, 0, 0], [3, 0, 200, 0, 0],
                                  [4, 300, 0, 0, 0], [5, 0, 400, 0, 0]]])
        with self.assertRaises(ValueError):
            ref.top_down([(300, 200, 150, 22)]*5, layout, [1, 1])

    def test_spare(self):
        layout = [[1, 0, 0, 0, 0], [2, 300, 0, 0, 0], [3, 0, 0, 150, 0]]
        for x,y in [(600, 0), (0, 400), (600, 400)]:
            for z in (0, 400, 800):
                layout.append([len(layout)+1, x, y, z, 0])
        ok, clock, taken, decks, moves, _ = ref.top_down([(300, 400, 150, 3)]*2+[(600, 400, 400, 3)]*10,
                                                        layout, [1])
        self.assertTrue(ok)
        self.assertEqual((clock, taken, len(decks[0]), decks[1]), (84, [(1, 36)], 10, [[3, 0, 0, 0, 0]]))
        self.assertEqual([m["pallet"] for m in moves], [1, 1, 2])

    def test_selection(self):
        tiny = {i: [(300, 200, 150, 21 if i in (3, 6) else 2)] for i in range(1, 9)}
        self.assertEqual(list(output.near(tiny)), [(3, [1, 2, 3, 4, 5]), (6, [4, 5, 6, 7, 8])])
        data = output.base()
        self.assertEqual(sum(len(output.fixed(r)) for r in data), 38)
        self.assertEqual([len(ref.random_case(i)["reference"]["report"]["heavyZone"]["boxes"])
                          for i in range(1, 7)], list(range(6)))
