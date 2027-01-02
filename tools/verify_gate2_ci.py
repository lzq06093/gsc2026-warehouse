"""Gate 2 handoff and quarantine controls. All inputs are small synthetic examples."""
from __future__ import annotations

from contextlib import redirect_stdout
from copy import deepcopy
from io import BytesIO,StringIO
from zipfile import ZipFile
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch

import cell_report as cell
import ci_diagnostics as diagnostics
import ci_inputs as inputs
import ci_job as worker
import ci_reports as reports
import ci_workflows as plan
import compare_platforms as cross
import package_t1 as pkg
import run_local as local
from verify_ci import summary,synthetic_blob
from verify_cell import example

TOKEN={"commit":"b"*40,"run":"123"}


def host(stage,**overrides):
    cfg=inputs.configuration(stage.lower(),1)
    data=summary(stage,cfg["selected"])
    for p in [data,*data["probes"]]:
        p.update(platform="GLNXA64",matlabVersion="fixture (R2026b)",computeVersion=cfg["computeVersion"],
                 codeVersion=cfg["codeVersion"])
        p.update(overrides)
    data["resultZip"]="results_"+pkg.RELEASE+"_"+stage+"_fixture.zip"
    if stage=="S7":
        for i,p in enumerate(data["probes"][6:-1],1):
            leg=dict(name="home",kind="joint",qDeg=[[0]*6,[i/20]+[0]*5])
            p["details"]=dict(steps=[dict(boxNumber=0,legs=[leg])],scenario=dict(index=i),
                              counts=dict(NewPallet=0),recallSeconds=1,auditSeconds=0)
        data["probes"][-1]["details"]=dict(conditions=[True]*4,done=[7,7,6],qualified=True)
    return data


def bundle(data,**updates):
    cfg=dict(inputs.configuration("s7",1),identity=TOKEN)
    verdict=dict(checkpoints=27,observations=20,qualified=True,automatic=[7,7,6],
                 lowerRequired=7,conditions=[True]*4)
    blob=reports.stage_bundle(data,synthetic_blob(data),cfg,verdict)
    if updates:
        items=cross.unpack(blob)
        del items["SHA256SUMS.txt"]
        proof=cross.read_json(items["run-verified.json"])
        proof.update(updates)
        items["run-verified.json"]=json.dumps(proof).encode()
        return reports.zip_items(items)
    return blob


def simulated(route):
    expected=cell.reconstruct(route)
    return dict(scenario=route["scenario"],moves=0,added=0,matched=True,report={k:expected[k] for k in cell.FIELDS},
                jointErrorDeg=0,blocks=dict(top=2,nonvirtual=3,inclusive=4),simSeconds=.5,loopSeconds=.1,
                trace=expected["trace"],leg=[a[1] for a in expected["table"]],
                segments=[[a[0],*a[2:]] for a in expected["table"]])


