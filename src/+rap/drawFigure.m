function description = drawFigure(p,k,D)
%DRAWFIGURE Twelve charts with independent coordinates and publication-sized text.
%   Inputs - FigurePage object, panel index and figure data.
%   Outputs - Panel description after drawing into the supplied page.
%   Units - page points and axis-specific units.
%   Errors - rap:FinalLocked or rap:PrimaryInterval for inconsistent figure settings.
assert(p.mode=="pilot" && D.mode=="pilot",'rap:FinalLocked','Only pilot figures are available.');
assert(p.interval=="bca" && string(D.plan.interval)=="bca", ...
    'rap:PrimaryInterval','Figure and plan must both select BCa.');
charts = {@layout,@cost,@sampling,@tradeoff,@delta,@supply,@repair,@stress,@withdraw,@discovery,@vehicle,@gates};
description = charts{k}(p,D,D.F{k});
if ismember(k,5:7)
    description = description+" BCa is primary. Tables retain percentile and studentized intervals for sensitivity.";
end
end

function description = layout(p,D,a)
m = D.map;
names = D.keys{1}{1,2};
roles = D.keys{1}{2,2};
arms = nnz(a(:,2)<=3);
bots = nnz(a(:,2)==4);
p.header(1,"System map","The warehouse and its transfer lanes", ...
    compose("%d robotic arms    /    %d home positions    /    %d storage locations    /    One cell = 1 m", ...
    arms,bots,numel(m.slots)));
step = 15;
left = 36;
rows = max(m.cells(:,2));
cols = max(m.cells(:,1));
w = rap.oversizeMap();
bottom = 112+step*max(rows,w.boundsMm(4)/m.cellMm);
top = bottom-rows*step;
X = @(u)left+(u-.5)*step;
Y = @(v)bottom-(v-.5)*step;
p.rect(left,top,step*cols,step*rows,p.light);
for x = 1:cols-1
    p.seg([1 1]*X(x+.5),[top top+rows*step],p.white,.55);
end
for y = 1:rows-1
    p.seg([left left+cols*step],[1 1]*Y(y+.5),p.white,.55);
end
start = left+w.boundsMm(1)/m.cellMm*step;
sideTop = bottom-w.boundsMm(4)/m.cellMm*step;
p.rect(start,sideTop,diff(w.boundsMm(1:2))/m.cellMm*step,diff(w.boundsMm(3:4))/m.cellMm*step,"#E5F3EE");
p.seg([start-7 start-7],[sideTop bottom-w.boundsMm(3)/m.cellMm*step],p.green,.9,"--");
p.t(left,top-12,"OUTBOUND   /   ORDINARY FLOOR",8.5,p.muted,true);
p.t(start,sideTop-10,"SIDE AISLE",8.5,p.green,true);
for q = a.'
    tag = names(q(1));
    role = roles(q(2));
    x = X(q(3));
    y = Y(q(4));
    c = p.blue;
    if q(5)
        c = p.red;
    end
    switch role
        case "rack"
            p.rect(x-1.9*step,y-1.9*step,3.8*step,3.8*step,c);
            for v = [-1.38 -1.02 1.02 1.38]
                p.seg(x+step*[-1.42 1.42],y+v*step*[1 1],p.white,.9);
            end
            p.t(x,y,tag,12,p.white,true,"center");
            if q(5)
                p.poly(x+[19 30 30],y+[-30 -30 -19],p.white);
            end
        case "home"
            p.rect(x-step*.46,y-step*.46,.92*step,.92*step,p.ink);
            p.t(x,y,tag,8,p.white,true,"center");
        case "intake"
            p.rect(x-12,y-7,24,14,c);
            p.t(x,y,tag,8.7,p.white,true,"center");
            if q(5)
                p.poly(x+[7 12 12],y+[-7 -7 -2],p.white);
            end
        case "outbound"
            p.rect(x-2.9*step,y-7,5.8*step,14,c);
            p.t(x,y,tag,9,p.white,true,"center");
            if q(5)
                p.poly(x+2.9*step+[-8 0 0],y+[-7 -7 1],p.white);
            end
        case "direction"
            for distance = [-31 30]
                endY = y+distance;
                p.seg([x x],endY-q(6)*[-13 7],p.muted,1.35);
                p.poly(x+[-3.6 3.6 0],endY-q(6)*[6 6 13],p.muted);
            end
        case "carrier"
            p.rect(x-11,y-7,22,14,p.plum);
            p.t(x,y,"E1",8.8,p.white,true,"center");
        case "oversize"
            p.mark(x-15,y,p.green,"d",4);
            p.t(x-8,y,tag,8.3,p.green,true);
    end
end
p.seg([left left+5*step],top+(rows+1.6)*step*[1 1],p.ink,1.8);
for j = [0 5]
    p.seg((left+j*step)*[1 1],top+step*(rows+[1.32 1.88]),p.ink,1.5);
