"""Generate Markdown tables from the verified chart CSVs. No model runs or network calls."""
from __future__ import annotations

import argparse
from collections import defaultdict
import os
from pathlib import Path
from statistics import fmean,median

import reference_figures as ref
from figure_report import check_readme,FIGURES
from freeze_p1 import require

ROOT = ref.ROOT
TABLES = ROOT/"out"/"tables-v64"


def cell(q):
    if isinstance(q,float):
        return f"{q:,.4f}".rstrip("0").rstrip(".") if q else "0"
    return str(q)


def table(fields,records):
    def line(v):
        require(len(v)==len(fields),"Table width")
        return "| "+" | ".join(cell(z).replace("|","\\|") for z in v)+" |"
    return "\n".join([line(fields),line(["---"]+["---:"]*(len(fields)-1)),*(line(row) for row in records)])


def num(x):
    value = ref.number(x)
    return int(value) if value.is_integer() else value


def project(folder,stem,columns):
    return [[x[f] if f in ("tier","policy","method","budget","mode","source","case","location","assessment","factor",
                            "policy_stops","local_stops","other_stops","unit","condition","scope","comparator")
             else num(x[f]) for f in columns] for x in ref.read(folder,stem)]


def pair_tables(folder,mode):
    rows = ref.read(folder,"paired")
    config = ref.stats.plan(mode)
    body = ["## Matched comparisons",
            "Each difference is first minus second. Negative values favor the first method. "
            "E2 adds the two nine-choice portfolios after observing Gate 1 and the tuning pilot. "
            "The extra comparison with B1 records a selection bound only. "
            "E3 averages three arrivals per warehouse before resampling. The six-slot primary stays first. "
            "The three-slot primary and the ample E4 baseline were added after the pilot. "
            "E4 time differences use automatic pairs separately for each baseline. The second E4 primary compares "
            "charged local moves with 2n - r on every available lower-tier request. A local handoff adds the "
            "full bound to transports already made. The count gives no time guarantee. Staff time is unmeasured."]
    effects, intervals = [], []
    for q in rows:
        label = q["id"]
        spec = config[q["scope"]][label]
        pair = spec["first"]+" minus "+spec["second"]
        if label.startswith("E3"):
            pair += " ("+q["feed_slots"]+" slots)"
        coverage = [q[k] for k in ("available","n")]
        coverage.append(q["first_handoffs"]+" / "+q["second_handoffs"] if label.startswith("E4") else "-")
        coverage.append(q["first_stops"]+" / "+q["second_stops"] if label.startswith("E4") else "-")
        effects.append([label,q["scope"],pair,"moves" if label.startswith("E2") or label=="E4Moves" else "s",*coverage,
                        *(num(q[f]) if label!="E2Bound" or f in ("mean","better") else "-"
                          for f in ("mean","median","better","tied","worse","worst"))])
        values = [label,q["scope"],f'{100*num(q["confidence"]):g}%',*coverage,
                  q["seed"],q["draws"],q["usable"],q["constant"]]
        for name in ref.stats.METHODS:
            values.append(f'[{num(q[name+"Lo"]):.4f}, {num(q[name+"Hi"]):.4f}]')
        intervals.append(values)
    receipt = ["Available","Paired","Handoffs (first / second)","Stage and reason (first / second)"]
    body.append(table(["ID","Role","Contrast","Unit",*receipt,"Mean","Median","Better","Tied","Worse","Worst increase"],
                      effects))
    body.extend(["## Paired mean intervals",
                 f'Interval choice **{config["interval"]}**. The two primary contrasts in each of E2, E3 and E4 use 97.5% intervals for a '
                 "nominal 95% family per experiment by Bonferroni. The one-way comparisons are secondary. Both earlier "
                 "rebuilds are references. Those intervals are descriptive. All three methods are shown "
                 "for sensitivity. The usable count excludes zero-spread pivots only.",
                 table(["ID","Role","Coverage",*receipt,"Seed","Draws","Usable","Point","Percentile","BCa","Studentized"],
                       intervals)])
    return body


