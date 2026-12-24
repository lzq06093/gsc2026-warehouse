"""Run one fresh Windows stage development check and preserve its evidence."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone, timedelta
import hashlib
import io
import itertools
import json
import os
from pathlib import Path
import re
import shutil
import sys
import time
from zipfile import ZIP_DEFLATED, ZipFile

from package_t1 import FILES, RELEASE, ROOT, build_bytes, read_member, verify, stage_versions
from windows_job import run_batch

JST = timezone(timedelta(hours=9))
JOBS = ("environment", "memory", "integerSolver", "statistics", "image", "tests", "simulink")
STATS = "Statistics and Machine Learning Toolbox"


def now():
    return datetime.now(JST)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def expected_tests():
    """Count only test methods, excluding fixtures and local helper functions."""
    total = 0
    for member in ("tests/contractsTest.m", "tests/recoveryTest.m"):
        source = read_member(member).decode("utf-8")
        blocks = re.findall(r"(?ms)^    methods \(Test\)\n(.*?)^    end$", source)
        count = sum(len(re.findall(r"(?m)^        function \w+\(tc\)", b)) for b in blocks)
        if count == 0:
            raise ValueError(f"No test methods in {member}")
        total += count
    return total


def _object(value):
    return value if isinstance(value, dict) else {}


def _number_equals(value, expected):
    # JSON true and false must never stand in for numeric counts.
    return type(value) in (int, float) and value == expected


def _product_names(products):
    """MATLAB encodes a scalar product struct as an object. None means unknown."""
    if isinstance(products, dict):
        products = [products]
    if not isinstance(products, list) or not products:
        return None
    names = set()
    for product in products:
        name = _object(product).get("Name")
        if not isinstance(name, str) or not name.strip():
            return None
        names.add(name.strip().casefold())
    return names


def judge_s1(summary, version, expected_tests):
    """Evaluate only the supplied summary. The MATLAB process exit is not an input."""
    summary = _object(summary)
    reasons = []
    missing = []
    version_ok = version == RELEASE and summary.get("codeVersion") == version
    stage_ok = summary.get("stage") == "S1"
    s1_complete = version_ok and stage_ok and summary.get("status") == "COMPLETE"
    if not version_ok:
        reasons.append("Missing or incorrect code version.")
    if not stage_ok:
        reasons.append("Expected stage S1.")
    if not _number_equals(summary.get("reused"), 0):
        reasons.append("Expected zero reused checks.")

    rows = summary.get("probes")
    if not isinstance(rows, list) or len(rows) != len(JOBS):
        reasons.append("Expected exactly seven probe results.")
    probes = {}
    for index, row in enumerate(rows if isinstance(rows, list) else []):
        name = _object(row).get("name")
        if not isinstance(name, str) or name not in JOBS or name in probes:
            reasons.append(f"Probe {index + 1} is missing, unknown or duplicated.")
            continue
        probes[name] = row
        if row.get("status") not in ("passed", "failed", "unavailable"):
            reasons.append(f"{name}: missing or invalid probe status.")
    for name in JOBS:
        if name not in probes:
            reasons.append(f"{name}: no result.")
    for name in ("environment", "integerSolver", "image", "tests"):
        if name in probes and probes[name].get("status") != "passed":
            reasons.append(f"{name}: did not pass.")

    env = _object(probes.get("environment", {}).get("details"))
    if not _number_equals(_object(env.get("validationTiming")).get("invalid"), 0):
        reasons.append("Validation timing: expected zero invalid boxes.")
    counts = _object(probes.get("tests", {}).get("details"))
    if type(expected_tests) is not int or expected_tests <= 0:
        reasons.append("Invalid source test count.")
    else:
        for key, target in (("total", expected_tests), ("passed", expected_tests),
                            ("failed", 0), ("incomplete", 0)):
            if not _number_equals(counts.get(key), target):
                reasons.append(f"tests.{key}: expected {target}.")

    stats = probes.get("statistics", {})
    if stats.get("status") == "failed":
        names = _product_names(env.get("products"))
        diagnostic = stats.get("diagnostic")
        if names is None:
            reasons.append("statistics: cannot establish toolbox absence from the inventory.")
        elif STATS.casefold() in names:
            reasons.append("statistics: toolbox is listed but the probe failed.")
        else:
            missing.append(STATS)
        if not isinstance(diagnostic, str) or "normcdf" not in diagnostic:
            reasons.append("statistics: missing normcdf diagnostic.")
    elif stats.get("status") != "passed":
        reasons.append("statistics: no qualifying result.")

    optional = {name: probes.get(name, {}).get("status") for name in ("memory", "simulink")}
    return dict(s1_complete=s1_complete, local_dev_check=not reasons, reasons=reasons,
                missing_toolboxes=missing, optional=optional)


JUDGES = {"S1": judge_s1}


def judge(summary, version, expected_tests, stage="S1"):
    return JUDGES[stage](summary, version, expected_tests)


def ready(case, binary):
    """Materialize only verified release members. Never reuse an earlier folder."""
    code = case / "p1"
    with ZipFile(io.BytesIO(binary)) as z:
        z.extractall(code)
        for name in FILES:
            f = code / name
            if f.resolve() != f or f.read_bytes() != z.read(name):
                raise ValueError(f"Working copy mismatch: {name}")
    for sub in ("tmp", "prefs"):
        (case / sub).mkdir()
    return code


def collect_result(code, stage, compute_version):
    """Keep the single result ZIP even when invalid, with a reason for rejection."""
    archive = None
    try:
        results = list(code.glob(f"results_{RELEASE}_{stage}_*_JST.zip"))
        if len(results) != 1:
            return None, None, [f"Expected one {stage} result ZIP, found {len(results)}."]
        archive = results[0]
        if not archive.is_file() or archive.resolve() != archive:
            return None, None, ["Unexpected result ZIP path."]
        with ZipFile(archive) as z:
            if z.testzip() is not None or len(set(z.namelist())) != len(z.namelist()):
                return archive, None, ["Result ZIP failed integrity or uniqueness checks."]
            raw = z.read("summary.json")
        if raw != (code / "out" / stage / compute_version / "summary.json").read_bytes():
            return archive, None, ["Archived and on-disk summaries differ."]
        summary = json.loads(raw)
        if not isinstance(summary, dict):
            return archive, None, ["Invalid summary object."]
        if summary.get("computeVersion") != compute_version or summary.get("stage") != stage:
            return archive, None, ["Stage or computation version mismatch."]
        return archive, summary, []
    except Exception as exc:
        # Archive, decoding and filesystem errors must not discard the batch log.
        return archive, None, [f"Result ZIP or summary could not be read ({type(exc).__name__})."]


def pack(destination, archive, record, log, stage):
    """Write a local evidence bundle exclusively. The checksum list excludes itself."""
    destination.mkdir(parents=True, exist_ok=True)
    if destination.resolve() != destination.absolute():
        raise ValueError("Redirected evidence directory.")
    items = {record.name: record.read_bytes(), log.name: log.read_bytes()}
    if archive is not None:
        items[archive.name] = archive.read_bytes()
    else:
        items["NO_RESULT_ZIP.txt"] = (
            f"No single {stage} result ZIP was available. See {record.name} for reasons.\n"
        ).encode("utf-8")
    items["SHA256SUMS.txt"] = "".join(
        f"{sha(content)}  {name}\n" for name, content in items.items()
    ).encode("utf-8")
    for index in itertools.count(1):
        suffix = "" if index == 1 else f"_{index}"
        target = destination / f"T2_{RELEASE}_{stage}_local_results{suffix}.zip"
        try:
            output = target.open("xb")
        except FileExistsError:
            continue
        with output, ZipFile(output, "w", compression=ZIP_DEFLATED) as z:
            for name, content in items.items():
                z.writestr(name, content)
        return target


def windows_host():
    return os.name == "nt"


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--exe", type=Path, help="Path to the installed MATLAB executable")
    cli.add_argument("--stage", choices=tuple(JUDGES), default="S1")
    cli.add_argument("--timeout-seconds", "--timeout", type=int, default=1200,
                     help="Maximum batch duration in seconds (default 1200)")
    args = cli.parse_args(argv)
    if not 1 <= args.timeout_seconds <= 4294967:
        cli.error("The timeout must fit a finite Windows wait interval.")
    if not windows_host():
        cli.error("The local batch launcher requires Windows.")
    exe = (args.exe or Path(shutil.which("matlab.exe") or "")).resolve()
    if not exe.is_file() or exe.name.lower() != "matlab.exe":
        cli.error("Specify the installed MATLAB executable with --exe.")

    started = now()
    run_id = started.strftime("%Y%m%d-%H%M%S-%f-JST")
    case = ROOT / "out" / "local" / run_id
    if case.resolve() != case:
        cli.error("The run directory must be inside this project without redirection.")
    case.mkdir(parents=True, exist_ok=False)
    log = case / f"batch-{run_id}.log"
    record = case / f"run-{run_id}.json"
    archive = summary = rc = code_hash = count = None
    problems = []
    timed_out = False
    compute_version = None
    timer = time.perf_counter()
    with log.open("xb") as output:
        try:
            binary = build_bytes()
            verify(binary)
            code_hash = sha(binary)
            compute_version = stage_versions()[args.stage]
            count = expected_tests()
            code = ready(case, binary)
            env = os.environ.copy()
            env.update(TEMP=str(case / "tmp"), TMP=str(case / "tmp"),
                       MATLAB_PREFDIR=str(case / "prefs"))
            env.pop("MATLABPATH", None)
            cmd = [str(exe), "-wait", "-sd", str(code), "-batch", f"START_HERE('{args.stage}')"]
            rc, timed_out = run_batch(cmd, code, env, output, args.timeout_seconds)
        except Exception as exc:
            system_code = getattr(exc, "winerror", None)
            problems.append(f"Preparation or MATLAB launch failed ({type(exc).__name__}, "
                            f"Windows error {system_code}).")
            output.write((problems[-1] + "\n").encode("utf-8"))
    if not problems:
        archive, summary, problems = collect_result(case / "p1", args.stage, compute_version)

    verdict = judge(summary, RELEASE, count, args.stage)
    if timed_out:
        problems.append(f"Batch timed out after {args.timeout_seconds} seconds.")
        verdict["local_dev_check"] = False
    verdict["reasons"] = problems + verdict["reasons"]
    fields = _object(summary)
    proof = dict(started=started.isoformat(), ended=now().isoformat(), run_id=run_id,
                 elapsed_s=round(time.perf_counter() - timer, 3), matlab_exit=rc,
                 platform=fields.get("platform"), matlabVersion=fields.get("matlabVersion"),
                 stage=args.stage, computeVersion=compute_version, timed_out=timed_out,
                 timeout_seconds=args.timeout_seconds,
                 codeVersion=RELEASE, codeZipSha256=code_hash, expected_tests=count,
                 evidence="local development check", official=False,
                 result_zip=archive.name if archive else None, **verdict)
    print(json.dumps(proof, ensure_ascii=False, indent=2))
    try:
        record.write_text(json.dumps(proof, indent=2) + "\n", encoding="utf-8")
        bundle = pack(ROOT / "dist", archive, record, log, args.stage)
    except Exception as exc:
        print(f"Could not preserve the evidence bundle ({type(exc).__name__}).", file=sys.stderr)
        return 1
    print(f"Evidence: {bundle.name}")
    return 0 if proof["local_dev_check"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
