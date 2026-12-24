"""Independent loading sequences and synthetic end-to-end witnesses for P1 T5."""
from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path

from reference_orders import seeded_order
from reference_packing import box_id
from reference_erc import weighted_order

EXPECTED = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "methods_expected.json"
WRONG_RULES = ("volume", "ignore_height", "descending_id", "small_first",
               "floor", "no_minimum", "even", "reverse", "front")


def catalog():
    rows = [("B0", "B0", 0, 0, 0)]
    for j in range(1, 9):
        rows.append((f"B1-{j}", "B1", j/8, 0, 0))
    for method, values in (("B2", [10, 25, 50, 75, 100, 150, 200, 400]),
                           ("M1", [100, 200, 350, 500, 750, 1000, 1500, 2000])):
        for j, v in enumerate(values, 1):
            rows.append((f"{method}-{j}", method, 0, v if method == "M1" else 0, v if method == "B2" else 0))
    pairs = [(0, 500), (0, 2000)]
    pairs.extend((t, v) for t in (0.5, 1) for v in (500, 1000, 2000))
    rows.extend((f"M1R-{j}", "M1R", t, v, 0) for j, (t, v) in enumerate(pairs, 1))
    return tuple(rows)


def loading(rows, eighths, wrong=""):
    """Group by footprint, then height. Resolve each group by its original ID."""
    buckets = defaultdict(lambda: defaultdict(list))
    for i, (number, x, y, h, _) in enumerate(rows, 1):
        size = x*y*h if wrong == "volume" else x*y
        buckets[size][0 if wrong == "ignore_height" else h].append((box_id(number), i))
    base = []
    for size in sorted(buckets, reverse=True):
        for height in sorted(buckets[size], reverse=True):
            pairs = sorted(buckets[size][height], reverse=wrong == "descending_id")
            base.extend(i for _, i in pairs)
    high = [i for i in base if rows[i-1][4]]
    if not high or not eighths:
        return tuple(base)
    whole, remainder = divmod(eighths*len(high), 8)
    count = whole + int(remainder >= 4)
    if wrong == "even":
        count = round(Fraction(eighths*len(high), 8))
    if wrong == "floor":
        count = whole
    if wrong != "no_minimum":
        count = max(1, count)
    if wrong == "small_first":
        high.sort(key=lambda i: rows[i-1][1]*rows[i-1][2])
    selected = set(high[:count])
    early, late = [], []
    for i in base:
        (late if i in selected else early).append(i)
    if wrong == "reverse":
        late.reverse()
    return tuple(late+early if wrong == "front" else early+late)


@lru_cache(maxsize=1)
def sequence_cases():
    draws = iter(seeded_order(4096, 20270501))
    cases = []
    for j, n in enumerate((*range(1, 25), 28, 30, 36, 40, 43, 54, 73, 90)):
        k = min(n, (0, 1, 2, 3, 5, 14, 4, 7)[j % 8])
        high = set(seeded_order(n, 20270510+j)[:k])
        sizes = [(100+50*(next(draws) % 12), 100+50*(next(draws) % 9),
                  80+20*(next(draws) % 17)) for _ in range(n)]
        if n >= 4:
            sizes[:4] = [(600, 400, 100), (300, 800, 200), (400, 300, 250), (400, 300, 250)]
        order = seeded_order(n, 20270610+j)
        if n > 1 and order == list(range(1, n+1)):
            order.reverse()
        rows = tuple((i, *sizes[i-1], int(i in high)) for i in order)
        cases.append(dict(rows=rows, sequences=[loading(rows, s) for s in range(9)]))
    return cases


def mutation_witnesses():
    return {wrong: sum(any(loading(c["rows"], j, wrong) != correct
                           for j, correct in enumerate(c["sequences"])) for c in sequence_cases())
            for wrong in WRONG_RULES}


def plan_inputs():
    # The first order is the eight-box worked example.
    yield ((400, 300, 200, 8), (600, 400, 250, 12), (600, 400, 300, 12), (800, 300, 300, 10),
           (400, 300, 200, 8), (600, 400, 300, 12), (300, 200, 150, 4), (500, 300, 200, 9)), (2, 4, 5)
    draws = iter(seeded_order(1024, 20270701))
    for j, n in enumerate((5, 6, 7, 9, 10, 11, 12, 16, 40)):
        boxes = tuple((100*(3+next(draws) % 6), 100*(2+next(draws) % 4),
                       50*(2+next(draws) % 6), 5+next(draws) % 15 if n <= 12 else 130+next(draws) % 50)
                      for _ in range(n))
        # Cover both postponed and retained high-risk boxes, including the largest footprint.
        ranked = sorted(range(1, n+1), key=lambda i: boxes[i-1][0]*boxes[i-1][1], reverse=True)
        high = tuple(ranked[t] for t in (0, 1, 3)) if n < 12 else tuple(ranked[::3])
        yield boxes, high


def compact(plan, amount):
    """Lossless ID dictionary indices for the placements. Retain all pallet fields."""
    pallets = plan["pallets"]
    by_pallet = {p["palletId"]: i for i, p in enumerate(pallets, 1)}
    positions = [[int(a["boxId"].rsplit("-", 1)[1]), by_pallet[a["palletId"]],
                  a["sequence"], *a["xyzMm"], a["rotationDeg"]] for a in plan["placements"]]
    return dict(positions=positions, pallets=pallets, erc=float(amount))


@lru_cache(maxsize=1)
def order_cases():
    cases = []
    for boxes, high in plan_inputs():
        rows = tuple((i, *b[:3], int(i in high)) for i, b in enumerate(boxes, 1))
        risk = tuple((Fraction(20 if flag else 1, 100), flag) for _, _, _, _, flag in rows)
        plans, links = [], []
        for label, _, theta, lam, mu in catalog():
            sequence = loading(rows, int(8*theta))
            plan, per, _ = weighted_order(boxes, sequence, risk, (lam, mu))
            entry = compact(plan, sum(per))
            if entry not in plans:
                plans.append(entry)
            links.append(dict(configId=label, planIndex=1+plans.index(entry)))
        cases.append(dict(boxes=boxes, high=high, plans=plans, links=links))
    return cases


def coverage():
    examples, orders = sequence_cases(), order_cases()
    return dict(sequences=len(examples), orders=len(orders),
                plans=[len(o["plans"]) for o in orders],
                short=sum(len(o["boxes"]) <= 12 for o in orders),
                varied=sum(len(o["plans"]) >= 4 for o in orders),
                palletChanges=sum(len({len(p["pallets"]) for p in o["plans"]}) > 1 for o in orders))


def expected_bytes():
    def table(name, cases):
        entries = [json.dumps(g, separators=(",", ":")) for g in cases]
        return '  "'+name+'": [\n    '+',\n    '.join(entries)+'\n  ]'

    tables = [table("sequences", sequence_cases()), table("orders", order_cases())]
    return ("{\n"+",\n".join(tables)+"\n}\n").encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate only the methods fixture")
    args = parser.parse_args()
    data = expected_bytes()
    print("Coverage", coverage())
    print("Mutation witnesses", mutation_witnesses())
    print("Fixture bytes", len(data))
    if len(data) > 128*1024:
        parser.exit(1, "Fixture exceeds the member limit.\n")
    if args.write:
        EXPECTED.write_bytes(data)
    if EXPECTED.read_bytes() != data:
        parser.exit(1, "Methods fixture differs from the reference.\n")


if __name__ == "__main__":
    main()
