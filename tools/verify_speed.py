"""Change one replay field at a time without asking the scheduler for a result."""
from copy import deepcopy
from hashlib import sha256
import json
import unittest

import reference_speed as ref


class SpeedChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = ref.read((ref.FIX/"islands_expected.json").read_bytes())["cases"]
        cls.sample = cls.rows[1]

    def test_hand_marks(self):
        self.assertEqual(ref.hand_checks(), 24)
        x = ref.replay(self.rows[0], [1179, 1180])
        self.assertEqual(x[0]["counts"], x[1]["counts"])
        self.assertEqual([s["robots"][0][1] for s in x], [1, 2])

    def test_every_field(self):
        s = ref.native(ref.replay(self.sample, [475])[0])
        for key in s:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "Unexpected "+key):
                ref.check_fields(s, dict(s, **{key: None}))
        with self.assertRaisesRegex(ValueError, "Snapshot fields"):
            ref.check_fields(s, dict(s, unexpected=True))

    def test_no_stale_frame(self):
        for a, b, key in ((257, 258, "counts"), (475, 476, "boxes"), (476, 477, "robots"),
                          (1799, 1800, "pallets"), (444, 470, "pending")):
            before, after = map(ref.native, ref.replay(self.sample, [a, b]))
            after[key] = before[key]
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "Unexpected "+key):
                ref.check_fields(ref.native(ref.replay(self.sample, [b])[0]), after)

    def test_movement_without_count_change(self):
        w = ref.replay(self.rows[3], [601, 602, 661, 662, 745, 746])
        self.assertEqual([q["pallets"][0][1] for q in w[:4]], ["OUT", "MOVE", "MOVE", "A1"])
        self.assertEqual(w[-2]["counts"], w[-1]["counts"])
        self.assertEqual(w[-1]["pallets"], [["X01-P01", "MOVE", 3], ["X01-P02", "MOVE", 2]])

    def test_content_and_index_binding(self):
        times = ref.draw(self.sample, 7)
        buf = json.dumps(list(map(ref.native, ref.replay(self.sample, times)))).encode()
        digest = sha256(buf).hexdigest()
        head = dict(index=7, name=self.sample["name"], times=times, bytes=len(buf), before=digest, after=digest)
        self.assertEqual(ref.compare_record(self.sample, 7, head, buf), len(times))
        for field, why in (("before", "Replay bytes"), ("after", "Replay bytes"), ("bytes", "Replay length"),
                           ("index", "Sample draw"), ("times", "Sample draw"), ("name", "Sample draw")):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, why):
                ref.compare_record(self.sample, 7, dict(head, **{field: None}), buf)
        with self.assertRaisesRegex(ValueError, "Replay bytes"):
            ref.compare_record(self.sample, 7, head, buf[:-1]+b" ")

    def test_unchanged_digest_is_insufficient(self):
        times = ref.draw(self.sample, 9)
        trial = list(map(ref.native, ref.replay(self.sample, times)))
        trial[-1]["counts"][-1] = 0
        buf = json.dumps(trial).encode()
        digest = sha256(buf).hexdigest()
        head = dict(index=9, name=self.sample["name"], times=times, bytes=len(buf), before=digest, after=digest)
        with self.assertRaisesRegex(ValueError, "Unexpected counts"):
            ref.compare_record(self.sample, 9, head, buf)

    def test_pairs_and_medians(self):
        current = sha256((ref.FIX.parents[1]/"src"/"+rap"/"warehouseScene.m").read_bytes()).hexdigest()
        row = dict(old=ref.OLD, current=current, oldFirst=[True, False]*4,
                   cases=[dict(mode=m, samples=n, bytes=b, digest=h) for m, n, b, h in ref.PROOFS],
                   seconds=[[2, 1, 6, 1, 4, 2, 3, 5] for _ in range(8)])
        row["seconds"][-1][3] = 101
        table = ref.timings(row)
        self.assertEqual(table["dense"], [6, 1, 6])
        self.assertEqual(table["combined"], [9, 4, 2.25])
        self.assertEqual(table["sparse"], [3, 5, 0.6])
        for k, v, why in (("seconds", [], "Timing grid"), ("cases", [], "Replay signatures"),
                          ("oldFirst", [True]*8, "Run order"), ("old", "bad", "Benchmark source")):
            with self.subTest(key=k), self.assertRaisesRegex(ValueError, why):
                ref.timings(dict(row, **{k: v}))
        for number in (False, -1, float("nan"), float("inf")):
            bad = deepcopy(row)
            bad["seconds"][3][1] = number
            with self.assertRaisesRegex(ValueError, "Timing grid"):
                ref.timings(bad)