end
p.t(left+5*step+9,top+(rows+1.6)*step,"5 m",9.3,p.ink,true);
p.t(left+170,top+(rows+1.6)*step,compose("Grid    %d x %d cells",cols,rows),9.3,p.muted);
p.t(480,116,"READING THE FLOOR",9.4,p.muted,true);
legend = ["U    Inbound arms" "K    Rack islands" "A    Outbound arms" "R    Robot homes" ...
    "Heavy-capable stations" "E1    Express carrier stops" "O    Oversize route"];
for i = 1:numel(legend)
    y = 143+29*(i-1);
    c = [p.blue p.blue p.blue p.ink p.red p.plum p.green];
    p.rect(481,y-5,10,10,c(i));
    if i==5
        p.poly([486 491 491],y+[-5 -5 0],p.white);
    end
    p.t(502,y,legend(i),10.7,p.ink,true);
end
p.seg([480 685],[337 337],p.lineColor);
p.t(481,355,"Arrows mark one-way lanes.",9.8,p.muted);
p.t(481,372,"The side aisle has a separate vehicle.",9.8,p.muted);
p.footer("One island layout   /   fixed geometry   /   no seed or interval", ...
    "Cells locate service points. Rack footprints, entry and exit stops and the side aisle are shown in plan view.");
description = "Three outbound arms run along the upper edge. Two intake arms sit below the eight rack islands. U2, K8 and A3 share the heavy-station color.";
end

function description = cost(p,~,a)
p.header(2,"Cost model","Which cartons block a recall?", ...
    "ERC counts the expected number of other cartons moved to reach the requested ones.");
p.t(38,115,"ONE PALLET",9.4,p.muted,true);
p.t(261,115,"IF REQUESTED ALONE",9.4,p.muted,true);
p.t(478,115,"BLOCKERS MOVED",9.4,p.muted,true);
c = [p.blue p.green p.plum];
for j = 1:3
    y = 164+(3-j)*54;
    label = extractBetween("ABC",j,j);
    p.rect(39,y-25,178,50,c(j));
    p.t(55,y,label,20,p.white,true);
    p.t(201,y,compose("%d%% request",round(100*a(j,2))),10,p.white,true,"right");
    p.t(262,y,"Recall "+label,13,p.ink,true);
    p.t(461,y,compose("%d",a(j,3)),16,c(j),true,"right");
    for k = 1:a(j,3)
        p.rect(481+(k-1)*45,y-13,40,26,c(j+k));
        p.t(501+(k-1)*45,y,extractBetween("ABC",j+k,j+k),11,p.white,true,"center");
    end
    if a(j,3)==0
        p.t(481,y,"None",10,p.muted);
    end
    if j>1
        p.seg([261 681],(y+27)*[1 1],p.lineColor,.7);
    end
end
p.rect(32,301,192,6,p.ink);
for x = [38 119 200]
    p.rect(x,307,17,8,p.ink);
end
p.t(262,317,"Request A and B together and only C is an extra move.",10.4,p.muted);
p.rect(31,339,658,53,p.light);
p.t(47,364,"Expected moves",10.8,p.ink,true);
p.t(196,364,compose("%.3f",sum(a(:,4))),18,p.blue,true);
p.t(341,364,"Pairwise sum",10.8,p.ink,true);
p.t(471,364,compose("%.3f",sum(a(:,5))),18,p.red,true);
p.footer("One three-carton example   /   eight request subsets   /   no seed or interval", ...
    "Independent requests. A shared blocker is charged once. The requested cartons themselves do not add to ERC.");
description = "A request for A alone requires moving both B and C. A request for B alone requires moving C. The top carton has no blocker.";
end

function description = sampling(p,D,a)
subtitle = "Each symbol represents one pallet at one recall rate. The dashed diagonal marks equality.";
if any(a(:,2)==0)
    subtitle = "Symbols are pallet means in groups sorted by formula within each rate. The dashed diagonal marks equality.";
end
p.header(3,"E1   /   Cost check","Expected moves and sampled moves",subtitle);
cols = [p.blue p.green p.plum p.red];
shape = ["s" "d" "^" "o"];
m = max(4,4*ceil(max(a(:,4:5),[],'all')/4));
X = @(z)58+244*z/m;
Y = @(z)362-244*z/m;
p.t(58,105,"Sample mean   /   moves per pallet",9.4,p.muted,true);
for j = linspace(0,m,5)
    p.seg(X([0 m]),Y([j j]),p.lineColor,.65);
    p.seg(X([j j]),Y([0 m]),p.lineColor,.65);
    p.t(48,Y(j),string(j),9,p.muted,false,"right");
    p.t(X(j),377,string(j),9,p.muted,false,"center");
end
p.t(180,394,"Formula   /   moves per pallet",9.2,p.muted,true,"center");
p.seg(X([0 m]),Y([0 m]),p.ink,1.25,"--");
gaps = zeros(1,4);
for j = 4:-1:1
    v = a(a(:,1)==D.rates(j),:);
    p.mark(X(v(:,4)),Y(v(:,5)),cols(j),shape(j),4.5,false);
    count = v(1,9);
    gaps(j) = sum(v(:,7).*v(:,8))/count;
