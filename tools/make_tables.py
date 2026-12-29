"""Generate Markdown tables from the verified chart CSVs. No model runs or network calls."""
from __future__ import annotations

import argparse
from collections import defaultdict
import os
from pathlib import Path

import reference_figures as ref
from figure_report import check_readme,FIGURES
from freeze_p1 import require

ROOT = ref.ROOT
TABLES = ROOT/"out"/"tables"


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
    return [[x[f] if f in ("tier","policy","method","budget","mode","source","case","location","assessment","factor")
             else num(x[f]) for f in columns] for x in ref.read(folder,stem)]


def pair_tables(folder,mode):
    rows = ref.read(folder,"paired")
    config = ref.stats.plan(mode)
    body = ["## Primary contrasts",
            "A negative mean favors the first method. E2 uses orders. E3 averages all three arrival draws "
            "within a warehouse before resampling. E4 uses only lower single-carton requests with completed "
            "local and rebuild trajectories. The repair table retains excluded transfers.",
            table(["Pair","Unit","n","Mean","Median","Better","Tied","Worse","Worst increase"],
                  [[r["id"]+" "+config["primary"][r["id"]]["first"]+" minus "+config["primary"][r["id"]]["second"],
                    "moves" if r["id"]=="E2" else "s",*(num(r[f]) for f in
                    ("n","mean","median","better","tied","worse","worst"))] for r in rows]),
            "## Paired mean intervals",
            f'Confidence level {100*config["confidence"]:.0f}%. Interval choice **{config["interval"]}**. '
            "All methods are displayed for sensitivity. A constant observation set uses a flagged point. "
            "Usable counts include nonconstant bootstrap-t samples only."]
    matrix = []
    for q in rows:
        values = [q["id"],q["seed"],q["draws"],q["usable"],q["constant"]]
        for name in ref.stats.METHODS:
            values.append(f'[{num(q[name+"Lo"]):.4f}, {num(q[name+"Hi"]):.4f}]')
        matrix.append(values)
    body.append(table(["Pair","Seed","Draws","Usable","Point","Percentile","BCa","Studentized"],matrix))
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
            table(["Position","Order","M1R ERC","B1 ERC","Difference","M1R pallets","B1 pallets"],
                  project(f,ref.NAMES[4],ref.HEADERS[4].split(","))),
            "## E4 | Recovery and custody",
            "Means include only assignments completed automatically by all three methods. "
            "Total recorded work includes partial motion before handoff and excludes unobserved staff time. "
            "The table keeps unavailable requests in the slot count.",
            table(["Tier","Policy","Slots","Available","Handoffs","Matched","Mean moves","Mean s","All moves","All s"],
                  project(f,ref.NAMES[6],ref.HEADERS[6].split(",")))]
    return body


def flow_tables(f):
    return ["## E3 | Supply order",
            "Mean time to the last pallet seal in seconds. The difference is relative to fixed supply within each design.",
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
    error = ref.check(figures,built)
    if mode=="pilot":
        print("README and linked pilot claims matched",check_readme((ROOT/"README.md").read_text(encoding="utf-8"),built))
    panels = {"paired":pair_tables(figures,mode),"pallets":pallet_tables(figures),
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
