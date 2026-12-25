"""Synthetic single-pallet recall oracle. Coordinates are global unless projected."""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import random

import reference_safety as gate
import reference_move as motion
import reference_packing as grid
import reference_recall as events

FILE = Path(__file__).resolve().parents[1]/"tests"/"fixtures"/"run_expected.json"
SEED = 20270108
TABLES = [tuple(map(int, motion.BUFFER[i:i+3])) for i in (0, 3)]
TOL = motion.TOL


def shift(b, base, direction):
    return tuple(b[j]+direction*base[j] for j in range(3))+b[3:]


def inside(b, base):
    return all(base[k] <= b[k] and b[k]+b[k+3] <= base[k]+grid.DECK[k] for k in (0, 1))


def above(rows, i):
    """Expand upward one box at a time, including separated but obstructing layers."""
    todo = [i]
    reached = set()
    while todo:
        b = rows[todo.pop()]
        for j, c in rows.items():
            if j not in reached and c[2] >= b[2]+b[5]-TOL and grid.contact_area(c, b):
                reached.add(j)
                todo.append(j)
    return reached


def spots(rows, size, rotations, mass, weight, preferred=None):
    placed = tuple(rows)
    inherited = []
    for j, b in enumerate(placed):
        poly, _, ok, _ = grid.support(placed[:j], inherited, b)
        assert ok
        inherited.append(poly)
    choices = grid.candidates(placed, size, rotations, mass, weight)
    if preferred is not None:
        b, angle = preferred
        top = max((r[2]+r[5] for r in placed if grid.contact_area(b, r)), default=0)
        if top == b[2] and mass+weight <= grid.WEIGHT and b[2]+b[5] <= grid.HEIGHT:
            choices.insert(0, b+(angle,))
    seen = set()
    for row in choices:
        if row not in seen and grid.support(placed, inherited, row[:6])[2]:
            yield row
        seen.add(row)


