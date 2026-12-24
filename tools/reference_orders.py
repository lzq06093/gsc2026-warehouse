"""Independent BED-BPP oracle. Default inputs are synthetic fixtures only."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import re

FIXTURES = Path(__file__).resolve().parents[1] / "tests" / "fixtures"
EXPECTED = FIXTURES / "orders_expected.json"
SEED = 20261230
TEST_SIZES = (2, 3, 4)


@dataclass(frozen=True)
class Rules:
    """Defaults are the specification. Tests vary one decision at a time."""
    use_property_id: bool = False
    file_order: bool = False
    any_target: bool = False
    minimum: int = 10
    maximum: int = 90
    height: int = 1500
    weight: int = 1000
    long_side: int = 1200
    short_side: int = 800
    rotation: bool = True
    deduplicate: bool = True
    normalize: bool = True
    sort_boxes: bool = True
    include_height: bool = True
    whole_mm: bool = False
    keep_largest: bool = False


def words(seed):
    a = b = (seed, seed, seed)
    m, n = 4294967087, 4294944443
    while True:
        p = (1403580 * a[1] % m - 810728 * a[0] % m) % m
        q = (527612 * b[2] % n - 1370589 * b[0] % n) % n
        a, b = (*a[1:], p), (*b[1:], q)
        yield (p - q) % m


def seeded_order(n, seed):
    if type(n) is not int or not 1 <= n <= 1_000_000:
        raise ValueError("Invalid order count")
    if type(seed) is not int or not 1 <= seed <= 4294944442:
        raise ValueError("Invalid shuffle seed")
    stream = words(seed)
    for _ in range(1000):
        next(stream)
    indices = list(range(1, n + 1))
    for end in reversed(range(1, n)):
        index = (end + 1) * next(stream) // 4294967088
        indices[end], indices[index] = indices[index], indices[end]
    return indices


def check_vectors():
    vectors = {"primary": seeded_order(10, SEED), "alternate": seeded_order(10, 1)}
    if vectors["primary"] != [1, 6, 4, 8, 2, 10, 5, 3, 9, 7]:
        raise ValueError("Seed 20261230 mismatch")
    if vectors["alternate"] != [4, 2, 5, 6, 8, 9, 3, 7, 10, 1]:
        raise ValueError("Seed 1 mismatch")
    return vectors


def read(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def nonblank(s):
    return isinstance(s, str) and bool(s.strip())


def dimensions(box):
    return box["length/mm"], box["width/mm"], box["height/mm"]


def orders(document, rules):
    """Use the original JSON keys. Traverse each order separately."""
    for key in sorted(document):
        order = document[key]
        props, items = order["properties"], order["item_sequence"]
        if not re.fullmatch(r"[0-9]{8}", key) or not nonblank(props["target"]):
            raise ValueError("Invalid order")
        if not isinstance(items, dict) or not items:
            raise ValueError("Invalid item sequence")
        for j in range(1, len(items) + 1):
            box = items[str(j)]
            values = (*dimensions(box), box["weight/kg"], box["sequence"])
            if (box["sequence"] != j or not nonblank(box["article"]) or
                    not all(type(v) in (int, float) and math.isfinite(v) and v > 0 for v in values)):
                raise ValueError("Invalid box")
        sequence = list(items.values()) if rules.file_order else sorted(
            items.values(), key=lambda b: b["sequence"])
        yield props["id"] if rules.use_property_id else key, props["target"], sequence


def small_answer(document, rules):
    rows = list(orders(document, rules))
    boxes = [box for _, _, contents in rows for box in contents]
    articles = sorted({b["article"] for b in boxes})
    lookup = {article: i for i, article in enumerate(articles, 1)}
    sizes = [len(contents) for _, _, contents in rows]
    return {
        "orderId": [key for key, _, _ in rows],
        "destination": [target for _, target, _ in rows],
        "boxCount": sizes,
        "firstBox": [1 + sum(sizes[:i]) for i in range(len(rows))],
        "articles": articles,
        "articleIndex": [lookup[b["article"]] for b in boxes],
        "dimensionsMm": [list(dimensions(b)) for b in boxes],
        "weightKg": [b["weight/kg"] for b in boxes],
    }


def fits(box, rules):
    x, y, h = dimensions(box)
    direct = x <= rules.long_side and y <= rules.short_side
    turned = rules.rotation and y <= rules.long_side and x <= rules.short_side
    return (direct or turned) and h <= rules.height and box["weight/kg"] <= rules.weight


def signature(contents, rules):
    triples = []
    for box in contents:
        x, y, h = dimensions(box)
        if rules.normalize and y > x:
            x, y = y, x
        values = (x, y, h) if rules.include_height else (x, y)
        triples.append(tuple(round(v) for v in values) if rules.whole_mm else values)
    return tuple(sorted(triples) if rules.sort_boxes else triples)


def select(document, rules):
    retained = {}
    destination = eligible = 0
    for key, target, contents in orders(document, rules):
        if not rules.any_target and target != "euro-pallet":
            continue
        destination += 1
        if not rules.minimum <= len(contents) <= rules.maximum:
            continue
        if not all(fits(box, rules) for box in contents):
            continue
        eligible += 1
        token = signature(contents, rules) if rules.deduplicate else key
        if rules.keep_largest or token not in retained:
            retained[token] = key
    ids = sorted(retained.values())
    return dict(destination=destination, eligible=eligible, unique=len(ids)), ids


def split_answer(document, rules):
    counts, ids = select(document, rules)
    if len(ids) < sum(TEST_SIZES):
        raise ValueError("Too few eligible fixture orders")
    shuffled = [ids[i - 1] for i in seeded_order(len(ids), SEED)]
    answer = {"counts": counts, "uniqueIds": ids}
    offset = 0
    for name, size in zip(("tuning", "gate1", "final"), TEST_SIZES, strict=True):
        stop = offset + size
        answer[name] = dict(orderId=shuffled[offset:stop],
                            shuffledIndex=list(range(offset + 1, stop + 1)))
        offset = stop
    return answer


def expected_bytes(rules=Rules()):
    answer = {
        "small": small_answer(read(FIXTURES / "orders_small.json"), rules),
        "shuffle": check_vectors(),
        "groupSizes": TEST_SIZES,
        "split": split_answer(read(FIXTURES / "split_cases.json"), rules),
    }
    return (json.dumps(answer, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def raw_counts(document):
    counts, ids = select(document, Rules())
    articles, sizes = set(), set()
    boxes = 0
    for order in document.values():
        for box in order["item_sequence"].values():
            boxes += 1
            articles.add(box["article"])
            sizes.add(dimensions(box))
    digest = hashlib.sha256("\n".join(ids).encode("ascii")).hexdigest()
    return dict(orders=len(document), boxes=boxes, articles=len(articles),
                dimensions=len(sizes), **counts, uniqueIdsSha256=digest)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument("--raw", type=Path, metavar="FILE", help="Print counts and the ID digest only")
    modes.add_argument("--write", action="store_true", help="Regenerate the synthetic reference")
    args = cli.parse_args()
    if args.raw is not None:
        try:
            report = raw_counts(read(args.raw))
        except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError):
            cli.exit(1, "Unable to read a valid order document.\n")
        print(json.dumps(report, sort_keys=True))
        return
    data = expected_bytes()
    if args.write:
        EXPECTED.write_bytes(data)
    if EXPECTED.read_bytes() != data:
        cli.exit(1, "Synthetic reference differs.\n")
    print("Synthetic reference matches. Both shuffle vectors verified.")


if __name__ == "__main__":
    main()
