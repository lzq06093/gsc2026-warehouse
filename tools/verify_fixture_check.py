"""Deliberate damage to the six portable JSON comparisons."""
import json
import math
import unittest

import fixture_check as fixtures
import package_t1 as pkg


class FixtureChecks(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(fixtures.FILES,{"audit_expected.json","cell_expected.json","rebuild_free.json",
            "repair_pilots.json","run_expected.json","new_pallet_expected.json"})
        self.assertIn("tools/fixture_check.py",pkg.FILES)
        self.assertIn("tools/verify_fixture_check.py",pkg.FILES)
        self.assertTrue({"tests/fixtures/"+name for name in fixtures.FILES}<=set(pkg.FILES))
        with self.assertRaisesRegex(ValueError,"not approved"):
            fixtures.compare("pallet_pilots.json",b"[]",b"[]")

    def test_real_fixture_damage(self):
        # All six saved records have nested numbers. Change exactly one leaf at a time.
        def find(value,kind):
            if isinstance(value,(list,dict)):
                items=value.items() if isinstance(value,dict) else enumerate(value)
                for key,item in items:
                    if type(item) is kind:
                        return value,key
                    result=find(item,kind)
                    if result:
                        return result

        for name in sorted(fixtures.FILES):
            raw=pkg.read_member("tests/fixtures/"+name)
            original=fixtures.compare(name,raw,raw)
            self.assertTrue(original.identical)
            self.assertGreater(original.floats,0)
            self.assertEqual(original.max_abs,0)
            for kind,change,reason in ((float,lambda v:v+1e-6,"absolute difference"),
                    (int,lambda v:v+1,"value"),(int,float,"type"),(float,lambda _:math.nan,"finite")):
                with self.subTest(file=name,reason=reason):
                    obj=json.loads(raw)
                    parent,key=find(obj,kind)
                    parent[key]=change(parent[key])
                    with self.assertRaisesRegex(ValueError,reason):
                        fixtures.compare(name,raw,json.dumps(obj).encode())
            obj=json.loads(raw)
            parent,key=find(obj,float)
            x=parent[key]
            parent[key]=math.nextafter(x,math.inf)
            moved=fixtures.compare(name,raw,json.dumps(obj).encode())
            self.assertFalse(moved.identical)
            self.assertEqual(moved.floats,original.floats)
            self.assertEqual(moved.max_abs,abs(parent[key]-x))

    def test_order_and_types(self):
        name="cell_expected.json"
        sample=dict(id=3,tokens=["box","load",True,None],mm=[0.0,1.5])
        raw=json.dumps(sample).encode()
        for value,reason in ((dict(reversed(list(sample.items()))),"keys"),
                (dict(sample,tokens=["load","box",True,None]),"value"),
                (dict(sample,tokens=["box","load",True]),"length"),
                (dict(sample,extra=False),"keys"),(dict(id=3,mm=sample["mm"]),"keys"),
                (dict(sample,id=3.0),"type"),(dict(sample,tokens=["box","load",1,None]),"type"),
                (dict(sample,tokens=["box","load",False,None]),"value"),
                (dict(sample,tokens=["box","load",True,"null"]),"type"),
                (dict(sample,mm=[0,1.5]),"type"),(list(sample.values()),"type")):
            with self.subTest(value=value),self.assertRaisesRegex(ValueError,reason):
                fixtures.compare(name,raw,json.dumps(value).encode())
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            fixtures.compare(name,b'{"id":3}',b'{"id":4,"id":3}')

    def test_absolute_boundary(self):
        name="audit_expected.json"
        for sign in (-1,1):
            edge=sign*1e-9
            result=fixtures.compare(name,b"0.0",json.dumps(edge).encode())
            self.assertEqual(result,(1,1e-9,False))
            bad=math.nextafter(edge,math.copysign(math.inf,edge))
            with self.assertRaisesRegex(ValueError,"absolute difference"):
                fixtures.compare(name,b"0.0",json.dumps(bad).encode())
        with self.assertRaisesRegex(ValueError,"absolute difference"):
            fixtures.compare(name,b"1000000.0",b"1000000.000001")
        for bad in (b"NaN",b"Infinity",b"-Infinity",b"1e400",b"-1e400"):
            for left,right in ((b"0.0",bad),(bad,b"0.0"),(bad,bad)):
                with self.subTest(left=left,right=right),self.assertRaisesRegex(ValueError,"finite"):
                    fixtures.compare(name,left,right)

    def test_control_l_at_the_replay_boundary(self):
        from unittest.mock import patch
        import verify_new_pallet as pallet
        raw=pallet.audit.NEW.read_bytes()
        expected=json.loads(raw)["L"]

        def exercise(change):
            result=json.loads(raw)["L"]
            audit=result.pop("audit")
            result.pop("name")
            change(audit)
            with patch.object(pallet.run,"run",return_value=(result,None)), \
                 patch.object(pallet.audit,"replay",return_value=audit):
                return pallet.synthetic(2)[0]

        def near(row):
            row["linkMm"]=math.nextafter(row["linkMm"],math.inf)

        observed=exercise(near)
        result=fixtures.check_control(raw,"L",observed)
        self.assertFalse(result.identical)
        self.assertEqual(result.max_abs,math.ulp(expected["audit"]["linkMm"]))
        with self.assertRaisesRegex(ValueError,"Independent control L changed.*absolute difference"):
            exercise(lambda a:a.update(linkMm=a["linkMm"]+1e-6))
        with self.assertRaisesRegex(ValueError,"Independent control L changed.*type"):
            exercise(lambda a:a.update(poses=float(a["poses"])))
        with self.assertRaisesRegex(ValueError,"Independent control L changed.*keys"):
            exercise(lambda a:a.update(extra=0))
