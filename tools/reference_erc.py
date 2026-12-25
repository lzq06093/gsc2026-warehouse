"""Exact offline witnesses for P1 T4 using synthetic recall probabilities only."""
from __future__ import annotations

import argparse
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import json
from pathlib import Path

from reference_orders import seeded_order
import reference_packing as geometry

EXPECTED = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "erc_expected.json"
TOL = geometry.TOL
LIFT_ERRORS = ("direct", "contact", "reverse")
COST_ERRORS = ("no_own", "addition")
RANK_ERRORS = ("direct_mixed", "same_flag", "swap", "lowest", "no_z")


def hits(low, high, contact=False):
    gap = high[2]-low[2]-low[5]
    return (abs(gap) <= TOL if contact else gap >= -TOL) and geometry.contact_area(low, high) > 0


def lifts(placed, wrong=""):
    """Try lifting each box and recursively clear everything in its path."""
    def clear(i, seen):
        for j, above in enumerate(placed):
            if j not in seen and hits(placed[i], above, wrong == "contact"):
                seen.add(j)
                if wrong != "direct":
                    clear(j, seen)

    rows = []
    for i in range(len(placed)):
        seen = {i}
        clear(i, seen)
        seen.remove(i)
        rows.append(tuple(j in seen for j in range(len(placed))))
    return tuple(zip(*rows)) if wrong == "reverse" else tuple(rows)


def enumerate_recalls(D, probabilities):
    """Accumulate exact event masses over all 2**n joint recall outcomes."""
    n = len(D)
    counts = [0]*n
    denominator = 1
    for p in probabilities:
        denominator *= p.denominator
    for outcome in product((False, True), repeat=n):
        mass = 1
        moved = set()
        for i, (recalled, p) in enumerate(zip(outcome, probabilities, strict=True)):
            mass *= p.numerator if recalled else p.denominator-p.numerator
            if recalled:
                moved.update(j for j, affected in enumerate(D[i]) if affected)
        for j in moved:
            if not outcome[j]:
                counts[j] += mass
    return tuple(F(value, denominator) for value in counts)


def cost(ancestors, own, wrong=""):
    # Disjoint events in which the next box is the first recalled ancestor.
    probability = F(0)
    for p in ancestors:
        probability += p if wrong == "addition" else (1-probability)*p
    return probability if wrong == "no_own" else (1-own)*probability


def contributions(D, probabilities, wrong=""):
    return tuple(cost((probabilities[i] for i, row in enumerate(D) if row[j]), p, wrong)
                 for j, p in enumerate(probabilities))


@lru_cache(maxsize=1)
def lift_cases():
    draws = iter(seeded_order(2048, 20270101))
    cases = []
    for k in range(50):
        n = k+1 if k < 12 else 4+next(draws) % 9
        boxes = []
        z = 0
        for i in range(n):
            # Staggered footprints create chains with no direct line of sight.
            x = 55*i if k % 3 else 90*(next(draws) % 4)
            y = 25*(next(draws) % 3)
            h = 50+next(draws) % 36
            boxes.append((x, y, z, 100+next(draws) % 9, 120, h))
            z += h + (30 if i % 3 == 0 and k % 4 else 0)
        placed = tuple(boxes[i-1] for i in seeded_order(n, 20270102+k))
        probabilities = tuple(F(next(draws) % 31, 100) for _ in placed)
        D = lifts(placed)
        each = enumerate_recalls(D, probabilities)
        if each != contributions(D, probabilities):
            raise AssertionError("Event enumeration and first-recall accounting disagree")
        cases.append(dict(placed=placed, p=probabilities, D=D, each=each, total=sum(each)))
    return cases


def sorted_drops(placed, rows, risk, own, weights, wrong=""):
    relations = lifts(placed)
    a, b = weights[::-1] if wrong == "swap" else weights
    details = []
    for row in rows:
        direct = {i for i, box in enumerate(placed) if hits(box, row[:6])}
        below = direct.union(i for i, carry in enumerate(relations) if any(carry[j] for j in direct))
        delta = cost((risk[i][0] for i in sorted(below)), own[0])
        counted = direct if wrong == "direct_mixed" else below
        mixed = sum((risk[i][1] == own[1]) == (wrong == "same_flag") for i in counted)
        score = row[2]+row[5]+a*delta+b*mixed
        details.append((row, delta, mixed, score, bool(below-direct)))

    def key(item):
        row, _, _, score, _ = item
        x, y, z = row[:3]
        if wrong == "lowest":
            return z, score, x+y, x, row[6]
        return score, 0 if wrong == "no_z" else z, x+y, x, row[6]

    ordered = sorted(details, key=key)
    if not wrong:
        for left, right in zip(ordered, ordered[1:]):
            gap = right[3]-left[3]
            if 0 < gap <= F(1, 10**6):
                raise ValueError("Insufficient score separation in synthetic input")
    return ordered


