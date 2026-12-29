"""Offline orbit-film controls. The movie and rendering engine are unnecessary here."""
from copy import deepcopy
import json
import unittest

import orbit_report as report
import package_t1 as pkg
import reference_orbit as ref


class OrbitChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.good = json.loads(ref.FIXTURE.with_name("orbit_frame.json").read_bytes())

    def test_ledger_and_rig(self):
        self.assertEqual(ref.FIXTURE.read_bytes(),ref.example())
        peak,n = report.frame(250,self.good)
        self.assertLess(peak,1e-6)
        self.assertEqual(n,7)

    def test_analytic_clock(self):
        angles = [ref.clock(j)[1] for j in range(1080)]
        self.assertEqual(set(angles[:151]),{-65})
        self.assertEqual(set(angles[990:]),{295})
        self.assertEqual(angles[570],115)
        self.assertTrue(all(b>a for a,b in zip(angles[150:990],angles[151:991])))
        for j in (True,-1,1080,0.5):
            with self.assertRaisesRegex(ValueError,"Frame range"):
                ref.clock(j)

    def test_changing_ownership(self):
        for field,why in (("counts","Ledger count"),("riding","Carried identity"),("pending","Recall visibility")):
            f = deepcopy(self.good)
            f[field] = [100]
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,why):
                report.frame(250,f)
        f = deepcopy(self.good)
        f["boxes"][0] = [None]*4
        with self.assertRaisesRegex(ValueError,"Visible carton identities"):
            report.frame(250,f)

    def test_timing_and_actor(self):
        for name in self.good["clock"]:
            f = deepcopy(self.good)
            f["clock"][name] = 1001
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,"Clock or camera"):
                report.frame(250,f)
        for k in range(4):
            f = deepcopy(self.good)
            f["fleet"][2][k] += 1
            with self.assertRaisesRegex(ValueError,"Fleet position or state"):
                report.frame(250,f)
        for arm,reason in [(1,"Rack ownership"),(8,"Vertical transfer time")]:
            f = deepcopy(self.good)
            f["active"][arm][1] = 0
            with self.assertRaisesRegex(ValueError,reason):
                report.frame(250,f)

    def test_grip_and_wrist(self):
        for arm,error in ((1,"Side grip"),(8,"Vertical grip")):
            f = deepcopy(self.good)
            f["boxes"][f["active"][arm][0]-1][0] += 1
            with self.assertRaisesRegex(ValueError,error):
                report.frame(250,f)
        for arm,k,v,error in ((1,0,0.01,"Side joint"),(8,4,1,"Vertical orientation"),(0,3,1000,"Joint range")):
            f = deepcopy(self.good)
            f["q"][arm][k] += v
            with self.assertRaisesRegex(ValueError,error):
                report.frame(250,f)

    def test_boxes(self):
        start = [0,0,0,0]
        for dist,angle,hits in [(280,0,0),(279,0,1),(236,90,0),(234,90,1),(290,45,1),(305,45,1),(306,45,1),(307,45,0)]:
            self.assertEqual(len(report.overlaps([start,[dist,0,0,angle]])),hits)
        self.assertFalse(report.overlaps([start,[0,0,180,0]]))
        f = deepcopy(self.good)
        f["boxes"][0] = f["boxes"][1]
        with self.assertRaisesRegex(ValueError,"Carton overlap"):
            report.frame(250,f)

    def test_projection(self):
        rows = [[220,146,1699,967,*ref.clock(i)[1:]] for i in range(1080)]
        self.assertEqual(report.camera_rows(rows),[220,146,1699,967])
        with self.assertRaisesRegex(ValueError,"Actual camera roster"):
            report.camera_rows(rows[1:])
        for k,v in enumerate((-1,108,1920,979,0,-5)):
            broken = deepcopy(rows)
            broken[0][k] = v
            with self.assertRaisesRegex(ValueError,"Cropping or overlay|Actual view"):
                report.camera_rows(broken)

    def test_membership(self):
        methods = {"src/+rap/"+f+".m" for f in ("orbitClock","orbitPlan","orbitFleet","orbitFrame","drawOrbit")}
        samples = {"tests/orbitTest.m","tests/fixtures/orbit.json","tests/fixtures/orbit_frame.json"}
        extras = {"tools/film_orbit.m","tools/compare_orbit.m"}
        self.assertTrue(methods|samples|extras|{"docs/warehouse_orbit.md","tools/verify_orbit.py",
             "tools/orbit_report.py","tools/reference_orbit.py"}<=set(pkg.FILES))
        self.assertTrue(extras<=set(pkg.MODEL_TOOLS))
        for key,item in pkg.load_manifest()["stages"].items():
            self.assertEqual(set(item["files"])&(methods|samples),methods|samples if key=="S1" else set())
            self.assertFalse(set(item["files"])&extras)
        for name in methods|extras:
            self.assertNotRegex(pkg.read_member(name).decode(),r"(?i)ffmpeg|py[.]|Simulink|system\s*\(|load_system|pilotOrder")
        script = pkg.read_member("tools/film_orbit.m").decode()
        for operation in ("check_film(","VideoReader(","VideoWriter(","auditIslands(","auditTraffic("):
            self.assertIn(operation,script)
