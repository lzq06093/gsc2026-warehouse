"""Independent transcription of planning document 03, section 5, for T1."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/transitions.json"
BOX = ("Received", "Stored", "InTransit", "Staged", "OnPallet", "Buffered",
       "Loaded", "Held", "Shipped", "Returned")
PALLET = ("Open", "Closed", "Loaded", "Shipped")
# Record allowed pairs by destination to avoid copying the switch layout.
SOURCES = {
    "Stored": {"Received"},
    "InTransit": {"Received", "Stored", "Staged", "OnPallet", "Buffered"},
    "Returned": {"InTransit"},
    "Staged": {"InTransit"},
    "OnPallet": {"Staged", "Buffered"},
    "Buffered": {"OnPallet"},
    "Loaded": {"OnPallet"},
    "Shipped": {"Loaded"},
    "Held": {"Loaded"},
}


def reference():
    box = [[src in SOURCES.get(dst, set()) for dst in BOX] for src in BOX]
    forward = set(zip(PALLET, PALLET[1:]))
    recall = forward | {("Closed", "Open")}
    return {
        "boxStates": list(BOX),
        "automaticBox": box,
        "palletStates": list(PALLET),
        "normalPallet": [[(a, b) in forward for b in PALLET] for a in PALLET],
        "recallPallet": [[(a, b) in recall for b in PALLET] for a in PALLET],
    }


if __name__ == "__main__":
    FIXTURE.parent.mkdir(exist_ok=True, parents=True)
    value = reference()
    if FIXTURE.exists():
        if json.loads(FIXTURE.read_text(encoding="utf-8")) != value:
            raise SystemExit("Fixture changed. Review before replacing it.")
    else:
        with FIXTURE.open("x", encoding="utf-8", newline="\n") as f:
            json.dump(value, f, indent=2)
            f.write("\n")
    print("Verified 100 box pairs and 32 pallet/context pairs.")