end
p.t(355,117,"Excess from adding every pair",14,p.ink,true);
p.t(355,140,"Pairwise sum minus ERC, mean moves per order",9.9,p.muted);
p.t(356,173,"RATE",8.5,p.muted,true);
p.t(684,173,"EXCESS",8.5,p.muted,true,"right");
p.seg([355 684],[184 184],p.lineColor,.8);
limit = max(.01,max(gaps));
for j = 1:4
    y = 205+(j-1)*43;
    p.key(362,y,cols(j),shape(j),string(D.rates(j))+"%");
    p.rect(420,y-5,191,10,p.light);
    p.rect(420,y-5,191*gaps(j)/limit,10,cols(j));
    p.t(683,y,compose("%+.3f",gaps(j)),11,cols(j),true,"right");
end
p.t(354,379,"Bars start at zero. All excess values use the same scale.",9.5,p.muted);
p.footer(compose("%d orders   /   %d pallets per rate   /   100,000 draws per pallet   /   descriptive, no interval", ...
    count,sum(v(:,8))),"Seed = 202746000 + 100 x order rank + pallet number. The rates reuse the same underlying draws.");
description = "The left panel places the sampled mean against the formula. The right panel shows the excess cost of adding individual blocking pairs at each recall rate.";
end

function description = tradeoff(p,D,a)
p.header(4,"E2   /   Capacity","Pallet count and expected moves", ...
    "Each trace joins four budgets in order. Coincident choices share a point. The vertical scales differ by panel.");
colors = [p.palette "#A51654" "#006873" "#183B6D"];
colors(3:4) = ["#729D88" "#C78D75"];
marks = [p.symbols "o" "s" "d"];
positions = [36 76 116 156 197 245 303 360];
sizes = [4.4 5.0 5.0 5.0 5.0 8.0 9.5 15];
for k = 1:numel(D.methods)
    p.mark(positions(k),108,colors(k),marks(k),sizes(k),k==1 || k==5);
    p.t(positions(k)+9,108,D.methods(k),9.2,p.ink,true);
end
p.t(687,108,"Budget sequence    B0 - 1,   B0,   B0 + 1,   unlimited",9.4,p.muted,false,"right");
lo = floor(10*min(a(:,5)))/10-.05;
hi = ceil(10*max(a(:,5)))/10+.05;
tick = max(.1,ceil((hi-lo)/.8)/10);
for j = 1:4
    mask = a(:,1)==D.rates(j);
    values = a(mask,:);
    peak = max(1,ceil(max(values(:,6))*1.05));
    x = 61+341*mod(j-1,2);
    y = 224+137*floor((j-1)/2);
    X = @(v)x+275*(v-lo)/(hi-lo);
    Y = @(v)y-79*v/peak;
    p.t(x,y-92,compose("%d%% recall",D.rates(j)),10.7,p.ink,true);
    p.t(x+275,y-92,"Mean ERC   /   moves per order",8.6,p.muted,false,"right");
    for level = [0 peak/2 peak]
        p.seg(X([lo hi]),Y([level level]),p.lineColor,.65);
        p.t(x-9,Y(level),compose("%g",level),8.6,p.muted,false,"right");
    end
    for target = ceil(lo/tick)*tick:tick:hi
        p.seg(X([target target]),Y([0 peak]),p.lineColor,.6);
        p.t(X(target),y+12,compose("%.1f",target),8.6,p.muted,false,"center");
    end
    for k = 1:numel(D.methods)
        series = values(values(:,2)==k,:);
        if k==8
            p.seg(X(series(:,5)),Y(series(:,6)),colors(k),1.45,"--");
        else
            p.seg(X(series(:,5)),Y(series(:,6)),colors(k),1.1);
        end
    end
    for k = [8 7 6 2 3 4 5 1]
        series = values(values(:,2)==k,:);
        p.mark(X(series(:,5)),Y(series(:,6)),colors(k),marks(k),sizes(k),k==5 || k==1);
    end
end
p.t(360,393,"Mean pallets per order",9.8,p.muted,true,"center");
p.footer(compose("%d paired orders per budget   /   risk seed = 100000 + rank   /   descriptive, no interval",a(1,4)), ...
    compose("Horizontal axes truncated to %.2f through %.2f pallets. The budget sequence includes choices that share a point.",lo,hi));
description = "Each panel plots eight policies at four budgets. Large open diamonds mark M1RB2, circles M1RB and squares B1B2. The thirteen-choice comparison with nine choices is descriptive.";
end

function description = delta(p,D,a)
p.header(5,"E2   /   Paired costs","Expected moves at the loose pallet limit", ...
    "3% recall risk. Negative values favor the first policy. Both panels follow the order ranking on the left.", ...
    "two primary comparisons");
