function [a,issues] = auditRecall(s,ledger,steps,finalLedger,extraObstacles)
%AUDITRECALL Replay finished motions from the opening inventory without planning.
if nargin < 4
    error('rap:AuditInput','Supply the station, opening ledger, steps and closing ledger.');
end
if nargin < 5
    extraObstacles = zeros(0,6);
end
a = struct('poses',0,'collisions',0,'unstable',0,'mismatches',0, ...
    'linkMm',Inf,'linkHeldMm',Inf,'linkLinkMm',Inf,'carryMm',-Inf,'verticalMm',-Inf);
issues = repmat(struct('step',0,'quantity',"",'value',0),1,0);
boxes = ledger.boxes;
ids = [boxes.boxId];
pids = [ledger.pallets.palletId];
[~,owner] = ismember([boxes.palletId],pids);
% Positive numbers identify pallets, -1 and -2 identify tables, zero is returned.
where = owner;
rows = zeros(numel(ids),6);
for j = find(owner > 0)
    rows(j,:) = pose(boxes(j));
end
weights = [boxes.weightKg].';
previous = s.homeDeg;
[~,active] = ismember(ledger.activePalletId,pids);
away = 0;
frozen = [];
frozenRows = [];
for k = 1:numel(steps)
    step = steps(k);
    if active == 0
        [~,active] = ismember(step.palletId,pids);
    end
    if active == 0 || (step.kind ~= "NewPallet" && ~isequal(step.palletId,pids(active)))
        mismatch(k,"active pallet",active);
        continue
    end
    if ismember(step.kind,["NewPallet" "Close"])
        delta = max(abs(previous-s.homeDeg));
        if delta > 1e-9
            mismatch(k,"arm away from home",delta);
        end
        held = where < 0 & owner == active;
        if step.kind == "NewPallet"
            next = boxes(1).orderId+string(sprintf('-P%02d',numel(pids)+1));
            if ~any(held) || ~any(where == active) || away ~= 0 || ~isequal(next,step.palletId)
                mismatch(k,"pallet exchange",active);
            end
            if step.reason == "access"
                away = active;
                frozen = find(where == active);
                frozenRows = rows(frozen,:);
            end
            pids(end+1) = next;
            active = numel(pids);
            owner(held) = active;
        else
            if any(held) && (away == 0 || ~any(where == active))
                mismatch(k,"unassigned storage",active);
            elseif away > 0
                owner(held) = away;
            end
            active = away;
            if away > 0 && (~isequal(find(where == away),frozen) || ~isequal(rows(frozen,:),frozenRows))
                mismatch(k,"parked inventory",away);
            end
            away = 0;
        end
        continue
    elseif step.kind == "Handover"
        continue
    end
    pallet = active;
    returning = step.kind == "Home";
    if ~returning
        i = find(ids == step.boxId,1);
        if isempty(i) || where(i) == 0 || owner(i) ~= active
            mismatch(k,"missing source",1);
            continue
        end
        if ~isequal(rows(i,:),step.fromMm)
            mismatch(k,"fromMm",max(abs(rows(i,:)-step.fromMm)));
        end
        where(i) = 0;
        checkTables(k,pallet,"lift");
    end
    others = [s.fixedMm;rows(where == pallet | where < 0,:);extraObstacles];
    [report,previous,errors] = replay(s,step,others,previous,k);
    a.mismatches = a.mismatches+numel(errors);
    issues = [issues errors];
    a.poses = a.poses+report.poses;
    collision = false;
    names = ["linkMm" "linkHeldMm" "linkLinkMm" "carryMm" "verticalMm"];
    bounds = [11 22 22 -11 1e-6];
    for j = 1:5
        key = names(j);
        value = report.(key);
        if j <= 3
            a.(key) = min(a.(key),value);
            fail = value < bounds(j);
        else
            a.(key) = max(a.(key),value);
            fail = value > bounds(j);
        end
        if fail
            issues(end+1) = problem(k,key,value);
            collision = true;
        end
    end
    a.collisions = a.collisions+collision;
    if returning
        continue
    end
    b = step.toMm;
    rows(i,:) = b;
    switch step.kind
        case "Extract"
            delta = max(abs(b(1:3)+[b(4:5)/2 0]-s.returnCenterMm));
            if delta > 1e-6
                mismatch(k,"return center",delta);
            end
        case "PlaceBack"
            where(i) = pallet;
        case {"Buffer","MakeRoom","Shift"}
            [~,which] = min(sum((s.bufferOriginMm(:,1:2)+[600 400]-b(1:2)-b(4:5)/2).^2,2));
            where(i) = -which;
        otherwise
            error('rap:AuditInput','Unknown motion.');
    end
    checkTables(k,pallet,"drop");
