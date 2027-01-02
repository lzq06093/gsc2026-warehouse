"""Run one fresh Windows stage development check and preserve its evidence."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone, timedelta
from fractions import Fraction
import math
import hashlib
import io
import itertools
import json
import os
from pathlib import Path
import re
import shutil
import statistics
import sys
import time
from zipfile import ZIP_DEFLATED, ZipFile

from package_t1 import FILES, RELEASE, ROOT, build_bytes, read_member, verify, stage_versions
from windows_job import run_batch
from package_t1 import load_manifest, FROZEN, FROZEN_SHA
import reference_orders
import reference_compare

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
    for member in ("tests/contractsTest.m", "tests/recoveryTest.m", "tests/dataTest.m",
                   "tests/packingTest.m", "tests/ercTest.m", "tests/methodsTest.m",
                   "tests/smallExactTest.m", "tests/compareTest.m", "tests/stageRunTest.m",
                   "tests/gateRunTest.m", "tests/recallTest.m", "tests/safetyTest.m", "tests/armTest.m",
                   "tests/moveTest.m", "tests/runTest.m", "tests/recallGateTest.m", "tests/newPalletTest.m", "tests/cellTest.m", "tests/warehouseTest.m", "tests/trafficTest.m", "tests/recallFlowTest.m", "tests/twoArmTest.m", "tests/sceneTest.m", "tests/islandTest.m", "tests/rackTest.m", "tests/islandSceneTest.m", "tests/flowGateTest.m", "tests/heavyTest.m", "tests/oversizeTest.m", "tests/priorityTest.m", "tests/expressCartTest.m", "tests/orderChangeTest.m", "tests/faultTest.m", "tests/batteryTest.m", "tests/supplyTest.m", "tests/stallTest.m", "tests/gate4Test.m", "tests/finalLockTest.m", "tests/ercExperimentTest.m", "tests/repairTest.m", "tests/jitterTest.m", "tests/flowExperimentTest.m", "tests/executionOrderTest.m", "tests/warehouseSmokeTest.m", "tests/weakSpotTest.m", "tests/statisticsTest.m", "tests/ciTest.m", "tests/releaseTest.m", "tests/stressTest.m", "tests/capacityTest.m", "tests/orbitTest.m", "tests/speedTest.m", "tests/propertyTest.m", "tests/cartScanTest.m", "tests/fairBaselineTest.m", "tests/poolChoiceTest.m", "tests/freeRebuildTest.m", "tests/allRulesTest.m", "tests/ciSmokeTest.m", "tests/packSearchTest.m"):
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


DATA_NAME = "bed-bpp_v1.json"
DATA_BYTES = 78279099
DATA_SHA256 = "6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc"
IDS_SHA256 = "4c8da4547189266fe0af28756c579862f81576c0141efac68a79cdd21feac961"
REQUIRED_COUNTS = dict(orderCount=10003, boxCount=428718, articleCount=2621,
                       dimensionCount=974, minBoxCount=14, maxBoxCount=123,
                       rollcontainerCount=5471, euroPalletCount=4532,
                       eligibleCount=4437, uniqueCount=2467)


class InputError(ValueError):
    """A data check failed. Keep paths and input values out of the run record."""


def file_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


BOX_COUNT_MOMENTS = (43, 14)


def check_box_counts(document):
    """Check rounded mean and sample standard deviation over all input orders."""
    counts = [len(order["item_sequence"]) for order in document.values()]
    if len(counts) < 2:
        raise InputError("At least two orders are required for the sample standard deviation.")
    for label, value, target in zip(("mean", "sample standard deviation"),
                                    (statistics.mean(counts), statistics.stdev(counts)),
                                    BOX_COUNT_MOMENTS, strict=True):
        if math.floor(value+0.5) != target:
            raise InputError(f"Box count {label} mismatch.")


def preflight(source, stage="S2"):
    if not source.is_file() or source.resolve() != source:
        raise InputError("Missing or redirected stage input.")
    if source.stat().st_size != DATA_BYTES:
        raise InputError("Stage input size mismatch.")
    raw = source.read_bytes()
    if sha(raw) != DATA_SHA256:
        raise InputError("Stage input SHA-256 mismatch.")
    document = json.loads(raw)
    check_box_counts(document)
    if stage == "S2":
        expected = reference_orders.s2_answers(document)
    else:
        expected = tuning_reference(document, {"S4": 10, "S5": 50, "S6": 200, "S7": 200, "S8": 200}[stage],
                                    offset=50 if stage in ("S6", "S7", "S8") else 0)
    data = expected["data"]
    for key, target in REQUIRED_COUNTS.items():
        if not _number_equals(data.get(key), target):
            raise InputError(f"Python reference mismatch: {key}.")
    if reference_orders.ids_digest(data["uniqueIds"]) != IDS_SHA256:
        raise InputError("Python reference mismatch: uniqueIds SHA-256.")
    if stage in ("S7", "S8"):
        # Retain only the gate partition in memory for independent reconstruction.
        return {"orders": [document[r["orderId"]]["item_sequence"] for r in expected["orders"]]}
    if stage != "S2":
        return {"orders": expected["orders"]}
    return expected


def stage_data(source, case):
    destination = case / "p1_data" / DATA_NAME
    destination.parent.mkdir()
    try:
        destination.hardlink_to(source)
        method = "hardlink"
    except OSError:
        with source.open("rb") as original, destination.open("xb") as copy:
            shutil.copyfileobj(original, copy)
        method = "copy"
    if file_digest(destination) != DATA_SHA256:
        raise InputError("Staged input SHA-256 mismatch.")
    return method


def equal_value(actual, expected):
    if isinstance(expected, list):
        return (isinstance(actual, list) and len(actual) == len(expected)
                and all(equal_value(a, b) for a, b in zip(actual, expected)))
    if type(expected) in (int, float):
        return _number_equals(actual, expected)
    return type(actual) is type(expected) and actual == expected


def bounded(value, limit):
    return type(value) in (int, float) and 0 <= value <= limit


def judge_s2(summary, version, expected):
    """Compare fresh MATLAB aggregates and ordered vectors with the independent oracle."""
    summary = _object(summary)
    complete = (version == RELEASE and summary.get("codeVersion") == version
                and summary.get("stage") == "S2" and summary.get("status") == "COMPLETE")
    reasons = []
    if not complete:
        reasons.append("Expected a complete S2 summary for this release.")
    if not _number_equals(summary.get("reused"), 0):
        reasons.append("Expected zero reused S2 checks.")
    rows = summary.get("probes")
    rows = rows if isinstance(rows, list) else []
    if len(rows) != 2:
        reasons.append("Expected exactly two S2 checks.")
    for name in ("data", "recall"):
        matches = [row for row in rows if _object(row).get("name") == name]
        if len(matches) != 1 or matches[0].get("status") != "passed":
            reasons.append(f"{name}: missing, duplicated or failed.")
            continue
        details = _object(matches[0].get("details"))
        target = _object(_object(expected).get(name))
        if not target or set(details) != set(target) | {"readSeconds"}:
            reasons.append(f"{name}: unexpected or missing detail fields.")
            continue
        if not bounded(details["readSeconds"], 600):
            reasons.append(f"{name}: invalid read duration or exceeded ten minutes.")
        for key, value in target.items():
            if key == "maxMeanError":
                valid = bounded(details[key], 1e-12)
            else:
                valid = equal_value(details[key], value)
            if not valid:
                reasons.append(f"{name}.{key}: reference mismatch.")
    return dict(s2_complete=complete, local_dev_check=not reasons, reasons=reasons,
                previousStagesComplete=summary.get("previousStagesComplete"))


def tuning_reference(document, count, offset=0):
    """Apply the S2 selection checks but only derive risks for the requested ranks."""
    counts, ids = reference_orders.select(document, reference_orders.Rules())
    data = reference_orders.dataset_counts(document, counts)
    data["uniqueIds"] = ids
    if len(ids) < 750:
        raise InputError("Too few distinct eligible orders.")
    expected = []
    permutation = reference_orders.seeded_order(len(ids), reference_orders.SEED)
    for rank, position in enumerate(permutation[offset:offset+count], offset+1):
        key = ids[position-1]
        n = len(document[key]["item_sequence"])
        _, high = reference_orders.recall(n, 0.03, 100000+rank)
        expected.append(dict(orderId=key, boxCount=n, highRiskCount=sum(high),
                             highRiskSequenceSum=sum(i for i, flag in enumerate(high, 1) if flag)))
    return {"data": data, "orders": expected}


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def vector(value, size, test):
    return isinstance(value, list) and len(value) == size and all(test(x) for x in value)


def same_mean(value, expected):
    return number(value) and value >= 0 and abs(value-float(expected)) <= 1e-9


def tuning_matches(details, rows):
    if set(_object(details)) != {"simpleRule", "choices"}:
        return False
    choices = details["choices"]
    if not isinstance(choices, list) or len(choices) != 4:
        return False
    table = [tuple((int(a), Fraction(str(b))) for a, b in zip(r["pallets"], r["erc"], strict=True))
             for r in rows]
    simple, oracle = reference_compare.tune(table)
    if details["simpleRule"] != reference_compare.FAMILIES[simple]:
        return False
    for item, expected in zip(choices, oracle, strict=True):
        if set(_object(item)) != {"method", "configIds", "meanErc", "tiedCount", "allMeans"}:
            return False
        ids = [reference_compare.LABELS[i] for i in expected["cols"]]
        means = item["allMeans"]
        if (item["method"] != expected["method"] or item["configIds"] != ids
                or not _number_equals(item["tiedCount"], expected["ties"])
                or not same_mean(item["meanErc"], expected["mean"])
                or not vector(means, 70, number)
                or not all(same_mean(x, y) for x, y in zip(means, expected["all"], strict=True))):
            return False
    return True


SUMMARY_FIELDS = set("""codeVersion computeVersion stage selectionMode previousStagesComplete
    startedJST status attempted reused remaining reviewRequired matlabVersion platform
    frameworkVersion priorSeconds logWarnings probes secondsBeforeExport resultZip""".split())
RECORD_FIELDS = set("""name status diagnostic details seconds stage computeVersion codeVersion
    matlabVersion platform frameworkVersion checkedJST attemptId interruptions halted""".split())
IDENTITY = ("orderId", "boxCount", "highRiskCount", "highRiskSequenceSum")


def check_tuning_stage(summary, version, expected, stage, checked_release=RELEASE, labels=None):
    """Check the full ordered evidence before returning the individual order rows."""
    timing = stage == "S4"
    count = {"S4": 10, "S5": 50, "S6": 200}[stage]
    labels = list(reference_compare.LABELS) if labels is None else labels
    jobs = ([f"o{i:03d}" for i in range(1, 201)]+["compare"] if stage == "S6" else
            [f"o{i:02d}" for i in range(1, count+1)]+([] if timing else ["tune"]))
    manifest = load_manifest()
    if (set(_object(summary)) != SUMMARY_FIELDS or version != checked_release or summary["codeVersion"] != version
            or summary["stage"] != stage or summary["status"] != "COMPLETE"
            or summary["computeVersion"] != manifest["stages"][stage]["computeVersion"]
            or summary["frameworkVersion"] != manifest["framework"]["version"]
            or not _number_equals(summary["reused"], 0) or not _number_equals(summary["remaining"], 0)
            or not _number_equals(summary["attempted"], len(jobs))
            or not _number_equals(summary["priorSeconds"], 0)
            or not all(isinstance(summary[k], str) and summary[k] for k in ("platform", "matlabVersion"))):
        raise ValueError("Expected a complete, fresh stage from this release.")
    probes = summary["probes"]
    if not isinstance(probes, list) or len(probes) != len(jobs):
        raise ValueError("Incorrect number of checks.")
    targets = _object(expected).get("orders")
    if not isinstance(targets, list) or len(targets) != count:
        raise ValueError("Missing independent input checks.")
    fields = set(IDENTITY) | {"configId", "issueCounts", "seconds"}
    fields |= {"readSeconds"} if timing else {"pallets", "erc"}
    rows = []
    attempts = set()
    for index, (name, probe) in enumerate(zip(jobs, probes, strict=True)):
        if (set(_object(probe)) != RECORD_FIELDS or probe["name"] != name or probe["status"] != "passed"
                or probe["halted"] is not False or not _number_equals(probe["interruptions"], 0)
                or not isinstance(probe["attemptId"], str) or not probe["attemptId"]
                or probe["attemptId"] in attempts or probe["diagnostic"] != ""
                or not number(probe["seconds"]) or probe["seconds"] < 0
                or any(probe[k] != summary[k] for k in ("stage", "codeVersion", "computeVersion",
                                                        "frameworkVersion", "matlabVersion", "platform"))):
            raise ValueError("Invalid checkpoint identity, order or status.")
        attempts.add(probe["attemptId"])
        details = probe["details"]
        if name == "compare":
            continue
        if name == "tune":
            if not tuning_matches(details, rows):
                raise ValueError("Tuning differs from the independent reference.")
            continue
        target = targets[index]
        if (set(_object(details)) != fields or set(_object(target)) != set(IDENTITY)
                or any(not equal_value(details[k], target[k]) for k in IDENTITY)
                or details["configId"] != labels
                or not vector(details["issueCounts"], len(labels), lambda x: _number_equals(x, 0))
                or not vector(details["seconds"], len(labels), lambda x: number(x) and x > 0)):
            raise ValueError("Invalid order identity, risk totals, fields, settings or timing.")
        if timing:
            if not bounded(details["readSeconds"], 600):
                raise ValueError("Invalid source duration.")
        elif (not vector(details["pallets"], len(labels), lambda x: number(x) and x > 0 and x == int(x))
              or not vector(details["erc"], len(labels), lambda x: number(x) and x >= 0)):
            raise ValueError("Invalid tuning measurements.")
        rows.append(details)
    return rows


def judge_tuning(summary, version, expected, stage, checked_release=RELEASE):
    verdict = {stage.lower()+"_complete": False, "local_dev_check": False, "reasons": [],
               "previousStagesComplete": _object(summary).get("previousStagesComplete")}
    try:
        rows = check_tuning_stage(summary, version, expected, stage, checked_release)
        if stage == "S4":
            times = [x for row in rows for x in row["seconds"]]
            mean = math.fsum(times)/len(times)
            read = math.fsum(row["readSeconds"] for row in rows)
            estimate = mean*1650+read
            decision = "proceed" if mean <= 3 else "review_speed_once" if mean <= 6 else "stop"
            verdict.update(meanSeconds=mean, maxSeconds=max(times), readSeconds=read,
                           estimatedS5Seconds=estimate, estimatedS5S6Hours=mean*5050/3600,
                           decision=decision, s5MayNeedContinuation=estimate > 400)
    except (TypeError, ValueError, ArithmeticError, KeyError, IndexError) as exc:
        verdict["reasons"].append(f"{stage}: {exc}" if type(exc) is ValueError
                                  else f"{stage}: malformed evidence.")
        return verdict
    verdict[stage.lower()+"_complete"] = True
    verdict["local_dev_check"] = True
    return verdict


def judge_s4(summary, version, expected):
    return judge_tuning(summary, version, expected, "S4")


def judge_s5(summary, version, expected, *, checked_release=RELEASE):
    return judge_tuning(summary, version, expected, "S5", checked_release)


GATE_METRICS = ("simpleMeanErc", "proposalMeanErc", "meanDifference",
                "bootstrapLow", "bootstrapHigh", "tLow", "tHigh")


def gate_catalog():
    raw = read_member(FROZEN)
    if sha(raw) != FROZEN_SHA:
        raise ValueError("Frozen selection changed.")
    settings = json.loads(raw)
    labels = ["B0"]+[k for m in settings["methods"] for k in m["configIds"]]
    return labels, settings["simpleRule"]


def gate_table(rows):
    return [tuple((int(p), Fraction(str(e))) for p, e in zip(row["pallets"], row["erc"], strict=True))
            for row in rows]


def gate_comparisons(table, labels, simple_rule, ids):
    """Recompute paired decisions in the 17-column order, without tuning again."""
    if len(table) != 200 or len(ids) != 200 or len(labels) != 17:
        raise ValueError("Expected 200 gate rows and 17 settings.")
    selected = [dict(cols=range(i, i+4)) for i in (1, 5, 9, 13)]
    tuned = (("B1", "B2").index(simple_rule), selected)
    results = []
    for i, decisions in enumerate(reference_compare.decisions(table, tuned)):
        values = reference_compare.summary(table, decisions)
        details = dict(orderId=list(ids), simpleConfigId=[], simplePallets=[], simpleErc=[],
                       proposalConfigId=[], proposalPallets=[], proposalErc=[], difference=[], overLimit=[])
        for row, (s, p, over, difference) in zip(table, decisions, strict=True):
            for key, index in (("simple", s), ("proposal", p)):
                details[key+"ConfigId"].append(labels[index])
                details[key+"Pallets"].append(row[index][0])
                details[key+"Erc"].append(float(row[index][1]))
            details["difference"].append(float(difference))
            details["overLimit"].append(over)
        results.append(dict(budget=("loose", "tight")[i//2], proposal=("M1R", "M1")[i % 2],
                            simpleRule=simple_rule, orderCount=len(table),
                            **dict(zip(GATE_METRICS, values[:7], strict=True)),
                            overLimitCount=values[7], orders=details))
    return results


def gate_conditions(comparisons, violations):
    main = comparisons[0]
    high, count = main["bootstrapHigh"], main["overLimitCount"]
    return dict(violations=violations, looseBootstrapHigh=high, differenceBelowZero=high < 0,
                looseOverLimitCount=count, overLimitWithinFour=count <= 4,
                conditions2to4=violations == 0 and high < 0 and count <= 4)


def comparison_matches(actual, expected):
    if set(_object(actual)) != set(expected) or set(_object(actual["orders"])) != set(expected["orders"]):
        return False
    for key, value in expected.items():
        if key in GATE_METRICS:
            if not number(actual[key]) or abs(actual[key]-value) > 1e-9:
                return False
        elif key != "orders" and not equal_value(actual[key], value):
            return False
    for key, values in expected["orders"].items():
        column = actual["orders"][key]
        if key in ("simpleErc", "proposalErc", "difference"):
            if not vector(column, 200, number) or any(
                    abs(a-b) > 1e-9 for a, b in zip(column, values, strict=True)):
                return False
        elif not equal_value(column, values):
            return False
    return True


def judge_s6(summary, version, expected, *, checked_release=RELEASE):
    """A valid comparison may fail the decision criteria without failing the run."""
    verdict = dict(s6_complete=False, local_dev_check=False, reasons=[],
                   previousStagesComplete=_object(summary).get("previousStagesComplete"))
    try:
        labels, simple_rule = gate_catalog()
        rows = check_tuning_stage(summary, version, expected, "S6", checked_release, labels)
        details = summary["probes"][-1]["details"]
        if (set(_object(details)) != {"comparisons"} or
                not vector(details["comparisons"], 4, lambda c: isinstance(c, dict))):
            raise ValueError("Invalid comparison fields.")
        results = gate_comparisons(gate_table(rows), labels, simple_rule, [r["orderId"] for r in rows])
        if not all(comparison_matches(a, b) for a, b in zip(details["comparisons"], results, strict=True)):
            raise ValueError("Comparison differs from the independent reference.")
        gate = gate_conditions(results, sum(sum(r["issueCounts"]) for r in rows))
    except (ArithmeticError, TypeError, KeyError, IndexError, ValueError, OSError):
        verdict["reasons"].append("S6: invalid gate evidence or reference mismatch.")
        return verdict
    verdict.update(s6_complete=True, local_dev_check=True, gate=gate)
    return verdict


def judge_s7(summary, version, expected):
    from recall_report import validate
    verdict = dict(s7_complete=False, local_dev_check=False, reasons=[],
                   previousStagesComplete=_object(summary).get("previousStagesComplete"))
    try:
        gate = validate(summary, version, expected)
    except Exception as exc:
        # A comparison failure must still leave the original result archive available.
        reason = str(exc) if type(exc) is ValueError else type(exc).__name__
        verdict["reasons"].append("S7: "+reason)
        return verdict
    verdict.update(s7_complete=True, local_dev_check=True, gate=gate)
    return verdict


def judge_s8(summary, version, expected):
    from cell_report import validate
    verdict = dict(s8_complete=False, local_dev_check=False, reasons=[],
                   previousStagesComplete=_object(summary).get("previousStagesComplete"))
    try:
        if len(expected["orders"]) != 200:
            raise ValueError("Expected only the gate partition.")
        validate(summary, version)
    except Exception as exc:
        verdict["reasons"].append("S8: "+(str(exc) if type(exc) is ValueError else type(exc).__name__))
        return verdict
    verdict.update(s8_complete=True, local_dev_check=True,
                   allWithinLimits=all(p["details"]["matched"] for p in summary["probes"][5:]))
    return verdict


def judge_s9(summary, version, expected):
    from flow_report import validate
    verdict = dict(s9_complete=False, local_dev_check=False, reasons=[],
                   previousStagesComplete=_object(summary).get("previousStagesComplete"))
    try:
        gate = validate(summary, version, stage_versions()["S9"], expected)
    except Exception as exc:
        verdict["reasons"].append("S9: "+(str(exc) if type(exc) is ValueError else type(exc).__name__))
        return verdict
    verdict.update(s9_complete=True, local_dev_check=True, gate=gate)
    return verdict


def prepare_flow(source, code, case, digest):
    """One launch per series. Keep the reference outside the release input tree."""
    import reference_flow_gate as ref
    series = ref.SERIES
    if (f'series = "{series}";' not in (code/"src"/"+rap"/"flowAttempts.m").read_text(encoding="ascii")
            or series not in ("gate", "repeat") or RELEASE != ref.FLOW_RELEASE):
        raise InputError("Only the frozen S9 release may start an evaluation.")
    if any((ROOT/"dist").glob(f"T2_{RELEASE}_S9_local_results*.zip")):
        raise InputError("An S9 bundle already exists. Do not start another evaluation.")
    archive = ROOT/"dist"/f"p1_code_{RELEASE}.zip"
    if archive.resolve() != archive or not archive.is_file() or file_digest(archive) != digest:
        raise InputError("Save the matching release archive before S9.")
    lock = case.parent/("S9-"+series+".lock")
    try:
        with lock.open("x", encoding="ascii") as out:
            print(case.name, digest, file=out)
    except FileExistsError as exc:
        raise InputError("An S9 attempt exists. Recover its checkpoints in place.") from exc
    folder = code/"out"/"flow-reference"
    ref.export(ref.dataset(source, series), series, folder)
    return folder


def judge_s10(summary,version,expected):
    import exception_report as report
    import reference_gate4 as control
    verdict = dict(s10_complete=False,local_dev_check=False,reasons=[],
                   previousStagesComplete=_object(summary).get("previousStagesComplete"))
    try:
        gate = report.validate(summary,version,stage_versions()["S10"],expected)
        regression = json.loads((expected/"regression.json").read_bytes())
        if regression!=control.prior_certificate():
            raise ValueError("Unverified disabled or heavy-enabled history.")
    except Exception as exc:
        verdict["reasons"].append("S10: "+(str(exc) if isinstance(exc,ValueError) else type(exc).__name__))
        return verdict
    verdict.update(s10_complete=True,local_dev_check=True,gate=gate,regression=regression)
    return verdict


def prepare_exceptions(source,code,case,digest):
    """Reserve one evaluation only after the fixed regressions and code checks."""
    import reference_gate4 as control
    import exception_report as report
    series = control.ACTIVE
    if (RELEASE!=control.RELEASE or series!="repeat" or
            report.REPEAT_COMPUTE!=stage_versions()["S10"] or
            f'series = "{series}";' not in (code/"src"/"+rap"/"gate4Attempt.m").read_text(encoding="ascii")):
        raise InputError("Only the frozen S10 release can launch this evaluation.")
    archive = ROOT/"dist"/f"p1_code_{RELEASE}_repeat.zip"
    if archive.resolve()!=archive or not archive.is_file() or file_digest(archive)!=digest:
        raise InputError("Save and verify the S10 code archive before launching.")
    first = archive.parent/f"T2_{RELEASE}_S10_local_results.zip"
    prior = case.parent/"S10-gate.lock"
    if (set(archive.parent.glob(f"T2_{RELEASE}_S10_local_results*.zip"))!={first}
            or first.resolve()!=first or file_digest(first)!=report.FIRST_ARCHIVE
            or prior.resolve()!=prior or not prior.is_file()
            or prior.read_text(encoding="ascii").split()[1:]!=[report.FIRST_CODE]):
        raise InputError("Require the original S10 evidence and no second result.")
    _,earlier = report.open_bundle(first)
    if earlier["qualified"] or earlier["series"]!=control.SERIES:
        raise InputError("An unsuccessful original S10 is required.")
    receipt = ROOT/"out"/"autopilot"/"v45-regression-repeat.json"
    if (receipt.resolve()!=receipt or not receipt.is_file() or
            json.loads(receipt.read_bytes())!=control.prior_certificate()):
        raise InputError("Verify the 20 disabled and 20 heavy-enabled histories first.")
    lock = case.parent/("S10-"+series+".lock")
    try:
        with lock.open("x",encoding="ascii") as f:
            print(case.name,digest,file=f)
    except FileExistsError as exc:
        raise InputError("S10 attempt exists. Resume from retained checkpoints in place.") from exc
    folder = code/"out"/"exception-reference"
    control.export(control.gen.dataset(source,series),series,folder)
    shutil.copyfile(receipt,folder/"regression.json")
    return folder


FLOW_PILOTS = {"S14":360,"S15":280,"S16":10}
PILOTS = {"S11":"E1","S12":"E2","S13":"E4","S14":"E3","S15":"E5","S16":"E8"}


def prepare_pilot(code):
    """Stage just the authenticated tuning rows. No raw order file in a pilot copy."""
    import reference_pallet as reference
    source = reference.tuning()
    data = reference.manifest(source)
    if sha(data)!=reference.TUNING_SHA:
        raise InputError("The fixed tuning input differs.")
    folder = code/"out"
    folder.mkdir(exist_ok=True)
    if folder.resolve()!=folder:
        raise InputError("Unexpected pilot destination.")
    with (folder/"pilot_tuning.json").open("xb") as f:
        f.write(data)
    return [len(source[k]) for k in range(1,51)]


def judge_pilot(summary,version,expected):
    stage = _object(summary).get("stage")
    if stage in FLOW_PILOTS:
        from flow_pilot_report import validate
    else:
        from pallet_report import validate
    ok = False
    reasons = []
    try:
        if stage not in PILOTS or version!=RELEASE:
            raise ValueError("Not a current pilot.")
        validate(summary,stage,stage_versions()[stage],expected,version)
        ok = True
    except Exception as ex:
        reasons.append("Pilot check failed: "+(str(ex) if isinstance(ex,ValueError) else type(ex).__name__))
    flag = stage.lower()+"_complete" if stage in PILOTS else "pilot_complete"
    return {flag:ok,"label":"pilot","group":"tuning","local_dev_check":ok,"reasons":reasons,
            "previousStagesComplete":_object(summary).get("previousStagesComplete")}


def judge_search(summary,version,expected):
    import search_report
    reasons = []
    try:
        if version!=RELEASE:
            raise ValueError("Not the current local search pilot.")
        search_report.validate(summary,version,expected)
    except Exception as ex:
        reasons.append("S19 verification failed. "+(str(ex) if isinstance(ex,ValueError) else type(ex).__name__))
    return dict(s19_complete=not reasons,label="pilot",group="tuning",local_dev_check=not reasons,
                previousStagesComplete=_object(summary).get("previousStagesComplete"),reasons=reasons)


def judge_s17(summary,version,expected):
    from warehouse_model_report import validate
    reasons = []
    try:
        if version!=RELEASE:
            raise ValueError("Not the active E7 release")
        validate(summary,version,stage_versions()["S17"],expected)
    except Exception as exc:
        reasons.append("S17 verification failed. "+(str(exc) if isinstance(exc,ValueError) else type(exc).__name__))
    return dict(s17_complete=not reasons,local_dev_check=not reasons,reasons=reasons,
                previousStagesComplete=_object(summary).get("previousStagesComplete"))


def judge_s18(summary,version,expected):
    from weak_spot_report import validate
    reasons = []
    try:
        validate(summary,version,stage_versions()["S18"],expected)
    except Exception as exc:
        reasons.append("S18 verification failed. "+(str(exc) if isinstance(exc,ValueError) else type(exc).__name__))
    return dict(s18_complete=not reasons,local_dev_check=not reasons,reasons=reasons,
                previousStagesComplete=_object(summary).get("previousStagesComplete"))


JUDGES = {"S1": judge_s1, "S2": judge_s2, "S4": judge_s4, "S5": judge_s5, "S6": judge_s6, "S7": judge_s7, "S8": judge_s8,
          "S9": judge_s9, "S10": judge_s10, "S11": judge_pilot, "S12": judge_pilot, "S13": judge_pilot,
          "S14": judge_pilot, "S15": judge_pilot, "S16": judge_pilot, "S17": judge_s17, "S18": judge_s18,
          "S19": judge_search}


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


def continue_station(stage, cmd, code, env, output, timeout, version, rc, timed_out, timer):
    """Continue a budget break in place. Never restart a failed or completed job."""
    used = 0
    while not timed_out:
        archive, summary, problems = collect_result(code, stage, version)
        if problems or summary.get("status") != "CONTINUE":
            break
        slots = summary["probes"]
        finished = [p for p in slots if p]
        names = [f"x{k:02d}" for k in range(1, 7)]+[f"r{k:02d}" for k in range(1, 21)]+["gate"]
        if stage == "S8":
            names = [f"c{k:02d}" for k in range(1, 6)]+[f"r{k:02d}" for k in range(1, 21)]
        if stage == "S9":
            names = [f"f{k:02d}" for k in range(1, 21)]+["gate"]
        if stage == "S10":
            from gate4_cases import NAMES
            names = [*NAMES,"gate"]
        if stage=="S17":
            from reference_execution import NAMES as execution_names
            names = execution_names
        elif stage=="S18":
            from reference_scenarios import JOBS
            names = JOBS
        elif stage in FLOW_PILOTS:
            names = [f"w{k:03d}" for k in range(1,FLOW_PILOTS[stage]+1)]
        elif stage in PILOTS or stage=="S19":
            names = [f"o{k:03d}" for k in range(1,51)]
        left = int(timeout-(time.perf_counter()-timer))
        if (len(slots) != len(names) or not used < len(finished) < len(names) or left < 1
                or summary.get("reused") != used or summary["remaining"] != len(names)-len(finished)
                or any(p.get("status") != "passed" or p["name"] != names[i]
                       or p.get("details", {}).get("issues") for i, p in enumerate(finished))):
            break
        used = len(finished)
        saved = code.parent/"partial"
        saved.mkdir(exist_ok=True)
        if saved.resolve() != saved or (saved/archive.name).exists():
            raise InputError("Unexpected partial archive destination.")
        archive.rename(saved/archive.name)
        output.write(f"Resuming {stage} after {used} completed jobs.\n".encode())
        output.flush()
        rc, timed_out = run_batch(cmd, code, env, output, left)
    return rc, timed_out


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
    reference = placement = original_after = None
    if args.stage=="S19":
        import search_report
        source = search_report.INPUT
        expected_digest = search_report.TUNING_SHA
    elif args.stage=="S17":
        import reference_execution as execution
        source = execution.SOURCE
        expected_digest = execution.ARCHIVE
    elif args.stage=="S18":
        import reference_scenarios as proposals
        source = proposals.FOLDER/"ai_scenarios.json"
        expected_digest = proposals.HASHES["ai"]
    else:
        source = ROOT / "data" / "raw" / DATA_NAME
        expected_digest = DATA_SHA256
    timer = time.perf_counter()
    with log.open("xb") as output:
        try:
            binary = build_bytes()
            verify(binary)
            code_hash = sha(binary)
            compute_version = stage_versions()[args.stage]
            code = ready(case, binary)
            if args.stage != "S1":
                if args.stage=="S19":
                    reference = search_report.tuning(destination=code)
                    placement = "tuning-only"
                elif args.stage=="S17":
                    reference = execution.stage_inputs(code)
                    placement = "archived-S9"
                elif args.stage=="S18":
                    proposals.panels()
                    reference = dict(proposals.HASHES)
                    placement = "synthetic-only"
                elif args.stage in PILOTS:
                    reference = prepare_pilot(code)
                    placement = "tuning-only"
                elif args.stage == "S10":
                    reference = prepare_exceptions(source, code, case, code_hash)
                elif args.stage == "S9":
                    reference = prepare_flow(source, code, case, code_hash)
                else:
                    reference = preflight(source) if args.stage == "S2" else preflight(source, args.stage)
                if args.stage not in PILOTS and args.stage not in ("S17","S18","S19"):
                    placement = stage_data(source, case)
            else:
                count = expected_tests()
            env = os.environ.copy()
            env.update(TEMP=str(case / "tmp"), TMP=str(case / "tmp"),
                       MATLAB_PREFDIR=str(case / "prefs"))
            env.pop("MATLABPATH", None)
            cmd = [str(exe), "-wait", "-sd", str(code), "-batch", f"START_HERE('{args.stage}')"]
            rc, timed_out = run_batch(cmd, code, env, output, args.timeout_seconds)
            if args.stage in ("S7", "S8", "S9", "S10","S17","S18","S19") or args.stage in PILOTS:
                rc, timed_out = continue_station(args.stage, cmd, code, env, output, args.timeout_seconds,
                                           compute_version, rc, timed_out, timer)
        except InputError as exc:
            problems.append(str(exc))
            output.write((problems[-1] + "\n").encode("utf-8"))
        except Exception as exc:
            system_code = getattr(exc, "winerror", None)
            problems.append(f"Preparation or MATLAB launch failed ({type(exc).__name__}, "
                            f"Windows error {system_code}).")
            output.write((problems[-1] + "\n").encode("utf-8"))
        finally:
            if args.stage != "S1" and reference is not None:
                try:
                    original_after = file_digest(source)
                except OSError:
                    original_after = None
    if not problems:
        archive, summary, problems = collect_result(case / "p1", args.stage, compute_version)
    if reference is not None and original_after != expected_digest:
        problems.append("Original stage input changed or could not be verified after the run.")

    verdict = judge(summary, RELEASE, reference if args.stage != "S1" else count, args.stage)
    if timed_out:
        problems.append(f"Batch timed out after {args.timeout_seconds} seconds.")
    if (args.stage in ("S6", "S7", "S8", "S9", "S10","S17","S18","S19") or args.stage in PILOTS) and rc != 0:
        problems.append(f"{args.stage} requires a successful MATLAB exit.")
    if problems:
        verdict.pop("gate", None)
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
    if args.stage != "S1":
        proof.update(inputPlacement=placement,
                     inputSha256Before=expected_digest if reference is not None else None,
                     inputSha256After=original_after)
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