n = size(a,1);
diffs = a(:,[5 10]);
lo = min(-1,floor(min(diffs,[],'all')));
hi = max(1,ceil(max(diffs,[],'all')));
scale = @(v)261-(v-lo)*130/(hi-lo);
spacing = max(1,ceil((hi-lo)/6));
colors = [p.blue p.muted p.red];
shapes = ["o" "s" "^"];
names = ["M1R minus B1" "M1RB minus B1B2"];
notes = ["Original" "Nine choices per side"];
summaries = [D.pairs.E2 D.pairs.E2Pool];
for j = 1:2
    left = 54+341*(j-1);
    X = @(v)left+(v-1)*290/(n-1);
    y = diffs(:,j);
    s = summaries(j);
    p.t(left-20,110,names(j),12,p.ink,true);
    p.t(left+290,110,notes(j),8.9,p.muted,false,"right");
    for tick = unique([0 ceil(lo/spacing)*spacing:spacing:hi])
        p.seg([left-3 left+293],scale([tick tick]),p.lineColor,.6);
        p.t(left-9,scale(tick),string(tick),8.7,p.muted,false,"right");
    end
    p.seg([left-3 left+293],scale([0 0]),p.ink,.95);
    if n<=100
        for i = 1:n
            p.seg(X([i i]),scale([0 y(i)]),colors(2+sign(y(i))),.95);
        end
    end
    for k = 1:3
        mask = sign(y)==k-2;
        p.mark(X(a(mask,1)),scale(y(mask)),colors(k),shapes(k),min(4.4,max(1.4,214/n)));
    end
    for tick = unique([1 round((1:5)*n/5)])
        p.t(X(tick),274,string(tick),8.6,p.muted,false,"center");
    end
    labels = ["Lower" "Tied" "Higher"];
    counts = [s.better s.tied s.worse];
    stats = ["Mean" "Median" "Max rise"];
    values = [s.mean s.median s.worst];
    for k = 1:3
        x = left-15+(k-1)*104;
        p.mark(x,295,colors(k),shapes(k),4.6);
        p.t(x+9,295,labels(k),9.1,colors(k),true);
        p.t(x+85,295,string(counts(k)),10.4,colors(k),true,"right");
        p.t(x-2,314,stats(k),8.7,p.muted);
        p.t(x+85,314,compose("%+.3f",values(k)),9.4,p.ink,true,"right");
    end
    p.rect(left-23,327,320,71,p.faint);
    p.t(left-14,339,"97.5% INTERVALS",8.7,p.muted,true);
    p.t(left+287,339,"Paired mean / BCa primary",8.7,p.muted,false,"right");
    bounds = [s.percentile;s.bca;s.studentized];
    intervalNames = ["Percentile" "BCa" "Studentized"];
    for k = 1:3
        y0 = 339+16*k;
        primary = lower(intervalNames(k))==p.interval;
        p.t(left-14,y0,intervalNames(k),8.9,p.ink,primary);
        p.t(left+287,y0,string(sprintf('[%.3f, %.3f]',bounds(k,:))),9,p.ink,primary,"right");
    end
end
conditions = D.conditions;
tight = conditions(conditions(:,1)==3 & conditions(:,2)==find(D.caps=="base",1),:);
oldMean = tight(tight(:,3)==2,6);
newMean = tight(tight(:,3)==4,6);
p.footer(compose("Tight cap    /    M1RB minus B1B2   %+.6f   (exploratory)         M1RB2 minus B1B2   %+.6f   (descriptive)",oldMean,newMean), ...
    compose("%d paired orders   /   same range   /   seed %d   /   10,000 resamples   /   95%% Bonferroni family", ...
    n,summaries(1).seed));
description = compose("M1R minus B1 has %d lower, %d tied and %d higher costs with mean %+.3f. ", ...
    summaries(1).better,summaries(1).tied,summaries(1).worse,summaries(1).mean)+ ...
    compose("M1RB minus B1B2 has %d lower, %d tied and %d higher with mean %+.3f. Both share one scale.", ...
    summaries(2).better,summaries(2).tied,summaries(2).worse,summaries(2).mean)+ ...
    compose(" Tight cap at 3%% risk, M1RB minus B1B2 %+.6f (exploratory) and M1RB2 minus B1B2 %+.6f (descriptive).",oldMean,newMean);
end

function description = supply(p,D,a)
p.header(6,"E3   /   Supply","Last pallet seal under four operating conditions", ...
    "Differences are seconds relative to fixed supply. Left of zero means earlier sealing. The fixed column gives the original time.", ...
    "two primary designs   /   exploratory panels");