class Recall:
    """An ordered deck, a chronological side-store and one request queue."""

    def __init__(self, rows, requests):
        self.deck = {j: tuple(row[:6]) for j, row in enumerate(rows, 1)}
        self.size = {j: b[3:] for j, b in self.deck.items()}
        # The optional eighth value records an initial quarter-turn on the deck.
        for j, b in enumerate(rows, 1):
            if len(b) == 8 and b[7] == 90:
                self.size[j] = (b[4], b[3], b[5])
        self.mass = {j: b[6] for j, b in enumerate(rows, 1)}
        self.last_plan = None
        self.wanted = list(requests)
        self.store = {}
        self.original = {}
        self.excluded = set()
        self.retries = 0
        self.todo = []
        self.q = motion.posture(motion.HOME, 0)
        self.near = False
        self.finish = ""

    def rest(self, i):
        return {j: box for j, box in (self.deck | self.store).items() if j != i}

    def grasp(self, i, box):
        group = self.rest(i)
        obstacles = motion.FIXED+list(group.values())
        q = motion.posture(motion.center(box), 0)
        if not q:
            return False, set()
        links = motion.gaps(q, (), obstacles, False)[:3]
        self.near |= any(abs(v-motion.LINK) <= 1e-5 for v in links)
        hits = set()
        if links[0] < motion.LINK-TOL:
            points = motion.ends(q)
            for j, other in group.items():
                if j in self.deck and motion.nearest_boxes(points,[motion.limits(other)],range(1, 8)) < motion.LINK-TOL:
                    hits.add(j)
        return min(links) >= motion.LINK-TOL, hits

    def ordered(self, group):
        rank = {j: i for i, j in enumerate(self.deck)}
        return sorted(group, key=lambda j: (self.deck[j][2]+self.deck[j][5], rank[j]), reverse=True)

    def store_options(self, i, keep_clear=None):
        remaining = {j: row for j, row in self.store.items() if i != j}
        options = []
        for index, base in enumerate(TABLES):
            group = [j for j in remaining if inside(remaining[j], base)]
            rows = [shift(remaining[j], base, -1) for j in group]
            for seq, v in enumerate(spots(rows, self.size[i], (0, 90),
                                          sum(self.mass[j] for j in group), self.mass[i])):
                options.append((v[2]+v[5], index, seq, shift(v[:6], base, 1), v[6]))
        for _, _, _, dest, angle in sorted(options):
            if keep_clear and i in above(remaining | {i: dest}, keep_clear):
                continue
            if (i, dest) not in self.excluded and self.grasp(i, dest)[0]:
                yield dest, angle

    def preview(self, action):
        kind, i, dest, angle = action
        if kind in ("Buffer", "MakeRoom"):
            b = self.deck.pop(i)
            self.original.setdefault(i, (b, 0 if b[3:] == self.size[i] else 90))
            self.store[i] = dest
        elif kind == "PlaceBack":
            self.store.pop(i)
            self.deck[i] = dest
        elif kind == "Shift":
            self.store.pop(i)
            self.store[i] = dest
        elif kind == "Extract":
            self.wanted.remove(i)
            if i in self.deck:
                b = self.deck.pop(i)
                self.original.setdefault(i, (b, 0 if b[3:] == self.size[i] else 90))
            else:
                self.store.pop(i)
        else:
            raise AssertionError(kind)

    def sequence(self, blocked, policy, prefer):
        view = deepcopy(self)
        result = []
        while view.store:
            rank = {j: k for k, j in enumerate(view.store)}
            def key(j):
                b = view.store[j]
                area, h = b[3]*b[4], b[5]
                return [(rank[j],), (area, h, rank[j]), (h, area, rank[j])][policy]
            for j in sorted(view.store, key=key, reverse=True):
                if j in blocked or above(view.store, j) or not view.grasp(j, view.store[j])[0]:
                    continue
                options = spots(view.deck.values(), view.size[j], (0, 90),
                                sum(view.mass[k] for k in view.deck), view.mass[j],
                                view.original[j] if prefer else None)
                choice = next((row for row in options if (j, row[:6]) not in view.excluded
                               and view.grasp(j, row[:6])[0]), None)
                if choice is not None:
                    result.append(("PlaceBack", j, choice[:6], choice[6]))
                    view.preview(result[-1])
                    blocked = set()
                    break
            else:
                self.near |= view.near
                return None
        self.near |= view.near
        return result

    def arrange(self, blocked):
        view = deepcopy(self)
        prefix = []
        while view.store:
            for policy in range(3):
                for prefer in (False, True):
                    suffix = view.sequence(blocked, policy, prefer)
                    if suffix:
                        self.near |= view.near
                        return prefix+suffix
            for i in view.ordered(view.deck):
                if i in blocked or above(view.deck, i) or not view.grasp(i, view.deck[i])[0]:
                    continue
                option = next(view.store_options(i), None)
                if option:
                    prefix.append(("MakeRoom", i, *option))
                    view.preview(prefix[-1])
                    blocked = set()
                    break
            else:
                self.near |= view.near
                return []

    def attempt(self, action):
        kind, i, dest, angle = action
        src = (self.deck | self.store)[i]
        plan, border = motion.plan(src, dest, self.mass[i], list(self.rest(i).values()), self.q)
        self.near |= border
        if plan["reason"]:
            return None, plan["reason"]
        if kind != "Shift":
            after = self.deck.copy()
            after.pop(i, None)
            if kind == "PlaceBack":
                after[i] = dest
            if (i in self.deck and above(self.deck, i) or
                    not all(gate.stable(list(d.values())) and sum(self.mass[j] for j in d) <= grid.WEIGHT
                            for d in (self.deck, after))):
                return self.end("gate"), ""
        self.preview(action)
        self.last_plan = plan
        self.q = plan["endDeg"]
        return dict(kind=kind, box=i, source=src, dest=dest, rotation=angle,
                    link=round(plan["linkMm"], 9), route=plan["route"]), ""

    def try_store(self, kind, i, target=None):
        for n, option in enumerate(self.store_options(i, target)):
            if n == 8:
                break
            item, fault = self.attempt((kind, i, *option))
            if item or fault in ("heavy", "pick", "approach"):
                return item

    def extract(self, i):
        b = (self.deck | self.store)[i]
        x, y, z = motion.RETURN
        dest = (x-b[3]/2, y-b[4]/2, z, *b[3:])
        return self.attempt(("Extract", i, dest, 0 if b[3:] == self.size[i] else 90))[0]

    def end(self, reason):
        self.finish = reason
        if reason == "done":
            self.original.clear()
            self.excluded.clear()
            self.todo.clear()
            self.retries = 0
        return dict(kind="Close" if reason == "done" else "Handover", box=0,
                    reason="" if reason == "done" else reason)

    def requested(self):
        self.todo.clear()
        covers = set().union(*(above(self.deck, i) for i in self.wanted if i in self.deck))
        if any(motion.margin(self.mass[i], self.size[i][2]) < -TOL for i in covers.union(self.wanted)):
            return self.end("heavy")
        buffered = [i for i in self.wanted if i in self.store]
        if buffered:
            for i in buffered:
                blocked = above(self.store, i)
                if not blocked:
                    if self.grasp(i, self.store[i])[0] and (item := self.extract(i)):
                        return item
                else:
                    for j in reversed(self.store):
                        if j in blocked and not above(self.store, j) and self.grasp(j, self.store[j])[0]:
                            if item := self.try_store("Shift", j, i):
                                return item
            return self.end("buffer")
        clear = {j for j in self.deck if not above(self.deck, j)}
        targets = [j for j in self.wanted if j in clear]
        ordinary = targets or [j for j in reversed(self.deck) if j in covers & clear and j not in self.wanted]
        for i in ordinary:
            if self.grasp(i, self.deck[i])[0]:
                item = self.extract(i) if targets else self.try_store("Buffer", i)
                if item:
                    return item
        front = set(ordinary)
        seen = set(front)
        extra = clear.difference(self.wanted, ordinary)
        while front:
            hits = set().union(*(self.grasp(i, self.deck[i])[1] for i in front))
            group = hits.union(*(above(self.deck, j) for j in hits))
            front = group-seen
            seen |= front
            for j in self.ordered(front & extra):
                if self.grasp(j, self.deck[j])[0] and (item := self.try_store("MakeRoom", j)):
                    return item
        for j in self.ordered(extra-seen):
            if self.grasp(j, self.deck[j])[0] and (item := self.try_store("MakeRoom", j)):
                return item
        return self.end("access")

    def step(self):
        if self.wanted:
            return self.requested()
        if not self.store:
            return self.end("done")
        blocked = set()
        while self.retries < 40:
            if not self.todo:
                self.todo = self.arrange(blocked)
            if not self.todo:
                return self.end("arrange")
            act = self.todo.pop(0)
            item, fault = self.attempt(act)
            if item:
                return item
            self.todo.clear()
            self.retries += 1
            if fault in ("heavy", "pick", "approach"):
                blocked.add(act[1])
            else:
                self.excluded.add((act[1], act[2]))
        return self.end("attempts")


