"""Independent exact synthetic tuning and paired comparison reference."""
from __future__ import annotations

import argparse
from array import array
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, islice
import json
import math
from pathlib import Path

from reference_orders import seeded_order, words
from reference_methods import catalog

FIXTURES = Path(__file__).resolve().parents[1] / "tests" / "fixtures"
EXPECTED = FIXTURES / "compare_expected.json"
LABELS = tuple(c[0] for c in catalog())
FAMILIES = ("B1", "B2", "M1", "M1R")
COMBINATIONS = tuple(combinations(range(1, 9), 4))
SEED = 20270108
TOL = F(1, 10**9)
SIZES = (2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 17, 19, 21, 23, 25, 28, 31, 36, 43, 50)
COMPARE_SIZES = (2, 3, 5, 7, 11, 19, 32, 200)


def pick(row, columns, limit, wrong=""):
    options = [(row[i][1], row[i][0], rank, i) for rank, i in enumerate(columns)
               if i or wrong != "omit_base"]
    within = [a for a in options if a[1] <= limit or wrong == "no_limit"]
    usable = within
    if not within:
        least = min(a[1] for a in options)
        usable = [a for a in options if a[1] == least or wrong == "over_erc"]
    lowest = min(a[0] for a in usable)
    tied = (a for a in usable if a[0]-lowest <= TOL)
    winner = min(tied, key=lambda a: (0 if wrong == "ignore_pallet_tie" else a[1], a[2]))
    return winner[3], not within


def tune(rows, wrong=""):
    choices = []
    for group, method in enumerate(FAMILIES):
        def average(indices):
            columns = [0]+[group*8+i for i in indices]
            total = F(0)
            for row in rows:
                limit = row[0][0]+int(wrong != "tight_tuning")
                column, _ = pick(row, columns, limit, wrong)
                total += row[column][1]
            return total/len(rows)

        means = [average(combo) for combo in COMBINATIONS]
        least = min(means)
        tied = [j for j, value in enumerate(means) if value-least <= TOL]
        index = tied[-1] if wrong == "last_group" else tied[0]
        if wrong == "individual":
            greedy = sorted(range(1, 9), key=lambda c: average((c,)))[:4]
            index = COMBINATIONS.index(tuple(sorted(greedy)))
        columns = tuple(group*8+i for i in COMBINATIONS[index])
        choices.append(dict(method=method, cols=columns, mean=means[index], ties=len(tied), all=means))
    simple = int(choices[0]["mean"]-choices[1]["mean"] > TOL)
    return simple, choices


def decisions(rows, tuned, wrong=""):
    simple, choices = tuned
    output = []
    for extra in (1, 0):
        for proposal in (3, 2):
            results = []
            for row in rows:
                base = row[0][0]
                s, _ = pick(row, (0, *choices[simple]["cols"]), base+extra, wrong)
                limit = base+1 if wrong == "wrong_budget" and proposal == 3 else row[s][0]
                p, over = pick(row, (0, *choices[proposal]["cols"]), limit, wrong)
                delta = row[p][1]-row[s][1]
                results.append((s, p, over, -delta if wrong == "reverse" else delta))
            output.append(results)
    return output


@lru_cache(maxsize=None)
def critical(n):
    # Put u = sqrt(df)*tan(a) in the t density. Use Simpson's rule to
    # integrate the resulting cos(a)**(df-1) density on [0, pi/2].
    df = n-1

    def integral(end):
        steps = 1024
        step = end/steps
        inner = math.fsum((4 if j % 2 else 2)*math.cos(j*step)**(df-1)
                          for j in range(1, steps))
        return step*(1+inner+math.cos(end)**(df-1))/3

    lo, hi = 0.0, math.pi/2
    target = 0.95*integral(hi)
    for _ in range(56):
        mid = (lo+hi)/2
        if integral(mid) < target:
            lo = mid
        else:
            hi = mid
    return math.sqrt(df)*math.tan((lo+hi)/2)


