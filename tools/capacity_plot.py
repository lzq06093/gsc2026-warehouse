"""Deterministic, offline SVG of the matched pilot with one shared colour scale."""
from html import escape


def render(table,effects):
    navy,ink,muted = "#102c43","#153449","#405c70"
    white,green = "#ffffff","#6bf0d1"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1230" viewBox="0 0 1800 1230" role="img">',
           '<title>Warehouse capacity pilot, matched across ten tuning groups</title>',
           '<desc>Six rack service times. Vehicle count increases down each panel. '
           'Available feed addresses increase to the right. Each cell gives end and seal times in minutes.</desc>']
    def box(x,y,w,h,c,r=0):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
    def txt(x,y,value,size=18,c=ink,anchor="start",bold=False):
        weight = "bold" if bold else "normal"
        out.append(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" '
                   f'font-weight="{weight}" text-anchor="{anchor}" fill="{c}">{escape(str(value))}</text>')
    def fill(t):
        # Low time is pale. Keep a single scale across all six panels.
        start = (229,246,239)
        stop = (14,75,107)
        return "#"+"".join(format(round(a+t*(b-a)),"02x") for a,b in zip(start,stop,strict=True))
    def colour(row):
        p = (row[1]-low)/max(high-low,1)
        colour = fill(p)
        linear = []
        for j in (1,3,5):
            v = int(colour[j:j+2],16)/255
            linear.append(v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4)
        y = sum(a*b for a,b in zip(linear,(0.2126,0.7152,0.0722),strict=True))
        return colour,white if y<0.179 else "#000000"
    times = [row[1] for row in table.values() if row[1] is not None]
    low = min(times,default=0)
    high = max(times,default=0)
    box(0,0,1800,1230,"#edf3f5")
    box(0,0,1800,132,navy)
    box(0,0,12,132,green)
    txt(48,42,"TUNING ONLY    /    pilot    /    50 ORDERS    /    FIXED SUPPLY",19,green,bold=True)
    txt(48,94,"How does warehouse capacity affect completion time?",37,white,bold=True)
    txt(1750,56,"150 SETTINGS",24,green,"end",True)
    txt(1750,95,"10 matched groups per setting",20,white,"end")
    txt(46,176,"Mean minutes",22,navy,bold=True)
    txt(220,176,"Warehouse end in bold, last pallet seal below. Darker cells take longer.",20,muted)
    if times:
        txt(1225,176,f"{low/60:.1f}",19,navy,"end",True)
        for i in range(20):
            box(1240+21*i,156,21,22,fill(i/19))
        txt(1674,176,f"{high/60:.1f}",19,navy,bold=True)
    for n,sec in enumerate(sorted({k[2] for k in table})):
        x = 40+580*(n%3)
        y = 207+397*(n//3)
        box(x,y,560,378,white,10)
        txt(x+18,y+36,f"Rack arm    {sec} s",23,navy,bold=True)
        txt(x+535,y+36,"Feeds per lane",17,muted,"end")
        txt(x+20,y+75,"Fleet",16,muted,bold=True)
        for feed in range(2,7):
            a = x+68+(feed-2)*96
            txt(a+45,y+75,feed,17,muted,"middle",True)
            for fleet in range(3,8):
                b = y+87+56*(fleet-3)
                if feed==2:
                    txt(x+36,b+32,fleet,19,navy,"middle",True)
                row = table[fleet,feed,sec]
                if row[0]<10:
                    box(a,b,91,51,"#f8e8db",5)
                    txt(a+45,b+32,"NA",17,navy,"middle",True)
                    continue
                shade,text = colour(row)
                box(a,b,91,51,shade,5)
                txt(a+45,b+22,f"{row[1]/60:.1f}",20,text,"middle",True)
                txt(a+45,b+42,f"{row[3]/60:.1f}",15,text,"middle")
                if (fleet,feed,sec)==(7,6,42):
                    out.append(f'<rect x="{a-1}" y="{b-1}" width="93" height="53" rx="6" '
                               'fill="none" stroke="#ce5509" stroke-width="3"/>')
    box(40,1005,1720,157,navy,10)
    txt(64,1041,"Mean time saved at the two endpoints",23,white,bold=True)
    txt(1730,1041,"Positive values mean an earlier finish. Each comparison holds the other two factors fixed.",
        17,"#d7e6ef","end")
    for i,(label,name) in enumerate((("fleet","3 to 7 vehicles"),("feeds","2 to 6 feeds"),("rack","60 to 30 s per rack action"))):
        x = 65+i*570
        txt(x,1081,name,18,green,bold=True)
        item = effects[label]
        if item is None:
            txt(x,1124,"NA   /   missing partner",18,white)
        else:
            txt(x,1127,f'{item["end"]/60:+.1f} min',29,white,bold=True)
            txt(x+188,1125,f'Seal {item["seal"]/60:+.1f} min    /    {item["pairs"]} pairs',18,white)
    txt(44,1201,"Orange marks the reference. A missing partner suppresses the affected mean. Truck departures are discrete.",
        18,muted)
    txt(1754,1201,"LOCAL    /    pilot",18,navy,"end",True)
    out.append("</svg>")
    return ("\n".join(out)+"\n").encode("ascii")
