"""Independent synthetic MiR aisle on an integer event clock."""
import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path

from reference_orders import seeded_order
from reference_two_arms import CLOCK

FIXTURE = Path(__file__).resolve().parents[1]/"tests"/"fixtures"/"oversize.json"
BAYS = range(2, 8)
ENTER, RETURNS, EXIT, TRUCK, SENT, HUMAN, CART = 1, 8, 9, 10, 11, 12, 13
PORTS = (0, 1000, *range(3000, 13001, 2000), 15000, 16500)
SPEED, ACCEL, HANDLE, LAST_CENTER = 1000, 300, 30, 16000
(ASK, LATE, ARRIVAL, REJECT, ADMIT, ASSIGN, START_PICK, PICK, REDIRECT,
 BRAKE, RESUME, PLACE, DROP, HOME, PARK, BOOK, LOAD, DEPART) = range(1, 19)


def abscissa(p):
    y = PORTS[p]
    return y, min(LAST_CENTER, y)


def seconds(d):
    if d <= SPEED*SPEED/ACCEL:
        return math.ceil(math.sqrt(4*d/ACCEL)-1e-10)
    return math.ceil(d/SPEED+SPEED/ACCEL-1e-10)


def movable(x):
    return all(x[k] <= bound for k,bound in zip(
        ("lengthMm", "widthMm", "heightMm", "weightKg"), (2000, 1200, 2200, 1080)))


@dataclass
class Journey:
    start: int
    origin: tuple
    target: tuple
    load: int

    def __post_init__(self):
        self.duration = seconds(max(abs(a-b) for a,b in zip(self.origin, self.target)))
        self.ramp = min(self.duration/2, SPEED/ACCEL)

    def leg(self, finish):
        return [self.start, finish, *self.origin, *self.target, self.load, 1, self.ramp, self.duration]

    def brake(self, clock):
        # The two reference points move with a common normalized progress.
        delta = clock-self.start
        ramp = self.ramp
        u = min(delta, ramp, self.duration-delta)
        if delta <= ramp:
            area = delta**2/2
        elif delta > self.duration-ramp:
            area = ramp*(self.duration-ramp)-(self.duration-delta)**2/2
        else:
            area = ramp*(delta-ramp/2)
        def point(value):
            ratio = value/(ramp*(self.duration-ramp))
            return tuple(a+(b-a)*ratio for a,b in zip(self.origin,self.target))
        start, stop = point(area), point(area+u*u/2)
        stop_time = clock+math.ceil(u-1e-10)
        return [clock, stop_time, *start, *stop, self.load, 2, u, stop_time-clock], stop