def t_interval(d, wrong=""):
    n = len(d)
    mean = sum(d)/n
    variance = sum((x-mean)**2 for x in d)/(n if wrong == "population" else n-1)
    margin = critical(n)*math.sqrt(variance/n)
    return float(mean)-margin, float(mean)+margin


@lru_cache(maxsize=1)
def stream():
    return array("I", islice(words(SEED), 1000+200*10000))


@lru_cache(maxsize=24)
def indices(n, skip=1000):
    return bytes((n*z)//4294967088 for z in islice(stream(), skip, skip+n*10000))


@lru_cache(maxsize=128)
def resampled(d, skip):
    # Exact integer units keep resampling fast without rounding rational ERC.
    n = len(d)
    denominator = math.lcm(*(x.denominator for x in d))
    values = [int(x*denominator) for x in d]
    draws = indices(n, skip)
    totals = sorted(sum(values[i] for i in draws[start:start+n]) for start in range(0, len(draws), n))
    return tuple(F(totals[i-1], n*denominator) for i in (250, 251, 9750, 9751))


def bootstrap(d, wrong=""):
    a, b, c, e = resampled(tuple(d), 0 if wrong == "no_warmup" else 1000)
    return (a, c) if wrong == "endpoint" else ((a+b)/2, (c+e)/2)


def summary(rows, records):
    n = len(rows)
    d = [x[3] for x in records]
    simple = sum(row[r[0]][1] for row, r in zip(rows, records))/n
    proposal = sum(row[r[1]][1] for row, r in zip(rows, records))/n
    return [float(x) for x in (simple, proposal, sum(d)/n, *bootstrap(d), *t_interval(d))]+[
        sum(r[2] for r in records)]


def formula(n):
    return tuple(tuple((2+int(i*(c+2) % 7 == 0)+int((i+c*c) % 5 == 0)-int(i*c % 11 == 5),
                        F((13*i*i+29*i*c+7*c*c) % 97, 40)+3*int(17 <= c <= 21))
                       for c in range(33)) for i in range(1, n+1))


def four_orders():
    data = [
        [(2, 100), (3, 50), (2, 80), (4, 10), (4, 10), (3, 40), (2, 90), (4, 5), (4, 5)],
        [(3, 60), (2, 30), (3, 40), (3, 50), (4, 70), (3, 20), (4, 10), (4, 10), (4, 10)],
        [(2, 90), (3, 50), (2, 50), (3, 70), (3, 80), (3, 10), (2, 40), (4, 10), (4, 10)],
        [(1, 20)]*9,
    ]
    rows = []
    for sample in data:
        row = [sample[0]]*33
        for start in (1, 9):
            row[start:start+4] = sample[1:5]
        for start in (17, 25):
            row[start:start+4] = sample[5:]
        rows.append(tuple((p, F(e, 100)) for p, e in row))
    return tuple(rows), (0, [dict(cols=tuple(range(s, s+4))) for s in (1, 9, 17, 25)])


@lru_cache(maxsize=None)
def seeded_table(seed):
    n = seed % 1000
    values = iter(seeded_order(66*n, seed))
    return tuple(tuple((1+(next(values)-1) % 3, F((next(values)-1) % 6, 8))
                       for _ in LABELS) for _ in range(n))


def synthetic_orders():
    cases = json.loads((FIXTURES/"methods_expected.json").read_bytes(), parse_float=F)["orders"]
    output = []
    for c in cases:
        assert [link["configId"] for link in c["links"]] == list(LABELS)
        plans = [c["plans"][link["planIndex"]-1] for link in c["links"]]
        output.append(tuple((len(p["pallets"]), F(p["erc"])) for p in plans))
    return tuple(output)


@lru_cache(maxsize=None)
def training(seed):
    return tune(seeded_table(seed))


def tuning_answer(tuned, units=1):
    simple, choices = tuned

    def scale(value):
        if units == 1:
            return float(value)
        scaled = value*units
        assert scaled.denominator == 1
        return scaled.numerator

    return dict(simpleRule=FAMILIES[simple],
                selected=[[LABELS[i] for i in c["cols"]] for c in choices],
                meanErc=[float(c["mean"]) for c in choices],
                tiedCount=[c["ties"] for c in choices], units=units,
                allMeans=[[scale(x) for x in c["all"]] for c in choices])


def comparison_answer(rows, tuned):
    comparisons = decisions(rows, tuned)
    # The selected one-based columns identify all order-level counts and costs.
    selections = [[value for s, p, over, _ in record for value in (s+1, p+1, int(over))]
                  for record in zip(*comparisons)]
    return dict(summary=[summary(rows, r) for r in comparisons], selections=selections)


def boundary_vector():
    return tuple(F((-1)**i*(i**3+7*i), 1000) for i in range(1, 14))


@lru_cache(maxsize=1)
def fixtures():
    four, manual = four_orders()
    calculated = tune(formula(50))
    synthetic = synthetic_orders()
    integrated = tune(synthetic)
    tuning = []
    for n in SIZES:
        seed = 20271000+n
        tuning.append(dict(seed=seed, answer=tuning_answer(training(seed), 8*n)))
    comparisons = []
    for i, n in enumerate(COMPARE_SIZES):
        seed = 20272000+n
        tuning_seed = tuning[i]["seed"]
        comparisons.append(dict(seed=seed, tuningSeed=tuning_seed,
                                answer=comparison_answer(seeded_table(seed), training(tuning_seed))))
    return dict(draws=[v+1 for v in indices(4)[:12]],
                four=comparison_answer(four, manual),
                formulaTune=tuning_answer(calculated, 2000),
                formulaCompare=comparison_answer(formula(61), calculated),
                tuning=tuning, comparisons=comparisons,
                integratedTune=tuning_answer(integrated),
                integratedCompare=comparison_answer(synthetic, integrated),
                boundary=[float(x) for x in bootstrap(boundary_vector())])


def mutation_witnesses():
    witnesses = {}
    four, manual = four_orders()
    examples = [(four, manual), (formula(61), tune(formula(50)))]
    examples += [(seeded_table(20272000+n), training(20271000+SIZES[j]))
                 for j, n in enumerate(COMPARE_SIZES)]
    for wrong in ("no_limit", "wrong_budget", "over_erc", "ignore_pallet_tie", "omit_base", "reverse"):
        witnesses[wrong] = any(decisions(r, t, wrong) != decisions(r, t) for r, t in examples)
    for wrong in ("tight_tuning", "individual", "last_group"):
        witnesses[wrong] = any(tuning_answer(tune(r, wrong)) != tuning_answer(correct)
                               for r, correct in [(formula(50), tune(formula(50)))]+[
                                   (seeded_table(20271000+n), training(20271000+n)) for n in SIZES])
    d = tuple(record[3] for record in decisions(four, manual)[0])
    witnesses["population"] = t_interval(d, "population") != t_interval(d)
    series = [boundary_vector(), d]
    series.extend(tuple(x[3] for x in r) for r in decisions(*examples[1]))
    for wrong in ("endpoint", "no_warmup"):
        witnesses[wrong] = any(bootstrap(v, wrong) != bootstrap(v) for v in series)
    return witnesses


def expected_bytes():
    return (json.dumps(fixtures(), separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate only the synthetic comparison fixture")
    args = parser.parse_args()
    data = expected_bytes()
    print("Seeded tuning tables", len(SIZES), "paired tables", len(COMPARE_SIZES), "bytes", len(data))
    checks = mutation_witnesses()
    print("Mutation witnesses", checks)
    if not all(checks.values()):
        parser.exit(1, "Uncovered wrong rule.\n")
    if len(data) > 128*1024:
        parser.exit(1, "Fixture exceeds the release limit.\n")
    if args.write:
        EXPECTED.write_bytes(data)
    if EXPECTED.read_bytes() != data:
        parser.exit(1, "Comparison fixture mismatch.\n")


if __name__ == "__main__":
    main()
