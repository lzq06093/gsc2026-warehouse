"""Verify a local S5 evidence bundle and optionally freeze a single selection."""
from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import re
from zipfile import BadZipFile, ZipFile

from package_t1 import FILES, RELEASE, ROOT, build_bytes, stage_versions
from reference_orders import ids_digest
import run_local


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate JSON key.")
    return result


def read_json(data):
    result = json.loads(data, object_pairs_hook=unique_object)
    require(isinstance(result, dict), "Expected an evidence object.")
    return result


def members(z):
    names = z.namelist()
    require(len(set(names)) == len(names) and z.testzip() is None, "Duplicate or corrupt ZIP member.")
    require(all(re.fullmatch(r"[A-Za-z0-9_.-]+", n) for n in names), "Unexpected member name.")
    return set(names)


def verify_code(digest):
    # An append-only log update after freezing may change the current rebuild.
    if run_local.sha(build_bytes()) == digest:
        return
    saved = ROOT / "dist" / f"p1_code_{RELEASE}.zip"
    require(saved.is_file() and saved.resolve() == saved, "Verified release ZIP required.")
    binary = saved.read_bytes()
    require(run_local.sha(binary) == digest, "Release checksum mismatch.")
    with ZipFile(io.BytesIO(binary)) as z:
        require(tuple(z.namelist()) == FILES and z.testzip() is None, "Invalid release ZIP.")
        for name in FILES:
            current = (ROOT/name).read_bytes()
            old = z.read(name)
            require(current == old or (name == "docs/genai/log.md" and current.startswith(old)),
                    "Release source mismatch.")


def verified_result(payload):
    with ZipFile(io.BytesIO(payload)) as outer:
        names = members(outer)
        require(len(names) == 4 and "SHA256SUMS.txt" in names, "Invalid evidence member list.")
        checks = outer.read("SHA256SUMS.txt").decode("utf-8").splitlines()
        expected = [run_local.sha(outer.read(n))+"  "+n for n in names-{"SHA256SUMS.txt"}]
        require(sorted(checks) == sorted(expected), "Evidence checksum mismatch.")
        records = [n for n in names if n.startswith("run-") and n.endswith(".json")]
        require(len(records) == 1, "Missing run record.")
        proof = read_json(outer.read(records[0]))
        run_id = proof.get("run_id")
        archive = proof.get("result_zip")
        require(isinstance(run_id, str) and run_id and isinstance(archive, str) and
                names == {f"run-{run_id}.json", f"batch-{run_id}.log", archive, "SHA256SUMS.txt"} and
                archive.startswith(f"results_{RELEASE}_S5_") and archive.endswith("_JST.zip"),
                "Run and archive identity mismatch.")
        require(proof.get("stage") == "S5" and proof.get("codeVersion") == RELEASE and
                proof.get("computeVersion") == stage_versions()["S5"] and
                proof.get("local_dev_check") is True and proof.get("s5_complete") is True and
                proof.get("timed_out") is False and proof.get("official") is False and
                proof.get("reasons") == [] and run_local._number_equals(proof.get("matlab_exit"), 0),
                "Expected fresh, successful local S5 evidence.")
        require(proof.get("inputSha256Before") == proof.get("inputSha256After") == run_local.DATA_SHA256,
                "Input checksum mismatch.")
        verify_code(proof.get("codeZipSha256"))
        with ZipFile(io.BytesIO(outer.read(archive))) as inner:
            files = members(inner)
            require("summary.json" in files and run_local.DATA_NAME not in files, "Invalid result ZIP.")
            summary = read_json(inner.read("summary.json"))
    require(summary.get("resultZip") == archive and all(
        proof.get(k) == summary.get(k) for k in ("stage", "codeVersion", "computeVersion",
                                                "matlabVersion", "platform", "previousStagesComplete")),
        "Result and run metadata differ.")
    return proof, summary


def frozen_bytes(bundle):
    payload = Path(bundle).read_bytes()
    proof, summary = verified_result(payload)
    expected = run_local.preflight(ROOT / "data" / "raw" / run_local.DATA_NAME, "S5")
    verdict = run_local.judge_s5(summary, RELEASE, expected)
    require(verdict["local_dev_check"] is True, "Independent S5 verification failed.")
    ids = [r["orderId"] for r in expected["orders"]]
    tune = summary["probes"][-1]["details"]
    methods = [{k: choice[k] for k in ("method", "configIds", "meanErc", "tiedCount")}
               for choice in tune["choices"]]
    record = dict(schema="frozen_p1/1", codeVersion=proof["codeVersion"],
                  codeZipSha256=proof["codeZipSha256"], computeVersion=proof["computeVersion"],
                  matlabVersion=proof["matlabVersion"], platform=proof["platform"],
                  resultBundleSha256=run_local.sha(payload), dataSha256=proof["inputSha256After"],
                  orderCount=len(ids), orderIdsSha256=ids_digest(ids), meanRecallRate=0.03,
                  recallLabel="synthetic recall probabilities", palletLimit="B0 pallets + 1",
                  simpleRule=tune["simpleRule"], methods=methods)
    return (json.dumps(record, indent=2, ensure_ascii=False, allow_nan=False)+"\n").encode("utf-8")


def freeze(bundle, write=False):
    content = frozen_bytes(bundle)
    target = ROOT / "config" / "frozen_p1.json"
    require(target.resolve() == target, "Refusing a redirected destination.")
    if write:
        target.parent.mkdir(exist_ok=True)
        try:
            with target.open("xb") as output:
                output.write(content)
        except FileExistsError:
            pass
    if target.exists():
        require(target.read_bytes() == content, "Existing settings differ. No overwrite permitted.")
        return "Verified S5 and matching settings."
    return "Verified S5. No existing settings to compare."


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--write", action="store_true", help="Create settings only if absent")
    args = parser.parse_args(argv)
    try:
        print(freeze(args.bundle, args.write))
    except (OSError, BadZipFile, ValueError, KeyError, TypeError, RuntimeError) as exc:
        parser.exit(1, f"Freeze rejected ({type(exc).__name__}): {exc}\n")


if __name__ == "__main__":
    main()