def pool_tables(source,folder,mode):
    rows = ref.read(folder,"e2_conditions")
    plan = ref.stats.plan(mode)
    results = []
    for row in sorted(rows,key=lambda r:(r["scope"]=="exploratory",r["id"]=="E2Bound")):
        spec = plan["descriptive" if row["id"]=="E2Bound" else "primary"][row["id"]]
        fields = [row["rate_pct"],row["budget"],row["scope"],spec["first"]+" minus "+spec["second"],
                  row["n"],num(row["mean"]),row["better"],f'{100*num(row["confidence"]):g}%']
        for method in ref.stats.METHODS:
            fields.append(f'[{num(row[method+"Lo"]):.4f}, {num(row[method+"Hi"]):.4f}]')
        results.append(fields)
    body = ["## E2 | Two primary comparisons and the remaining conditions",
            "The first two rows use 97.5% intervals for a nominal 95% family. Both second-stage pools use nine "
            "candidates. The bound against B1 follows from inclusion. Its magnitude, number improved and intervals "
            "are descriptive. The remaining conditions are exploratory. Each interval uses the same 10,000 paired "
            "order draws with seed 20275002. Negative differences favor the first method.",
            table(["Risk (%)","Cap","Role","Contrast","Orders","Mean ERC difference","Lower","Level",
                   "Percentile","BCa","Studentized"],results)]
    if mode=="pilot":
        timings,summary = [],[]
        for pct in ref.RATES:
            data = ref.pool_data(source,pct,mode)
            a = [num(v["M1RSeconds"]) for v in data]
            b = [num(v["M1RBSeconds"]) for v in data]
            summary.append([pct,len(a),sum(v["firstTimed"]=="M1R" for v in data),
                            fmean(a),fmean(b),median(a),median(b),fmean(y-x for x,y in zip(a,b,strict=True))])
            timings.extend([pct,row["tuningRank"],row["firstTimed"],x,y,y-x]
                           for row,x,y in zip(data,a,b,strict=True))
        body += ["## Candidate computation | seconds",
                 "Both groups start fresh after risk assignment. The five-candidate M1R clock measures B0 plus four "
                 "M1R configurations. M1RB also evaluates four B1 configurations. This comparison excludes selection, "
                 "including any separate work needed to establish the B1 limit for an operational M1R run. "
                 "Group order alternates by rank and rate. Clock differences are local observations.",
                 table(["Risk (%)","Orders","M1R first","Mean five","Mean nine","Median five","Median nine","Mean extra"],
                       summary),
                 table(["Risk (%)","Order","First timed","M1R","M1RB","Nine minus five"],timings)]
    return body


def pallet_tables(f):
    groups = defaultdict(list)
    for row in ref.read(f,ref.NAMES[2]):
        groups[int(row["rate_pct"])].append(row)
    samples = []
    for rate,rows in groups.items():
        n = int(rows[0]["orders"])
        per_order = [sum(num(r[k])*int(r["members"]) for r in rows)/n
                     for k in ("formula_moves","sample_moves","pair_moves","pair_excess")]
        samples.append([rate,n,sum(int(r["members"]) for r in rows),*per_order])
    body = ["## E1 | Independent requests",
            "Mean expected moves per order. Pair excess subtracts the formula from the sum over ordered pairs.",
            table(["Rate (%)","Orders","Pallets","Formula","Sampled","Pairs","Pair excess"],samples),
            "## E2 | Capacity and expected moves",
            "These per-order means include budget misses. The effective limit for finite M1 and M1R selections uses the corresponding B1 count.",
            table(["Rate (%)","Method","Budget","Orders","Mean pallets","Mean ERC","Over effective"],
                  project(f,ref.NAMES[3],ref.HEADERS[3].split(","))),
            "## E2 | Ordered differences",
            "Both panels follow the same order sorted by M1R minus B1.",
            table(["Position","Order","M1R ERC","B1 ERC","Difference","M1R pallets","B1 pallets",
                   "M1RB ERC","B1B2 ERC","Pool difference","M1RB pallets","B1B2 pallets","M1RB minus B1"],
                  project(f,ref.NAMES[4],ref.HEADERS[4].split(","))),
            "## E4 | Recovery and custody",
            "Mean work uses the intersection completed by all four policies. The pair counts separately compare each "
            "policy with local. The difference subtracts the policy from local. "
            "Handoffs use all available requests. Total work includes motion before handoff, excluding staff time. "
            "The slot count includes unavailable requests.",
            table(["Tier","Policy","Slots","Available","Handoffs","All-four pairs","Mean moves","Mean s","All moves","All s",
                   "Local pairs","Local handoffs","Local minus policy (s)","Policy stops","Local stops"],
                  project(f,ref.NAMES[6],ref.HEADERS[6].split(",")))]
    return body