def audit(state, all_ids, requests, returned):
    """Physical inventory audit using pairwise intersection, independent of placement."""
    assert not (state.deck.keys() & state.store.keys())
    assert not ((state.deck.keys() | state.store.keys()) & returned)
    assert state.deck.keys() | state.store.keys() | returned == all_ids
    assert returned <= requests
    if state.finish == "done":
        assert requests == returned and not state.store
    if state.finish and requests-returned:
        assert state.finish != "done"
    surfaces = [[*state.deck.values()], [], []]
    for b in state.store.values():
        owners = [p for p, (x, y, _) in enumerate(TABLES, 1)
                  if x <= b[0] and b[0]+b[3] <= x+1200 and y <= b[1] and b[1]+b[4] <= y+800]
        assert len(owners) == 1
        surfaces[owners[0]].append(b)
    for rows, origin in zip(surfaces, [(0, 0, 0)]+TABLES):
        for j, b in enumerate(rows):
            assert all(origin[k] <= b[k] < b[k]+b[k+3] <= origin[k]+limit
                       for k, limit in enumerate((1200, 800, 1500)))
            area = 0
            for k, a in enumerate(rows):
                if j == k:
                    continue
                x, y, z = [min(b[i]+b[i+3], a[i]+a[i+3])-max(a[i], b[i]) for i in range(3)]
                assert min(x, y, z) <= 0
                if a[2]+a[5] == b[2]:
                    area += max(0, x)*max(0, y)
            assert b[2] == 0 or 5*area >= 4*b[3]*b[4]


