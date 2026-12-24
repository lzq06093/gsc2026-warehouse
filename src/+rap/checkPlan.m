function issues = checkPlan(order, plan)
%CHECKPLAN Audit section 6.5 records independently of placement generation.
codes = ["record" "boxes" "pallets" "sequence" "rotation" "outside" ...
    "height" "weight" "overlap" "support" "balance" "order" "totals"];
issues = strings(0,1);
keys = zeros(0,3);
entities = strings(0,1);
c = rap.config();
if ~isempty(rap.validateOrder(order))
    name = "unknown";
    if isstruct(order) && isscalar(order)
        name = label(identifier(order,'orderId'),name);
    end
    issues = "record: invalid input order " + name;
    return
end
boxes = order.boxes;
expected = [boxes.boxId];
if ~isstruct(plan) || ~isscalar(plan)
    issues = "record: invalid plan for " + order.orderId;
    return
end
haveBoxes = isfield(plan,'placements') && recordRow(plan.placements);
havePallets = isfield(plan,'pallets') && recordRow(plan.pallets);
placements = struct([]);
pallets = struct([]);
if haveBoxes
    placements = plan.placements;
else
    report("record",0,0,"placements",order.orderId + " invalid placements");
end
if havePallets
    pallets = plan.pallets;
else
    report("record",0,0,"pallets",order.orderId + " invalid pallets");
end

% Retain readable identifiers for diagnostics without using damaged records
% to infer missing objects, totals, or an order of support.
m = numel(pallets);
n = numel(placements);
pids = strings(m,1);
validPallet = false(m,1);
for p = 1:m
    r = pallets(p);
    pids(p) = identifier(r,'palletId');
    wanted = order.orderId + string(sprintf('-P%02d',p));
    if ~palletRecord(r)
        report("record",p,0,"p"+p,label(pids(p),wanted) + " invalid pallet record");
        continue
    end
    validPallet(p) = true;
    if pids(p) ~= wanted || r.orderId ~= order.orderId
        report("pallets",p,0,"p"+p,pids(p) + " expected " + wanted + " for " + order.orderId);
    end
end
ids = strings(n,1);
where = strings(n,1);
seq = zeros(n,1);
valid = false(n,1);
group = zeros(n,1);
for i = 1:n
    a = placements(i);
    ids(i) = identifier(a,'boxId');
    where(i) = identifier(a,'palletId');
    p = find(pids == where(i) & pids ~= "",1);
    if isempty(p)
        p = m+1;
    end
    group(i) = p;
    if ~placementRecord(a)
        key = label(ids(i),order.orderId+" placement "+i);
        report("record",p,i,"box:"+key,key + " invalid placement");
        continue
    end
    valid(i) = true;
    seq(i) = a.sequence;
    if p > m && havePallets && all(pids ~= "")
        report("pallets",p,i,"orphan:"+ids(i),ids(i) + " refers to absent " + where(i));
    end
end
[known,source] = ismember(ids,expected);
if haveBoxes && all(ids ~= "")
    for j = 1:numel(expected)
        if ~any(ids == expected(j))
            report("boxes",m+2,j,expected(j),expected(j) + " missing from plan");
        end
    end
end
% Derive the physical extent from each original box and the reported angle.
lo = nan(n,3);
hi = nan(n,3);
weight = nan(n,1);
for i = find(valid).'
    id = ids(i);
    p = group(i);
    if ~known(i) || nnz(ids == id & valid) > 1
        report("boxes",p,seq(i),id,id + " unknown or repeated");
    end
    if ~known(i)
        continue
    end
    a = placements(i);
    b = boxes(source(i));
    weight(i) = b.weightKg;
    lo(i,:) = a.xyzMm;
    hi(i,3) = lo(i,3)+b.heightMm;
    if ~ismember(a.rotationDeg,b.allowedRotationsDeg)
        report("rotation",p,seq(i),id,id + " forbidden rotation");
    end
    if ismember(a.rotationDeg,c.horizontalRotationsDeg)
        sides = [b.lengthMm b.widthMm];
        if a.rotationDeg == 90
            sides = sides([2 1]);
        end
        hi(i,1:2) = lo(i,1:2)+sides;
    end
    if any(lo(i,:) < 0) || any(hi(i,1:2) > c.palletSizeMm)
        report("outside",p,seq(i),id,id + " outside deck bounds");
    end
    if hi(i,3) > c.maxHeightMm
        report("height",p,seq(i),id,id + " above height limit");
    end
