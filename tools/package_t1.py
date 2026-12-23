"""Build a deterministic T1 code archive. Strict allowlist, no data directory."""
from __future__ import annotations

import hashlib
import io
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
NAME = "p1_code_v01.zip"
FILES = (
    "START_HERE.m",
    "README.md",
    "src/+rap/config.m",
    "src/+rap/nextStates.m",
    "src/+rap/probeS1.m",
    "src/+rap/validateBox.m",
    "src/+rap/validateEvent.m",
    "tests/contractsTest.m",
    "tests/fixtures/transitions.json",
    "docs/data_model.md",
    "docs/genai/log.md",
    "tools/transitions.py",
    "tools/verify_t1.py",
    "tools/package_t1.py",
)


def read_member(member):
    path = ROOT / member
    if path.resolve(strict=True) != path or path.stat().st_size > 128 * 1024:
        raise ValueError(f"Refusing redirected or oversized member {member}")
    content = path.read_bytes()
    if not content.decode("utf-8").strip() or b"\0" in content:
        raise ValueError(f"Not a nonempty UTF-8 source file: {member}")
    return content


def build_bytes():
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as z:
        for name in FILES:
            item = zipfile.ZipInfo(name, (2026, 12, 24, 0, 0, 0))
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
