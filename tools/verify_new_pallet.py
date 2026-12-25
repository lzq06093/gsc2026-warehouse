"""Release checks and synthetic controls for the second recall evaluation."""
from hashlib import sha256
import json
import unittest

import package_t1 as pkg
import reference_audit as audit
import reference_run as run


def synthetic(index):
    label = audit.CONTROLS[index-1]
    args = list(run.extra_cases())[index-1]
    history, final = [], {}
    result, _ = run.run(*args, trace=history, snapshot=final)
    result.update(name=label, audit=audit.replay(args[0], history, final))
    if json.loads(json.dumps(result)) != json.loads(audit.NEW.read_bytes())[label]:
        raise ValueError(f"Independent control {label} changed.")
    return result, history


class NewPalletChecks(unittest.TestCase):
    def test_first_reports(self):
        for ext, digest in (
            ("md", "57c20c416b7494e4d958102874ea34a9d0c08b97288fd5a6083f270a1ba34a34"),
            ("json", "c53dc0dd1f4838ebc18088cea9a29289941f1dbc94c2fb19e862b786361271ad"),
            ("csv", "9a08225b2707851791fbb4f0a4b8abaf43aa0fab240ed23258a6500e18a11199"),
        ):
            path = pkg.ROOT/"results"/("p2_recall_first."+ext)
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), digest)

    def test_original_moves(self):
        fixed = json.loads(run.FILE.read_bytes())["fixed"]
        # Canonical v24 hash over every movement field of A-G and J.
        moves = [[{k: v for k, v in t.items() if k != "pid"} for t in case["steps"] if t["box"]]
                 for case in fixed[:7]+fixed[9:10]]
        data = json.dumps(moves, sort_keys=True, separators=(",", ":")).encode()
        self.assertEqual(sha256(data).hexdigest(), "8d371a9f8e42a6c5b6528a5185a529a056d17227683d43d3fb29e6b3669e3445")

    def test_synthetic_projection(self):
        data = json.loads(audit.NEW.read_bytes())
        self.assertEqual("".join(data), audit.LABELS)
        for label in "ABCDEFGHIJNR":
            self.assertEqual(json.loads(json.dumps(audit.example(label))), data[label])
        for a, n in zip(data.values(), [636, 2218, 3431, 4404, 4800, 0, 3409, 2010, 1654, 3916,
                                        22031, 29069, 25743, 8108, 28348, 33026, 3182], strict=True):
            self.assertEqual(a["audit"]["poses"], n)
            self.assertEqual([a["audit"][k] for k in ("collisions", "unstable", "mismatches")], [0]*3)
        self.assertEqual(data["R"]["steps"][-2]["rise"], 890)
        self.assertEqual(data["H"]["onNew"], 1)
        self.assertEqual(data["I"]["status"], "access")
        self.assertTrue(pkg.read_member("src/+rap/probeS7.m").decode().endswith(audit.control_source(data)))

    def test_stage_isolation(self):
        stages = pkg.load_manifest()["stages"]
        for key in ("S1", "S7"):
            self.assertTrue({"src/+rap/homeMove.m", "src/+rap/routeLeg.m"} <= set(stages[key]["files"]))
        self.assertIn("tests/fixtures/new_pallet_expected.json", stages["S1"]["files"])
        self.assertIn("tests/newPalletTest.m", stages["S1"]["files"])
        self.assertIn("tools/verify_new_pallet.py", pkg.FILES)
        self.assertEqual(pkg.read_member("src/+rap/planMove.m").count(b"rap.routeLeg("), 2)
        for key, version in zip(("S2", "S4", "S5", "S6"), ("c9c8fe0401de9e053", "c5e9d1b5c89c3b5f4",
                                                          "ce242df384a857d65", "c16c8e1c655ad2e38"), strict=True):
            self.assertEqual(stages[key]["computeVersion"], version)

    def test_actor_literal_only(self):
        from verify_recall import boundary_code
        name = "tests/newPalletTest.m"
        self.assertNotIn("system", boundary_code(name, 'actor = "system";'))
        with self.assertRaises(AssertionError):
            boundary_code(name, 'system("invalid")')

    def test_handoff_and_limit(self):
        sample = run.Recall(*list(run.cases())[7])
        self.assertEqual(sample.step()["kind"], "Buffer")
        self.assertEqual(sample.step()["kind"], "Extract")
        self.assertEqual(sample.step()["kind"], "Home")
        self.assertTrue(sample.fill)
        sample.decks.update({2: {}, 3: {}})
        self.assertEqual(sample.step()["reason"], "arrange")
        self.assertEqual(sample.finish, "arrange")
        plan, _ = run.motion.home(run.motion.posture((300, 200, 400), 0), [(0, 0, 0, 600, 400, 200)])
        self.assertIsNone(plan)
