"""Source-only capacity checks with independent mutations of the recorded stock trial."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

import capacity_audit as audit
import capacity_report as report
import package_t1 as pkg
import reference_capacity as ref


class CapacityChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.real = json.loads(ref.FIXTURE.with_name("capacity_trace.json").read_bytes())
        cls.source = ref.synthetic(2)
        cls.oracle = ref.run("synthetic",2,cls.source)

    def check(self,observed,expected=None):
        return audit.check("synthetic",2,self.source,observed,expected or self.oracle)

    def test_receipt(self):
        key,values,_ = self.check(deepcopy(self.real))
        self.assertEqual(key,(1,3,5,30))
        self.assertEqual(values,[5400,5400,3842,0,328,386,723,18,540,120,18,116,5,0,9])
        self.assertEqual(values,ref.summary(self.oracle))
        self.assertEqual(ref.FIXTURE.read_bytes(),ref.example())

    def test_design_coverage(self):
        expected = set()
        for i in range(1,1501):
            item = ref.design("tuning",i)
            v,sec = audit.controls("tuning",i,item)
            expected.add((v[0],v[3],v[5],sec))
        self.assertEqual(len(expected),1500)
        self.assertEqual(expected,set(report.PANEL))
        for group,index in (("tuning",0),("tuning",1501),("tuning",True),("synthetic",1001),("other",1)):
            with self.subTest(group=group,index=index),self.assertRaisesRegex(ValueError,"Case identity"):
                ref.design(group,index)

    def test_lock(self):
        out = pkg.ROOT/"out"
        self.assertEqual(out.resolve(),out)
        out.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=out,prefix="capacity-test-") as run:
            path = Path(run)/"pilot_tuning.json"
            path.write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError,"Tuning digest"):
                ref.tuning(path)
            with self.assertRaisesRegex(ValueError,"Trial file"):
                report.roster([path.parent],1)
        with self.assertRaisesRegex(ValueError,"Local output path"):
            ref.local_path(pkg.ROOT/"tools"/"file.json")

    def test_design_changes(self):
        for name in ("rackS","index","group","label"):
            item = deepcopy(self.real)
            item["spec"][name] = 42
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,"Pilot identity|Pilot controls"):
                self.check(item)
        for k in range(10):
            item = deepcopy(self.real)
            item["spec"]["control"][k] += 1
            with self.subTest(k=k),self.assertRaisesRegex(ValueError,"Pilot controls"):
                self.check(item)

    def test_stamp_or_reference(self):
        item = deepcopy(self.real)
        item["caseSha"] = "0"*64
        with self.assertRaisesRegex(ValueError,"Trial digest"):
            self.check(item)
        item = deepcopy(self.real)
        item["trace"]["inputSha"] = "0"*64
        with self.assertRaisesRegex(ValueError,"Pilot input digest"):
            self.check(item)
        for name in ("events","jobs","decks","tracks","arrivals"):
            want = deepcopy(self.oracle)
            want["trace"][name].pop()
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,"Different reference "+name):
                self.check(deepcopy(self.real),want)

    def test_vehicle_limit(self):
        for new,why in (("F1-6","Feed prefix"),("F1-0","Feed prefix")):
            x = deepcopy(self.real)
            jobs = x["trace"]["jobs"]
            jobs[-1] = jobs[-1].rsplit("|",1)[0]+"|"+new
            with self.assertRaisesRegex(ValueError,why):
                self.check(x)
        x = deepcopy(self.real)
        x["trace"]["jobs"][0] = x["trace"]["jobs"][0].replace("|1|","|4|",1)
        with self.assertRaisesRegex(ValueError,"Duplicate robot assignment"):
            self.check(x)

    def test_rack_service(self):
        x = deepcopy(self.real)
        d = x["trace"]
        d["events"] = [s.replace("|81|Shelve|K1|","|80|Shelve|K1|") for s in d["events"]]
        with self.assertRaisesRegex(ValueError,"Rack custody clock"):
            self.check(x)
        for key in ("busyS","passed","shelved","retrieved"):
            x = deepcopy(self.real)
            x["trace"]["report"]["rackArms"][0][key] += 1
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,"Rack accounting"):
                self.check(x)

    def test_timing_and_metrics(self):
        for k in range(len(ref.FIELDS)):
            x = deepcopy(self.real)
            x["metrics"][k] += 1
            with self.subTest(field=ref.FIELDS[k]),self.assertRaisesRegex(ValueError,"Pilot metrics"):
                self.check(x)
        for key in ("shippedS","closedS"):
            x = deepcopy(self.real)
            x["trace"]["report"]["orders"][0][key] = 9000
            with self.assertRaisesRegex(ValueError,"Departure record|Warehouse time"):
                self.check(x)
        d = deepcopy(self.real)
        d["trace"]["states"][0] = "Stored"
        with self.assertRaisesRegex(ValueError,"Lost, duplicated"):
            self.check(d)

    def test_paired_sign_and_missing(self):
        samples = {k:[2000-2*k[1]+3*k[2]+k[3]]*len(ref.FIELDS) for k in report.PANEL}
        effects = report.contrasts(samples)
        self.assertEqual([effects[k]["pairs"] for k in effects],[300,300,250])
        self.assertEqual([effects[k]["end"] for k in effects],[8,-12,30])
        data,chart = report.artifacts(samples)
        self.assertEqual(len(data.splitlines()),151)
        self.assertEqual(ElementTree.fromstring(chart).attrib["viewBox"],"0 0 1800 1230")
        self.assertIn(b"pilot",chart)
        samples[1,7,6,30] = None
        self.assertEqual(report.contrasts(samples),dict(fleet=None,feeds=None,rack=None))
        self.assertIsNone(report.aggregates(samples)[7,6,30][1])
        self.assertIn(b"NA",report.artifacts(samples)[0])
        del samples[1,7,6,30]
        with self.assertRaisesRegex(ValueError,"Full design required"):
            report.aggregates(samples)

    def test_defaults_and_changed_rack(self):
        v = ref.design("synthetic",2)["control"]
        prior = ref.ref.simulate(self.source,v)
        self.assertNotEqual(prior["events"],self.oracle["trace"]["events"])
        self.assertEqual(sum(q["busyS"] for q in prior["report"]["rackArms"]),18*42)
        self.assertEqual(ref.ref.grid.RACK,42)
        data = ref.ref.build_input(self.source,v)[0]
        for t in (True,0,31,60.0,61):
            with self.assertRaisesRegex(ValueError,"WarehouseInput"):
                ref.ref.grid.simulate(dict(data,pilotRackS=t))

    def test_membership_and_history(self):
        files = {"src/+rap/capacityDesign.m","src/+rap/capacityTrial.m","tests/capacityTest.m",
                 "tests/fixtures/capacity.json","tests/fixtures/capacity_trace.json"}
        self.assertTrue(files | {"tools/compare_capacity.m","tools/capacity_report.py",
             "tools/capacity_plot.py","tools/capacity_audit.py","tools/reference_capacity.py",
             "tools/verify_capacity.py","docs/capacity_pilot.md"} <= set(pkg.FILES))
        for k,item in pkg.load_manifest()["stages"].items():
            self.assertEqual(files.intersection(item["files"]),files if k=="S1" else set())
            self.assertNotIn("tools/compare_capacity.m",item["files"])
        text = pkg.read_member("tools/capacity_audit.py").decode()
        for name in ("simulate(",".run(","choose_decks(","runWarehouse","planRoute"):
            self.assertNotIn(name,text)
