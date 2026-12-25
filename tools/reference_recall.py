"""Independent finite-state oracle for synthetic pallet recalls. No external orders."""
from __future__ import annotations

import argparse
from collections import defaultdict, deque
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
import json
from math import prod
from pathlib import Path
import random

FIXTURE = Path(__file__).resolve().parents[1]/"tests"/"fixtures"/"recall_expected.json"
# Action tokens contain one operation and a one-based box or pallet number.
# Upper case denotes system tasks, lower case human tasks. Q asks for recall.
BOX_KINDS = "BERP"
PALLET_KINDS = "CLSU"


@dataclass(frozen=True)
class State:
    decks: tuple
    modes: str       # H denotes an open pallet assigned to a human.
    active: int      # zero means idle
    buffer: tuple
    recall: str      # N, Q, I, H, C
    pending: tuple   # only Q and I affect future scheduling


def replace(text, i, value):
    return text[:i-1]+value+text[i:]


class Model:
    def __init__(self, decks, edges):
        self.home = {b: p for p, deck in enumerate(decks, 1) for b in deck}
        self.above = {b: {hi for low, hi in edges if low == b} for b in self.home}
        self.start = State(tuple(map(tuple, decks)), "C"*len(decks), 0, (), "N"*len(self.home), ())

    def location(self, s, b):
        p = self.home[b]
        if b in s.decks[p-1]:
            return {"L": "L", "S": "S"}.get(s.modes[p-1], "O")
        if b in s.buffer:
            return "B"
        return "R" if s.recall[b-1] == "C" else "T"

    def blockers(self, deck, b):
        todo = list(self.above[b])
        seen = set()
        while todo:
            j = todo.pop()
            if j in deck and j not in seen:
                seen.add(j)
                todo.extend(self.above[j])
        return seen

    def on(self, p):
        return [b for b, owner in self.home.items() if owner == p]

    def tasks(self, s):
        p = s.active
        if not p:
            return []
        deck = s.decks[p-1]
        priority = defaultdict(list)
        wanted = [b for b in s.pending if self.home[b] == p]
        for b in wanted:
            where = self.location(s, b)
            if where == "T":
                priority[0].append(("R", b))
            elif where == "B":
                priority[1].append(("E", b))
            elif not self.blockers(deck, b):
                priority[2].append(("E", b))
        covers = set().union(*(self.blockers(deck, b) for b in wanted if b in deck))
        for j in reversed(deck):
            if j in covers and j not in wanted and not self.blockers(deck, j):
                priority[3].append(("B", j))
        for j in reversed(s.buffer):
            if self.home[j] == p:
                priority[4].append(("P", j))
        priority[5].append(("C", p))
        return priority[min(priority)]

    def extra(self, s):
        p = s.active
        if not p or any(self.location(s, j) == "T" for j in self.on(p)):
            return []
        if not any(self.home[j] == p for j in s.pending+s.buffer):
            return []
        ordinary = {j for code, j in self.tasks(s) if code == "B"}
        deck = s.decks[p-1]
        return [("M", j) for j in reversed(deck) if not self.blockers(deck, j)
                and s.recall[j-1] == "N" and j not in ordinary]

    def legal(self, s, make_room=False):
        """Construct the set of possible completions, independent of event parsing."""
        options = set(self.tasks(s))
        if make_room:
            options.update(self.extra(s))
        for p, mode in enumerate(s.modes, 1):
            deck = s.decks[p-1]
            if mode == "C" and deck and not set(s.pending).intersection(deck):
                options.add(("L", p))
            if mode == "L":
                options.add(("S", p))
            if mode != "H":
                continue
            group = self.on(p)
            held = [b for b in group if self.location(s, b) == "T"]
            if held:
                options.add(("r", held[0]))
                continue
            for b in group:
                loc = self.location(s, b)
                if loc == "B" or (loc == "O" and not self.blockers(deck, b)):
                    if s.recall[b-1] == "H":
                        options.add(("e", b))
                    elif s.recall[b-1] == "N":
                        options.add(("b" if loc == "O" else "p", b))
            if all(s.recall[b-1] != "H" for b in group):
                options.add(("u", p))
        return options

    def move(self, s, action):
        """Apply an already enabled action and dispatch eligible work immediately."""
        op, j = action
        kind = op.upper()
        decks, modes, active = list(s.decks), s.modes, s.active
        buffer, recall, pending = s.buffer, s.recall, s.pending
        outcome = "done"
        p = j if kind in PALLET_KINDS+"D" else self.home[j]
        deck = decks[p-1]
        if kind == "Q":
            if recall[j-1] != "N":
                return s, "duplicate"
            if modes[p-1] in "HLS":
                recall = replace(recall, j, "H")
                outcome = "handedToHuman"
            else:
                pending += (j,)
                recall = replace(recall, j, "Q")
        elif kind == "D":  # Final rejection of a load, indexed by pallet.
            modes = replace(modes, p, "H")
            outcome = "handedToHuman"
        elif kind == "F":
            active, modes = 0, replace(modes, p, "H")
            for b in pending:
                if self.home[b] == p:
                    recall = replace(recall, b, "H")
            pending = tuple(b for b in pending if self.home[b] != p)
            outcome = "handedToHuman"
        elif kind == "X":
            return s, "rejected"
        elif kind in "BEM":
            decks[p-1] = tuple(b for b in deck if b != j)
            if kind in "BM":
                buffer += (j,)
            else:
                buffer = tuple(b for b in buffer if b != j)
        elif kind == "R":
            recall = replace(recall, j, "C")
            pending = tuple(b for b in pending if b != j)
        elif kind == "P":
            buffer = tuple(b for b in buffer if b != j)
            decks[p-1] += (j,)
        elif kind in PALLET_KINDS:
            modes = replace(modes, p, "O" if kind == "U" else kind)
            if kind == "C":
                active = 0
        if not active:
            if "O" in modes:
                active = modes.index("O")+1
            elif pending:
                active = self.home[pending[0]]
                modes = replace(modes, active, "O")
        for b in pending:
            if self.home[b] == active:
                recall = replace(recall, b, "I")
        if kind == "Q" and recall[j-1] != "H":
            outcome = "started" if recall[j-1] == "I" else "waiting"
        return State(tuple(decks), modes, active, buffer, recall, pending), outcome