class Gate2CiChecks(unittest.TestCase):
    def setUp(self):
        base=pkg.ROOT/"out"
        base.mkdir(exist_ok=True)
        self.root=Path(self.enterContext(TemporaryDirectory(dir=base))).resolve()
        self.work=self.root/"out"/"ci"/"work"
        self.incoming=self.work.parent/"incoming"
        self.path=self.incoming/"s7.zip"
        self.enterContext(patch.object(inputs,"WORK",self.work))
        self.enterContext(patch.object(cell,"ROOT",self.root))
        self.enterContext(patch.dict(os.environ,{"GITHUB_ACTIONS":"true"}))
        self.s7=host("S7")
        self.assertEqual(cell.DETAILS_DIGEST,"cb0e957f91934f5c1377c68f7cee8fbcc0da99be2d86a47ae738a4ee93320797")
        self.enterContext(patch.object(cell,"DETAILS_DIGEST",cell.route_details(self.s7)))

    def reject_before_matlab(self,reason):
        with patch.object(inputs,"live",return_value=TOKEN),patch.object(inputs,"stage_source") as setup, \
                patch.object(inputs,"cached_input") as data,patch.object(cell,"routes") as old:
            with self.assertRaisesRegex(ValueError,reason):
                inputs.prepare("s8",1)
            old.assert_not_called()
            data.assert_not_called()
            setup.assert_not_called()
            self.assertFalse((self.work/"request.json").exists())

    def test_missing_or_extra_never_uses_dist(self):
        inputs.fresh(self.root/"dist"/cell.ROUTES,bundle(self.s7))
        inputs.fresh(self.root/"dist"/"p1_code_v29.zip",b"old code sentinel")
        self.reject_before_matlab("only the s7.zip")
        with self.assertRaisesRegex(ValueError,"Hosted S8"):
            cell.routes()
        cfg=dict(inputs.configuration("s8",1),identity=TOKEN,s7Sha256="0"*64)
        with patch.object(cell,"routes") as old,self.assertRaisesRegex(ValueError,"only the s7.zip"):
            reports.verify_worker(cfg,host("S8"),self.work/"p1",[])
        old.assert_not_called()
        inputs.fresh(self.path,bundle(self.s7))
        inputs.fresh(self.incoming/"unrelated",b"x")
        self.reject_before_matlab("only the s7.zip")

    def test_receipt_and_checksums_before_matlab(self):
        self.incoming.mkdir(parents=True)
        for changed,error in [
                (dict(identity=dict(TOKEN,run="124")),"commit or workflow"),
                (dict(identity=dict(TOKEN,commit="c"*40)),"commit or workflow"),
                (dict(verified=False),"Unverified CI"),(dict(stage="S8"),"labels disagree"),
                (dict(key="s8"),"verified S7"),(dict(part=True),"verified S7"),
                (dict(frameworkVersion="wrong"),"Wrong S7"),
                (dict(resultSha256="0"*64),"Unverified CI"),
                (dict(decision=dict(qualified=False)),"did not qualify")]:
            with self.subTest(reason=error,field=list(changed)):
                self.path.write_bytes(bundle(self.s7,**changed))
                self.reject_before_matlab(error)
        good=bundle(self.s7)
        items=cross.unpack(good)
        items["report.md"]+=b"!"
        broken=BytesIO()
        with ZipFile(broken,"w") as archive:
            for name,data in items.items():
                archive.writestr(name,data)
        self.path.write_bytes(broken.getvalue())
        self.reject_before_matlab("Checksum")

    def test_receipt_verdict_agrees_with_inner_gate(self):
        self.incoming.mkdir(parents=True)
        decision=cross.read_json(cross.unpack(bundle(self.s7))["run-verified.json"])["decision"]
        self.path.write_bytes(bundle(self.s7,decision=dict(decision,checkpoints=26)))
        self.reject_before_matlab("Inconsistent S7 verdict")
        self.path.write_bytes(bundle(self.s7,decision=dict(decision,conditions=[True,True,True,False])))
        self.reject_before_matlab("Inconsistent S7 verdict")

    def test_wrong_inner_or_gate_before_matlab(self):
        self.incoming.mkdir(parents=True)
        for changes in (dict(codeVersion="v27"),dict(computeVersion="c"+"0"*16),
                        dict(platform="PCWIN64"),dict(matlabVersion="R2025a")):
            with self.subTest(field=list(changes)):
                self.path.write_bytes(bundle(host("S7",**changes)))
                self.reject_before_matlab("Wrong S7")
        bad=deepcopy(self.s7)
        bad["probes"][-1]["details"]["qualified"]=False
        self.path.write_bytes(bundle(bad))
        self.reject_before_matlab("did not qualify")
        bad=deepcopy(self.s7)
        bad["probes"][7]["details"]["steps"][0]["legs"][0]["qDeg"][1][0]+=.01
        self.path.write_bytes(bundle(bad))
        self.reject_before_matlab("reviewed S7 details")
        for raw in (synthetic_blob(self.s7),reports.zip_items({"s7.zip":bundle(self.s7)})):
            self.path.write_bytes(raw)
            self.reject_before_matlab("direct CI")

    def test_whole_file_pinned_across_steps(self):
        raw=bundle(self.s7)
        inputs.fresh(self.path,raw)
        code=self.work/"p1"
        with patch.object(inputs,"live",return_value=TOKEN),patch.object(inputs,"stage_source",return_value=code), \
                patch.object(inputs,"cached_input",return_value=b"synthetic"),redirect_stdout(StringIO()):
            inputs.prepare("s8",1)
        cfg=cross.read_json((self.work/"request.json").read_bytes())
        self.assertEqual(cfg["s7Sha256"],local.sha(raw))
        self.s7["probes"][6]["details"]["recallSeconds"]+=.5
        self.path.write_bytes(bundle(self.s7))
        self.assertEqual(cell.route_details(self.s7),cell.DETAILS_DIGEST)
        with self.assertRaisesRegex(ValueError,"changed after preparation"):
            reports.verify_worker(cfg,host("S8"),code,[])

    def test_synthetic_reconstruction(self):
        inputs.fresh(self.path,bundle(self.s7))
        cfg=dict(inputs.prepared_configuration("s8",1,TOKEN),identity=TOKEN,preloaded=0)
        data=host("S8")
        for i,p in enumerate(data["probes"]):
            p["details"]=example(i)[0] if i<5 else simulated(self.s7["probes"][i+1]["details"])
        with patch.object(cell,"routes",side_effect=AssertionError("No local fallback")), \
                patch.object(local,"preflight",side_effect=AssertionError("No order file in replay")):
            result=reports.verify_worker(cfg,data,self.work/"p1",[])
            self.assertEqual((result["checkpoints"],result["s7Sha256"]),(25,cfg["s7Sha256"]))
            data["probes"][-1]["details"]["segments"][0][2]+=1
            with self.assertRaisesRegex(ValueError,"r20 differs at segment"):
                reports.verify_worker(cfg,data,self.work/"p1",[])

    def test_finish_rechecks_s7_and_quarantines_the_export(self):
        # Exercise the public entry points without fetching input or running MATLAB.
        output=self.work.parent/"artifacts"
        payload=b"synthetic input"
        inputs.fresh(self.path,bundle(self.s7))
        with patch.object(inputs,"live",return_value=TOKEN),patch.object(inputs,"cached_input",return_value=payload), \
                patch.object(inputs,"stage_source",return_value=self.work/"p1"),redirect_stdout(StringIO()):
            inputs.prepare("s8",1)
        data=host("S8")
        members=cross.unpack(synthetic_blob(data))
        members["session_log.csv"]=("stage,attempted,reused,remaining,matlab_version,code_version,compute_version,"
              "status,seconds\nS8,25,0,0,{matlabVersion},{codeVersion},{computeVersion},COMPLETE,9\n".format(**data)).encode()
        raw=BytesIO()
        with ZipFile(raw,"w") as z:
            for name,value in members.items():
                z.writestr(name,value)
        inputs.fresh(self.work/"p1"/data["resultZip"],raw.getvalue())
        inputs.fresh(self.work/"result-name.txt",data["resultZip"].encode())
        self.s7["probes"][6]["details"]["auditSeconds"]=2
        self.path.write_bytes(bundle(self.s7))
        check=Mock(return_value={"orders":[{}]*200})
        source=SimpleNamespace(PILOTS=local.PILOTS,DATA_NAME=local.DATA_NAME,file_digest=local.file_digest,
                               DATA_BYTES=len(payload),DATA_SHA256=local.sha(payload),preflight=check)
        with patch.object(worker,"ROOT",self.root),patch.object(worker,"OUTPUT",output), \
                patch.object(worker,"os",SimpleNamespace(environ={})),patch.object(inputs,"live",return_value=TOKEN), \
                patch.object(worker,"local",source), \
                patch.object(sys,"argv",["ci_job.py","finish","s8","1"]),redirect_stdout(StringIO()) as log, \
                self.assertRaises(SystemExit) as stop:
            worker.main()
        check.assert_called_once_with(self.work/"p1_data"/local.DATA_NAME,"S8")
        self.assertEqual(stop.exception.code,1)
        items=cross.unpack((output/"unverified.zip").read_bytes())
        self.assertEqual(items["result.zip"],raw.getvalue())
        reason="S7 artifact changed after preparation"
        self.assertEqual(cross.read_json(items["failure.json"])["reasons"],[reason])
        self.assertIn(reason,log.getvalue())

    def test_workflow_handoff_and_independent_arm(self):
        spec=plan.benchmarks()
        doc=plan.review("gate2",(pkg.ROOT/"ci"/"gate2.yml").read_bytes(),spec)
        jobs=doc["jobs"]
        self.assertNotIn("needs",jobs["arm"])
        self.assertEqual(jobs["s8"]["needs"],"s7")
        for job in jobs.values():
            self.assertNotIn("continue-on-error",job)
        steps=jobs["s8"]["steps"]
        download,=[s for s in steps if s.get("uses")==plan.PINS["download"]]
        self.assertEqual(download["with"],dict(name="s7",path="out/ci/incoming"))
        before=next(i for i,s in enumerate(steps) if s.get("run")=="python -B tools/ci_job.py prepare s8 1")
        self.assertLess(steps.index(download),before)
        self.assertLess(before,next(i for i,s in enumerate(steps) if s.get("uses")==plan.PINS["matlab"]))
        for flaw in ("missing","dependent"):
            damaged=deepcopy(doc)
            if flaw=="missing":
                damaged["jobs"]["s8"]["steps"].remove(download)
            else:
                damaged["jobs"]["arm"]["needs"]="s8"
            raw=("\n".join(plan.header("gate2",damaged,spec["stages"])+plan.emit(damaged))+"\n").encode()
            with self.assertRaisesRegex(ValueError,"Workflow drift"):
                plan.review("gate2",raw,spec)

    def test_original_stage_reasons_survive(self):
        failed=dict(local_dev_check=False,reasons=["Missing probe","Invalid cost"])
        with patch.object(local,"judge_s1",return_value=failed), \
                self.assertRaisesRegex(diagnostics.StageFailure,"Missing probe.*Invalid cost"):
            worker.check_smoke({},hosted=True)
        cfg=inputs.configuration("s2",1)
        with patch.object(local,"preflight",return_value={}),patch.object(local,"judge",return_value=failed), \
                self.assertRaisesRegex(diagnostics.StageFailure,"Missing probe.*Invalid cost"):
            reports.verify_worker(cfg,host("S2"),self.work/"p1",[])

    def test_bare_ids_and_decimals(self):
        message="Missing 00100234 in row 3 at 0.123456789"
        self.assertEqual(diagnostics.public_reason(message),"Missing [redacted] in row 3 at 0.123456789")
        self.assertEqual(diagnostics.public_reason("1234 12345 00456789."),"1234 [redacted] [redacted].")
        text="difference -0.000000123456, error 1.1000001e-13 and .123456"
        self.assertEqual(diagnostics.public_reason(text),text)

    def test_zero_padded_id_before_decimal(self):
        self.assertEqual(diagnostics.public_reason("Missing 00100234.5 at 0.123456"),
                         "Missing [redacted].5 at 0.123456")
        self.assertEqual(diagnostics.public_reason("row 3: 00001.0, 0.123456"),
                         "row 3: [redacted].0, 0.123456")

    def test_library_exception_reports_project_caller(self):
        def read_missing():
            return (self.root/"private"/"00100234").read_bytes()
        try:
            read_missing()
        except FileNotFoundError as exc:
            reason=diagnostics.failure_record(TOKEN,"finish","S8",exc)["reasons"]
        else:
            self.fail("The file must not exist")
        line=read_missing.__code__.co_firstlineno+1
        self.assertEqual(reason,[f"FileNotFoundError at verify_gate2_ci.py:{line} in read_missing"])

    def test_unexpected_error_location_without_directories(self):
        def failed_export(args,identity):
            raise FileNotFoundError("Missing 00100234",str(self.root/"private"/"file"))
        output=self.work.parent/"artifacts"
        with patch.object(worker,"ROOT",self.root),patch.object(worker,"OUTPUT",output), \
                patch.object(worker,"os",SimpleNamespace(environ={})),patch.object(inputs,"live",return_value=TOKEN), \
                patch.object(worker,"hosted",failed_export),patch.object(sys,"argv",["ci_job.py","finish","s8","1"]), \
                redirect_stdout(StringIO()) as log,self.assertRaises(SystemExit) as stop:
            worker.main()
        self.assertEqual(stop.exception.code,1)
        items=cross.unpack((output/"unverified.zip").read_bytes())
        record=cross.read_json(items["failure.json"])
        line=failed_export.__code__.co_firstlineno+1
        expected=f"FileNotFoundError at verify_gate2_ci.py:{line} in failed_export"
        self.assertEqual(record["reasons"],[expected])
        self.assertIn(expected,log.getvalue())
        self.assertNotRegex(log.getvalue()+items["failure.json"].decode(),r"[/\\]|private|00100234")

    def test_quarantine_and_redacted_output(self):
        raw=synthetic_blob(host("S8"))
        name=host("S8")["resultZip"]
        inputs.fresh(self.work/"p1"/name,raw)
        inputs.fresh(self.work/"result-name.txt",name.encode())
        output=self.work.parent/"artifacts"
        windows="D:"+chr(92)+"Private Folder"+chr(92)+"sample"
        linux="/"+"home"+"/"+"private/file"
        exc=diagnostics.StageFailure("S8 failed",["bad field for orderId 12345678",
                                                "bad archive "+windows,"bad sample "+linux])
        with patch.object(worker,"ROOT",self.root),patch.object(worker,"OUTPUT",output), \
                patch.object(worker,"os",SimpleNamespace(environ={})),patch.object(inputs,"live",return_value=TOKEN), \
                patch.object(worker,"hosted",side_effect=exc),patch.object(sys,"argv",["ci_job.py","finish","s8","1"]), \
                redirect_stdout(StringIO()) as log,self.assertRaises(SystemExit) as stop:
            worker.main()
        self.assertEqual(stop.exception.code,1)
        path=output/"unverified.zip"
        self.assertEqual(list(output.iterdir()),[path])
        blob=path.read_bytes()
        items=cross.unpack(blob)
        cross.check_checksums(items)
        self.assertEqual(items["result.zip"],raw)
        self.assertEqual(set(items),{"SHA256SUMS.txt","result.zip","failure.json"})
        record=cross.read_json(items["failure.json"])
        self.assertIs(record["verified"],False)
        self.assertEqual(record["resultSha256"],local.sha(raw))
        self.assertEqual(record["reasons"],["bad field for order [redacted]","bad archive [path]","bad sample [path]"])
        for reason in record["reasons"]:
            self.assertIn(reason,log.getvalue())
        for leak in ("Private","private","12345678"):
            self.assertNotIn(leak,log.getvalue()+items["failure.json"].decode())
        for evidence in (blob,reports.zip_items({"unverified.zip":blob})):
            with self.assertRaisesRegex(ValueError,"Unverified"):
                cross.envelope(evidence)
        with self.assertRaisesRegex(ValueError,"Unverified"):
            cross.compare_files(path,path)
        inputs.fresh(self.path,blob)
        self.reject_before_matlab("Unverified")

    def test_partial_exports_and_bad_zip_keep_primary_reason(self):
        record=diagnostics.failure_record(TOKEN,"finish","S8",ValueError("Wrong result"))
        data=host("S8")
        path=self.work/"p1"/data["resultZip"]
        raw=synthetic_blob(data)
        inputs.fresh(path,raw)
        def contents():
            return cross.unpack(diagnostics.failure_bundle(record,self.root,self.work,reports.zip_items))
        self.assertEqual(contents()["result.zip"],raw)  # no completed result-name.txt
        with patch.object(cross,"LIMIT",len(raw)):
            self.assertEqual(set(contents()),{"SHA256SUMS.txt","failure.json"})
        for bad in (raw[:80],b"",reports.zip_items({"summary.json":b"{}"})):
            path.write_bytes(bad)
            items=contents()
            self.assertEqual(set(items),{"SHA256SUMS.txt","failure.json"})
            self.assertEqual(cross.read_json(items["failure.json"]),record)

    def test_all_stage_exports_including_smoke(self):
        for stage in sorted({v["stage"] for v in plan.benchmarks()["stages"].values()}):
            with self.subTest(stage=stage):
                data=summary(stage)
                data["resultZip"]="results_fixture_"+stage+"_export.zip"
                step="smoke" if stage=="S1" else "finish"
                folder=self.root if stage=="S1" else self.work/"p1"
                record=diagnostics.failure_record(TOKEN,step,stage,ValueError("Nonmatching probe"))
                raw=synthetic_blob(data)
                inputs.fresh(folder/data["resultZip"],raw)
                packet=diagnostics.failure_bundle(record,self.root,self.work,reports.zip_items)
                items=cross.unpack(packet)
                self.assertEqual(cross.read_json(items["failure.json"])["reasons"],["Nonmatching probe"])
                self.assertEqual(items["result.zip"],raw)
