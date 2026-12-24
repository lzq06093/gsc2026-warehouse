"""One fixed synthetic sample and an independent exhaustive grid reference."""
from __future__ import annotations

import argparse
from fractions import Fraction as F
from functools import lru_cache
import json
from pathlib import Path

from reference_orders import seeded_order
from reference_methods import catalog, loading
from reference_erc import weighted_order

EXPECTED = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "small_expected.json"
SEED = 20270901
COUNTS = ((3, 5), (4, 7), (5, 8), (6, 10))
WRONG = ("no_support", "full_support", "half_support", "direct", "omit_own", "four_layers", "no_turn")


@lru_cache(maxsize=1)
def sample():
    """One permutation, consumed in consecutive groups of four without resetting."""
    stream = iter(x-1 for x in seeded_order(30000, SEED))
    draws = 0
    accepted = []
    for n, target in COUNTS:
        count = 0
        while count < target:
            draws += 1
            boxes = tuple((1+next(stream) % 3, 1+next(stream) % 2, 1+next(stream) % 2,
                           20 if next(stream) % 10 < 3 else 1) for _ in range(n))
            volume = sum(x*y*h for x, y, h, _ in boxes)
            if not 12 <= volume <= 30 or len({b[3] for b in boxes}) == 1:
                continue
            accepted.append((draws, boxes))
            count += 1
    return tuple(accepted)


def worked():
    full = (3, 2, 1, 1)
    high = (3, 2, 1, 20)
    return ((high, full), (full, high, full, full, full), (high,)+(full,)*5,
            ((2, 1, 2, 1), (2, 1, 1, 20), (2, 2, 1, 20), high))


@lru_cache(maxsize=None)
def footprints(w, d, turn):
    """All horizontal grid positions. Equal square orientations coincide."""
    choices = [(w, d)]
    if turn and d != w:
        choices.append((d, w))
    return tuple(tuple(3*(y+j)+x+i for j in range(b) for i in range(a))
                 for a, b in choices for y in range(3-b) for x in range(4-a))


def charge(boxes, j, mask, omit):
    none = F(1)
    for i, box in enumerate(boxes):
        if mask & (1 << i):
            none *= 1-F(box[3], 100)
    return (1-none)*(1 if omit else 1-F(boxes[j][3], 100))


@lru_cache(maxsize=512)
def exhaustive(boxes, wrong=""):
    """Minimize exactly by exploring all successive vertical drops on one deck."""
    n = len(boxes)
    limit = 4 if wrong == "four_layers" else 5
    support = {"no_support": 0, "full_support": 10, "half_support": 5}.get(wrong, 8)
    direct = wrong == "direct"
    shapes = [footprints(x, y, wrong != "no_turn") for x, y, _, _ in boxes]
    # Each exact rational charge has denominator dividing 100**n. Use common
    # integer units in the inner loop so no floating-point comparison is needed.
    scale = 100**n
    cost = [[0]*(1 << n) for _ in boxes]
    for j in range(n):
        for mask in range(1 << n):
            if not mask & (1 << j):
                amount = scale*charge(boxes, j, mask, wrong == "omit_own")
                assert amount.denominator == 1
                cost[j][mask] = amount.numerator
    impossible = scale*(n+1)
    volume = [sum(x*y*h for i, (x, y, h, _) in enumerate(boxes) if mask & (1 << i))
              for mask in range(1 << n)]

    @lru_cache(maxsize=None)
    def search(remaining, heights, columns):
        if not remaining:
            return 0
        if sum(heights) + volume[remaining] > 6*limit:
            return impossible
        best = impossible
        for j, (_, _, h, _) in enumerate(boxes):
            bit = 1 << j
            if not remaining & bit:
                continue
            for cells in shapes[j]:
                z = max(heights[i] for i in cells)
                if z+h > limit or 10*sum(heights[i] == z for i in cells) < support*len(cells):
                    continue
                lower = 0
                for i in cells:
                    lower |= columns[i]
                increment = cost[j][lower]
                if increment >= best:
                    continue
                # Each column carries all earlier lift dependencies, including
                # boxes below a gap. Union masks count a shared ancestor once.
                levels, masks = list(heights), list(columns)
                for i in cells:
                    levels[i] = z+h
                    masks[i] = bit | (columns[i] if direct else lower)
                tail = search(remaining ^ bit, tuple(levels), tuple(masks))
                best = min(best, increment+tail)
                if best == 0:
                    return 0
        return best

    result = search((1 << n)-1, (0,)*6, (0,)*6)
    search.cache_clear()
    return None if result == impossible else F(result, scale)


def method_runs(boxes):
    physical = tuple((400*x, 400*y, 300*h, 20) for x, y, h, _ in boxes)
    risk = tuple((F(p, 100), int(p == 20)) for _, _, _, p in boxes)
    rows = tuple((i, *b[:3], flag) for i, (b, (_, flag)) in enumerate(zip(physical, risk), 1))
    for label, name, theta, lam, mu in catalog():
        if name in ("B0", "M1R"):
            sequence = loading(rows, int(8*theta))
            _, amounts, _ = weighted_order(physical, sequence, risk, (lam, mu))
            yield label, len(amounts), sum(amounts)


def comparison(boxes):
    best, chosen = None, ""
    for label, count, amount in method_runs(boxes):
        if count == 1 and (best is None or amount < best):
            best, chosen = amount, label
    return chosen, best


def nullable(x):
    return None if x is None else float(x)


@lru_cache(maxsize=1)
def cases():
    result = []
    for index, (draw, boxes) in enumerate(sample(), 1):
        value = exhaustive(boxes)
        chosen, best = comparison(boxes)
        if best is not None and (value is None or best < value):
            raise AssertionError(f"Single-pallet bound contradicted in case {index}")
        gap = best-value if best is not None else None
        result.append(dict(caseId=index, draw=draw, boxes=boxes,
                           status="infeasible" if value is None else "optimal",
                           exactErc=nullable(value), configId=chosen, methodErc=nullable(best),
                           gap=nullable(gap)))
    return result


def mutation_witnesses():
    inputs = worked()+tuple(boxes for _, boxes in sample())
    return {rule: next((i for i, boxes in enumerate(inputs, 1)
                       if exhaustive(boxes, rule) != exhaustive(boxes)), None) for rule in WRONG}


def expected_bytes():
    return (json.dumps(dict(seed=SEED, cases=cases()), separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write the fixed synthetic small-grid reference")
    args = parser.parse_args()
    data = expected_bytes()
    if len(data) > 128*1024:
        parser.exit(1, "Reference exceeds the release limit.\n")
    if args.write:
        EXPECTED.write_bytes(data)
    if EXPECTED.read_bytes() != data:
        parser.exit(1, "Small-grid reference mismatch.\n")
    print("Fixed sample", SEED, "draws", sample()[-1][0], "accepted", len(cases()), "bytes", len(data))
    print("Mutation witnesses (worked cases first)", mutation_witnesses())


if __name__ == "__main__":
    main()
