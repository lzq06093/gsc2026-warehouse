"""Read-only audit of CSV projections, image structure and documented measurements."""
from __future__ import annotations

import argparse
from collections import Counter
import math
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET
import zlib

import reference_compare as p1
import reference_figures as ref
from freeze_p1 import require

ROOT = ref.ROOT
FIGURES = ROOT/"out"/"figures-v67"
NS = "{http://www.w3.org/2000/svg}"


def png(raw):
    require(raw[:8]==b"\x89PNG\r\n\x1a\n" and len(raw)<=131072,"PNG signature or size")
    blocks = []
    i = 8
    while i<len(raw):
        length = int.from_bytes(raw[i:i+4],"big")
        tag = raw[i+4:i+8]
        payload = raw[i+8:i+8+length]
        checksum = raw[i+8+length:i+12+length]
        require(len(payload)==length and len(checksum)==4 and
                zlib.crc32(tag+payload)==int.from_bytes(checksum,"big"),"PNG block")
        blocks.append((tag,payload))
        i+=length+12
    require([x[0] for x in blocks]==[b"IHDR",b"PLTE",b"pHYs",b"IDAT",b"IEND"] and blocks[-1][1]==b"",
            "Raster blocks")
    require(struct.unpack(">IIBBBBB",blocks[0][1])==(3000,1900,8,3,0,0,0),"PNG dimensions")
    require(struct.unpack(">IIB",blocks[2][1])==(11811,11811,1),"PNG density")
    palette = blocks[1][1]
    require(len(palette)%3==0 and 48<=len(palette)<=768 and palette[:3]==b"\xff"*3,"Palette")
    image = zlib.decompress(blocks[3][1])
    require(len(image)==3001*1900 and not any(image[::3001]) and max(image)<len(palette)//3,"Raster decode")
    blank = b"\x00"*3001
    require(image[:12*3001]==image[-12*3001:]==blank*12 and
            all(not any(image[3001*j:3001*j+12]+image[(j+1)*3001-12:(j+1)*3001]) for j in range(1900)),
            "Clipped image border")
    for start,stop in ((30,350),(440,1600),(1700,1870)):
        area = image[start*3001:stop*3001]
        require(10000<=len(area)-area.count(0)<len(area)*.7,"Blank or obscured panel")
    return len(palette)//3


def vector(raw,index,mode):
    require(len(raw)<=131072 and raw.isascii(),"SVG size or text")
    tree = ET.fromstring(raw)
    require(tree.tag==NS+"svg" and tree.attrib==dict(width="720pt",height="456pt",viewBox="0 0 720 456"),
            "SVG page")
    labels = []
    for e in tree.iter():
        require(e.tag in {NS+k for k in ("svg","g","rect","text","polygon","polyline","circle")} and
                not any(k.lower().startswith("on") or "href" in k.lower() or "url(" in v for k,v in e.attrib.items()),
                "Unexpected SVG element")
        if e.tag==NS+"text":
            require(e.text and ref.number(e.attrib["font-size"])>=8 and
                    2<=float(e.attrib["x"])<=718 and 5<=float(e.attrib["y"])<=454,"Clipped or small label")
            labels.append(e.text)
        elif e.tag in (NS+"polygon",NS+"polyline"):
            for pt in e.attrib["points"].split():
                x,y = map(float,pt.split(","))
                require(0<=x<=720 and 0<=y<=456,"Clipped polyline")
        elif e.tag==NS+"circle":
            x,y,r = (float(e.attrib[k]) for k in ("cx","cy","r"))
            require(0<r<=min(x,720-x,y,456-y),"Clipped marker")
        elif e.tag==NS+"rect":
            x,y = float(e.get("x","0")),float(e.get("y","0"))
            require(0<=x<x+float(e.get("width"))<=720 and 0<=y<y+float(e.get("height"))<=456,"Clipped rectangle")
    words = " ".join(labels)
    require(len(labels)>=10 and labels[0].startswith(f"{index:02d} ") and mode.upper() in labels[1],"Figure identity")
    require(index==5 or "exploratory" in labels[1],"Missing exploratory label")
    require("seed" in words.lower() and "interval" in words.lower(),"Seed and interval legend")
    require(index!=4 or "truncated" in words,"Pallet axis disclosure")
    require(index!=5 or all(n in labels for n in ("97.5% INTERVALS","Percentile","BCa","Studentized")),"Missing mean interval")
    return len(labels)


def repair_label(value):
    """Match explicit two-step decimal rounding for the one-place repair bars only."""
    from decimal import Decimal,ROUND_HALF_UP
    clean = Decimal(str(value)).quantize(Decimal("0.0000000001"),rounding=ROUND_HALF_UP)
    return str(clean.quantize(Decimal("0.1"),rounding=ROUND_HALF_UP))


def e2_headings(tree,old,new):
    """The tight-cap note repeats the right comparison. Require both independent panel titles."""
    names = ("M1R minus B1","M1RB minus B1B2")
    note = f"Tight cap / {names[1]} {old:+.6f} (exploratory) M1RB2 minus B1B2 {new:+.6f} (descriptive)"
    labels = [(" ".join(e.text.split()),float(e.get("x")),float(e.get("y"))) for e in tree.iter(NS+"text")]
    for title,at in zip(names,(34,375),strict=True):
        hits = [(x,y) for t,x,y in labels if t==title]
        require(len(hits)==1 and abs(hits[0][0]-at)<.001 and 100<hits[0][1]<125,
                "Displayed receipt 5 panel heading")
    notes = [(t,x,y) for t,x,y in labels if t.startswith("Tight cap")]
    require(len(notes)==1 and notes[0][0]==note and 0<notes[0][1]<50 and 400<notes[0][2]<440,
            "Displayed receipt 5 tight cap note")


def interval_labels(tree,pairs):
    """Bind each label to its own endpoints in the same panel and check the primary emphasis."""
    labels=[(float(x.get("x")),float(x.get("y")),x.text,x.get("font-weight")) for x in tree.iter(NS+"text")]
    for start,key in ((40,"E2"),(381,"E2Pool")):
        rows=[(s,bold) for x,y,s,bold in labels if start<=x<=start+301 and 350<y<395]
        wanted=[]
        for name,method in (("Percentile","percentile"),("BCa","bca"),("Studentized","studentized")):
            first,last=pairs[key][method]
            weight="bold" if method=="bca" else "normal"
            wanted.extend([(name,weight),(f"[{first:.3f}, {last:.3f}]",weight)])
        require(rows==wanted,"Interval labels, bounds or primary emphasis "+key)


def displayed(raw,caption,index,built):
    """Check displayed claims independently of the sidecars and the render routine."""
    tables,pairs = built
    rows = tables[index-1]
    tree = ET.fromstring(raw)
    labels = [" ".join(e.text.split()) for e in tree.iter(NS+"text")]
    words = " | ".join(labels)
    expected = []
    snippets = []
    prose = []
    if index in (5,6,7):
        snippets.append("BCa primary")
        prose.append("BCa is primary. Tables retain percentile and studentized intervals for sensitivity.")
    if index==1:
        expected.extend(q[0] for q in rows if q[1] not in ("direction","carrier"))
        count = sum(q[1] in ("intake","rack","outbound") for q in rows)
        snippets.extend([f"{count} robotic arms",f"{len(ref.island.HOMES)} home positions",
                         f"{len(ref.island.SLOTS)} storage locations"])
        prose.extend(q[0] for q in rows if q[4])
        positions = {e.text:float(e.get("y")) for e in tree.iter(NS+"text")}
        levels = [[positions[r[0]] for r in rows if r[1]==key] for key in ("outbound","rack","intake")]
        require(max(levels[0])<min(levels[1]) and max(levels[1])<min(levels[2])
                and positions["O-OUT"]<positions["O-IN"], "Outbound must be above intake")
        prose.append("upper edge")
        lanes = [r for r in rows if r[1]=="direction"]
        arrows = []
        for line in tree.iter(NS+"polyline"):
            xy = [tuple(map(float,q.split(","))) for q in line.get("points").split()]
            if len(xy)==2 and xy[0][0]==xy[1][0] and abs(xy[0][1]-xy[1][1])==20:
                arrows.append((xy[0][0],1 if xy[0][1]>xy[1][1] else -1))
        require([s for _,s in sorted(arrows)]==[r[5] for r in sorted(lanes,key=lambda v:v[2]) for _ in range(2)],
                "Projected travel directions")
    elif index==2:
        expected.extend(str(q[2]) for q in rows)
        expected.extend(f"{sum(q[i] for q in rows):.3f}" for i in (3,4))
        expected.extend(f"{100*q[1]:g}% request" for q in rows)
    elif index==3:
        for pct in ref.RATES:
            a = [q for q in rows if q[0]==pct]
            excess = math.fsum(q[6]*q[7] for q in a)/a[0][8]
            expected.extend([f"{pct}%",f"{excess:+.3f}"])
            snippets.extend([f"{a[0][8]} orders",f"{sum(q[7] for q in a)} pallets per rate"])
        snippets.append("202746000")
    elif index==4:
        expected.extend(f"{rate}% recall" for rate in ref.RATES)
        expected.extend(ref.ALL_PACK)
        prose.extend(("M1RB","B1B2","M1RB2","descriptive"))
        diamonds = [g for g in tree.iter(NS+"g") if g.get("stroke")=="#183B6D"]
        require([len(g) for g in diamonds]==[1,4,4,4,4] and
                all(t.tag==NS+"polygon" for g in diamonds for t in g),"All-rule diamond count")
        lines = [e.get("points").split() for e in tree.iter(NS+"polyline") if len(e.get("points").split())==4]
        require(len(lines)==len(ref.ALL_PACK)*len(ref.RATES),"Tradeoff traces")
        limits = re.search(r"truncated to ([0-9.-]+) through ([0-9.-]+)",words)
        require(limits is not None,"Tradeoff ticks")
        lo,hi = map(float,limits.groups())
        require(lo<min(x[4] for x in rows) and hi>max(x[4] for x in rows),"Truncated points")
        for i,pct in enumerate(ref.RATES):
            peak = max(1,math.ceil(1.05*max(x[5] for x in rows if x[0]==pct)))
            for j,method in enumerate(ref.ALL_PACK):
                actual = lines[len(ref.ALL_PACK)*i+j]
                seq = [q for q in rows if q[:2]==[pct,method]]
                for m,(point,value) in enumerate(zip(actual,seq,strict=True)):
                    x,y = map(float,point.split(","))
                    if method=="M1RB2":
                        shape = [tuple(map(float,t.split(","))) for t in diamonds[i+1][m].get("points").split()]
                        require(len(shape)==4 and all(abs(u-x-dx)<.0011 and abs(v-y-dy)<.0011
                                for (u,v),(dx,dy) in zip(shape,((0,-7.5),(7.5,0),(0,7.5),(-7.5,0)),strict=True)),
                                "All-rule diamond position")
                    p = (x-61-341*(i%2))/275
                    z = (224+137*(i//2)-y)/79
                    require(abs(p-(value[4]-lo)/(hi-lo))<=.000003 and abs(z-value[5]/peak)<=.000008,
                            "Projected tradeoff")
        snippets.extend([f"{rows[0][3]} paired orders","100000 + rank"])
    elif index==5:
        old,new = ref.tight_means(tables)
        e2_headings(tree,old,new)
        interval_labels(tree,pairs)
        snippets.extend(["Tight cap",f"M1RB minus B1B2 {old:+.6f} (exploratory)",
                         f"M1RB2 minus B1B2 {new:+.6f} (descriptive)"])
        prose.extend([f"{old:+.6f} (exploratory)",f"{new:+.6f} (descriptive)"])
        snippets.extend(["M1R minus B1","M1RB minus B1B2","Nine choices per side","same range",
                         "95% Bonferroni family"])
        require(labels.count("Paired mean / BCa primary")==2,"Primary method on both E2 panels")
        for key in ("E2","E2Pool"):
            r = pairs[key]
            require(r["confidence"]==.975,"Primary level")
            for k in ("better","worse","tied"):
                expected.append(str(r[k]))
                prose.append(str(r[k]))
            expected.extend(f"{r[k]:+.3f}" for k in ("mean","median","worst"))
            prose.append(f'{r["mean"]:+.3f}')
            expected.extend(f'[{r[k][0]:.3f}, {r[k][1]:.3f}]' for k in ref.stats.METHODS)
            snippets.extend([f'{r["n"]} paired orders',f'seed {r["seed"]}'])
        require(labels.count("97.5% INTERVALS")==2,"Both primary intervals")
        if len(rows)<=100:
            stems=[]
            for e in tree.iter(NS+"polyline"):
                segment=[tuple(map(float,z.split(","))) for z in e.get("points").split()]
                if len(segment)==2 and segment[0][0]==segment[1][0]:
                    stems.append(segment)
            low = min(-1,math.floor(min(q[j] for q in rows for j in (4,9))))
            high = max(1,math.ceil(max(q[j] for q in rows for j in (4,9))))
            require(len(stems)==2*len(rows),"Both order panels")
            for panel,col in enumerate((4,9)):
                for i,row in enumerate(rows):
                    line = stems[panel*len(rows)+i]
                    x = 54+341*panel+290*i/(len(rows)-1)
                    y0 = 261+130*low/(high-low)
                    require(abs(line[0][0]-x)<.00051 and abs(line[0][1]-y0)<.00051 and
                            abs(line[1][1]-(y0-130*row[col]/(high-low)))<.00051,
                            "Common scale and paired order")
    elif index==6:
        r = pairs["E3"]
        snippets.extend([f'{r["n"]} warehouses',f'Two-way minus fixed {r["mean"]:+.2f} s',"2027470000"])
        snippets.extend([f'6 slots Two-way minus fixed {r["mean"]:+.2f} s',
                         f'3 slots Two-way minus fixed {pairs["E3Feed3"]["mean"]:+.2f} s',"97.5%"])
        prose.extend(f'{pairs[key]["mean"]:+.2f}' for key in ("E3","E3Feed3","E3Oneway","E3Feed3Oneway"))
        heads = ("Feed slots","Robots","Delay cap","Notice")
        require([label for label in labels if label in heads]==list(heads), "Supply panel order")
        start, end = labels.index("Feed slots"),labels.index("Robots")
        slots = [str(v[3]) for j in (9,10,11,5) for v in rows if v[0]==j and v[5]=="fixed"]
        require([s for s in labels[start:end] if s in slots]==slots, "Supply slot order")
        for q in rows:
            if q[5]=="fixed":
                expected.extend([f"{q[8]:.1f}"]*(4 if q[0]==5 else 1))
    elif index==7:
        main = pairs["E4"]
        bound = pairs["E4Moves"]
        ample = pairs["E4Ample"]
        legacy = pairs["E4TwoTables"]
        all_time,all_work = main["conditions"][-4:-2]
        snippets.extend([f'{main["mean"]:+.2f} s for {main["n"]} complete pairs',"202746500",
                         f'{bound["mean"]:+.2f} moves for all {bound["n"]}',"97.5% intervals",
                         "The move bound gives no time guarantee."])
        expected.extend(["Rebuild","Free","Restore","Local"]*len(ref.TIERS))
        expected.extend([f"ALL {all_work[4]} REQUESTS","Local vs. 2n - r",
                         f'{abs(all_work[10]):.2f} {"fewer" if all_work[10]<=0 else "more"} moves',
                         f"{all_work[12]} fewer {all_work[13]} tied {all_work[14]} more"])
        prose.extend(["rebuildFree",f'{all_time[7]} handoffs ({all_time[9]})',
                      f'{ample["mean"]:+.2f} s for {ample["n"]} ample pairs',
                      f'{legacy["mean"]:+.2f} s for {legacy["n"]} two-table pairs',
                      f"{all_work[10]:+.2f} moves"])
        bars = [e for e in tree.iter(NS+"rect") if e.get("x") in ("225.000","408.000") and e.get("height")=="8.000"]
        for q in rows:
            expected.extend([repair_label(q[6]),repair_label(q[7]),f"{q[4]} / {q[3]}"])
            if q[1]=="rebuild":
                expected.extend([f"{q[5]} matched",f"{q[3]} available"])
                prose.append(str(q[5]))
            y = 128+80*ref.TIERS.index(q[0])+17*ref.FREE_ROLES.index(q[1])
            for x,width,k in ((225,118,6),(408,126,7)):
                target = width*q[k]/max(1,max(v[k] for v in rows))
                if target:
                    bar, = [v for v in bars if float(v.get('x'))==x and float(v.get('y'))==y]
                    require(abs(float(bar.get('width'))-target)<.00051,"Repair bar scale")
                    bars.remove(bar)
        require(not bars,"Unexpected repair bar")
    elif index==8:
        expected.extend(f"{q[5]:+.1f}" if q[1] else f"{q[4]:.1f}" for q in rows)
        expected.extend(str(sum(q[7] for q in rows if q[0]==k)) for k in ref.STRESS)
        snippets.extend(f"{sum(q[j] for q in rows)} {key}" for j,key in enumerate(
            ("stalls","losses","duplicates","collisions"),9))
        snippets.extend([f"{sum(q[3] for q in rows)} runs","2027470000"])
        prose.append(f"{sum(q[7] for q in rows)} calls")
    elif index==9:
        snippets.extend([f"{rows[0][1]} cases per location",f"{sum(q[1] for q in rows)} requests","2027470000"])
        for q in rows:
            expected.extend([f"{q[2]:.1f}",f"{q[3]:+.2f}"])
    elif index==10:
        for source in ref.SOURCES:
            v = [q for q in rows if q[0]==source]
            n = sum(q[2] for q in v)
            expected.extend([str(v[-1][4]),f"{n} admitted / {len(v)-n} rejected"])
            prose.append(str(v[-1][4]))
        snippets.extend([f"{sum(q[3]>1 for q in rows)} hits above level one","2027490000","202749600","20274900"])
    elif index==11:
        for q in rows:
            expected.extend([f"{q[3]:.2f}",f"{q[5]:.2f}"])
            if not q[1]:
                expected.extend([q[0].upper(),f"{q[2]:.0f}",f"{q[4]:+.1f}%"])
        snippets.append("20274800")
        prose.append(f"{min(q[5] for q in rows):.2f} mm")
    else:
        outcomes = []
        for q in rows:
            outcomes.extend([f"{q[2]} / {q[1]}","Qualified" if q[6] else "Not qualified"])
        require([s for s in labels if s in outcomes]==outcomes,"Ordered gate outcomes")
        snippets.extend([f"First {rows[0][4]}/{rows[0][5]}, repeat {rows[1][4]}/{rows[1][5]}",
                         "20270120","20270220","20270200","202710","202711","202720","202721"])
        require([q[-1] for q in rows]==[0,1,1,0,1] and "did not qualify" in caption,"Gate caption")
    missing = Counter(expected)-Counter(labels)
    require(not missing,f"Displayed numbers {index}: {missing}")
    require(all(x in words for x in snippets),f"Displayed receipt {index}")
    require(all(x in caption for x in prose),f"Caption values {index}")
    return len(expected)+len(snippets)+len(prose)


def movement_claim(row):
    """Keep counts of requests separate from the mean number of moves per request."""
    require(row[0]=="all" and row[2:4]==["fullRebuildBound","moves"] and
            row[4]==row[5]==sum(row[12:15]),"Incomplete E4 movement population")
    return (f'Across all {row[4]} available requests, the charged local move count was below the full rebuild '
            f'bound in {row[12]} cases, equal in {row[13]} and above in {row[14]}. '
            f'The exploratory mean difference was {row[10]:+.6f} moves per request.')


def claims(built):
    _,pairs = built
    tight,extended = ref.tight_means(built[0])
    a,b,c = (pairs[k] for k in ("E2","E3","E4"))
    x,y,z,q = (pairs[k] for k in ("E3Feed3","E3Oneway","E3Feed3Oneway","E4TwoTables"))
    pooled,guarded = pairs["E2Pool"],pairs["E2Bound"]
    moves,ample = pairs["E4Moves"],pairs["E4Ample"]
    all_time,all_moves = c["conditions"][-4:-2]
    return (f'Pilot E2 had {a["better"]} lower, {a["worse"]} higher and {a["tied"]} tied costs on {a["n"]} orders. '
            f'The mean M1R minus B1 difference was {a["mean"]:+.3f} moves. '
            f'M1RB minus B1B2 averaged {pooled["mean"]:+.6f} moves with {pooled["better"]} lower, '
            f'{pooled["tied"]} tied and {pooled["worse"]} higher. Both primary intervals use 97.5%. '
            f'The descriptive M1RB minus B1 mean was {guarded["mean"]:+.6f} moves, lower in {guarded["better"]} orders. '
            f'At the tight limit, the exploratory M1RB minus B1B2 difference was {tight:+.6f} moves per order. '
            f'The descriptive M1RB2 minus B1B2 difference was {extended:+.6f}.\n\n'
            f'Pilot E3 used {b["n"]} warehouse means. Two-way minus fixed averaged {b["mean"]:+.2f} s with six slots '
            f'and {x["mean"]:+.2f} s with three. Two-way minus one-way averaged {y["mean"]:+.2f} s and {z["mean"]:+.2f} s.\n\n'
            f'Pilot E4 had {c["available"]} lower-tier requests. Local minus rebuildFree averaged {c["mean"]:+.2f} s '
            f'for {c["n"]} completed pairs, with {c["first_handoffs"]} local and {c["second_handoffs"]} free handoffs '
            f'({c["second_stops"]}). Local minus the full rebuild bound averaged {moves["mean"]:+.6f} moves '
            f'for all {moves["n"]} requests. Both primary intervals use 97.5%. '
            f'Local minus rebuildAmple averaged {ample["mean"]:+.2f} s for {ample["n"]} completed pairs, with '
            f'{ample["first_handoffs"]} local and {ample["second_handoffs"]} ample handoffs ({ample["second_stops"]}). '
            f'Local minus rebuild averaged {q["mean"]:+.2f} s for {q["n"]} completed pairs, with '
            f'{q["first_handoffs"]} local and {q["second_handoffs"]} rebuild handoffs ({q["second_stops"]}).\n\n'
            f'{movement_claim(all_moves)} RebuildFree had {all_time[7]} handoffs ({all_time[9]}). '
            'Manual completion time is unknown.')


@lru_cache(maxsize=1)
def exploratory_claim():
    import reference_pools as pools
    tight,loose = (r["comparisons"][3] for r in pools.gate_controls(list(pools.gate()))[:2])
    return (f'In the exploratory Gate 1 comparison, M1RB minus B1B2 averaged {loose["mean"]:+.6f} moves per order '
            f'with the loose limit and {tight["mean"]:+.6f} with the tight limit. '
            f'At the tight limit M1RB had {tight["better"]} lower, {tight["tied"]} tied and {tight["worse"]} higher costs.')


def design_claim(built):
    tables,pairs = built
    a,b = pairs["E3"],pairs["E3Feed3"]
    return (f'Figure 06 compares designs {a["design"]} and {b["design"]} at {a["feed_slots"]} and {b["feed_slots"]} '
            f'feed slots per lane. Each primary comparison uses a {100*a["confidence"]:g}% interval. '
            f'Figure 07 compares {len({r[1] for r in tables[6]})} repair policies and shows handoffs separately. '
            'The second E4 primary counts every available lower-tier request against the full rebuild bound.')


@lru_cache(maxsize=1)
def legacy_claims():
    # The anonymous Gate 1 CSV is the sole source of these estimates.
    raw = ref.read(ROOT/"results","p1_gate_runs")
    require(len(raw)==3400,"Gate 1 population")
    table = [[(int(x["pallets"]),Fraction(x["erc"])) for x in raw[i:i+17]] for i in range(0,len(raw),17)]
    choices = [dict(cols=range(i,i+4)) for i in (1,5,9,13)]
    results = p1.decisions(table,(0,choices))
    names = [("Loose","M1R"),("Loose","M1"),("Tight","M1R"),("Tight","M1")]
    lines = []
    for index,(label,group) in enumerate(zip(names,results,strict=True)):
        x,y = [sum(row[r[k]][1] for row,r in zip(table,group))/len(table) for k in (0,1)]
        good,bad = sum(z[3]<0 for z in group),sum(z[3]>0 for z in group)
        percent = float((y-x)*100/x)
        lines.append(f"| {label[0]} | {label[1]} | {float(x):.4f} | {float(y):.4f} | {percent:+.2f}% | {bad} |")
        if index==0:
            totals = [sum(r[a[i]][0] for a,r in zip(group,table)) for i in (1,0)]
            lo,hi = p1.bootstrap([t[3] for t in group])
            lines.extend([f"On {len(group)} distinct BED-BPP orders",f"{-percent:.1f}% lower mean planned ERC",
                          f"lower ERC on {good} orders and higher ERC on {bad}",
                          f"Loose M1R used {totals[0]} pallets overall, B1 used {totals[1]} and B0 used {sum(r[0][0] for r in table)}",
                          f"[{float(lo):.3f}, {float(hi):.3f}]"])
        if index==3:
            lines.append(f"even though {bad} orders had higher cost")
    return lines


def check_readme(text,built):
    text = text.replace("\u2212","-")
    tables,_ = built
    gate = tables[11]
    first = ref.read(ROOT/"results","p2_recall_first")
    second = next(x for x in ref.read(ROOT/"results","p4_exceptions_repeat_runs") if x["name"]=="b06")
    nums = ("zero","one","two","three","four","five","six","seven","eight","nine","ten")
    attempts = max(row[1] for row in tables[9])
    spelling = {60:"sixty"}
    keep = [*legacy_claims(),design_claim(built),exploratory_claim(),
            "Figure 04 shows eight selection rules.", "M1 is an earlier project method.",
            "M1RB2 has 13 candidates, including all nine B1B2 candidates.",
            f'All {nums[gate[0][5]]} lower requests must end with automatic closure. {nums[gate[0][4]].capitalize()} did.',
            f'uses {gate[2][1]} predeclared island scenarios',
            f'B06 sent all {int(second["shipped"])} cartons, including the '
            +nums[int(second["shipped"])-int(second["ordinarySent"])]+" verified aisle transfers",
            ]
    trial = [claims(built),
            f'Each stage has {len(tables[4])} tuning checkpoints',
            f'each source has {spelling.get(attempts,str(attempts))} attempts',
            f'The {nums[len([v for v in tables[10] if v[0].startswith("s")])//2]} synthetic cases and '
            +nums[len([v for v in tables[10] if v[0].startswith("g")])//2]+" archived S9 examples"]
    require("(docs/pilot_checks.md)" in text,"README pilot evidence link")
    pilot = (ROOT/"docs"/"pilot_checks.md").read_text(encoding="utf-8")
    require(exploratory_claim() in (ROOT/"docs"/"limitations.md").read_text(encoding="utf-8"),
            "Missing adverse Gate 1 comparison")
    for key in trial:
        require(key.lower() in pilot.lower(),"Pilot text differs from CSV: "+key)
        require(key.lower() not in text.lower(),"Keep tuning numbers outside README")
    for key in keep:
        require(key.lower() in text.lower(),"README differs from CSV: "+key)
    require(all(not int(row[k]) for row in first for k in ("collisions","unstable","mismatches")) and
            [int(x["index"]) for x in first if x["outcome"]!="done"]==[2,4] and
            "Case 4 required a human handoff" in text and "Case 2 also required a handoff" in text,"Gate 2 cases")
    return len(keep)+len(trial)+3


def verify(folder,mode,built,source=ROOT/'results'):
    ref.stats.plan(mode)
    peak = max(ref.check(folder,built),ref.check_e2(folder,source,mode))
    nr = details = 0
    for j,name in enumerate(ref.NAMES,1):
        pieces = [folder/(name+"."+suffix) for suffix in ("png","svg","csv","md")]
        require(all(p.is_file() and p.resolve()==p and 0<p.stat().st_size<=131072 for p in pieces),"Sidecars")
        colors = png(pieces[0].read_bytes())
        n = vector(pieces[1].read_bytes(),j,mode)
        nr+=n
        caption = pieces[3].read_text(encoding="ascii")
        require(caption.endswith(".\n") and 1==len(caption.splitlines()) and len(caption)>50,
                "Caption "+name)
        details+=displayed(pieces[1].read_bytes(),caption,j,built)
        print(name,len(built[0][j-1]),"rows",colors,"colors",n,"text objects")
    print(details,"visible number and caption checks matched.")
    checked = check_readme((ROOT/"README.md").read_text(encoding="utf-8"),built) if mode=="pilot" else 0
    print("Read back 12 PNGs and SVGs,",nr,"labels. README and linked pilot page match",checked,"CSV claims. Max numeric error",peak)
    return peak


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--compare",required=True,action="store_true")
    cli.add_argument("--mode",choices=("pilot","formal"),default="pilot")
    cli.add_argument("--source",type=Path,default=ROOT/"results")
    cli.add_argument("--figures",type=Path,default=FIGURES)
    args=cli.parse_args()
    built = ref.build(args.source.absolute(),args.mode)
    verify(args.figures.absolute(),args.mode,built,args.source.absolute())


if __name__=="__main__":
    main()