def run(rows, requests, after=0, late=0, trace=None, snapshot=None):
    state = Recall(rows, requests)
    ids = set(state.deck)
    asked, returned, history = set(requests), set(), []
    audit(state, ids, asked, returned)
    while not state.finish:
        if late and len(history) == after:
            asked.add(late)
            state.wanted.append(late)
        entry = state.step()
        history.append(entry)
        if trace is not None:
            trace.append((entry, state.last_plan if entry['box'] else None))
        if entry["kind"] == "Extract":
            returned.add(entry["box"])
        audit(state, ids, asked, returned)
        assert len(history) <= 500
    assert state.finish == "done" or history[-1]["kind"] == "Handover"
    if snapshot is not None:
        snapshot.update(deck=state.deck, store=state.store, returned=returned, requested=asked,
                        handed=state.finish != "done")
    return dict(rows=rows, requests=requests, after=after, late=late, steps=history,
                final=list(state.q), status=state.finish, failures=state.retries), state.near


def cases():
    s = [(0, 0, 0), (600, 0, 0), (0, 400, 0), (600, 400, 0), (0, 0, 200), (600, 400, 200)]
    t = [(0, 400, 0), (400, 400, 0), (800, 400, 0)]+[(400, 0, j*300) for j in range(4)]
    base = [b+(600, 400, 200, 10) for b in s]
    bridge = [(0, 0, 0, 600, 800, 300, 10), (600, 0, 0, 600, 800, 300, 10)]
    more = [(0, 400, 200), (600, 0, 200), (0, 0, 400), (600, 0, 400), (0, 400, 400), (600, 400, 400)]
    yield base, [5]
    yield base, [1]
    yield base, [1, 4]
    yield [b+(400, 400, 300, 8) for b in t], [2]
    yield [(0, 0, 250*i, 800, 500, 250, 9) for i in range(4)], [1], 3, 4
    yield [b+(600, 400, 200, 19.5 if i == 4 else 10) for i, b in enumerate(s)], [1]
    for width in (600, 450):
        yield bridge+[(150, 100, 300, 900, width, 200, 9)], [1]
    yield [b+(400, 400, 300, 19 if i >= 3 else 8) for i, b in enumerate(t)], [2]
    yield [b+(600, 400, 200, 7) for b in s+more], [1]


def samples():
    rng = random.Random(SEED)
    for index in range(12):
        for _ in range(100):
            rows = []
            if index < 3:
                # Vary the occluding stack and neighboring columns independently.
                for x, y in [(0, 400), (400, 400), (800, 400), (0, 0), (800, 0)]:
                    rows.append((x, y, 0, 400, 400, rng.randrange(230, 306), rng.randrange(5, 13)))
                z = 0
                for _ in range(4):
                    h = rng.randrange(270, 318)
                    rows.append((400, 0, z, 400, 400, h, rng.randrange(6, 14)))
                    z += h
                requested = [2]
            else:
                width = rng.choice([400, 600])
                cells = [(x, y) for y in (0, 400) for x in range(0, 1200, width)]
                tops = [0]*len(cells)
                for k in range(rng.randint(8, 16)):
                    j = k if k < len(cells) else rng.choice([i for i, z in enumerate(tops) if z < 750])
                    h = rng.randint(135, 245)
                    rows.append((*cells[j], tops[j], width, 400, h, rng.randint(4, 13)))
                    tops[j] += h
                requested = rng.sample(range(1, len(rows)+1), 1+index % 2)
            case, near = run(rows, requested)
            if not near:
                yield case
                break
        else:
            raise AssertionError("No unambiguous sample")


def fixture():
    fixed = [run(*a)[0] for a in cases()]
    random_cases = list(samples())
    graph = events.enumerate_states(events.small_graphs()[0], True)
    return dict(seed=SEED, graph=graph, fixed=fixed, samples=random_cases)


def expected_bytes():
    data = (json.dumps(fixture(), separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")
    assert len(data) <= 128*1024
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = expected_bytes()
    if args.write:
        FILE.write_bytes(data)
    else:
        assert data == FILE.read_bytes()
    for i, a in enumerate(json.loads(data)["samples"], 1):
        print(i, len(a["rows"]), a["requests"], a["status"], Counter(t["kind"] for t in a["steps"]))
    print("bytes", len(data))