def rank_inputs():
    draws = iter(seeded_order(1024, 20270202))
    for k in range(9):
        h = 130+next(draws) % 90
        placed = ((0, 0, 0, 600, 400, h), (600, 0, 0, 600, 400, h),
                  (200, 0, h, 800, 400, 100+next(draws) % 100))
        risk = ((F(1, 5), 1), (F(3, 20), 1), (F(1, 100), 0))
        size = (400, 400 if k < 6 else 300, 120+next(draws) % 100)
        yield placed, size, risk, (F(1+k, 100), 0), (100+next(draws), 25+7*k)
    split = ((0, 0, 0, 1200, 400, 300), (0, 400, 0, 1200, 400, 200))
    risk = ((F(1, 100), 0), (F(1, 5), 1))
    for w in ((0, 100), (750, 0), (0, 150), (0, 75), (500, 0), (500, 75)):
        yield split, (1200, 400, 200), risk, (F(1, 100), 0), w
    for n in (1, 2, 3):
        placed = tuple((400*i, 0, 0, 400, 400, 200) for i in range(n))
        risk = tuple((F(1+i*3, 100), i % 2) for i in range(n))
        yield placed, (300, 200, 150), risk, (F(1, 4), 1), (2000, 100)


def rank_rows(case, wrong=""):
    return sorted_drops(case["placed"], case["rows"], case["risk"], case["own"], case["weights"], wrong)


@lru_cache(maxsize=1)
def rank_cases():
    cases = []
    for placed, size, risk, own, weights in rank_inputs():
        rows = geometry.candidates(placed, size, (0, 90), 10*len(placed), 10)
        if not 1 <= len(rows) <= 100:
            raise ValueError("Unexpected candidate count")
        case = dict(placed=placed, sizeMm=size, rows=rows, risk=risk, own=own, weights=weights)
        ranked = rank_rows(case)
        case.update(ranked=[x[0] for x in ranked], delta=[x[1] for x in ranked],
                    mixed=[x[2] for x in ranked], score=[x[3] for x in ranked],
                    indirect=any(x[4] for x in ranked))
        cases.append(case)
    return cases


def order_inputs():
    draws = iter(seeded_order(2048, 20270301))

    def shuffled(data, flags, weights):
        sequence = seeded_order(len(data), 20270302+next(draws))
        boxes, risk = [None]*len(data), [None]*len(data)
        for idx, box, flag in zip(sequence, data, flags, strict=True):
            boxes[idx-1] = box
            risk[idx-1] = (F(20 if flag else 1, 100), flag)
        return tuple(boxes), tuple(sequence), tuple(risk), weights

    yield shuffled([(350, 600, 250, 10)], [0], (500, 0))
    for w in ((750, 0), (0, 150), (500, 75)):
        for _ in range(4):
            h = 180+next(draws) % 60
            data = [(1200, 400, h+100, 10), (1200, 400, h, 10),
                    (1200, 400, 80+next(draws) % 170, 10)]
            yield shuffled(data, [0, 1, 0], w)
    for w in ((500, 0), (0, 100), (200, 50), (400, 50), (600, 0)):
        data = [(900, 700, 200+next(draws) % 30, 5), (1100, 500, 100, 5),
                (700, 600, 200, 5), (600, 400, 100, 5)]
        yield shuffled(data, [0, 1, 0, 0], w)
    for n, w in ((6, (900, 0)), (9, (0, 90)), (13, (500, 75)), (20, (2000, 0)), (40, (800, 45))):
        data = [(100*(2+next(draws) % 5), 100*(2+next(draws) % 4),
                 50*(2+next(draws) % 6), 100+next(draws) % 96) for _ in range(n)]
        flags = [int(next(draws) % 4 == 0) for _ in data]
        yield shuffled(data, flags, w)


@lru_cache(maxsize=128)
def weighted_order(boxes, sequence, risk, weights):
    groups, amounts, skips = [], [], 0
    while sequence:
        stack, inherited, prior, group, rest = [], [], [], [], []
        mass = 0
        increments = F(0)
        for i in sequence:
            size, weight = boxes[i-1][:3], boxes[i-1][3]
            rows = geometry.drop_options(tuple(stack), size, mass, weight)
            ranked = sorted_drops(stack, rows, prior, risk[i-1], weights)
            for row, delta, _, _, _ in ranked:
                polygon, _, ok, stable = geometry.support(stack, inherited, row[:6])
                if not ok:
                    skips += int(not stable)
                    continue
                group.append((i, *row[:3], row[6]))
                stack.append(row[:6])
                inherited.append(polygon)
                prior.append(risk[i-1])
                increments += delta
                mass += weight
                break
            else:
                rest.append(i)
        if not group:
            raise ValueError("Unplaceable box in synthetic order")
        p = tuple(pair[0] for pair in prior)
        # The synthetic multi-pallet cases also permit full event enumeration.
        if len(p) > 12:
            raise ValueError("Enumeration budget exceeded")
        amount = sum(enumerate_recalls(lifts(stack), p))
        if amount != increments:
            raise AssertionError("Incremental and enumerated pallet costs disagree")
        groups.append(group)
        amounts.append(amount)
        sequence = rest
    plan = geometry.describe(boxes, groups)
    if geometry.audit_plan(boxes, plan):
        raise ValueError("Independent audit rejected weighted plan")
    return plan, amounts, skips


