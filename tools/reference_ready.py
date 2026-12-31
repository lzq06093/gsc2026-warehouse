"""Independent hosted deadlines, fixed examples and paired synthetic warehouse controls."""
import argparse
from collections import Counter
import csv
from itertools import accumulate
import json
from pathlib import Path

from freeze_p1 import require
import reference_ci as reference
from reference_orders import seeded_order

FIXTURE = reference.ROOT/"tests"/"fixtures"/"ci_smoke.json"
HEADER = ["scenario","trial","attempted","beforeExport","afterExport","complete"]


def deadline(seconds,export):
    """A probe may start only before 7080. All seven and the export must finish below 7200."""
    require(len(seconds)==7 and all(type(t) is int and t>=0 for t in [*seconds,export]),"Invalid elapsed time")
    ends=list(accumulate(seconds,initial=0))
    n=sum(when<7080 for when in ends[:-1])
    finish=ends[n]+export
    return [n,ends[n],finish,int(n==7 and finish<7200)]


def examples():
    data=json.loads(FIXTURE.read_bytes())
    require(data==dict(label="synthetic",seconds=[1]*5+[767,1],multipliers=[1,2,6],
                       expected=[773,1546,4638],reserveAt=7080,deadline=7200),"Hosted S1 fixture")
    for factor,total in zip(data["multipliers"],data["expected"],strict=True):
        require(deadline([t*factor for t in data["seconds"]],0)==[7,total,total,1],"Clock multiplier")
    for start,run,delay,accepted in [(7079,120,0,1),(7079,120,1,0),(7079,122,0,0),(7080,1,0,0)]:
        require(deadline([1]*5+[start-5,run],delay)[-1]==accepted,"Clock boundary")


def timelines(i):
    v=seeded_order(31,2027660000+i)
    nominal=v[:7]
    nominal[5]+=760
    for multiplier,delay in zip((1,2,6),v[10:13],strict=True):
        yield deadline([t*multiplier for t in nominal],delay)
    prefix=sum(v[:5])
    for start,last,delay in [(7078+v[7]%5,v[6],1),(7079,119+v[8]%5,0),(7079,119,v[9]%3)]:
        yield deadline(v[:5]+[start-prefix,last],delay)


def clocks(logs,limit=1000):
    stats=Counter()
    seen=set()
    for path in logs:
        with path.open(encoding="ascii") as log:
            roster=[json.loads(line)["attempt"] for line in log]
        require(roster and len(set(roster))==len(roster) and not seen.intersection(roster),"Duplicate scenario")
        seen.update(roster)
        with path.with_name("clock.csv").open(encoding="ascii",newline="") as stream:
            rows=csv.reader(stream,strict=True)
            require(next(rows,None)==HEADER,"Clock header")
            for i in roster:
                for j,values in enumerate(timelines(i),1):
                    require(next(rows,None)==list(map(str,[i,j,*values])),f"Clock disagreement at {i} trial {j}")
                    stats["pass" if values[-1] else "refuse"]+=1
                    stats["attempted"]+=values[0]
            require(next(rows,None) is None,"Unexpected clock record")
    require(seen==set(range(1,limit+1)),"Clock coverage")
    return dict(stats)


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--compare",type=Path)
    cli.add_argument("--logs",type=Path,nargs="+")
    a=cli.parse_args()
    examples()
    require(bool(a.compare)==bool(a.logs),"Supply both controls and MATLAB outputs")
    if a.compare:
        reference.check_small(a.compare,a.logs)
        print("Verified 6000 hosted clocks",clocks(a.logs))
    else:
        print("S1 at 1x, 2x and 6x, plus four boundary cases matched.")


if __name__=="__main__":
    main()
