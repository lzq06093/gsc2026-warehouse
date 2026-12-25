function v = cellBoxes(s,c)
%CELLBOXES Validate a step boundary. All indices refer to the ledger box array.
fields = {'ledger';'qDeg';'stored';'home';'banned';'agenda';'failures';'fillOnly';'added';'status'};
if nargin ~= 2 || ~isequal(s,rap.recallStation()) || ~isstruct(c) || ~isscalar(c) || ...
        ~isequal(fieldnames(c),fields) || ~isempty(rap.validateLedger(c.ledger)) || ...
        any([c.ledger.boxes.state] == "InTransit") || ~row(c.qDeg,6) || ...
        c.qDeg(5) ~= 90 || abs(sum(c.qDeg(2:4))+270) > 1e-9 || any(abs(c.qDeg) > 360) || ...
        ~row(c.failures,1) || c.failures < 0 || fix(c.failures) ~= c.failures || ...
        ~islogical(c.fillOnly) || ~isscalar(c.fillOnly) || ~row(c.added,1) || ...
        ~ismember(c.added,[0 1 2]) || ~label(c.status) || ~ismember(c.status,["ready" "handedToHuman"])
    invalid();
end
v.qDeg = c.qDeg;
v.boxes = c.ledger.boxes;
v.ids = [v.boxes.boxId];
v.pid = c.ledger.activePalletId;
v.rows = zeros(numel(v.ids),6);
v.rot = [v.boxes.rotationDeg];
v.home = c.home;
v.banned = c.banned;
fields = {'boxId';'boxMm'};
v.store = records(c.stored,fields,v);
home = records(c.home,[fields;{'rotationDeg'}],v);
records(c.banned,fields,v);
records(c.agenda,[{'kind'};fields;{'rotationDeg'}],v);
if numel(unique(home)) ~= numel(home) || numel(unique(v.store)) ~= numel(v.store) || ...
        numel(v.store) ~= numel(c.ledger.bufferIds) || ~all(ismember(v.ids(v.store),c.ledger.bufferIds))
    invalid();
end
for k = 1:numel(v.store)
    i = v.store(k);
    b = c.stored(k).boxMm;
    if ~any(onTable(b,s.bufferOriginMm))
        invalid();
    end
    v.rows(i,:) = b;
    v.rot(i) = 90*double(b(4) ~= v.boxes(i).lengthMm || ~any(v.boxes(i).allowedRotationsDeg == 0));
end
v.deck = zeros(1,0);
v.pending = zeros(1,0);
if ~ismissing(v.pid)
    deck = c.ledger.pallets([c.ledger.pallets.palletId] == v.pid);
    [~,v.deck] = ismember(deck.boxIds,v.ids);
    for i = v.deck
        b = v.boxes(i);
        dims = [b.lengthMm b.widthMm];
        if b.rotationDeg == 90
            dims = fliplr(dims);
        end
        v.rows(i,:) = [b.positionMm dims b.heightMm];
    end
    [~,queue] = ismember(c.ledger.requestIds,v.ids);
    if ~isempty(queue)
        v.pending = queue([v.boxes(queue).palletId] == v.pid & ...
            [v.boxes(queue).recallState] == "InProgress");
    end
end
% Pure operations on a supplied snapshot, shared by preview and execution.
v.obstacles = @obstacles;
v.highest = @highest;
v.destinations = @destinations;
end

function ok = label(a)
ok = isstring(a) && isscalar(a) && ~ismissing(a);
end

function ok = row(a,n)
ok = isa(a,'double') && isreal(a) && isequal(size(a),[1 n]) && all(isfinite(a));
end

function ids = records(a,fields,v)
if ~isstruct(a) || ~isrow(a) || ~isequal(fieldnames(a),fields)
    invalid();