p.key(39,108,p.muted,"s","Fixed");
p.key(112,108,p.blue,"o","One-way");
p.key(204,108,p.red,"d","Two-way");
p.t(687,108,"Shaded rows mark the two primary designs.",9.5,p.muted,false,"right");
groups = {[9 10 11 5],1:5,[6 5 7 8],[5 12]};
titles = ["Feed slots" "Robots" "Delay cap" "Notice"];
column = [4 2 3 5];
primary = [D.plan.primary.E3.design D.plan.primary.E3Feed3.design];
low = min(-20,20*floor(min(a(:,10))/20));
high = max(20,20*ceil(max(a(:,10))/20));
for g = 1:4
    x = 31+338*mod(g-1,2);
    y = 138+143*floor((g-1)/2);
    ids = groups{g};
    X = @(z)x+111+193*(z-low)/(high-low);
    p.t(x,y,titles(g),10.8,p.ink,true);
    p.t(x+95,y,"Fixed (s)",8.8,p.muted,true,"right");
    p.t(x+208,y,"Change from fixed (s)",8.8,p.muted,true,"center");
    for i = 1:numel(ids)
        if any(ids(i)==primary)
            p.rect(x-2,y+19*i-8,317,16,p.light);
        end
    end
    for v = [low 0 high]
        p.seg(X([v v]),[y+10 y+numel(ids)*19+7],p.lineColor,.75);
        p.t(X(v),y+numel(ids)*19+18,string(v),8.6,p.muted,false,"center");
    end
    for i = 1:numel(ids)
        r = a(a(:,1)==ids(i),:);
        yy = y+19*i;
        if g==4
            labels = ["Through" "Stock"];
            tag = labels(r(1,5));
        elseif g==3
            tag = string(r(1,column(g)))+" s";
        else
            tag = string(r(1,column(g)));
        end
        p.t(x+4,yy,tag,9.3,p.ink,any(ids(i)==primary));
        p.t(x+94,yy,compose("%.1f",r(1,9)),9.1,p.ink,false,"right");
        p.mark(X(0),yy,p.muted,"s",3.6);
        for k = 2:3
            levels = [p.muted p.blue p.red];
            shapes = ["s" "o" "d"];
            z = yy+(k-2.5)*7;
            p.seg(X([0 r(k,10)]),[z z],levels(k),1.1);
            p.mark(X(r(k,10)),z,levels(k),shapes(k),4.1);
        end
    end
end
p.t(374,362,compose("6 slots    Two-way minus fixed    %+.2f s",D.pairs.E3.mean),10.5,p.red,true);
p.t(374,383,compose("3 slots    Two-way minus fixed    %+.2f s",D.pairs.E3Feed3.mean),10.5,p.red,true);
p.footer(compose("%d warehouses x 3 draws per design   /   %d trials per method and design   /   no intervals drawn", ...
    D.pairs.E3.n,a(1,7)),"Seed base = 2027470000 + 100 x draw index. Tables show two 97.5% intervals, BCa primary. The 3-slot contrast followed the pilot.");
description = compose("Two-way minus fixed is %+.2f s at six slots and %+.2f s at three. The secondary differences against one-way are %+.2f s and %+.2f s. The second primary design was added after observing the pilot.", ...
    D.pairs.E3.mean,D.pairs.E3Feed3.mean,D.pairs.E3Oneway.mean,D.pairs.E3Feed3Oneway.mean);
end

function description = repair(p,D,a)
p.header(7,"E4   /   Recovery","Repair work and transfers to staff", ...
    "Bars use the same completed cases. Free can change the move order. Handoffs include every available request.", ...
    "exploratory   /   lower-tier primaries below");
p.t(31,106,"TIER",8.8,p.muted,true);
p.t(135,106,"POLICY",8.8,p.muted,true);
p.t(225,106,"MEAN MOVES",8.8,p.muted,true);
p.t(408,106,"MEAN TIME (s)",8.8,p.muted,true);
p.t(684,106,"HANDOFFS",8.8,p.muted,true,"right");
colors = [p.red p.green p.plum p.blue];
markers = ["^" "d" "s" "o"];
tiers = ["Lower" "Middle" "Upper"];
labels = ["Rebuild" "Free" "Restore" "Local"];
for j = 1:3
    top = 118+80*(j-1);
    r = a(a(:,1)==j,:);
    p.seg([31 689],[top top],p.lineColor,.75);
    p.t(32,top+16,tiers(j),12,p.ink,true);
    p.t(32,top+38,compose("%d matched",r(1,6)),9.4,p.muted);
    p.t(32,top+56,compose("%d available",r(1,4)),9.4,p.muted);
    for i = 1:numel(labels)
        yy = top+14+17*(i-1);
        p.key(138,yy,colors(i),markers(i),labels(i));
        w = 118*r(i,7)/max(1,max(a(:,7)));
        t = 126*r(i,8)/max(1,max(a(:,8)));
        p.rect(225,yy-4,w,8,colors(i));
        p.t(382,yy,compose("%.1f",round(round(r(i,7),10),1)),9.7,p.ink,true,"right");
        p.rect(408,yy-4,t,8,colors(i));
        p.t(580,yy,compose("%.1f",round(round(r(i,8),10),1)),9.7,p.ink,true,"right");
        p.t(681,yy,compose("%d / %d",r(i,5),r(i,4)),9.7,colors(i),true,"right");
    end
