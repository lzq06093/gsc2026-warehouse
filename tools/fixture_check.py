"""Compare only the six synthetic JSON records affected by math-library roundoff."""
import json
import math
from typing import NamedTuple

FILES = frozenset({"audit_expected.json", "cell_expected.json", "rebuild_free.json",
                   "repair_pilots.json", "run_expected.json", "new_pallet_expected.json"})
ABS_LIMIT = 1e-9


class Comparison(NamedTuple):
    floats: int
    max_abs: float
    identical: bool


def _object(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return value


def _finite(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("Expected a finite JSON number")
    return value


def _decode(raw):
    if type(raw) is not bytes:
        raise TypeError("Expected JSON bytes")
    return json.loads(raw, object_pairs_hook=_object, parse_float=_finite, parse_constant=_finite)


def compare(name, expected, actual):
    """Require the same JSON structure and exact non-floats, even on byte-identical input."""
    if name not in FILES:
        raise ValueError("Fixture not approved for float comparison")
    count = 0
    maximum = 0.0

    def visit(left, right, path):
        nonlocal count, maximum
        if type(left) is not type(right):
            raise ValueError(f"{path}: type {type(left).__name__} != {type(right).__name__}")
        if isinstance(left, dict):
            if list(left) != list(right):
                raise ValueError(f"{path}: object keys or order differ")
            for key in left:
                visit(left[key], right[key], f"{path}.{key}")
        elif isinstance(left, list):
            if len(left) != len(right):
                raise ValueError(f"{path}: list length differs")
            for i, (a, b) in enumerate(zip(left, right, strict=True)):
                visit(a, b, f"{path}[{i}]")
        elif isinstance(left, float):
            difference = abs(left - right)
            if difference > ABS_LIMIT:
                raise ValueError(f"{path}: absolute difference {difference!r} exceeds {ABS_LIMIT}")
            count += 1
            maximum = max(maximum, difference)
        elif left != right:
            raise ValueError(f"{path}: value differs")

    visit(_decode(expected), _decode(actual), name)
    return Comparison(count, maximum, expected == actual)


def check(name, expected, actual):
    result = compare(name, expected, actual)
    print(f"Fixture {name} floats={result.floats} maxAbs={result.max_abs!r} bytesIdentical={result.identical}")
    return result


def check_control(raw, label, observation):
    """Compare one S7 projection in JSON form without changing the archived replay transcript."""
    name = "new_pallet_expected.json"
    try:
        def encode(value):
            return json.dumps(value, separators=(",", ":"), allow_nan=False).encode("ascii")

        return compare(name, encode(_decode(raw)[label]), encode(observation))
    except (KeyError, ValueError) as exc:
        raise ValueError(f"Independent control {label} changed. {exc}") from exc