end
for p = 1:m
    if ~haveBoxes || pids(p) == ""
        continue
    end
    r = pallets(p);
    pid = pids(p);
    members = group == p;
    complete = all(where ~= "") && all(valid(members));
    idx = find(members & valid);
    [numbers,orderInGroup] = sort(seq(idx));
    idx = idx(orderInGroup);
    count = numel(idx);
    ordered = complete && isequal(numbers(:),(1:count).');
    if validPallet(p) && complete && count == 0
        report("pallets",p,0,"empty:"+pid,pid + " is empty");
    end
    if complete && (~ordered || (validPallet(p) && ~isequal(reshape(ids(idx),1,[]),r.boxIds)))
        report("sequence",p,0,pid,pid + " sequence or boxIds mismatch");
    end
    if complete && all(known(idx)) && count > 0
        total = 0;
        for j = 1:count
            total = total+weight(idx(j));
        end
        if total > c.maxWeightKg
            report("weight",p,0,pid,pid + " above weight limit");
        end
        if validPallet(p) && (abs(total-r.totalWeightKg) > 1e-9 || ...
                abs(max(hi(idx,3))-r.topMm) > c.toleranceMm)
            report("totals",p,0,pid,pid + " inconsistent mass or top height");
        end
    end

    % A complete horizontal and vertical intersection table is independent
    % of loading order. Only strictly earlier rows can carry the next box.
    geometry = all(isfinite(hi(idx,:)),2);
    extent = cell(1,3);
    for dim = 1:3
        left = lo(idx,dim);
        right = hi(idx,dim);
        extent{dim} = min(right,right.')-max(left,left.');
    end
    xy = geometry & geometry.' & extent{1} > c.toleranceMm & extent{2} > c.toleranceMm;
    hits = triu(xy & extent{3} > c.toleranceMm,1);
    [first,last] = find(hits);
    for j = 1:numel(first)
        i = idx(first(j));
        k = idx(last(j));
        report("overlap",p,first(j),"pair"+i+"-"+k,ids(i) + " intersects " + ids(k));
    end
    if ~ordered
        continue
    end
    hulls = cell(count,1);
    for j = 1:count
        i = idx(j);
        if ~geometry(j)
            continue
        end
        prior = find(xy(1:j-1,j));
        if any(lo(idx(prior),3) >= hi(i,3)-c.toleranceMm)
            report("order",p,j,ids(i),ids(i) + " inserted below an earlier box");
        end
        if ~all(geometry(1:j-1))
            continue
        end
        base = lo(i,1:2);
        far = hi(i,1:2);
        if abs(lo(i,3)) <= c.toleranceMm
            hulls{j} = corners(base,far);
            continue
        end
        touch = prior(abs(hi(idx(prior),3)-lo(i,3)) <= c.toleranceMm);
        contact = extent{1}(touch,j).*extent{2}(touch,j);
        ratio = sum(sort(contact))/(boxes(source(i)).lengthMm*boxes(source(i)).widthMm);
        hulls{j} = inheritedRegion(hulls(touch),base,far,c.toleranceMm);
        if ratio < c.minSupportRatio
            report("support",p,j,ids(i),ids(i) + " insufficient contact");
        elseif ~balanced(hulls{j},(base+far)/2,c.toleranceMm)
            report("balance",p,j,ids(i),ids(i) + " insufficient center clearance");
        end
    end
end
if ~isempty(keys)
    [~,permutation] = sortrows(keys);
    [~,keep] = unique(entities(permutation),'stable');
    issues = issues(permutation(keep));
end

    function report(code,palletRank,boxRank,entity,description)
        keys(end+1,:) = [find(codes == code,1) palletRank boxRank];
        entities(end+1,1) = code + ":" + entity;
        issues(end+1,1) = code + ": " + description;
    end
end

function ok = recordRow(x)
ok = isstruct(x) && (isrow(x) || isequal(size(x),[0 0]));
end

function ok = textId(x)
ok = isstring(x) && isscalar(x) && ~ismissing(x) && strlength(strip(x)) > 0;
end

function id = identifier(row,key)
id = "";
if isfield(row,key) && textId(row.(key))
    id = row.(key);
end
end

function id = label(id,fallback)
if id == ""
    id = fallback;
end
end

function ok = numericRow(x,n)
ok = isa(x,'double') && isreal(x) && isequal(size(x),[1 n]) && all(isfinite(x));
end

function ok = palletRecord(r)
ok = all(isfield(r,{'palletId','orderId','state','boxIds','totalWeightKg','topMm'})) && ...
    textId(r.palletId) && textId(r.orderId) && textId(r.state) && r.state == "Closed" && ...
    isstring(r.boxIds) && isrow(r.boxIds) && ~any(ismissing(r.boxIds)) && ...
    all(strlength(strip(r.boxIds)) > 0) && numericRow(r.totalWeightKg,1) && numericRow(r.topMm,1);
end

function ok = placementRecord(a)
ok = all(isfield(a,{'boxId','palletId','sequence','xyzMm','rotationDeg'})) && ...
    textId(a.boxId) && textId(a.palletId) && numericRow(a.sequence,1) && ...
    numericRow(a.xyzMm,3) && numericRow(a.rotationDeg,1);
end

function xy = corners(low,high)
xy = [low;high(1) low(2);high;low(1) high(2)];
end

function hull = inheritedRegion(regions,low,high,tol)
% Enumerate contained vertices and edge crossings, then use MATLAB's convex hull.
hull = zeros(0,2);
rect = corners(low,high);
points = zeros(0,2);
for k = 1:numel(regions)
    poly = regions{k};
    if isempty(poly)
        continue
    end
    inside = inpolygon(rect(:,1),rect(:,2),poly(:,1),poly(:,2));
    take = all(poly >= low & poly <= high,2);
    points = [points;rect(inside,:);poly(take,:)];
    delta = poly([2:end 1],:)-poly;
    for dim = 1:2
        other = 3-dim;
        for bound = [low(dim) high(dim)]
            moves = delta(:,dim) ~= 0;
            t = (bound-poly(moves,dim))./delta(moves,dim);
            y = poly(moves,other)+t.*delta(moves,other);
            y = y(t >= 0 & t <= 1 & y >= low(other) & y <= high(other));
            crossing = zeros(numel(y),2);
            crossing(:,dim) = bound;
            crossing(:,other) = y;
            points = [points;crossing];
        end
    end
end
points = unique(points,'rows');
keep = true(size(points,1),1);
for k = 1:size(points,1)
    if keep(k)
        d = points(k+1:end,:)-points(k,:);
        keep(k+find(sum(d.^2,2) <= tol^2)) = false;
    end
end
v = points(keep,:);
if size(v,1) >= 3 && rank(v-v(1,:)) == 2
    outline = convhull(v(:,1),v(:,2));
    hull = v(outline(1:end-1),:);
end
end

function ok = balanced(hull,center,tol)
% Measure distance to the nearest point of each finite boundary segment.
ok = false;
if isempty(hull) || ~inpolygon(center(1),center(2),hull(:,1),hull(:,2))
    return
end
steps = hull([2:end 1],:)-hull;
offset = center-hull;
u = max(0,min(1,sum(offset.*steps,2)./sum(steps.^2,2)));
ok = all(sum((offset-u.*steps).^2,2) >= tol^2);
end