end
q = D.e4.summary(end-2,:);
tally = D.e4.summary(end-3,:);
p.rect(30,358,660,42,p.light);
p.rect(30,358,4,42,p.blue);
p.t(44,371,compose("ALL %d REQUESTS",q(5)),9.3,p.ink,true);
p.t(44,387,"Local vs. 2n - r",9.5,p.muted);
if q(11)<=0
    p.t(185,372,compose("%.2f fewer moves",abs(q(11))),12,p.blue,true);
else
    p.t(185,372,compose("%.2f more moves",q(11)),12,p.red,true);
end
p.t(185,388,"Mean per request",9,p.muted);
p.t(408,372,compose("%d fewer     %d tied     %d more",q(13),q(14),q(15)),11.2,p.ink,true);
p.t(408,388,"The move bound gives no time guarantee.",9,p.muted);
p.footer(compose("Lower tier    Local minus Free    %+.2f s for %d complete pairs.    Local minus bound    %+.2f moves for all %d.", ...
    D.pairs.E4.mean,D.pairs.E4.n,D.pairs.E4Moves.mean,D.pairs.E4Moves.n), ...
    "Request seed = 202746500 + 100 x rank + class.    Two 97.5% intervals, BCa primary.    Staff completion time unknown.");
description = compose("All four methods completed %d lower, %d middle and %d upper cases in common. Free denotes rebuildFree. Across %d requests Free had %d handoffs (%s). The exploratory difference against the transport bound was %+.2f moves. The lower-tier time references were %+.2f s for %d ample pairs and %+.2f s for %d two-table pairs.", ...
    a(1,6),a(5,6),a(9,6),q(5),tally(8),D.e4.labels(tally(10)),q(11), ...
    D.pairs.E4Ample.mean,D.pairs.E4Ample.n,D.pairs.E4TwoTables.mean,D.pairs.E4TwoTables.n);
end

function description = stress(p,~,a)
p.header(8,"E5   /   Stress","How disruptions change the last seal", ...
    "Each setting is compared with its own control. Positive seconds mean a later seal. Staff calls sum across all four levels.");
labels = ["Risk swaps" "Robot outage" "Rack outage" "Urgent orders" "Closures" "Charge" "Recall burst"];
heads = ["Light" "Medium" "Heavy"];
p.t(32,116,"FACTOR",9,p.muted,true);
p.t(179,116,"Control (s)",9,p.muted,true,"right");
p.t(685,116,"Calls",9,p.muted,true,"right");
for j = 1:3
    p.t(264+143*(j-1),116,heads(j)+"    /    change (s)",9,p.muted,true,"center");
end
for i = 1:7
    v = a(a(:,1)==i,:);
    y = 145+35*(i-1);
    p.seg([31 688],[y-17 y-17],p.lineColor,.65);
    p.t(32,y,labels(i),10.1,p.ink,true);
    p.t(179,y,compose("%.1f",v(1,5)),9.7,p.muted,false,"right");
    for j = 1:3
        x = 197+143*(j-1);
        d = v(j+1,6);
        if d<0
            col = p.green;
            shade = "#E3F3EE";
        elseif d>0
            col = p.red;
            shade = "#FBEFE6";
        else
            col = p.muted;
            shade = p.light;
        end
        p.rect(x,y-12,133,24,shade);
        value = v(j+1,3);
        label = string(value);
        if any(i==[1 6 7])
            label = label+"%";
        elseif value<0
            label = "Permanent";
        elseif any(i==[2 3 5])
            label = label+" s";
            if (i==5 && j==3) || (any(i==[2 3]) && j==2)
                label = "2 x "+label;
            end
        end
        p.t(x+7,y,label,9.1,p.muted);
        p.t(x+126,y,compose("%+.1f",d),10.1,col,true,"right");
    end
    p.t(682,y,string(sum(v(:,8))),11,p.ink,true,"right");
end
p.t(32,390,compose("Recorded across all levels     %d stalls     /     %d losses     /     %d duplicates     /     %d collisions", ...
    sum(a(:,10)),sum(a(:,11)),sum(a(:,12)),sum(a(:,13))),9.6,p.ink,true);
p.footer(compose("%d warehouses per setting   /   %d runs   /   first draw per warehouse   /   descriptive, no interval", ...
    a(1,4),sum(a(:,4))),"Base seed = 2027470000 + 100 x draw index. The charge control starts at 100%. A permanent outage removes one unit.");
description = compose("The grid compares seven stressors with their own controls and shows %d calls to staff across %d runs.",sum(a(:,8)),sum(a(:,4)));
end

function description = withdraw(p,~,a)
p.header(9,"E8   /   Withdrawal","The cost of recalling the same carton at different stages", ...
    "Latency starts at the request. The move difference compares each run with its own warehouse without a request.");
