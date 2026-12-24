"""Opt-in Windows Job Object check using only owned, bounded Python children.

This check is deliberately separate from offline acceptance. No MATLAB is used.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from windows_job import run_batch

SCRIPT = Path(__file__).resolve()
MAX_LIFE = 45


def command(mode, folder, label):
    return [sys._base_executable, "-B", str(SCRIPT), mode, str(folder), label]


def child(folder, label, tree=False):
    import msvcrt

    lock = folder / (label + ".lock")
    with lock.open("w+b") as handle:
        handle.write(b"x")
        handle.flush()
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        (folder / (label + ".ready")).write_text("ready", encoding="utf-8")
        if tree:
            subprocess.Popen(command("child", folder, label + "-leaf"),
                             creationflags=subprocess.CREATE_NO_WINDOW)
        time.sleep(MAX_LIFE)


def alive(folder, label):
    import msvcrt

    if not (folder / (label + ".ready")).is_file():
        return None
    with (folder / (label + ".lock")).open("r+b") as handle:
        try:
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            return True
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        return False


def expect_state(folder, labels, expected, timeout=10):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if all(alive(folder, label) is expected for label in labels):
            return
        time.sleep(0.05)
    raise RuntimeError("Owned child locks did not reach the expected state")


def launcher(folder, label, timeout):
    with (folder / (label + ".log")).open("wb") as log:
        return run_batch(command("tree", folder, label), folder, os.environ.copy(),
                         log, timeout)


def check(folder):
    witness = subprocess.Popen(command("child", folder, "witness"),
                               creationflags=subprocess.CREATE_NO_WINDOW)
    owner = None
    try:
        expect_state(folder, ["witness"], True)
        # The owner exposes ready locks before the timeout; observe live children first.
        owner = subprocess.Popen(command("timeout-owner", folder, "timeout"),
                                 creationflags=subprocess.CREATE_NO_WINDOW)
        expect_state(folder, ["timeout", "timeout-leaf"], True)
        owner.wait(timeout=20)
        if owner.returncode != 0:
            raise RuntimeError("Timeout owner failed")
        expect_state(folder, ["timeout", "timeout-leaf"], False)
        expect_state(folder, ["witness"], True)
        owner = subprocess.Popen(command("owner", folder, "abrupt"),
                                 creationflags=subprocess.CREATE_NO_WINDOW)
        expect_state(folder, ["abrupt", "abrupt-leaf"], True)
        owner.kill()
        owner.wait(timeout=10)
        expect_state(folder, ["abrupt", "abrupt-leaf"], False)
        expect_state(folder, ["witness"], True)
        return {"timeout_tree_ended": True, "unrelated_survived": True,
                "owner_exit_tree_ended": True}
    finally:
        if owner is not None and owner.poll() is None:
            owner.kill()
            owner.wait(timeout=10)
        witness.terminate()
        witness.wait(timeout=10)


def main():
    if os.name != "nt":
        print("Windows only; no check was run.")
        return 2
    if len(sys.argv) == 4:
        mode, folder, label = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
        if mode in ("child", "tree"):
            child(folder, label, mode == "tree")
            return 0
        rc, timed_out = launcher(folder, label, 8 if mode == "timeout-owner" else 30)
        return 0 if mode == "timeout-owner" and timed_out and rc == 124 else 1
    out = SCRIPT.parents[1] / "out"
    if out.resolve() != out:
        raise ValueError("Redirected output folder")
    out.mkdir(exist_ok=True)
    result = {"passed": False}
    try:
        with TemporaryDirectory(dir=out, prefix="windows-job-") as folder:
            result.update(check(Path(folder)))
        result["passed"] = True
    except Exception as exc:
        # Store no usernames, absolute paths or process identifiers.
        result["error_type"] = type(exc).__name__
    target = out / ("windows_job_check_" + str(time.time_ns()) + ".json")
    with target.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(target.name)
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