def repair_tables(f):
    rows = project(f,"e4_comparisons",ref.E4_HEADER)
    return ["## E4 | All requests and matched times",
            "Each entry subtracts the named comparator from local. Only the first two lower-tier rows are "
            "primary, with 97.5% intervals reported in [paired](paired.md). Each time comparison uses its "
            "own automatic pairs. The full rebuild bound of 2n - r moves uses all available requests. "
            "A local handoff adds 2n - r to work already performed. The bound has no staff or time measure. "
            "The total pools requests within orders and is descriptive. Stop counts refer to the last refusal "
            "in an exhausted pass, or the recorded local reason. Staff completion times remain unknown.",
            table(["Class","Role","Comparator","Unit","Available","Paired","Local handoffs","Other handoffs",
                   "Local stops","Other stops","Mean","Median","Lower","Tied","Higher"],rows)]


def flow_tables(f):
    return ["## E3 | Supply order",
            "Mean time to the last seal in seconds, relative to fixed supply within each design. "
            "See the paired table for designs 5 and 10, including the secondary one-way comparisons.",
            table(["Design","Robots","Delay cap (s)","Feed slots","Notice","Method","Runs","Warehouses","Mean s","Change (s)"],
                  project(f,ref.NAMES[5],ref.HEADERS[5].split(","))),
            "## E5 | Stress levels",
            "Settings use percentages for risk swaps, charge and bursts. Urgent settings count orders. "
            "Other settings use seconds, with -1 for permanent loss. Robot and rack level 2 cover two units. "
            "Closure level 3 affects two segments. Calls and safety counts are totals.",
            table(["Factor","Level","Setting","Groups","Mean seal (s)","Change (s)","Mean late (s)","Calls",
                   "Mean pallet change","Stalls","Lost","Duplicate","Collision"],
                  project(f,ref.NAMES[7],ref.HEADERS[7].split(","))),
            "## E8 | Same-carton recall",
            "Times are in seconds. Moves and pallet changes subtract the matched no-request control.",
            table(["Location","n","Latency (s)","Extra moves","Other late (s)","Pallet change"],
                  project(f,ref.NAMES[8],ref.HEADERS[8].split(",")))]


