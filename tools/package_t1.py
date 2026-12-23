"""Build a deterministic T1 code archive. Strict allowlist, no data directory."""
from __future__ import annotations

import hashlib
import io
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RELEASE = "v04"
NAME = f"p1_code_{RELEASE}.zip"
# ZIP clocks have two-second resolution. Fixed JST wall times keep rebuilds identical.
ZIP_TIME = {"v01": (2026, 12, 24, 0, 0, 0), "v02": (2026, 12, 24, 1, 48, 0),
            "v03": (2026, 12, 24, 2, 27, 0), "v04": (2026, 12, 24, 4, 0, 0)}
FILES = (
    "START_HERE.m",
    "README.md",
    "src/+rap/config.m",
    "src/+rap/nextStates.m",
    "src/+rap/probeS1.m",
    "src/+rap/S1Store.m",
    "src/+rap/runS1.m",
    "src/+rap/s1Budget.m",
    "src/+rap/s1Failure.m",
    "src/+rap/s1Summary.m",
    "src/+rap/s1TestReport.m",
    "src/+rap/parseMemory.m",
    "src/+rap/readMemory.m",
    "src/+rap/readTextFile.m",
    "src/+rap/validateBox.m",
    "src/+rap/validateEvent.m",
    "tests/contractsTest.m",
    "tests/recoveryTest.m",
    "tests/fixtures/transitions.json",
    "docs/data_model.md",
    "docs/review_v04.md",
    "docs/genai/log.md",
    "tools/transitions.py",
    "tools/verify_t1.py",
    "tools/package_t1.py",
    "tools/run_local.py",
)


def read_member(member):
    path = ROOT / member
    if path.resolve(strict=True) != path or path.stat().st_size > 128 * 1024:
        raise ValueError(f"Refusing redirected or oversized member {member}")
    content = path.read_bytes()
    if b"\r" in content:
        raise ValueError(f"Carriage return in {member}. Use LF line endings.")
    if not content.decode("utf-8").strip() or b"\0" in content:
        raise ValueError(f"Not a nonempty UTF-8 source file: {member}")
    return content


def missing_matlab_files():
    sources = {p.relative_to(ROOT).as_posix()
               for folder in ("src", "tests")
               for p in (ROOT / folder).rglob("*.m") if p.is_file()}
    return sorted(sources.difference(FILES))


def build_bytes():
    missing = missing_matlab_files()
    if missing:
        raise ValueError(f"MATLAB files missing from the release allowlist: {missing}")
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as z:
        for name in FILES:
            item = zipfile.ZipInfo(name, ZIP_TIME[RELEASE])
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            z.writestr(item, read_member(name), compress_type=zipfile.ZIP_DEFLATED)
    return stream.getvalue()


def verify(payload):
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        if tuple(z.namelist()) != FILES or z.testzip() is not None:
            raise ValueError("Archive manifest or CRC mismatch")
        for member in FILES:
            if z.read(member) != read_member(member):
                raise ValueError(f"Source differs for {member}")


def main():
    binary = build_bytes()
    verify(binary)
    destination = ROOT / "dist" / NAME
    destination.parent.mkdir(exist_ok=True)
    if destination.parent.resolve() != ROOT / "dist":
        raise ValueError("Unexpected dist path")
    if destination.exists():
        if destination.read_bytes() != binary:
            raise FileExistsError("Retain the previous release and bump the version.")
    else:
        with destination.open("xb") as f:
            f.write(binary)
    saved = destination.read_bytes()
    verify(saved)
    print(f"{destination} | {len(FILES)} members | {len(saved)} bytes")
    print("SHA-256", hashlib.sha256(saved).hexdigest())
    print("CRC and per-file source comparison passed. MATLAB not executed.")


if __name__ == "__main__":
    main()
