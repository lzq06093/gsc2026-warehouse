"""Read-only scene equivalence, independent draw and paired warm timing summaries."""
import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from statistics import median

from freeze_p1 import require, unique_object
from reference_orders import seeded_order
import reference_scene as scene


FIX = scene.FIX
OLD = "9c94d7fe760669154f769ca77f1d9489f1c10599f1473b04c346ca9381b55262"
PROOFS = (
    ("dense", 1801, 3364877, "1913a1a12d6e1c55433c4ed026a0bcbad9a259dc4dc573a87cc99f051abea59e"),
    ("events", 491, 905492, "4232abc40224fa631bcd79aac4460b0e381a087f11f91ae229a9c6dd281f7ad4"),
    ("sparse", 13, 16531, "6f87983cc7135f38c48308f9ca20b2046e79defe6639e6c0b27902fec4ce1e00"),
)


def read(blob):
    return json.loads(blob, object_pairs_hook=unique_object)


def replay(raw, times):
    # The Python reader walks the recorded moves and rebuilds occupancy for each instant.
    return scene.reconstruct(dict(raw, times=times, layout="islands"))["scenes"]


def hand_checks():
    spec = read((FIX/"speed.json").read_bytes())
    require(spec["schema"] == "scene-samples-v1" and len(spec["cases"]) == 2, "Hand cases")
    total = 0
    for item in spec["cases"]:
        raw = read((FIX/(item["fixture"]+".json")).read_bytes())["cases"][item["row"]-1]
        require(item["name"] == raw["name"], "Fixture identity")
        wanted = item["marks"]
        for s, target in zip(replay(raw, [q[0] for q in wanted]), wanted, strict=True):
            x, y, _, failed = s["robots"][0]
            require(sum(s["counts"]) == 1, "One carton")
            mark = [s["timeS"], s["counts"].index(1)+1, x, y, failed, len(s["pending"]), len(s["pallets"])]
            require(mark == target, "Hand trace")
            total += 1
    require(total == 24, "Hand coverage")
    return total


def draw(raw, index):
    p = seeded_order(1000, 2027590000+index)
    end = raw["report"]["endS"]
    unique = sorted({int(e.split("|")[1]) for e in raw["events"]})
    selected = [(41*u+v) % (end+1) for u, v in zip(p[:5], p[5:10], strict=True)]
    selected.extend(unique[u % len(unique)] for u in p[10:14])
    return sorted({0, end} | {t+d for t in selected for d in range(-1, 2) if 0 <= t+d <= end})


def native(snapshot):
    """Match base MATLAB jsonencode: heterogeneous cells flatten by column."""
    expected = dict(snapshot)
    for field in ("robots", "problem", "pallets"):
        expected[field] = [x for col in zip(*snapshot[field], strict=True) for x in col]
    for field in ("boxes", "pending"):
        if len(snapshot[field]) == 1:
            expected[field] = snapshot[field][0]
    expected["belts"] = [q[0] if len(q) == 1 else q for q in snapshot["belts"]]
    return expected


def check_fields(expected, actual):
    require(isinstance(actual, dict) and expected.keys() == actual.keys(), "Snapshot fields")
    for key, value in expected.items():
        require(json.dumps(value) == json.dumps(actual[key]), "Unexpected "+key+" at "+str(expected["timeS"]))


def compare_record(raw, i, header, payload):
    times = draw(raw, i)
    require(header["index"] == i and header["name"] == raw["name"] and header["times"] == times, "Sample draw")
    require(header["bytes"] == len(payload), "Replay length")
    require(header["before"] == header["after"] == sha256(payload).hexdigest(), "Replay bytes")
    observations = read(payload)
    require(isinstance(observations, list) and len(observations) == len(times), "Replay coverage")
    for ref, actual in zip(replay(raw, times), observations, strict=True):
        check_fields(native(ref), actual)
    return len(times)


def compare(bank, lines, offset):
    rows = read(Path(bank).read_bytes())["cases"]
    require((offset, len(rows)) in ((0, 512), (512, 528)), "Bank size")
    samples = octets = 0
    with Path(lines).open("rb") as stream:
        for i, raw in enumerate(rows, offset+1):
            header = read(stream.readline())
            payload = stream.readline().rstrip(b"\r\n")
            samples += compare_record(raw, i, header, payload)
            octets += len(payload)
        require(not stream.read(), "Trailing records")
    return len(rows), samples, octets


def timings(record):
    current = sha256((FIX.parents[1]/"src"/"+rap"/"warehouseScene.m").read_bytes()).hexdigest()
    require(record["old"] == OLD and record["current"] == current, "Benchmark source")
    require(record["oldFirst"] == [True, False]*4 and all(
        type(v) is bool for v in record["oldFirst"]), "Run order")
    require(record["cases"] == [dict(mode=m, samples=n, bytes=b, digest=h) for m, n, b, h in PROOFS],
            "Replay signatures")
    rows = record["seconds"]
    require(len(rows) == 8 and all(len(r) == 8 and all(type(x) in (int, float) and
            isfinite(x) and x > 0 for x in r) for r in rows), "Timing grid")
    cols = list(zip(*rows, strict=True))
    table = {"simulation": median(cols[0]), "audit": median(cols[1])}
    for name, j in (("dense", 2), ("events", 4), ("sparse", 6), ("combined", 0)):
        if j:
            left, right = (median(cols[j]), median(cols[j+1]))
        else:
            left, right = (median(r[0]+r[1]+r[k] for r in rows) for k in (2, 3))
        table[name] = [left, right, left/right]
    return table


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--paired", type=Path)
    parser.add_argument("--bank", nargs=3, metavar=("BANK", "REPLAY", "OFFSET"))
    args = parser.parse_args()
    print("Single-carton hand checks:", hand_checks())
    if args.paired:
        print(json.dumps(timings(read(args.paired.read_bytes())), sort_keys=True))
    if args.bank:
        path, replay_path, index = args.bank
        print("Histories, samples, bytes:", *compare(path, replay_path, int(index)))


if __name__ == "__main__":
    main()