def enumerate_states(model, make_room=False):
    """Breadth-first reachability followed by a reverse search from all terminal nodes."""
    initial = model.start
    todo = deque([initial])
    reverse = {initial: set()}
    terminal = set()
    good = bad = 0
    candidates = [(k, b) for k in BOX_KINDS+BOX_KINDS.lower() for b in model.home]
    candidates += [(k, p) for k in PALLET_KINDS+PALLET_KINDS.lower()
                   for p in range(1, len(initial.decks)+1)]
    if make_room:
        candidates += [(k, b) for k in "Mm" for b in model.home]
    while todo:
        state = todo.popleft()
        if all(mode == "S" or (mode == "C" and not deck)
               for mode, deck in zip(state.modes, state.decks)):
            terminal.add(state)
        legal = model.legal(state, make_room)
        actions = [("Q", b) for b in model.home]
        actions += [("F", j) for kind, j in model.tasks(state) if kind in "BEP"]
        actions += [("D", p) for kind, p in sorted(legal) if kind == "L"]
        for action in candidates:
            if action in legal:
                actions.append(action)
            else:
                bad += 1
        for action in actions:
            dest, _ = model.move(state, action)
            good += 1
            if dest not in reverse:
                reverse[dest] = set()
                todo.append(dest)
            reverse[dest].add(state)
    todo.extend(terminal)
    while todo:
        for parent in reverse[todo.popleft()]:
            if parent not in terminal:
                terminal.add(parent)
                todo.append(parent)
    return [len(reverse), good, bad, len(terminal)]


def small_graphs():
    return [Model([[1, 2]], [(1, 2)]), Model([[1, 2, 3]], [(1, 3), (2, 3)]),
            Model([[1], [2, 3]], [(2, 3)])]