end
ids = zeros(1,numel(a));
for k = 1:numel(a)
    r = a(k);
    if ~label(r.boxId) || ~any(v.ids == r.boxId) || ~row(r.boxMm,6)
        invalid();
    end
    ids(k) = find(v.ids == r.boxId,1);
    b = v.boxes(ids(k));
    dim = [b.lengthMm b.widthMm b.heightMm];
    angles = b.allowedRotationsDeg;
    if isfield(a,'rotationDeg')
        if ~row(r.rotationDeg,1) || ~ismember(r.rotationDeg,angles)
            invalid();
        end
        angles = r.rotationDeg;
    end
    if ~(any(angles == 0) && isequal(dim,r.boxMm(4:6))) && ...
            ~(any(angles == 90) && isequal(dim([2 1 3]),r.boxMm(4:6)))
        invalid();
    end
    if isfield(a,'kind') && (~label(r.kind) || ~ismember(r.kind,["MakeRoom" "PlaceBack"]))
        invalid();
    end
end
end

function invalid()
error('rap:CellInput','Invalid station, cell snapshot or storage inventory.');
end

function on = onTable(rows,base)
low = rows(:,1:3)-base;
on = all(low >= 0 & low+rows(:,4:6) <= [1200 800 1500],2);
end

function [all,ids] = obstacles(s,v,i)
ids = [v.deck v.store];
ids(ids == i) = [];
all = [s.fixedMm;v.rows(ids,:)];
end

function order = highest(v,subset)
idx = find(ismember(v.deck,subset));
tops = sum(v.rows(v.deck(idx),[3 6]),2);
[~,perm] = sortrows([tops idx(:)],[-1 -2]);
order = reshape(v.deck(idx(perm)),1,[]);
end

function options = destinations(s,v,i,target,limit,prefer)
% A zero target selects storage, a positive one protects a stored request.
% A negative target selects the pallet.
b = v.boxes(i);
sizeMm = [b.lengthMm b.widthMm b.heightMm];
if target < 0
    deck = v.rows(v.deck,:);
    mass = sum([v.boxes(v.deck).weightKg]);
    [rows,polys] = rap.openSpots(deck,sizeMm,b.allowedRotationsDeg,mass,b.weightKg);
    if prefer && ~isempty(v.home)
        h = v.home([v.home.boxId] == b.boxId);
        if ~isempty(h) && validHome(deck,polys,h.boxMm,mass+b.weightKg)
            first = [h.boxMm h.rotationDeg];
            rows = [first;rows(~all(rows == first,2),:)];
        end
    end
else
    pool = v.store(v.store ~= i);
    rows = zeros(0,9);
    for t = 1:2
        base = s.bufferOriginMm(t,:);
        group = pool(onTable(v.rows(pool,:),base));
        placed = v.rows(group,:)-[base 0 0 0];
        mass = sum([v.boxes(group).weightKg]);
        found = rap.openSpots(placed,sizeMm,b.allowedRotationsDeg,mass,b.weightKg);
        found(:,1:3) = found(:,1:3)+base;
        n = size(found,1);
        rows = [rows;found repmat(t,n,1) (1:n).'];
    end
    rows = sortrows(rows,[3 8 9]);
end
obs = obstacles(s,v,i);
options = zeros(0,7);
for k = 1:size(rows,1)
    dest = rows(k,1:6);
    if target > 0
        above = rap.blockers([v.rows(pool,:);dest]);
        if above(find(pool == target,1),end)
            continue
        end
    end
    if ~excluded(v.banned,b.boxId,dest) && rap.graspCheck(s,dest,obs)
        options(end+1,:) = rows(k,1:7);
        if size(options,1) == limit
            break
        end
    end
end
end

function yes = excluded(banned,id,dest)
yes = false;
for r = banned
    if r.boxId == id && isequal(r.boxMm,dest)
        yes = true;
        return
    end
end
end

function ok = validHome(deck,polys,b,mass)
cfg = rap.config();
span = min(deck(:,1:2)+deck(:,4:5),b(1:2)+b(4:5))-max(deck(:,1:2),b(1:2));
under = deck(all(span > cfg.toleranceMm,2),:);
top = max([0;under(:,3)+under(:,6)]);
ok = onTable(b,[0 0 0]) && mass <= cfg.maxWeightKg && abs(top-b(3)) <= cfg.toleranceMm;
if ok
    [~,~,ok] = rap.supportPolygon(deck,polys,b);
end
end
