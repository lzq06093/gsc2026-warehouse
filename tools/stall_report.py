"""Verify the complete search and independently replay the selected panel."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import audit_stall as replay
import reference_stall as ref
import stall_cases as c
import stall_hunt as hunt
import stall_panel as panel
import stall_search as search

need = ref.flow.require


def digest(x):
    return hashlib.sha256(search.encode(x).encode("ascii")).hexdigest()


def stats(rows):
    durations = sorted(r["score"] for r in rows)
    n = len(rows)
    hist = dict(sorted(Counter(durations).items()))
    counts = Counter()
    violated = Counter()
    for r in rows:
        need(not r["problem"] and 0<=r["score"]<ref.LIMIT and 0<=r["motion"]<ref.LIMIT,
             f"Failed trial {r['family']} {r['index']}")
        need(r["checked"]["home"]==ref.reachable() and r["checked"]["ticks"]==r["checked"]["exclusive"],
             "Missing premise test")
        need(set(r["violated"])<={"feed"},"Unexpected or unresolved exception")
        counts.update(r["checked"])
        violated.update(r["violated"])
    return dict(n=n,stalls=sum(bool(r["problem"]) for r in rows),medianS=durations[(n-1)//2],
                p95S=durations[(95*n-1)//100],maxS=durations[-1],motionS=max(r["motion"] for r in rows),
                delayed=sum(bool(x["violated"]) for x in rows),maxDelayS=max(x["blocked"]["maximumS"] for x in rows),
                episodes=sum(x["blocked"]["episodes"] for x in rows),histogram=hist,checks=dict(counts),
                failedPremises=dict(violated),events=sum(r["events"] for r in rows),digest=digest(rows))


def histories(base,hist,folder):
    summary = []
    receipts = {}
    for name in c.BUDGET:
        rows = base[name]
        initials = sorted(rows,key=lambda r:(-r["score"],r["index"]))[:20]
        need(len(hist[name])==20,"Search starts")
        for r in rows:
            need(r["seed"]==c.SEEDS[name]+r["index"],"Seed drift")
            receipts[name,r["index"],0] = r
        trials = []
        increases = 0
        for r,h in zip(initials,hist[name],strict=True):
            i = r["index"]
            need(h["index"]==i and h["family"]==name and h["initial"]==r["score"],"Wrong search head")
            log = folder/f"{name}-{i:03d}.steps"
            chain = list(map(json.loads,log.read_bytes().splitlines()))
            need(len(chain)==h["attempts"]==c.DIRECTIONS and [x["score"] for x in chain]==h["scores"],
                 "Missing or altered directed receipt")
            p = r
            accepted = []
            issues = []
            checks = Counter()
            for j,x in enumerate(chain,1):
                need(x["index"]==i and x["seed"]==r["seed"] and x["family"]==name,"Search identity")
                if x["problem"] or x.get("violated"):
                    issues.append(dict(step=j,detail=x))
                if x["score"]>p["score"]:
                    accepted.append(j)
                    p = x
                receipts[name,i,j] = x
                checks.update(x.get("checked",{}))
            need(accepted==h["accepted"] and p==h["maximum"] and issues==h["problems"],"Bad search chain")
            need(dict(checks)==h["checks"] and max(x["motion"] for x in chain)==h["motion"],"Search counters")
            trials.extend(chain)
            increases += len(accepted)
        summary.append(dict(family=name,seed=c.SEEDS[name],pilot=name=="large",base=stats(rows),
                            heads=[x["index"] for x in initials],increases=increases,directed=stats(trials)))
    return summary,receipts


def verify(original,directed,reference,observed):
    base = hunt.read(original)
    hist = panel.histories(directed)
    summary,receipts = histories(base,hist,directed)
    selection,lookup = panel.panel(base,hist)
    totals = Counter()
    family = Counter()
    unique = set()
    high = 0
    panel_ids = []
    longest = None
    with reference.open("rb") as source, observed.open("rb") as output:
        for n,(key,line,seen) in enumerate(zip(selection,source,output,strict=True),1):
            name,i,j,score = key
            row = json.loads(line)
            actual = json.loads(seen)
            need(actual["number"]==n==row["number"] and (row["family"],row["index"],row["step"])==key[:3],
                 "Selection number")
            spec = hunt.restore(lookup[name,i],j) if j else search.make(name,i)
            unique.add(digest(spec))
            if name=="large":
                spec["inputArrival"] = [b[4] for o in spec["orders"] for b in o["boxes"]]
                spec["orders"] = [dict(o,boxes=[]) for o in spec["orders"]]
            need(all(row[k]==value for k,value in spec.items()),"Selection input changed")
            traces = row["reference"]
            receipt = receipts[name,i,j]
            need(score==row["progress"]["quietS"]==receipt["score"] and
                 row["progress"]["movingS"]==receipt["motion"] and row["progress"]["startS"]==receipt["at"]
                 and digest([traces[k] for k in ("events","jobs","tracks","decks")])==receipt["digest"],
                 "Selection trace does not match original search")
            if n==1:
                longest = dict(family=name,index=i,step=j,progress=row["progress"])
            totals.update(replay.compare(actual["data"],row))
            if n<=panel.HIGHEST:
                high += 1
            else:
                family[name] += 1
            panel_ids.append(key)
    need(family==panel.COUNTS and high==panel.HIGHEST and len(unique)==len(selection),"Panel coverage")
    original_failures = json.loads(ref.REDUCED.read_bytes())["cases"]
    before = [r["spec"]["index"] for r in original_failures]
    need(before==list(range(3,201,4)),"Incomplete failure record")
    return dict(schema="stall/1",limitS=c.GRID.CLOCK.limit,thresholdS=ref.LIMIT,
                historical=dict(samplePerFamily=200,opposedLimits=before,tightInvalid=[92],
                                reduced=len(before),deletionTrials=sum(r["tried"] for r in original_failures)),
                families=summary,panel=dict(size=len(selection),highest=high,controls=dict(family),
                                             digest=digest(panel_ids),totals=dict(totals),peak=longest),
                recovery="Two idle, empty, compatible decks with full reciprocal feeds may exchange lanes.",
                unresolved=["Immediate head-space availability has counterexamples.",
                            "General progress under multi-robot contention remains unproved."])


def render(v):
    sample = v["panel"]
    totals = sample["totals"]
    lines = ["# Warehouse progress search","","All results are local. The large cases are tuning pilots. "
             "All other cases are synthetic. No final evaluation orders are used.","",
             "## Before the repair","",
             "Each family started with 200 timing runs. Fifty opposed cases reached 86400 s, at indices "
             "3, 7, ... 199. The other six families showed no stall. Tight 92 exceeded island-eight capacity "
             "because one light carton required a side lift there. Its invalid input was corrected and the entire "
             "family was repeated.","",
             "All 50 opposed failures survived reduction as two six-box orders and three interruptions. "
             "Each of 17 single deletions broke the wait. Two empty decks were assigned each other's full feed. "
             "Both idle and healthy arms may now exchange compatible empty decks once all twelve parcels are "
             "physically present and none is being returned or moved. No physical location changes. "
             "All 50 examples completed in both languages.","","## After the repair","",
             "Base seeds are offsets plus the one-based index. Directed searches take the twenty longest gaps "
             "in each family, attempt 200 local changes per head and retain strict improvements. "
             "The table uses nearest-rank percentiles in seconds. Delayed counts runs where a head had "
             "neither its own slot nor a vacancy at some dispatch.","",
             "| Family | Offset | Search | Runs | Stalls | Median | P95 | Longest | Moving | Delayed | Longest delay |",
             "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for s in v["families"]:
        for mode in ("base","directed"):
            a = s[mode]
            values = [s["family"],s["seed"],mode]+[a[k] for k in
                     ("n","stalls","medianS","p95S","maxS","motionS","delayed","maxDelayS")]
            lines.append("| "+" | ".join(map(str,values))+" |")
    peak = sample["peak"]
    gap = peak["progress"]
    lines.extend(["","The independent MATLAB panel matched all {} controls and {} highest-scoring distinct "
                  "cases across {} events, {} jobs, {} exchanges and {} reciprocal vehicle probes.".format(
                      sum(sample["controls"].values()),sample["highest"],totals["events"],totals["jobs"],
                      totals["exchanges"],totals["reciprocal"]),"",
                  f"The longest observed quiet interval was {gap['quietS']} s from {gap['startS']} to "
                  f"{gap['endS']} in {peak['family']} {peak['index']}, change {peak['step']}. "
                  "The JSON retains the fleet and FIFO snapshot, full histograms, premises and search digests.","",
                  "No stall was found in the post-repair search. Immediate sorting space failed as a general premise. "
                  "Waiting heads in these trials cleared. General multi-robot progress remains unproved. "
                  "See [the argument](../docs/progress_argument.md) for the precise scope."])
    return [(search.encode(v)+"\n").encode("ascii"),("\n".join(lines)+"\n").encode("ascii")]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--compare",nargs=4,type=Path)
    mode.add_argument("--write",nargs=4,type=Path)
    args = cli.parse_args()
    v = verify(*(args.write or args.compare))
    paths = [search.ROOT/"results"/("p4_stall."+k) for k in ("json","md")]
    payload = render(v)
    need(all(p.resolve()==p and len(b)<=131072 for p,b in zip(paths,payload)),"Output size or location")
    if args.write:
        need(not any(p.exists() for p in paths),"Existing results")
    for p,b in zip(paths,payload,strict=True):
        if args.write:
            with p.open("xb") as out:
                out.write(b)
        need(p.read_bytes()==b,"Changed "+p.name)
    print("Matched",v["panel"]["size"],v["panel"]["totals"])
    for s in v["families"]:
        print(s["family"],s["base"]["n"],s["directed"]["n"],s["directed"]["delayed"],
              s["base"]["maxS"],s["directed"]["maxS"])


if __name__=="__main__":
    main()
