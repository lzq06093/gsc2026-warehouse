"""Battery rule boundaries and independent hand calculations."""
import json
from types import SimpleNamespace
import unittest

import battery_model as model
import battery_report as pilot
import package_t1 as pkg
import reference_battery as ref


class BatteryChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [x["reference"] for x in json.loads(ref.FIXTURE.read_bytes())["cases"]]

    def test_controls(self):
        self.assertEqual(ref.fixture(),ref.FIXTURE.read_bytes())
        a = self.rows[0]
        self.assertEqual(a["jobs"],["Supply|1|O01-001|6|1|3|14|28|38|612|B1|F1-1"])
        self.assertIn("10|576|LowBattery|R1|||||",a["events"])
        self.assertEqual(a["report"]["battery"],
                         dict(last=[37450],minimum=[9306],seconds=[1787],sessions=[2],
                              holds=["612|R1|low"],ready=["2389|R1|ready"],denials=[]))
        self.assertEqual(self.rows[1]["report"]["battery"]["ready"],["2048|R1|ready"])
        self.assertEqual(self.rows[2]["report"]["battery"]["denials"],["28|R1|6|1|3|14"])
        self.assertEqual(self.rows[3]["report"]["battery"]["minimum"],[30])
        self.assertEqual(self.rows[3]["report"]["battery"]["holds"],["50|R1|floor"])
        self.assertEqual(self.rows[15]["report"]["battery"]["denials"],["28|R1|6|1|3|14"])
        self.assertEqual([e.split("|")[2] for e in self.rows[13]["events"] if "|576|" in e],
                         ["Drop","LowBattery"])

    def test_priority(self):
        fleet = SimpleNamespace(paths={1:[],2:[],3:[]},fault=None)
        b = model.Batteries(dict(start=[5550,5300,5300],together=2),fleet)
        b.noticed.update((1,2,3))
        b.update(fleet,{1,2,3})
        self.assertEqual(b.holds,["0|R2|low","0|R3|low"])
        self.assertEqual(self.rows[4]["report"]["battery"]["holds"],["51|R1|low"])
        self.assertEqual(self.rows[5]["report"]["battery"]["holds"],["51|R1|low","68|R3|low"])
        self.assertEqual(self.rows[6]["report"]["battery"]["holds"],
                         ["0|R1|floor","0|R2|floor","0|R3|floor"])

    def test_limits(self):
        fleet = SimpleNamespace(paths={1:[]},fault=None)
        for bad in (None,True,{"start":[]},{"start":[1,1]},{"start":[-1]},{"start":[46801]},
                    {"low":11.2},{"floor":9360},{"high":1},{"together":2},{"other":2}):
            with self.assertRaisesRegex(ValueError,"WarehouseInput"):
                model.Batteries(bad,fleet)
        with self.assertRaisesRegex(ValueError,"BatteryEmpty"):
            model.Batteries(dict(start=[0]),fleet)
        with self.assertRaisesRegex(ValueError,"BatteryEmpty"):
            ref.base.run(1,[ref.base.cart.order(1,"official",[10])],[ref.base.fail("R1",0,150)],
                         power=(1,dict(start=[109],floor=60,low=110,high=330)))

    def test_defaults(self):
        three = ref.base.cart.order(1,"official",[10,20,30])
        plain = ref.base.run(8,[three],[])["reference"]
        run = self.rows[7]
        self.assertEqual({k:v for k,v in run.items() if k!="report"},
                         {k:v for k,v in plain.items() if k!="report"})
        self.assertEqual({k:v for k,v in run["report"].items() if k!="battery"},plain["report"])
        self.assertTrue(self.rows[16]["jobs"][3].endswith("|K3-IN"))
        self.assertTrue(self.rows[20]["jobs"][4].endswith("|F1-3"))

    def test_pilot(self):
        for g in range(1,11):
            self.assertEqual(pilot.charge(g,"full"),[46800]*7)
            self.assertEqual(pilot.charge(g,"half"),[23400]*7)
            self.assertEqual(pilot.charge(g,"thirty"),[14040]*7)
            self.assertEqual(sorted(pilot.charge(g,"mixed")),[4680,7020,9360,14040,23400,37440,46800])

    def test_scope(self):
        self.assertTrue({"docs/review_v53.md","docs/battery.md","tools/battery_model.py","tools/reference_battery.py",
                         "tools/battery_report.py","tools/verify_battery.py","src/+rap/auditBattery.m",
                         "tests/batteryTest.m","tests/fixtures/battery.json"}<=set(pkg.FILES))
        self.assertTrue({"tools/compare_battery.m","tools/check_battery.m"}<=set(pkg.MODEL_TOOLS))
        pilot_source = pkg.read_member("tools/check_battery.m").decode()
        self.assertEqual(pilot_source.count("rap.tuningOrders(50)"),1)
        self.assertNotRegex(pilot_source,r"(?i)gateOrders|loadBedBpp|data[/\\]raw")
        for path in ("auditBattery","batteryProfile"):
            code = pkg.read_member("src/+rap/"+path+".m").decode()
            self.assertNotIn("W.",code)
            self.assertNotRegex(code,r"rap\.(?:batteryQueue|batteryTick|batteryReserve|open|decide|run|apply)")