@lru_cache(maxsize=1)
def order_cases():
    cases = []
    for boxes, sequence, risk, weights in order_inputs():
        plan, per, skips = weighted_order(boxes, sequence, risk, weights)
        unweighted, _ = geometry.place_order(boxes, sequence)
        cases.append(dict(boxes=boxes, sequence=sequence, risk=risk, weights=weights, plan=plan,
                          perPallet=per, total=sum(per), skipped=skips, changed=plan != unweighted))
    return cases


def coverage():
    graph, ranks, orders = lift_cases(), rank_cases(), order_cases()
    return dict(graphs=len(graph),
                indirect=sum(g["D"] != lifts(g["placed"], "direct") for g in graph),
                gaps=sum(g["D"] != lifts(g["placed"], "contact") for g in graph),
                rankings=len(ranks), indirectRanks=sum(g["indirect"] for g in ranks),
                mixedRanks=sum(max(g["mixed"]) >= 2 for g in ranks),
                orders=len(orders),
                lambdaOnly=sum(a > 0 and b == 0 for a, b in (g["weights"] for g in orders)),
                muOnly=sum(a == 0 and b > 0 for a, b in (g["weights"] for g in orders)),
                both=sum(all(g["weights"]) for g in orders),
                lambdaChanged=sum(g["changed"] and g["weights"][1] == 0 for g in orders),
                muChanged=sum(g["changed"] and g["weights"][0] == 0 for g in orders),
                centerSkips=sum(g["skipped"] > 0 and any(g["weights"]) for g in orders),
                multi=sum(len(g["perPallet"]) > 1 for g in orders))


def mutation_witnesses():
    result = {}
    for wrong in LIFT_ERRORS:
        result[wrong] = sum(lifts(g["placed"], wrong) != g["D"] for g in lift_cases())
    for wrong in COST_ERRORS:
        result[wrong] = sum(contributions(g["D"], g["p"], wrong) != g["each"] for g in lift_cases())
    for wrong in RANK_ERRORS:
        differences = 0
        for case in rank_cases():
            other = rank_rows(case, wrong)
            differences += (case["ranked"] != [x[0] for x in other] or
                            case["mixed"] != [x[2] for x in other])
        result[wrong] = differences
    return result


def large_ranking():
    """One global exact sort, with drops interleaved across three support levels."""
    placed = [(0, 0, 0, 1200, 800, 100), (0, 0, 100, 544, 800, 50),
              (612, 0, 100, 588, 800, 100)]
    risk = [(F(1, 8), 1), (F(1, 32), 0), (F(1, 16), 0)]
    own, weights = (F(1, 16), 0), (500, 75)
    count = 68*64
    rows = []
    for i in range(count):
        y, x = divmod((1013*i+349) % count, 68)
        z = 150 if x < 32 else 200 if x >= 36 else 100
        rows.append((17*x, 12*y, z, 8, 8, 80, 0))
    index = {r: i for i, r in enumerate(rows, 1)}
    assert len(index) == count > 4096
    ordered = sorted_drops(placed, rows, risk, own, weights)
    # The three elevation classes compress identical score components losslessly.
    levels = {}
    for r, delta, mixed, score, _ in ordered:
        values = (delta, mixed, score)
        assert levels.setdefault(r[2], values) == values
    return dict(placed=placed, risk=risk, own=own, weights=weights,
                permutation=[index[r] for r, *_ in ordered],
                metrics=[[z, *levels[z]] for z in sorted(levels)])


def expected_bytes():
    def number(x):
        if isinstance(x, F):
            return float(x)
        raise TypeError(type(x))

    def table(name, cases):
        entries = [json.dumps(g, default=number, separators=(",", ":")) for g in cases]
        return '  "'+name+'": [\n    '+',\n    '.join(entries)+'\n  ]'

    tables = [table("lifts", lift_cases()), table("ranks", rank_cases()), table("orders", order_cases())]
    tables.append('  "largeRanking": '+json.dumps(large_ranking(), default=number, separators=(",", ":")))
    return ("{\n"+",\n".join(tables)+"\n}\n").encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate only the synthetic ERC fixture")
    args = parser.parse_args()
    result = expected_bytes()
    print("Coverage", coverage())
    print("Mutation witnesses", mutation_witnesses())
    print("Fixture bytes", len(result))
    if len(result) > 128*1024:
        parser.exit(1, "Fixture too large.\n")
    if args.write:
        EXPECTED.write_bytes(result)
    if EXPECTED.read_bytes() != result:
        parser.exit(1, "ERC fixture does not match the reference.\n")


if __name__ == "__main__":
    main()
