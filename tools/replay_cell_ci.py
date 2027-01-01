"""Replay the S7-to-S8 check offline. Never emit or upload simulated hosted evidence."""
from __future__ import annotations

import argparse
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZIP_DEFLATED, ZipFile

import ci_inputs as inputs
import ci_reports as reports
import compare_platforms as cross
from freeze_p1 import require
import package_t1 as pkg
import run_local as local

TOKEN = {"commit":"a"*40,"run":"1"}  # Not a real dispatch.
SOURCES = {"S7":("p2_recall.json","resultBundleSha256"),"S8":("p2_cell.json","resultSha256")}


def relabel(stage,path):
    """Check the original archive against its public receipt before changing host labels in memory."""
    report,field=SOURCES[stage]
    raw=cross.safe_bytes(path)
    source=cross.read_json((pkg.ROOT/"results"/report).read_bytes())["source"]
    require(source["codeVersion"]=="v29" and local.sha(raw)==source[field],"Unexpected v29 archive "+stage)
    s,proof,nested=cross.envelope(raw)
    require(proof["local_dev_check"] is True and s["stage"]==stage and s["platform"]=="PCWIN64" and
            s["codeVersion"]=="v29" and s["computeVersion"]==source["computeVersion"],"Wrong local source")
    members=cross.unpack(nested)
    previous=s["matlabVersion"]
    for item in [s,*s["probes"]]:
        item.update(platform="GLNXA64",matlabVersion="offline fixture (R2026b)",codeVersion=pkg.RELEASE)
    s["resultZip"]=s["resultZip"].replace("v29",pkg.RELEASE).replace("PCWIN64","GLNXA64")
    members["summary.json"]=json.dumps(s,allow_nan=False).encode("ascii")
    members["session_log.csv"]=members["session_log.csv"].replace(
        previous.encode(),s["matlabVersion"].encode()).replace(b",v29,",b","+pkg.RELEASE.encode()+b",")
    binary=BytesIO()
    with ZipFile(binary,"w",ZIP_DEFLATED) as z:
        for name,data in members.items():
            z.writestr(name,data)
    return s,binary.getvalue()


def clean_check():
    require(Path.cwd()==pkg.ROOT and not any((pkg.ROOT/name).exists() for name in
            ("dist","out","data","results")),"Expected a clean release copy")
    files=cross.unpack(sys.stdin.buffer.read(cross.LIMIT+1))
    cross.check_checksums(files)
    require(set(files)=={"s7.zip","s8.zip","SHA256SUMS.txt"},"Unexpected offline input")
    inputs.fresh(inputs.WORK.parent/"incoming"/"s7.zip",files["s7.zip"])
    cfg=inputs.prepared_configuration("s8",1,TOKEN)
    cfg.update(identity=TOKEN,preloaded=0)
    code=inputs.WORK/"p1"
    s,_=cross.inner(files["s8.zip"],roster=cfg["selected"])
    inputs.fresh(code/s["resultZip"],files["s8.zip"])
    sessions=reports.verify_sessions(cfg,s,code,[s["resultZip"]])
    decision=reports.verify_worker(cfg,s,code,sessions)
    segments=sum(len(p["details"]["segments"]) for p in s["probes"][5:])
    require(decision["s7Sha256"]==local.sha(files["s7.zip"]) and decision["checkpoints"]==25 and
            segments==1231 and not any((pkg.ROOT/name).exists() for name in ("data","dist","results")),
            "Unexpected S8 replay")
    print("Offline Windows v29 label replay in a clean copy (no dist, out, data or results at entry): "
          "25 checkpoints, 5 controls, 20 routes, 1231 segments. No MATLAB or hosted run.")


def compare():
    paths={stage:pkg.ROOT/"dist"/("T2_v29_"+stage+"_local_results.zip") for stage in SOURCES}
    if os.environ.get("GITHUB_ACTIONS")=="true" or not all(p.is_file() for p in paths.values()):
        from verify_gate2_ci import Gate2CiChecks
        result=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Gate2CiChecks))
        require(result.wasSuccessful() and result.testsRun>0 and not result.skipped,"Synthetic S8 checks failed")
        print("Synthetic Gate 2 checks only. Local v29 archive replay not run.")
        return
    s7,inner=relabel("S7",paths["S7"])
    cfg=dict(inputs.configuration("s7",1),identity=TOKEN)
    evidence=reports.stage_bundle(s7,inner,cfg,reports.replay("s7",s7))
    _,s8=relabel("S8",paths["S8"])
    payload=reports.zip_items({"s7.zip":evidence,"s8.zip":s8})
    package=pkg.build_bytes()
    pkg.verify(package)
    parent=pkg.ROOT/"out"
    parent.mkdir(exist_ok=True)
    require(parent.resolve()==parent,"Redirected rehearsal root")
    with TemporaryDirectory(dir=parent) as folder:
        code=local.ready(Path(folder),package)
        env={k:v for k,v in os.environ.items() if k not in ("PYTHONPATH","PYTHONHOME")}
        subprocess.run([sys.executable,"-B","tools/replay_cell_ci.py","--child"],cwd=code,env=env,
                       input=payload,check=True,timeout=900)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--compare",action="store_true")
    mode.add_argument("--child",action="store_true",help=argparse.SUPPRESS)
    if parser.parse_args().compare:
        compare()
    else:
        clean_check()