SIX = Model([[1, 2, 3, 4], [5, 6]], [(1, 3), (2, 3), (3, 4), (5, 6)])
REQUESTS = ((1,), (4,), (1, 4), (1, 3), (5, 1, 6))
SCRIPT = "L2 Q6 Q1 Q1 B4 XB3 FB3 b3 e1 r1 u1 P3 P4 C1 L1 S2 S1".split()
DIGITS = "0123456789ABC"
OUTCOME = {"started": "s", "waiting": "w", "duplicate": "d", "handedToHuman": "h",
           "done": "c", "rejected": "r"}


def automatic(model, requests):
    state = model.start
    for b in requests:
        state, _ = model.move(state, ("Q", b))
    result = []
    while state.active:
        task = model.tasks(state)[0]
        result.append(task)
        state, _ = model.move(state, task)
    return result


def exact_cost(model, probabilities):
    """Integrate the executed buffer moves and compare against the ancestor product."""
    ids = list(model.home)
    ancestors = defaultdict(set)
    for low in ids:
        for high in model.blockers(model.start.decks[0], low):
            ancestors[high].add(low)
    p = dict(zip(ids, probabilities, strict=True))
    formula = sum((1-p[b])*(1-prod(1-p[j] for j in ancestors[b])) for b in ids)
    weighted = F(0)
    counts = []
    for flags in product((False, True), repeat=len(ids)):
        requests = {b for b, flag in zip(ids, flags) if flag}
        mass = prod(p[b] if b in requests else 1-p[b] for b in ids)
        moves = sum(op == "B" for op, _ in automatic(model, sorted(requests)))
        assert moves == sum(b not in requests and bool(ancestors[b] & requests) for b in ids)
        counts.append(moves)
        weighted += mass*moves
    assert formula == weighted
    return weighted, counts


def stack_checks():
    rng = random.Random(20261225)
    answer = []
    for i in range(40):
        n = 3+i % 5
        # Intervals on successive horizontal layers allow branches and shared blockers.
        spans = [(x := rng.randrange(5), x+rng.randrange(1, 5)) for _ in range(n)]
        edges = [(a+1, b+1) for a in range(n) for b in range(a+1, n)
                 if max(spans[a][0], spans[b][0]) < min(spans[a][1], spans[b][1])]
        model = Model([range(1, n+1)], edges)
        value, counts = exact_cost(model, [F(rng.randint(1, 50), 100) for _ in range(n)])
        answer.append([n, len(counts), str(value)])
    return answer


def ids(items):
    return "".join(DIGITS[x] for x in items)


def token(action):
    return action[0]+DIGITS[action[1]]


def trace(model, actions):
    """Compact, lossless snapshots of the changing fields, tasks and counters."""
    s = model.start
    requests, result = [], []
    counts = [0]*8
    for text in actions:
        j = DIGITS.index(text[-1])
        op = text[0]
        if op in "FX":
            if text[1] == "L":
                assert ("L", j) in model.legal(s)
                if op == "F":
                    op = "D"
            else:
                assert (text[1], j) in model.tasks(s) and text[1] in "BEP"
            counts[6] += 1
        elif op == "Q":
            if j in requests:
                counts[7] += 1
            else:
                requests.append(j)
        else:
            assert (op, j) in model.legal(s, make_room=True)
            counts[1] += op == "R"
            counts[2] += op == "r"
            counts[5] += op.upper() == "B"
        s, outcome = model.move(s, (op, j))
        where = "".join(model.location(s, b) for b in range(1, len(model.home)+1))
        counts[0] = len(requests)
        counts[3] = sum(a == "H" and b in "LS" for a, b in zip(s.recall, where))
        counts[4] = s.recall.count("H")-counts[3]
        result.append("|".join((text, OUTCOME[outcome], where, s.recall, s.modes, str(s.active),
                                ",".join(map(ids, s.decks)), ids(s.buffer), ids(requests),
                                "".join(map(token, model.tasks(s))), ",".join(map(str, counts)))))
    return result