names = ["Before arrival" "Inbound" "On the rack" "On a robot" "On the feed" "Open pallet" "Sealed pallet"];
p.t(32,115,"REQUEST LOCATION",8.8,p.muted,true);
p.t(152,115,"MEAN LATENCY (s)",8.8,p.muted,true);
p.t(437,115,"MEAN CHANGE IN MOVES",8.8,p.muted,true);
hi = max(100,ceil(max(a(:,3))/100)*100);
right = max(1,ceil(max(a(:,4))));
left = min(-1,floor(min(a(:,4))));
X = @(v)437+189*(v-left)/(right-left);
for v = [0 hi/2 hi]
    x = 152+185*v/hi;
    p.seg([x x],[130 363],p.lineColor,.7);
    p.t(x,377,string(v),8.8,p.muted,false,"center");
end
for v = [left 0 right]
    p.seg(X([v v]),[130 363],p.lineColor,.9);
    p.t(X(v),377,string(v),8.8,p.muted,false,"center");
end
for j = 1:7
    y = 145+(j-1)*34;
    p.t(32,y,names(j),10.5,p.ink,true);
    p.rect(152,y-4.5,185*a(j,3)/hi,9,p.blue);
    p.t(397,y,compose("%.1f",a(j,3)),10.4,p.ink,true,"right");
    val = a(j,4);
    c = p.red;
    shape = "d";
    if val<0
        c = p.green;
        shape = "s";
    end
    p.seg(X([0 val]),[y y],c,2.1);
    p.mark(X(val),y,c,shape,6.2);
    p.t(683,y,compose("%+.2f",val),10.4,c,true,"right");
end
p.footer(compose("%d cases per location   /   %d requests   /   seed = 2027470000 + 100 x draw index + 60 + slot   /   descriptive, no interval", ...
    a(1,2),sum(a(:,2))),"Before-arrival latency includes waiting for the box. A positive difference counts additional transports relative to the matched run.");
description = "The left bars compare request latency at seven locations. The right-hand markers show fewer or more transports than the corresponding run without a recall.";
end

function description = discovery(p,D,a)
p.header(10,"E6   /   Scenario search","How many distinct alerts did each source find?", ...
    "A repeated signature counts once per source. Rejected proposals still consume an attempt. The lines show the initial search.");
colors = [p.blue p.green p.red];
marks = ["s" "d" "o"];
styles = ["-" ":" "--"];
names = ["Random" "Fixed rules" "Codex"];
peak = max(5,ceil(max(a(:,5))/5)*5);
X = @(v)58+402*v/60;
Y = @(v)358-222*v/peak;
p.t(57,112,"Distinct signatures",10,p.muted,true);
for y = 0:5:peak
    p.seg(X([0 60]),Y([y y]),p.lineColor,.75);
    p.t(46,Y(y),string(y),9,p.muted,false,"right");
end
for x = 0:10:60
    p.t(X(x),374,string(x),9,p.muted,false,"center");
end
totals = zeros(1,3);
for j = 1:3
    v = a(a(:,1)==j,:);
    x = [0;v(:,2)];
    y = [0;v(:,5)];
    xx = repelem(x,2);
    yy = repelem(y,2);
    p.seg(X(xx(2:end)),Y(yy(1:end-1)),colors(j),1.75,styles(j));
    p.mark(X(x(11:10:end)),Y(y(11:10:end)),colors(j),marks(j),5.9);
    totals(j) = y(end);
end
p.t(256,393,"Proposal number",9.6,p.muted,true,"center");
p.rect(494,109,196,276,p.faint);
p.t(508,129,"AFTER 60 ATTEMPTS",8.8,p.muted,true);
for j = 1:3
    z = 160+(j-1)*64;
    p.key(515,z,colors(j),marks(j),names(j));
    p.t(674,z,string(totals(j)),18,colors(j),true,"right");
    v = a(a(:,1)==j,:);
    p.t(509,z+21,compose("%d admitted    /    %d rejected",sum(v(:,3)),nnz(~v(:,3))),9.2,p.muted);
    p.seg([508 674],[z+34 z+34],p.lineColor,.7);
end
p.t(509,351,compose("%d hits above level one.",nnz(a(:,4)>1)),9.4,p.ink,true);
p.t(509,369,"Higher means more distinct alerts.",9,p.muted);
p.footer(compose("%d attempts   /   %d sources   /   frozen proposal order   /   descriptive, no interval", ...
    size(a,1),numel(D.panels)),"Seed bases    Random 2027490000    /    Rules 202749600    /    Codex 20274900. Each base adds the proposal number.");
description = compose("At 60 attempts, random proposals show %d distinct alerts, fixed rules %d and Codex %d.",totals(1),totals(2),totals(3));
end

function description = vehicle(p,D,a)
names = upper(D.keys{11}{1,2});
p.header(11,"E7   /   Model timing","Schedule duration and closest vehicle spacing", ...
    "Light and Simulink durations include the entire schedule. The impaired runs slow one vehicle and one arm.");
