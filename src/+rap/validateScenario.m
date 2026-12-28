function x = validateScenario(x)
%VALIDATESCENARIO Validate every reference before constructing the simulation.
m = rap.warehouseMap("islands");
fields = ["source" "seed" "mode" "boxes" "sizeMm" "gapS" "fleet" "supply" "recalls" "unreadable" ...
    "stops" "failures" "closures" "chargePct" "urgent" "changes" "heavy" "oversize" "why"];
need(isstruct(x) && isscalar(x) && sameFields(x,fields),"format");
need(textual(x.source) && ismember(string(x.source),["ai" "ai2" "random" "rule"]) && ...
    textual(x.mode) && ismember(string(x.mode),["through" "stock"]) && ...
    textual(x.supply) && ismember(string(x.supply),["fixed" "oneway" "twoway"]) && ...
    textual(x.why) && strlength(strip(string(x.why)))>0 && strlength(string(x.why))<=300 && ...
    all(double(char(x.why))>=32 & double(char(x.why))<=126),"format");
need(one(x.seed,1,2000000000) && one(x.fleet,1,size(m.robots,1)) && ...
    one(x.chargePct,10,100) && one(x.gapS,1,9),"format");
x.source = string(x.source);
x.supply = string(x.supply);
x.mode = string(x.mode);
x.why = string(x.why);
x.boxes = list(x.boxes,1,4,1,8);
x.urgent = list(x.urgent,0,2,1,4);
need(numel(unique(x.urgent))==numel(x.urgent),"format");
x.sizeMm = list(x.sizeMm,6,6,120,410);
need(all(x.sizeMm>=[210 210 160 160 120 120] & x.sizeMm<=[410 410 290 290 230 230]),"format");
x.recalls = rows(x.recalls,4,[1 1 0],[4 8 1140]);
x.unreadable = rows(x.unreadable,2,[1 1],[4 8]);
x.stops = rows(x.stops,2,[1 0 1],[7 1140 3600]);
x.closures = rows(x.closures,1,[1 0 1],[6 1140 3600]);
x.heavy = rows(x.heavy,2,[1 1],[4 8]);
x.oversize = rows(x.oversize,2,[0 -1],[300 1140]);
need(size(unique(x.unreadable,'rows'),1)==size(x.unreadable,1) && ...
    size(unique(x.heavy,'rows'),1)==size(x.heavy,1),"format");
need(numel(x.failures)<=3 && (isempty(x.failures) || (isstruct(x.failures) && ...
    isvector(x.failures) && sameFields(x.failures,["unit" "startS" "lengthS"]))),"format");
need(numel(x.changes)<=3 && (isempty(x.changes) || (isstruct(x.changes) && ...
    isvector(x.changes) && sameFields(x.changes,["order" "timeS" "kind" "value"]))),"format");
changes = struct('order',{},'timeS',{},'kind',{},'value',{});
for k = 1:numel(x.changes)
    q = x.changes(k);
    need(one(q.order,1,4) && one(q.timeS,0,1140) && one(q.value,0,14400) && textual(q.kind) && ...
        ismember(string(q.kind),["class" "drop" "cancel" "due"]),"format");
    q.kind = string(q.kind);
    changes(k) = orderfields(q,changes);
end
x.changes = changes;
failures = struct('unit',{},'startS',{},'lengthS',{});
for k = 1:numel(x.failures)
    q = x.failures(k);
    need(textual(q.unit) && ~isempty(regexp(char(q.unit),'^(R[1-7]|U[12]|K[1-8]|A[1-3]|E1)$','once')) && ...
        one(q.startS,0,1140) && one(q.lengthS,-1,3600) && q.lengthS~=0,"format");
    q.unit = string(q.unit);
    failures(k) = orderfields(q,failures);
end
x.failures = failures;
need(all(x.sizeMm(1:2:end)<=x.sizeMm(2:2:end)),"interval");
n = numel(x.boxes);
notice = 5*m.time.loadS*(x.mode=="stock");
for key = ["recalls" "unreadable" "heavy"]
    a = x.(key);
    need(all(a(:,1)<=n) && size(unique(a(:,1:2),'rows'),1)==size(a,1),"target");
    for j = 1:size(a,1)
        need(a(j,2)<=x.boxes(a(j,1)),"target");
    end
end
need(all(x.urgent<=n),"target");
need(all(x.recalls(:,3)>=notice),"notice");
for q = changes
    need(q.order<=n,"target");
    need(q.timeS>=notice,"notice");
    need((q.kind=="cancel" && q.value==0) || (q.kind=="class" && q.value>=1 && q.value<=4) || ...
        (q.kind=="drop" && q.value>=1 && q.value<=x.boxes(q.order)) || q.kind=="due","change");
end
stopped = -ones(1,x.fleet);
for stop = sortrows(x.stops,2).'
    need(stop(1)<=x.fleet,"unit");
    need(stop(2)>stopped(stop(1)),"overlap");
    stopped(stop(1)) = stop(2)+stop(3);
end
roster = ["R"+string(1:x.fleet) "U"+string(1:numel(m.belts)) "K"+string(1:numel(m.rackIn)) ...
    "A"+string(1:m.armCount) "E1"];
gone = false(size(roster));
until = zeros(size(roster));
[~,order] = sort([failures.startS]);
for k = order
    q = failures(k);
    j = find(roster==q.unit,1);
    need(~isempty(j),"unit");
    need(q.startS>=until(j) && (j>x.fleet || stopped(j)<0),"overlap");
    until(j) = q.startS+q.lengthS;
    if q.lengthS==-1
        until(j) = Inf;
    end
    gone(j) = gone(j) || isinf(until(j)) || (j<=x.fleet && q.lengthS>600);
end
for prefix = ["R" "U" "A"]
    need(any(startsWith(roster(~gone),prefix)),"fleet");
end
need(isempty(x.heavy) || ~any(ismember(roster(gone),["U2" "K8" "A3"])),"heavy");
end

function ok = textual(a)
ok = (isstring(a) && isscalar(a) && ~ismissing(a)) || (ischar(a) && isrow(a));
end

function ok = sameFields(x,names)
ok = isequal(sort(string(fieldnames(x))),sort(names(:)));
end

function ok = one(v,a,b)
ok = isnumeric(v) && isscalar(v) && isreal(v) && v==fix(v) && a<=v && v<=b;
end

function v = list(v,lo,hi,a,b)
need(isnumeric(v) && isreal(v) && (isvector(v) || isempty(v)) && lo<=numel(v) && ...
    numel(v)<=hi && all(v==fix(v) & v>=a & v<=b,'all'),"format");
v = reshape(v,1,[]);
end

function v = rows(v,limit,lo,hi)
n = numel(lo);
need(isnumeric(v) && isreal(v) && ismatrix(v) && size(v,1)<=limit,"format");
if isempty(v)
    v = zeros(0,n);
end
need(size(v,2)==n && all(fix(v)==v & v>=lo & v<=hi,'all'),"format");
end

function need(ok,why)
if ~ok
    error('rap:ScenarioFormat','%s',why);
end
end