def random_trace(rng, n, m, load_case=False):
    # Two or three pallets, each with up to two independent vertical stacks.
    layout = [10, 10, 20, 20]+([30] if m == 3 else [])
    layout += [10*rng.randint(1, m)+rng.randrange(2) for _ in range(n-len(layout))]
    rng.shuffle(layout)
    decks = [[i for i, v in enumerate(layout, 1) if v//10 == p] for p in range(1, m+1)]
    edges = [(a+1, b+1) for b in range(n) for a in range(b) if layout[a] == layout[b]]
    model = Model(decks, edges)
    s = model.start
    operations = []
    if load_case:
        # Keep the other station busy across both load decisions and a release.
        p, q = rng.sample(range(1, m+1), 2)
        b = rng.choice(decks[p-1])
        operations = ["Q"+DIGITS[b], "XL"+str(q), "FL"+str(q), "u"+str(q)]
        for action in [("Q", b), ("X", q), ("D", q), ("u", q)]:
            s, _ = model.move(s, action)
    for i in range(len(operations), 21):
        moves = sorted(model.legal(s))
        options = moves*3
        options += [("Q", j) for j in sorted(model.home) if s.recall[j-1] == "N"]
        options += [("Q", rng.randint(1, n))]
        gates = [t for t in model.tasks(s) if t[0] in "BEP"]
        if gates and rng.random() < 0.24:
            task = rng.choice(gates)
            op = rng.choice("FFX")
            action = op, task[1]
            operations.append(op+token(task))
        else:
            action = rng.choice(options)
            operations.append(token(action))
        s, _ = model.move(s, action)
    return dict(layout=layout, steps=trace(model, operations))


def coverage(traces):
    box, pallet, recall, events = set(), set(), set(), set()
    for test in traces:
        prev = "O"*len(test["layout"])
        for entry in test["steps"]:
            op, outcome, loc, rec, modes, *_ = entry.split("|")
            box.update(loc)
            pallet.update(modes.replace("H", "O"))
            recall.update(rec)
            if outcome == "w":
                events.add("busy")
            if op[0] == "Q" and outcome != "d":
                before = prev[DIGITS.index(op[-1])-1]
                if before == "B":
                    events.add("buffered")
                if before in "LS":
                    events.add("loaded")
            if op[0] == "u":
                events.add("release")
            prev = loc
    return ["".join(sorted(x)) for x in (box, pallet, recall)]+sorted(events)


def fixture():
    graphs = [enumerate_states(m) for m in small_graphs()]
    assert graphs == [[125, 438, 2856, 125], [1272, 6255, 38951, 1272], [3334, 17921, 127381, 3334]]
    first = Model([[1, 2, 3, 4]], [(1, 3), (2, 3), (3, 4)])
    cost, counts = exact_cost(first, [F(x, 100) for x in (1, 20, 1, 5)])
    assert cost == F(411044, 1000000)
    examples = [trace(SIX, ["Q"+str(j) for j in request]+list(map(token, automatic(SIX, request))))
                for request in REQUESTS]
    rng = random.Random(20261226)
    trials = [random_trace(rng, 5+i % 8, 2+i % 2) for i in range(40)]
    loads = [random_trace(rng, 5+i % 8, 2+i % 2, True) for i in range(10)]
    return dict(loads=loads, graphs=graphs, cost=float(cost), counts=counts, stacks=stack_checks(),
                examples=examples, handoff=trace(SIX, SCRIPT), coverage=coverage(trials), trials=trials)


def expected_bytes():
    return (json.dumps(fixture(), separators=(",", ":"))+"\n").encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Generate the synthetic recall fixture")
    data = expected_bytes()
    if len(data) > 128*1024:
        parser.exit(1, "Fixture exceeds the member limit.\n")
    if parser.parse_args().write:
        FIXTURE.write_bytes(data)
    if FIXTURE.read_bytes() != data:
        parser.exit(1, "Recall reference differs.\n")
    answer = json.loads(data)
    print("States, accepted, rejected, finishable:", answer["graphs"])
    print("Exact ERC", answer["cost"], "stacks", len(answer["stacks"]))
    print("Coverage", answer["coverage"], "bytes", len(data))


if __name__ == "__main__":
    main()