p.t(33,114,"CASE",8.9,p.muted,true);
p.t(153,114,"Light (s)",9.3,p.muted,true,"right");
p.t(254,114,"Simulink (s)",9.3,p.muted,true,"right");
p.t(354,114,"Impaired (s)",9.3,p.muted,true,"right");
p.t(450,114,"Normal increase",9.3,p.muted,true,"center");
p.t(616,105,"Minimum vehicle gap (mm)",9.2,p.muted,true,"center");
p.t(605,121,"Normal",8.7,p.muted,false,"right");
p.t(683,121,"Impaired",8.7,p.muted,false,"right");
p.seg([32 688],[132 132],p.lineColor,.8);
maximum = max(1,max(abs(a(:,5))));
for j = 1:numel(names)
    y = 153+31*(j-1);
    v = a(a(:,1)==j,:);
    if mod(j,2)==0
        p.rect(31,y-14,658,28,p.faint);
    end
    c = p.blue;
    if startsWith(names(j),"G")
        c = p.plum;
    end
    p.t(34,y,names(j),10.6,c,true);
    p.t(154,y,compose("%.0f",v(1,3)),10.4,p.ink,false,"right");
    p.t(254,y,compose("%.2f",v(1,4)),10.4,p.ink,true,"right");
    p.t(354,y,compose("%.2f",v(2,4)),10.4,p.ink,false,"right");
    p.rect(379,y-3.6,82,7.2,p.light);
    p.rect(379,y-3.6,82*abs(v(1,5))/maximum,7.2,p.blue);
    p.t(517,y,compose("%+.1f%%",v(1,5)),9.5,p.ink,true,"right");
    for k = 1:2
        xpos = 605+78*(k-1);
        small = v(k,6)<100;
        if small
            p.mark(xpos-44,y,p.red,"^",4.4);
            c = p.red;
        else
            c = p.ink;
        end
        p.t(xpos,y,compose("%.2f",v(k,6)),9.8,c,small,"right");
    end
end
p.seg([31 689],[361 361],p.lineColor,.7);
p.t(32,383,"S    Synthetic        G    Archived Gate 3",9.6,p.muted,true);
p.key(407,383,p.red,"^","Sampled minimum below 100 mm");
p.footer(compose("%d schedules x 2 conditions   /   20 Hz sampling   /   seed = 20274800 + row number   /   no interval",numel(names)), ...
    "Increase compares normal Simulink time with light time. Bars start at zero. Gap is the minimum across vehicle pairs and sampled instants.");
description = compose("The table lists light, normal and impaired durations for seven schedules. The smallest displayed vehicle gap is %.2f mm.",min(a(:,6)));
end

function description = gates(p,~,a)
p.header(12,"Local evaluations","Gate outcomes, including the first attempts", ...
    "Counts are completed automatic recalls for Gate 2 and passing runs for Gates 3 and 4. The verdict follows the rules of each gate.");
labels = ["Gate 2    First" "Gate 2    Repeat" "Gate 3    Single" "Gate 4    First" "Gate 4    Repeat"];
p.t(32,113,"ASSESSMENT",8.9,p.muted,true);
p.t(184,113,"AUTOMATIC OR PASSING",8.9,p.muted,true);
p.t(489,113,"COUNT",8.9,p.muted,true,"right");
p.t(679,113,"LOCAL VERDICT",8.9,p.muted,true,"right");
for j = 1:5
    y = 145+(j-1)*42;
    p.seg([32 688],[y-21 y-21],p.lineColor,.7);
    p.t(33,y,labels(j),10.8,p.ink,true);
    span = 232/a(j,2);
    for n = 1:a(j,2)
        x = 184+(n-1)*span;
        if n<=a(j,3)
            p.rect(x,y-6,span-.8,12,p.blue);
        else
            p.rect(x,y-6,span-.8,12,p.red);
            p.seg([x+.4 x+span-1.1],[y+5 y-5],p.white,.8);
        end
    end
    p.t(489,y,compose("%d / %d",a(j,3),a(j,2)),11,p.ink,true,"right");
    if a(j,7)
        p.mark(572,y,p.green,"o",5.7);
        p.t(678,y,"Qualified",10.9,p.green,true,"right");
    else
        p.mark(572,y,p.red,"^",6.5);
        p.t(678,y,"Not qualified",10.9,p.red,true,"right");
    end
end
p.rect(31,339,658,54,p.light);
p.t(42,355,compose("Gate 2 required every lower-tier request to finish automatically. First %d/%d, repeat %d/%d.", ...
    a(1,5),a(1,6),a(2,5),a(2,6)),10,p.ink,true);
p.t(42,377,"Gate 2 used disjoint ranks. Gate 4 reused the same 80 ranks with new seeds and an oversize fallback.",9.5,p.ink);
p.footer("Counts only   /   no interval   /   Gate 2 seed bases 20270120 and 20270220   /   Gate 3 arrival base 20270200", ...
    "Gate 4 prefixes    202710 and 202711, then 202720 and 202721. Bars group outcomes by count. They do not show event order.");
description = "The first attempts at Gates 2 and 4 did not qualify. Both repeats qualified locally. Gate 3 passed on its single assessment.";
end