def other_tables(f):
    events = ref.read(f,ref.NAMES[9])
    curves = []
    for s in ref.SOURCES:
        a = [e for e in events if e["source"]==s]
        hits = [r for r in a if int(r["level"])>0]
        curves.append([s,len(a),sum(q["admitted"]=="0" for q in a),len(hits),hits[0]["attempt"] if hits else "-",
                       *(num(q["distinct"]) for q in a[9::10])])
    return ["## E6 | Initial discovery",
            "Rejections consume a slot. The last six columns give cumulative distinct signatures. "
            "The regression pass is excluded from discovery.",
            table(["Source","Attempts","Invalid","Hits","First","10","20","30","40","50","60"],curves),
            "## E7 | Simulated timing and clearance",
            "Slowed is one for the impaired treatment. The proximity count is a count of vehicle-pair time samples below 100 mm.",
            table(["Schedule","Slowed","Light (s)","Simulink (s)","Longer (%)","Minimum gap (mm)","Close samples","Seed"],
                  project(f,ref.NAMES[10],ref.HEADERS[10].split(","))),
            "## Gate history",
            "For Gate 2 passed counts automatic completion. The local decision also requires all lower-tier recalls "
            "and its three audits. A lower-tier denominator of zero means the criterion does not apply. "
            "The second Gate 4 run reused observed ranks.",
            table(["Assessment","Runs","Passed","Other","Lower automatic","Lower total","Qualified (1=yes)"],
                  project(f,ref.NAMES[11],ref.HEADERS[11].split(",")))]


def documents(source,figures,folder,mode):
    built = ref.build(source,mode)
    error = max(ref.check(figures,built),ref.check_e2(figures,source,mode))
    if mode=="pilot":
        print("README and linked pilot claims matched",check_readme((ROOT/"README.md").read_text(encoding="utf-8"),built))
    panels = {"paired":pair_tables(figures,mode),"pallets":pallet_tables(figures),
              "pool_comparisons":pool_tables(source,figures,mode),"repair_comparisons":repair_tables(figures),
              "flow":flow_tables(figures),"discovery_and_gates":other_tables(figures)}
    gallery = ["## Measurement tables","\n".join("- ["+k.replace("_"," ").title()+"]("+k+".md)" for k in panels),
               "## Figures"]
    base = Path(os.path.relpath(figures,folder)).as_posix()
    entries = []
    for name in ref.NAMES:
        title = name.replace("_"," ").title().replace(" Erc"," ERC")
        for ext in ("md","png","svg"):
            item = figures/(name+"."+ext)
            require(item.resolve()==item and item.is_file() and 0<item.stat().st_size<=131072,
                    "Incomplete figure set at "+name+"."+ext)
        caption = (figures/(name+".md")).read_text(encoding="ascii").strip()
        links = [f"[{ext.upper()}]({base}/{name}.{ext})" for ext in ("png","svg","csv")]
        entries.append([title,*links,caption])
    gallery.append(table(["Figure","Raster","Vector","Data","Caption"],entries))
    panels["index"]=gallery
    print("Matched all figure data, maximum absolute difference",error)
    files = {}
    for k,sections in panels.items():
        title = "Warehouse figures and tables" if k=="index" else k.replace("_"," ").title()
        content = ["# "+mode.upper()+" | "+title]
        if mode=="pilot":
            content.append("Local development results. The tuning experiments do not establish a result for unseen orders.")
        content.extend(sections)
        files[k+".md"]=("\n\n".join(content)+"\n").encode("ascii")
    return files


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--compare",action="store_true")
    cli.add_argument("--mode",choices=("pilot","formal"),default="pilot")
    cli.add_argument("--source",type=Path,default=ROOT/"results")
    cli.add_argument("--figures",type=Path,default=FIGURES)
    cli.add_argument("--folder",type=Path,default=TABLES)
    args=cli.parse_args()
    folder = args.folder.absolute()
    files = documents(args.source.absolute(),args.figures.absolute(),folder,args.mode)
    require(folder.resolve()==folder,"Table folder")
    for name,raw in files.items():
        f = folder/name
        require(f.resolve()==f and len(raw)<=131072 and (not f.exists() or f.read_bytes()==raw),"Keep existing "+name)
    if not args.compare:
        folder.mkdir(parents=True,exist_ok=True)
    for name,raw in files.items():
        f = folder/name
        if not args.compare and not f.exists():
            with f.open("xb") as dest:
                dest.write(raw)
        require(f.is_file() and f.read_bytes()==raw,"Missing table or changed output "+name)
    print("Verified",len(files),"Markdown files in",args.mode,"mode.")


if __name__=="__main__":
    main()
