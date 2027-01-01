"""Synthetic-only checks for the timing model and evidence reader."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import re
import unittest
from unittest.mock import patch
import io
import tempfile

import cell_report as reports
import fixture_check
import package_t1 as pkg
import reference_cell as ref
import run_local as local


def example(k):
    expected = reports.control(k)
    record = dict(scenario=expected["scenario"], moves=expected["moves"], added=expected["added"],
                  matched=True, report={key: expected[key] for key in reports.FIELDS},
                  jointErrorDeg=0, blocks=dict(top=11, nonvirtual=24, inclusive=50),
                  simSeconds=0., loopSeconds=0., trace=expected["trace"],
                  leg=[a[1] for a in expected["table"]], segments=[[a[0], *a[2:]] for a in expected["table"]])
    return record, expected


class CellChecks(unittest.TestCase):
    @staticmethod
    def earlier_summary():
        manifest = pkg.load_manifest()
        labels = dict(stage="S8", codeVersion="v26", computeVersion=manifest["stages"]["S8"]["computeVersion"],
                      frameworkVersion=manifest["framework"]["version"], matlabVersion="fixture", platform="test")
        probes = [dict(labels, name=job, status="passed", diagnostic="", seconds=1, checkedJST="test",
                       attemptId=job, interruptions=0, halted=False, details={}) for job in reports.JOBS]
        return dict(labels, status="COMPLETE", selectionMode="explicit", previousStagesComplete=False,
                    reviewRequired=True, startedJST="test", attempted=len(probes), reused=0, remaining=0,
                    priorSeconds=0, logWarnings="", probes=probes, secondsBeforeExport=1, resultZip="test.zip")

    def test_current_launcher_rejects_old_release(self):
        with patch.object(reports, "routes") as reader:
            with self.assertRaisesRegex(ValueError, "incompatible S8 evidence"):
                reports.validate(self.earlier_summary(), "v26")
            reader.assert_not_called()

    def test_archived_release_advances_to_route_check(self):
        summary = self.earlier_summary()
        with patch.object(reports, "routes", side_effect=ValueError("synthetic route boundary")) as reader:
            with self.assertRaisesRegex(ValueError, "synthetic route boundary"):
                reports.validate(summary, "v26", release=summary["codeVersion"])
            reader.assert_called_once_with()
            summary["computeVersion"] = "different"
            with self.assertRaisesRegex(ValueError, "incompatible S8 evidence"):
                reports.validate(summary, "v26", release=summary["codeVersion"])
            reader.assert_called_once_with()

    def test_time_parameters(self):
        p = ref.P
        self.assertEqual((p.stepS, p.jointSpeed, p.jointAccel, p.lineSpeed, p.lineAccel),
                         (.002, 60, 80, 250, 1200))
        self.assertEqual(p.speedLimit, (120, 120, 150, 210, 210, 210))
        self.assertEqual((p.gripS, p.releaseS, p.gripLimitS, p.brakeS, p.gain, p.lagS, p.settleDeg, p.settleSpeed),
                         (.25, .4, 1, .75, 25, .01, .02, .1))

    def test_synthetic_timing(self):
        data = ref.FIXTURE.read_bytes()
        fixture_check.check(ref.FIXTURE.name, data, ref.expected_bytes())
        cases = json.loads(data)
        self.assertEqual([a["samples"] for a in cases], [7044, 20027, 41439, 8044, 2516])
        self.assertEqual([a["rows"] for a in cases], [9, 24, 38, 9, 9])
        self.assertEqual([a["settleSamples"] for a in cases], [373, 994, 1611, 373, 82])
        self.assertEqual(cases[-1]["rowEnds"], [1369]+[None]*8)
        self.assertEqual(cases[-1]["outcome"], "grip")
        self.assertEqual(cases[0]["finalDeg"], cases[3]["finalDeg"])
        for c in cases:
            self.assertEqual(len(c["trace"]), 1+c["samples"]//(100 if c["recall"] == "A" else 500))

    def test_trajectory_kinematics(self):
        for xyz in ((1300, -450, 1800), (450, 325, 630), (-150, -700, 1010)):
            q = ref.arm.posture(xyz, 90)
            self.assertLess(ref.dist(ref.tip(q), xyz), 1e-9)
        start = ref.arm.posture(ref.arm.HOME, 0)
        for span, seconds in ((11.25, .75), (45, 1.5), (90, 2.25)):
            row = ref.Segment(1, "home", False, start, (start[0]+span, *start[1:]))
            self.assertAlmostEqual(row.duration, seconds)
            self.assertAlmostEqual(row.at(seconds/2)[0], start[0]+span/2)
        with self.assertRaises(ValueError):
            ref.table([dict(legs=[dict(name="home", kind="joint", qDeg=[start, start])])])

    def test_model_scope(self):
        m = pkg.load_manifest()
        self.assertEqual(m["framework"]["version"], "fb74aeca1d133477c")
        self.assertEqual(m["stages"]["S7"]["computeVersion"], "c1709230b687edfeb")
        s8 = m["stages"]["S8"]
        self.assertEqual(pkg.dependency_errors("S8", s8), [])
        files = set(s8["files"])
        self.assertTrue({"tests/fixtures/new_pallet_expected.json", "tests/fixtures/cell_expected.json",
                         "src/+rap/probeS8.m", "src/+rap/cellControl.m", "src/+rap/cellVacuum.m",
                         "src/+rap/recallScenario.m", "src/+rap/runRecall.m", pkg.FROZEN} <= files)
        self.assertFalse(files & (set(pkg.FRAMEWORK_FILES) | set(pkg.MODEL_TOOLS) | {"src/+rap/auditRecall.m"}))
        self.assertIn("tests/cellTest.m", m["stages"]["S1"]["files"])
        self.assertFalse(any(n.endswith(".slx") or n.startswith("results/") for n in pkg.FILES))
        allowed = {"src/+rap/"+name+".m" for name in ("probeS1", "buildCell", "simCell", "probeS8",
                                                             "buildWarehouseModel", "simWarehouse")}
        allowed.update({"tools/show_cell.m", "tools/ci_display.m"})
        for n in set(pkg.FILES)-allowed:
            if n.endswith(".m"):
                self.assertNotRegex(pkg.read_member(n).decode(),
                                    r"\b(?:sim|load_system|new_system|open_system|close_system|add_block|"
                                    r"get_param|set_param|add_line|save_system)\s*\(|\bSimulink\.\w+")
        build = pkg.read_member("src/+rap/buildCell.m").decode()
        for key in ("MATLABFunctionConfiguration", "FunctionScript", "Joint servo", "Discrete-Time Integrator",
                    "Integration: Forward Euler", "FixedStepDiscrete", "rap.cellControl(", "rap.cellVacuum(",
                    "Stop Simulation", "OpenAtSimulationStart"):
            self.assertIn(key, build)
        self.assertNotRegex(build, r"Stateflow|Simscape|Robotics|simtest")
        self.assertEqual(build.count("functionBlock(name,"), 2)
        self.assertTrue({"tools/show_cell.m", "tools/verify_cell.py", "tools/cell_report.py",
                         "tools/reference_cell.py", "docs/review_v70.md", "docs/cell_model.md"} <= set(pkg.FILES))

    def test_evidence_damage(self):
        d, expected = example(0)
        reports.check(d, expected, "c01")
        for change in (lambda x: x.update(jointErrorDeg=1.1e-9),
                       lambda x: x["report"]["rowEnds"].__setitem__(1, 2141),
                       lambda x: x["report"].update(grips=0),
                       lambda x: x["report"].update(timeS=14.08800001),
                       lambda x: x["report"].update(lateralMm=3),
                       lambda x: x["segments"][1].__setitem__(3, 0),
                       lambda x: x["leg"].__setitem__(0, "rise"),
                       lambda x: x["trace"][0].__setitem__(3, 1),
                       lambda x: x["trace"][2].__setitem__(4, -45),
                       lambda x: x["blocks"].update(top=15),
                       lambda x: x["blocks"].update(nonvirtual=1001)):
            other = deepcopy(d)
            change(other)
            with self.assertRaises(ValueError):
                reports.check(other, expected, "c01")
        with self.assertRaises(ValueError):
            reports.validate({}, pkg.RELEASE)

    def test_limit_boundaries(self):
        data, expected = example(0)
        r = data["report"]
        expected.update(end=r["finalDeg"].copy())
        self.assertTrue(reports.within(dict(r, toolMm=1, lateralMm=.5), expected))
        for fields in (dict(toolMm=1.0001), dict(lateralMm=.5001), dict(speedRatio=1),
                       dict(grips=0), dict(releases=0), dict(outcome="grip"), dict(finalDeg=[0]*6)):
            self.assertFalse(reports.within(dict(r, **fields), expected))

    def test_report_fields(self):
        d, _ = example(0)
        rows = [reports.public(dict(d, scenario=dict(index=i, tier=tier, orderIndex=i*10-5)))
                for i, tier in enumerate(reports.TIERS, 1)]
        rows += [dict(rows[-1], timeS=1)]
        times = reports.aggregate(rows)
        self.assertEqual(times["upper"]["median"], (1+7044*ref.DT)/2)
        data = reports.render(dict(times=times, runs=rows))
        self.assertEqual(set(data), {reports.MD, reports.JSON, reports.CSV})
        self.assertEqual(json.loads(data[reports.JSON])["csvSha256"], sha256(data[reports.CSV]).hexdigest())
        self.assertFalse(set(rows[0]) & {"orderId", "segments", "trace", "dimensionsMm", "rowEnds"})

    def test_session_continuation(self):
        (pkg.ROOT/"out").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=pkg.ROOT/"out") as folder:
            base = Path(folder)
            code = base/"code"
            code.mkdir()
            item = code/"partial.zip"
            item.write_bytes(b"synthetic")
            passed = dict(name="c01", status="passed", details={})
            s = dict(status="CONTINUE", reused=0, remaining=24, probes=[passed]+[None]*24)
            with patch.object(local, "collect_result", side_effect=[(item, s, []), (None, {}, [])]), \
                    patch.object(local, "run_batch", return_value=(0, False)) as runner:
                local.continue_station("S8", [], code, {}, io.BytesIO(), 600, "test", 0, False,
                                       local.time.perf_counter())
                self.assertEqual(runner.call_count, 1)
                self.assertEqual((base/"partial"/item.name).read_bytes(), b"synthetic")
            passed["status"] = "failed"
            with patch.object(local, "collect_result", return_value=(item, s, [])), \
                    patch.object(local, "run_batch") as runner:
                local.continue_station("S8", [], code, {}, io.BytesIO(), 600, "test", 1, False,
                                       local.time.perf_counter())
                runner.assert_not_called()