end
% Independently compare physical ownership, deck coordinates and final requests.
last = numel(steps);
finalIds = [finalLedger.boxes.boxId];
if ~isequal([finalLedger.pallets.palletId],pids)
    mismatch(last,"pallet inventory",numel(pids));
end
member = [finalLedger.pallets.boxIds];
for i = 1:numel(ids)
    j = find(finalIds == ids(i));
    if numel(j) ~= 1
        mismatch(last,"final identity",i);
        continue
    end
    b = finalLedger.boxes(j);
    onDeck = nnz(member == ids(i));
    buffered = nnz(finalLedger.bufferIds == ids(i));
    if onDeck+buffered+double(b.state == "Returned") ~= 1
        mismatch(last,"final multiplicity",i);
    end
    if where(i) > 0
        pid = pids(where(i));
        p = find([finalLedger.pallets.palletId] == pid);
        ok = numel(p) == 1 && any(finalLedger.pallets(p).boxIds == ids(i)) && ...
            isequal(b.palletId,pid) && ismember(b.state,["OnPallet" "Loaded" "Shipped"]) && ...
            isequal(pose(b),rows(i,:));
    elseif where(i) < 0
        ok = buffered == 1 && b.state == "Buffered" && isequal(b.palletId,pids(owner(i)));
    else
        ok = b.state == "Returned" && ismissing(b.palletId);
    end
    if ~ok
        mismatch(last,"final pose or location",i);
    end
    if (any(finalLedger.requestIds == ids(i)) || b.recallState ~= "None") && ...
            (isempty(steps) || ~any([steps.kind] == "Handover")) && (where(i) ~= 0 || b.state ~= "Returned")
        mismatch(last,"request not returned",i);
    end
end
unknown = [finalIds member finalLedger.bufferIds];
for i = find(~ismember(unknown,ids))
    mismatch(last,"unrecognized identity",i);
end

    function mismatch(index,quantity,value)
        a.mismatches = a.mismatches+1;
        issues(end+1) = problem(index,quantity,value);
    end

    function checkTables(index,pid,phase)
        for t = [pid -1 -2]
            take = where == t;
            if ~any(take)
                continue
            end
            group = rows(take,:);
            if t < 0
                group(:,1:3) = group(:,1:3)-s.bufferOriginMm(-t,:);
            end
            [reason,amount] = stability(group,weights(take));
            if reason ~= ""
                a.unstable = a.unstable+1;
                issues(end+1) = problem(index,phase+" surface "+string(t)+" "+reason,amount);
            end
        end
    end
end

function b = pose(item)
dims = [item.lengthMm item.widthMm item.heightMm];
if item.rotationDeg == 90
    dims = dims([2 1 3]);
end
b = [item.positionMm dims];
end

function item = problem(k,name,value)
item = struct('step',k,'quantity',name,'value',value);
end

function [reason,value] = stability(rows,w)
reason = "";
low = rows(:,1:3);
high = low+rows(:,4:6);
value = max([-low;high-[1200 800 1500]],[],'all');
if value > 0
    reason = "bounds";
    return
end
for i = 2:size(rows,1)
    delta = min(high(i,:),high(1:i-1,:))-max(low(i,:),low(1:i-1,:));
    value = max(min(delta,[],2));
    if value > 0
        reason = "overlap";
        return
    end
end
[balanced,value] = rap.forceBalance(rows,w);
if ~balanced
    reason = "force residual";
end
end

function [r,previous,issues] = replay(s,m,others,previous,k)
r = struct('poses',0,'linkMm',Inf,'linkHeldMm',Inf,'linkLinkMm',Inf,'carryMm',-Inf,'verticalMm',-Inf);
issues = repmat(problem(k,"",0),1,0);
legs = m.plan.legs;
returning = m.kind == "Home";
if returning
    yaw = previous(1)-90-previous(6);
    if ~ismember(numel(legs),[1 2]) || any([legs.loaded]) || ...
            legs(end).kind ~= "joint" || legs(end).name ~= "home" || ...
            (numel(legs) == 2 && (legs(1).kind ~= "line" || legs(1).name ~= "rise"))
        issues(end+1) = problem(k,"home leg type",numel(legs));
        return
    end
else
    issues = transferChecks(s,m,legs,k,issues);
    yaw = m.plan.yawDeg;
    load = m.fromMm(4:6);
    if mod(yaw(1),180) ~= 0
        load = load([2 1 3]);
    end
