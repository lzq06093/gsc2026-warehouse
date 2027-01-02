"""Synthetic checks for S7. Never read a gate order or run a real stage here."""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import unittest
from unittest.mock import patch

import freeze_p1
import fixture_check
import package_t1 as pkg
import recall_report as report
import reference_audit as audit
import reference_methods as methods
import reference_run as replay
import run_local as local
import windows_job


def fixture(automatic=7):
    spec = pkg.load_manifest()
    common = dict(stage="S7", codeVersion=pkg.RELEASE, computeVersion=spec["stages"]["S7"]["computeVersion"],
                  frameworkVersion=spec["framework"]["version"], matlabVersion="fixture", platform="SYNTHETIC")
    summary = dict(common, status="COMPLETE", selectionMode="explicit", previousStagesComplete=False,
                   reviewRequired=True, startedJST="fixture", attempted=27, reused=0, remaining=0,
                   priorSeconds=0, logWarnings="", probes=[], secondsBeforeExport=3,
                   resultZip=f"results_{pkg.RELEASE}_S7_SYNTHETIC_20261224_123400_000_JST.zip")
    history = []
    refs = []

    def append(name, d):
        summary["probes"].append(dict(common, name=name, status="passed", diagnostic="", seconds=1,
                                      checkedJST="fixture", attemptId=name, interruptions=0, halted=False, details=d))

    for i in range(1, 21):
        tier = report.TIERS[(i-1) % 3]
        done = (tier != "lower" or i//3 < automatic)
        meta = dict(index=i, tier=tier, orderIndex=i*10-5, skipped=0, palletNumber=1, boxNumber=1, configId="B0",
                    pallets=1, boxesOnPallet=3, blockers=int(tier != "upper"))
        blank = dict(kind="Close" if done else "Handover", boxNumber=0, rotationDeg=[],
                     fromMm=[], toMm=[], route=[], yawDeg=[], legs=[])
        steps = [blank]
        if done:
            steps.insert(0, dict(kind="Extract", boxNumber=1, fromMm=[0, 0, 0, 600, 400, 200],
                                 toMm=[1200, -650, 0, 600, 400, 200], rotationDeg=0, route=[0, 1],
                                 yawDeg=[90, -90], legs=[dict(qDeg=[[0]*6]*2)]*6))
        ref = dict(scenario=meta, onNew=0, outcome="done" if done else "heavy", finalDeg=[0]*6,
                   layout=[[1, 1, 1, 0, 0, 0, 0]], steps=steps,
                   counts={k: sum(t["kind"] == k for t in steps) for k in report.KINDS})
        refs.append(deepcopy(ref))
        gaps = [100, 120, 220, -30, 0] if done else [None]*5
        observation = dict(poses=467 if done else 0, collisions=0, unstable=0, mismatches=0,
                           **dict(zip(report.GAPS, gaps, strict=True)))
        row = dict(ref, issues=[], audit=observation, recallSeconds=0.03, auditSeconds=0.05)
        if not done:
            row["steps"] = blank
        history.append(row)
    if automatic == 7:
        for i in range(1, 7):
            append(f"x{i:02d}", deepcopy(history[i-1]))
    else:
        summary["probes"] = fixture(7)[0]["probes"][:6]
    for i, row in enumerate(history, 1):
        append(f"r{i:02d}", row)
    append("gate", report.verdict(history))
    return summary, refs


def control_stub(i):
    summary, refs = fixture()
    return refs[i-1], summary["probes"][i-1]["details"]["audit"]


def stub(items, i, table, labels):
    return items[i-1]


class Gate2Checks(unittest.TestCase):
    def test_gate2_requires_every_lower_close(self):
        for n in (7, 6, 5):
            summary, _ = fixture(n)
            gate = summary["probes"][-1]["details"]
            self.assertEqual(gate["done"], [n, 7, 6])
            self.assertEqual(gate["conditions"], [True, True, True, n == 7])
            self.assertIs(gate["qualified"], n == 7)
        rows = [p["details"] for p in fixture(7)[0]["probes"][6:-1]]
        rows[1]["outcome"] = "arrange"
        self.assertTrue(report.verdict(rows)["qualified"])
        rows[3]["outcome"] = "arrange"
        actual = report.verdict(rows)
        self.assertEqual(actual["done"], [6, 6, 6])
        self.assertEqual(actual["conditions"], [True, True, True, False])
        self.assertFalse(actual["qualified"])

    def test_gate2_release(self):
        stages = pkg.load_manifest()["stages"]
        self.assertEqual(list(stages), ["S1", "S2", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "S11", "S12", "S13", "S14", "S15", "S16", "S17", "S18", "S19"])
        self.assertEqual(pkg.dependency_errors("S7", stages["S7"]), [])
        files = set(stages["S7"]["files"])
        required = {f"src/+rap/{key}.m" for key in ("stageS7", "probeS7", "gateOrders", "pickPlan", "runConfig",
                    "recallScenario", "recallVerdict", "auditRecall", "armClearance", "forceBalance", "runRecall")}
        self.assertTrue(required | {pkg.FROZEN} <= files)
        self.assertFalse(files & set(pkg.FRAMEWORK_FILES))
        self.assertTrue({"docs/recall_gate.md", "tools/reference_audit.py", "tools/recall_report.py",
                         "tools/verify_gate2.py", "tools/verify_dependencies.py", "tools/film_recall.m"} <= set(pkg.FILES))
        self.assertFalse(any(f.startswith("results/") for f in pkg.FILES))
        self.assertIn("tests/recallGateTest.m", stages["S1"]["files"])
        self.assertEqual(sha256(pkg.read_member("tests/fixtures/move_expected.json")).hexdigest(),
                         "b1afeb6351164d3e6a84e094551afbbc96ad025c2a2b359870d4c393091de182")
        self.assertEqual(sha256(pkg.read_member("tests/fixtures/run_expected.json")).hexdigest(),
                         "f933a39fdda3f55fd5e8375f961cee75590b458ff9523f189d142c2ec3f3fe64")
        src = pkg.read_member("src/+rap/auditRecall.m").decode()
        self.assertNotRegex(src, r"\b(planMove|jointLeg|lineLeg|poseGap|graspCheck|openSpots|"
                                 r"cellBoxes|supportPolygon|safetyGate)\b")
        for item in ("armClearance", "armShapes", "forceBalance", "armPosture"):
            self.assertIn("rap."+item+"(", src)
        self.assertNotIn("reference_audit", pkg.read_member("tools/recall_report.py").decode())
        for path in files:
            self.assertFalse(path.startswith("tests/"))

    def test_audit_values(self):
        content = pkg.read_member("tests/fixtures/audit_expected.json")
        fixture_check.check(audit.FILE.name, content, audit.expected_bytes())
        values = json.loads(content)
        plan = values["boundary"]
        self.assertEqual(plan["route"], [0, 1])
        self.assertEqual(plan["flangeZMm"], [700, 500])
        self.assertAlmostEqual(plan["heldMm"], 20, delta=1e-6)
        self.assertAlmostEqual(plan["linkMm"], 111.3, delta=1e-6)
        self.assertTrue(report.same(plan["endDeg"], [25.121285, -184.199038, -95.216369,
                                                      9.415407, 90, 25.121285], 1e-5))
        for name, target in zip("ADEGI", ((636, 111.3, 137.758481, 328.314963, -50),
                              (4404, 111.3, 137.758385, 233.412704, -24.124766),
                              (4800, 111.3, 137.758434, 270.489605, -30.439570),
                              (3409, 111.3, 137.758384, 295.036694, -38.168252),
                              (1654, 68.713272, 137.758384, 424.963497, -25.859944)), strict=True):
            current = values[name]
            self.assertEqual([current[k] for k in report.COUNTS], [0, 0, 0])
            self.assertEqual(current["poses"], target[0])
            self.assertLess(abs(current["verticalMm"]), 1e-6)
            self.assertTrue(report.same([current[k] for k in report.GAPS[:4]], target[1:], 1e-5))
        obstacle = values["obstacle"]
        self.assertEqual(obstacle["collisions"], 1)
        self.assertAlmostEqual(obstacle["linkMm"], -28.250073, delta=1e-5)
        self.assertAlmostEqual(obstacle["carryMm"], 150, delta=1e-5)

    def test_gate2_rebuild_packing(self):
        for case in methods.order_cases()[:6]:
            boxes = case["boxes"]
            rows = [(i, *b[:3], i in case["high"]) for i, b in enumerate(boxes, 1)]
            risks = [0.2 if flag else 0.01 for *_, flag in rows]
            for link in case["links"]:
                name = link["configId"]
                if name not in report.SETTINGS:
                    continue
                shift, penalty = report.SETTINGS[name]
                decks, amount = report.pack(boxes, risks, methods.loading(rows, shift), penalty)
                ref = case["plans"][link["planIndex"]-1]
                positions = [[i, p, j, *b[:3], angle] for p, deck in enumerate(decks, 1)
                             for j, (i, b, angle) in enumerate(deck, 1)]
                self.assertEqual(positions, ref["positions"])
                self.assertAlmostEqual(amount, ref["erc"], delta=1e-9)

    def test_gate2_baseline_and_rotation(self):
        row = [(2, 1)]*17
        self.assertEqual(report.chosen(row), (0, 0))
        row[1], row[13] = (3, 0.5), (3, 0.1)
        self.assertEqual(report.chosen(row), (1, 13))
        row[1] = (4, 0.05)
        self.assertEqual(report.chosen(row), (0, 0))
        sample = [(0, 0, 0, 600, 400, 200, 8, 90)]
        model = replay.Recall(sample, [1])
        self.assertEqual(model.size[1], (400, 600, 200))
        action = model.step()
        self.assertEqual((action["kind"], action["rotation"]), ("Extract", 90))
        self.assertEqual(action["dest"][3:], (600, 400, 200))

    def test_gate2_tiers(self):
        labels = local.gate_catalog()[0]
        single = {"1": {"length/mm": 800, "width/mm": 800, "height/mm": 150, "weight/kg": 5}}
        stack = {str(i): single["1"] for i in range(1, 4)}
        source = [stack]*200
        source[4] = single
        table = [None]*200
        for k in (5, 6, 15, 25):
            table[k-1] = report.compute(source[k-1], k, labels)[2]
        for i, k in enumerate((6, 15, 25), 1):
            meta = report.scene(source, i, table, labels)[0]
            self.assertEqual((meta["orderIndex"], meta["blockers"]), (k, 3-i))
        table[5][0] = (99, 2)
        with self.assertRaisesRegex(ValueError, "archived"):
            report.scene(source, 1, table, labels)

    @patch.object(report, "archived_runs", return_value=(None, None))
    @patch.object(report, "projected", stub)
    @patch.object(report, "control", control_stub)
    def test_gate2_reject_invalid_evidence(self, _):
        base, refs = fixture()
        expected = {"orders": refs+[None]*180}

        def judge(s):
            return local.judge_s7(s, pkg.RELEASE, expected)

        self.assertTrue(judge(base)["gate"]["qualified"])
        for change in (lambda s: s["probes"].pop(3),
                       lambda s: s["probes"][0]["details"]["audit"].update(poses=1),
                       lambda s: s["probes"][4]["details"].update(onNew=2),
                       lambda s: s["probes"][6]["details"].update(onNew=1),
                       lambda s: s.update(codeVersion="wrong"),
                       lambda s: s.update(computeVersion="wrong"),
                       lambda s: s["probes"][9].update(matlabVersion="wrong"),
                       lambda s: s["probes"][6].update(status="failed"),
                       lambda s: s["probes"][-1]["details"].update(qualified=False),
                       lambda s: s["probes"][7]["details"]["scenario"].update(configId="changed"),
                       lambda s: s["probes"][7]["details"]["layout"][0].__setitem__(2, 42),
                       lambda s: s["probes"][6]["details"]["steps"][0].update(boxNumber=2),
                       lambda s: s["probes"][6]["details"]["steps"][0]["fromMm"].__setitem__(1, 1),
                       lambda s: s["probes"][6]["details"]["steps"][0]["legs"][1]["qDeg"][0].__setitem__(0, 5),
                       lambda s: s["probes"][6]["details"]["finalDeg"].__setitem__(0, 2e-6),
                       lambda s: s["probes"][7]["details"]["audit"].update(linkMm=1)):
            damaged = deepcopy(base)
            change(damaged)
            self.assertFalse(judge(damaged)["local_dev_check"])

    @patch.object(report, "archived_runs", return_value=(None, None))
    @patch.object(report, "projected", stub)
    @patch.object(report, "control", control_stub)
    def test_gate2_unfavorable_and_read_only(self, _):
        from verify_t1 import BatchDouble, scratch
        s, refs = fixture(6)
        expected = {"orders": refs+[None]*180}
        with scratch("gate2") as folder, redirect_stdout(io.StringIO()):
            root = Path(folder).resolve()
            exe = root/"matlab.exe"
            exe.write_bytes(b"synthetic")
            source = root/"data"/"raw"/local.DATA_NAME
            source.parent.mkdir(parents=True)
            source.write_bytes(b"synthetic")
            (root/"results").mkdir()
            (root/"results"/"p1_gate_runs.csv").write_bytes(b"synthetic")
            with patch.object(report, "ROOT", root), patch.object(local, "ROOT", root), \
                    patch.object(freeze_p1, "ROOT", root), patch.object(local, "windows_host", return_value=True), \
                    patch.object(local, "preflight", return_value=expected), \
                    patch.object(local, "DATA_SHA256", local.file_digest(source)), \
                    patch.object(windows_job, "WindowsAPI", return_value=BatchDouble(s)):
                self.assertEqual(local.main(["--exe", str(exe), "--stage", "S7"]), 0)
                bundle = root/"dist"/f"T2_{pkg.RELEASE}_S7_local_results.zip"
                report.reports(bundle, write=True)
                folder = root/"results"
                before = {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in folder.iterdir()}
                result = json.loads((folder/report.JSON).read_bytes())
                self.assertFalse(result["gate"]["qualified"])
                self.assertEqual(result["gate"]["done"], [6, 7, 6])
                text = (folder/report.MD).read_text(encoding="ascii")
                self.assertIn("Gate 2 is not qualified", text)
                self.assertIn("Condition 4 failed", text)
                self.assertIn("6/7 (required 7/7) - fail", text)
                self.assertEqual(result["gate"]["conditions"], [True, True, True, False])
                self.assertFalse({"orderId", "fromMm", "toMm", "layout"} & set(result["runs"][0]))
                report.main(["--compare", str(bundle)])
                self.assertEqual(before, {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in folder.iterdir()})
                with self.assertRaises(ValueError):
                    report.reports(bundle, write=True)
                (folder/report.CSV).write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    report.reports(bundle, compare_only=True)