def simulate(items, *, journey=Journey):
    # Index 0 is reserved for an empty cart. No calls to the MATLAB scheduler.
    goods = dict(enumerate(items, 1))
    if len({x["itemId"] for x in items}) != len(items):
        raise ValueError("Duplicate item ID")
    ledger = {i: 0 for i in goods}
    # Terminal place, admission time, outside wait, loading time, exit time, manual flag.
    stats = {i: [0, -1, -1, -1, -1, 0] for i in goods}
    waiting, asked, onboard, booked = [], set(), {}, {}
    records, legs = [], []
    position = abscissa(ENTER)
    phase, job, start, port, available, busy, decision = "", 0, 0, 0, None, 0, 0
    motion = None
    agenda = {0}
    for item in items:
        agenda.update([item["arrivalS"], item["knownS"]])
        if item["recallS"] is not None:
            agenda.add(item["recallS"])

    def log(code, who, src=0, dst=0):
        records.append([t, code, who, src, dst])

    def drive(destination, cargo):
        nonlocal available, motion
        motion = journey(t, position, abscissa(destination), cargo)
        available = t+motion.duration

    def priority(i):
        return goods[i]["dueS"], goods[i]["itemId"]

    def end(i, where):
        stats[i][0] = ledger[i] = where
        stats[i][4] = t

    def enter_station():
        while waiting and list(ledger.values()).count(ENTER)<2:
            i = waiting.pop(0)
            log(ADMIT, i, 0, ENTER)
            ledger[i] = ENTER
            stats[i][1:3] = [t, t-goods[i]["arrivalS"]]

    def roll_over():
        nonlocal phase, position, available, job, busy, motion, port
        while available == t:
            if motion is not None:
                if motion.duration:
                    legs.append(motion.leg(t))
                position = motion.target
                motion = None
            if phase == "approach":
                log(START_PICK, job, start, port)
                phase, available = "lifting", t+HANDLE
            elif phase == "lifting":
                log(PICK, job, start, port)
                ledger[job] = CART
                phase = "hauling"
                drive(port, job)
            elif phase == "stopping":
                log(RESUME, job, CART, port)
                phase = "hauling"
                drive(port, job)
            elif phase == "hauling":
                log(PLACE, job, CART, port)
                phase, available = "lowering", t+HANDLE
            else:
                if phase == "lowering":
                    log(DROP, job, CART, port)
                    ledger[job] = port
                    if port == RETURNS:
                        end(job, port)
                else:
                    log(PARK, 0, CART, ENTER)
                busy += t-decision
                job, port, phase, available = 0, 0, "", None

    def select():
        ordinary = [i for i in goods if ledger[i] in (ENTER, *BAYS)]
        urgent = [i for i in asked if ledger[i] in (ENTER, EXIT, *BAYS)]
        if urgent:
            return min(urgent, key=lambda i: (goods[i]["recallS"], i)), RETURNS
        eligible = [i for i in ordinary if goods[i]["knownS"] <= t]
        if eligible and list(ledger.values()).count(EXIT)<2:
            return min(eligible, key=priority), EXIT
        slots = sorted(set(BAYS)-set(ledger.values()))
        incoming = [i for i in ordinary if ledger[i] == ENTER]
        if slots and incoming:
            return min(incoming, key=lambda i: (goods[i]["arrivalS"],i)), slots[0]
        return 0, 0

    while agenda:
        t = min(agenda)
        agenda.remove(t)
        roll_over()
        for i in sorted((k for k,v in booked.items() if v == t), key=priority):
            log(LOAD, i, EXIT, TRUCK)
            ledger[i], stats[i][3] = TRUCK, t
            onboard[i] = t+(-t)%CLOCK.truck
            agenda.add(onboard[i])
            del booked[i]
        for i in sorted(k for k,v in onboard.items() if v == t):
            log(DEPART, i, TRUCK, SENT)
            end(i, SENT)
            del onboard[i]
        for i,x in goods.items():
            if x["recallS"] != t:
                continue
            if ledger[i] in (TRUCK,SENT,HUMAN):
                log(LATE, i, ledger[i], HUMAN)
                stats[i][5] = 1
                continue
            log(ASK, i, ledger[i], RETURNS)
            asked.add(i)
            booked.pop(i,None)
            if i == job and phase in ("approach","lifting","hauling") and port != RETURNS:
                log(REDIRECT, i, port, RETURNS)
                port = RETURNS
                if phase == "hauling":
                    if motion.start < t:
                        legs.append(motion.leg(t))
                        brake, position = motion.brake(t)
                        legs.append(brake)
                        log(BRAKE,i,CART,port)
                        motion, phase, available = None, "stopping", brake[1]
                    else:
                        drive(port, i)
        for i,x in goods.items():
            if x["arrivalS"] != t:
                continue
            log(ARRIVAL, i)
            if movable(x):
                waiting.append(i)
            else:
                log(REJECT, i, 0, HUMAN)
                end(i, HUMAN)
                stats[i][2], stats[i][5] = 0, 1
        enter_station()
        # Reserve only the exit snapshot at opening, never new work during the window.
        if (t+CLOCK.window) % CLOCK.truck == 0:
            eligible = sorted((i for i in goods if ledger[i]==EXIT and i not in asked), key=priority)
            for k, i in enumerate(eligible[:CLOCK.window//CLOCK.load], 1):
                booked[i] = t+k*CLOCK.load
                agenda.add(booked[i])
                log(BOOK, i, EXIT, TRUCK)
        if not phase:
            job, port = select()
            decision = t
            if job:
                start = ledger[job]
                log(ASSIGN, job, start, port)
                phase = "approach"
                drive(start, 0)
                roll_over()
            elif position != abscissa(ENTER):
                log(HOME, 0, CART, ENTER)
                phase = "returning"
                drive(ENTER, 0)
        if available is not None:
            agenda.add(available)
        if any(ledger[i]==EXIT and i not in asked and i not in booked for i in goods):
            agenda.add(t+CLOCK.truck-(t+CLOCK.window)%CLOCK.truck)
        if not phase and all(a[0] for a in stats.values()) and not any(
                x["recallS"] is not None and x["recallS"]>t for x in goods.values()):
            break
    if not all(a[0] for a in stats.values()):
        raise ValueError("Stranded stock")
    return dict(log=records, items=list(stats.values()), legs=legs, endS=t, busyS=busy)


def collect(regular, manifest, *, journey=Journey):
    """Rebuild only eligible diversions from ordinary arrival and request records."""
    requests = {}
    jobs = []
    handlers = {o["orderId"]: o for o in regular["orders"]}
    for record in regular["events"]:
        _, at, kind, _, box, _, order, _, reason = record.split("|")
        if kind == "RecallRequest":
            requests.setdefault(box, int(at))
        if kind == "BoxArrival" and reason in {"size", "weight", "bigArm"}:
            source = handlers[order]
            x,y,z,w = source["boxes"][int(box.rsplit("-",1)[-1])-1][:4]
            jobs.append(dict(itemId=box, orderId=order, arrivalS=int(at), dueS=source["dueS"],
                             knownS=source["knownS"], lengthMm=x, widthMm=y, heightMm=z, weightKg=w))
    for entry in jobs:
        entry["recallS"] = requests.get(entry["itemId"])
    together = manifest+jobs
    require_distinct = {o["orderId"]+f"-{i:03d}" for o in regular["orders"] for i in range(1,len(o["boxes"])+1)}
    if require_distinct.intersection(row["itemId"] for row in manifest):
        raise ValueError("Duplicate ordinary box")
    result = simulate(together,journey=journey)
    result["sentAsItem"] = [x["itemId"] for x in jobs]
    return result


def item(n, arrival=0, known=0, due=2500, recall=None, **changes):
    goods = dict(itemId=f"IT{n:03d}", orderId="", lengthMm=2000, widthMm=1200, heightMm=2200,
                 weightKg=1080, arrivalS=arrival, dueS=due, knownS=known, recallS=recall)
    goods.update(changes)
    return goods


def generated(index, report=False):
    stream = iter(seeded_order(1024, (20279700 if report else 20273700)+index))
    count = 30 if report else (index-1) % 21
    values = []
    for i in seeded_order(count, (20279800 if report else 20276700)+index) if count else []:
        arrival = next(stream) % (6 if index%3 == 1 else 700)
        known = (0, next(stream)*2, next(stream)*6)[next(stream)%3]
        recall = (None,None,None,None,arrival,arrival+30,arrival+35,arrival+49,
                  arrival+60,1200,1259,1260,1300,1801,next(stream)*3,next(stream)*8)[next(stream)%16]
        b = item(i, arrival, known, next(stream)*5, recall,
                 lengthMm=1000+next(stream)%1001, widthMm=650+next(stream)%551,
                 heightMm=800+next(stream), weightKg=120+next(stream)%961)
        if next(stream)%7==0:
            key = ("lengthMm", "widthMm", "heightMm", "weightKg")[next(stream)%4]
            b[key] = dict(lengthMm=2001,widthMm=1201,heightMm=2201,weightKg=1081)[key]
        values.append(b)
    return values


def control(index, items):
    return dict(index=index, input=items, expected=simulate(items))


def fixture():
    controls = [[], [item(1), item(2)]]
    controls.extend([[item(1, recall=t)] for t in (0, 30, 36, 49, 64, 79, 1200, 1259, 1260, 1900)])
    controls.extend([[item(i,0,5000,7000-i) for i in range(1,13)],
                     [item(1,10,50,recall=1),item(2,50,70,weightKg=1081)],
                     [item(1,0,300),item(2,60,60),item(3,100,600,recall=655)]])
    return encode(dict(schema="oversize/1", cases=[control(k, g) for k,g in enumerate(controls,1)]))


def encode(data):
    return (json.dumps(data, separators=(",",":"), allow_nan=False)+"\n").encode("ascii")


def batch(path):
    with path.open("xb") as f:
        for i in range(1,2001):
            f.write(encode(control(i,generated(i))))
        for i in range(1,11):
            f.write(encode(control(2000+i,generated(i,True))))
    print("Synthetic aisle controls: 2000 random groups and 10 groups of 30 for reporting.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", type=Path)
    args = parser.parse_args()
    if args.batch:
        batch(args.batch)
    elif fixture() != FIXTURE.read_bytes():
        raise ValueError("Synthetic aisle fixture differs")
    else:
        print("15 synthetic oversize examples reproduced.")


if __name__ == "__main__":
    main()