end
for l = 1:numel(legs)
    path = legs(l).qDeg;
    delta = max(abs(previous-path(1,:)));
    if delta > 1e-9
        issues(end+1) = problem(k,"leg "+string(l)+" start",delta);
    end
    previous = path(end,:);
    scene = struct('baseMm',s.baseMm,'toolMm',s.toolMm,'loadMm',zeros(0,3), ...
        'loadOffsetMm',[0 0],'loadYawDeg',0,'obstacles',others);
    if returning
        if legs(l).kind == "line"
            delta = flange(s,path(end,:))-flange(s,path(1,:));
            if any(abs(delta(1:2)) > 1e-6) || delta(3) <= 0
                issues(end+1) = problem(k,"nonvertical rise",delta(3));
            end
        end
    elseif l <= 2
        scene.obstacles = [others;m.fromMm];
    elseif l == 6
        scene.obstacles = [others;m.toMm];
    else
        scene.loadMm = load;
    end
    joint = legs(l).kind == "joint";
    for j = 2:size(path,1)
        q = samples(s,path(j-1,:),path(j,:),joint,yaw(1+(l > 3)),scene);
        r.poses = r.poses+size(q,1);
        for n = 1:size(q,1)
            d = rap.armClearance(s.arm,q(n,:),scene);
            r.linkMm = min(r.linkMm,min(d.linkObstacle,[],'all'));
            r.linkHeldMm = min(r.linkHeldMm,min(d.linkHeld,[],'all'));
            r.linkLinkMm = min(r.linkLinkMm,min(d.linkLink,[],'all'));
            overlap = max(d.heldObstacle,[],'all');
            if joint
                r.carryMm = max(r.carryMm,overlap);
            else
                r.verticalMm = max(r.verticalMm,overlap);
            end
        end
    end
end
end

function issues = transferChecks(s,m,legs,k,issues)
yaw = m.plan.yawDeg;
load = m.fromMm(4:6);
if mod(yaw(1),180) ~= 0
    load = load([2 1 3]);
end
sides = load;
if mod(yaw(2),180) ~= 0
    sides = sides([2 1 3]);
end
actual = zeros(1,2);
for t = 1:2
    endpoint = legs(3*t-1).qDeg(end,:);
    actual(t) = endpoint(1)-90-endpoint(6);
    box = m.fromMm;
    if t == 2
        box = m.toMm;
    end
    tip = flange(s,endpoint)-[0 0 s.toolMm(3)];
    delta = max(abs(tip-box(1:3)-[box(4:5)/2 box(6)]));
    if delta > 1e-6
        issues(end+1) = problem(k,"tool center "+string(t),delta);
    end
end
if any(abs(mod(actual-yaw+180,360)-180) > 1e-6) || ...
        any(abs(yaw-90*round(yaw/90)) > 1e-6) || ~isequal(sides,m.toMm(4:6))
    issues(end+1) = problem(k,"orientation",diff(actual));
end
end

function p = flange(s,q)
F = rap.armForward(s.arm,q);
p = F(1:3,4,7).'+s.baseMm;
end

function q = samples(s,a,b,joint,yaw,scene)
if joint
    fraction = max(abs(b-a))/5;
else
    p = flange(s,a);
    z = flange(s,b);
    fraction = abs(z(3)-p(3))/20;
end
n = max(1,ceil(fraction-1e-9));
while true
    q = zeros(n+1,6);
    q(1,:) = a;
    q(end,:) = b;
    if joint
        q(2:n,:) = a+((1:n-1).'/n).*(b-a);
    else
        for j = 1:n-1
            h = p(3)+(z(3)-p(3))*j/n;
            q(j+1,:) = rap.armPosture(s,[p(1:2) h],yaw);
        end
    end
    if smallEnough(s.arm,q,scene)
        return
    end
    n = 2*n;
end
end

function ok = smallEnough(arm,q,scene)
signs = [-1 -1 -1;-1 -1 1;-1 1 -1;-1 1 1;1 -1 -1;1 -1 1;1 1 -1;1 1 1];
ok = false;
for i = 1:size(q,1)
    model = rap.armShapes(arm,q(i,:),scene);
    pts = [vertcat(model.capsules.aMm);vertcat(model.capsules.bMm)];
    for j = 1:size(model.held,1)
        h = model.held(j,:);
        c = cosd(h(7));
        s = sind(h(7));
        pts = [pts;h(1:3)+(signs.*(h(4:6)/2))*[c s 0;-s c 0;0 0 1]];
    end
    if i > 1 && any(sum((pts-prev).^2,2) > (20+1e-6)^2)
        return
    end
    prev = pts;
end
ok = true;
end
