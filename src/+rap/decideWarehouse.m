function W = decideWarehouse(W)
%DECIDEWAREHOUSE Assign lanes, the packing arm and finally all free robots.
t = W.map.time;
if isfield(W,'traffic')
    W = restoreTraffic(W);
end
while any(W.lanes == 0)
    if isempty(W.waiting)
        ready = 0;
        for m = W.priority
            if W.known(m) && W.orders(m).state == "Expected" && all([W.boxes(W.members{m}).arrived])
                ready = m;
                break
            end
        end
        if ready == 0
            break
        end
        W = releaseOrder(W,ready);
        if isempty(W.waiting)
            continue
        end
    end
    W.lanes(find(W.lanes == 0,1)) = W.waiting(1);
    W.waiting(1) = [];
end
% Pallet indices are assigned in the same FIFO order as lane admissions.
active = sort(W.lanes(W.lanes > 0));
if ~W.armBusy && ~isempty(active)
    p = active(1);
    i = W.sequence{p}(numel(W.pallets(p).boxIds)+1);
    if W.boxes(i).state == "Staged"
        W.armBusy = true;
        W = rap.warehouseEvent(W,W.timeS+t.placeS,"Place",W.ids(i),W.pallets(p).palletId);
    end
end
if isfield(W,'traffic')
    W = dispatchTraffic(W,active);
    return
end
if all(W.robotJobs)
    return
end
for p = active
    lane = find(W.lanes == p);
    filled = numel(W.pallets(p).boxIds);
    sequence = W.sequence{p};
    for i = sequence(filled+1:min(filled+6,numel(sequence)))
        if W.assigned(i) || ~(W.boxes(i).state == "Stored" || startsWith(W.boxes(i).place,"IN-"))
            continue
        end
        positions = (lane-1)*6+(1:6);
        spot = positions(find(W.feed(positions)==0,1));
        W.feed(spot) = i;
        W = assign(W,"Supply",i,2+numel(W.shelf)+spot);
        if all(W.robotJobs)
            return
        end
    end
end
available = W.arrivalOrder(W.assigned(W.arrivalOrder) == 0);
if isempty(available)
    return
end
incoming = available(startsWith([W.boxes(available).place],"IN-"));
if isempty(incoming)
    return
end
reject = [W.boxes(incoming).handoff] ~= "";
for i = incoming(reject)
    W = assign(W,"Reject",i,numel(W.map.names));
    if all(W.robotJobs)
        return
    end
end
for i = incoming(~reject)
    if W.orders(W.owner(i)).state ~= "Expected"
        continue
    end
    slot = rap.chooseSlot(W,i);
    if slot == 0
        continue
    end
    W.shelf(slot) = i;
    W = assign(W,"Store",i,2+slot);
    if all(W.robotJobs)
        return
    end
end
end

function W = releaseOrder(W,m)
W.orders(m).releaseS = W.timeS;
idx = W.members{m};
idx = idx([W.boxes(idx).handoff] == "");
if isempty(idx)
    W.orders(m).state = "Empty";
    return
end
order = W.headers(m);
order.boxes = W.boxes(idx);
plan = W.planner(order);
rap.makeLedger(order,plan);
if numel(plan.pallets) > floor(W.map.time.openS/W.map.time.loadS)
    error('rap:TruckCapacity','An order cannot be split across departures.');
end
W.plans{m} = plan;
W.orders(m).state = "Released";
W.orders(m).palletIds = [plan.pallets.palletId];
for a = plan.placements
    i = find(W.ids == a.boxId,1);
    W.xyz(i,:) = a.xyzMm;
    W.rotation(i) = a.rotationDeg;
end
for deck = plan.pallets
    p = numel(W.pallets)+1;
    [~,W.sequence{p}] = ismember(deck.boxIds,W.ids);
    W.waiting(end+1) = p;
    W.outbound(p) = false;
    W.pallets(p) = struct('palletId',deck.palletId,'orderId',deck.orderId,'state',"Open", ...
        'boxIds',strings(1,0),'totalWeightKg',0,'topMm',0);
end
end

function W = assign(W,kind,i,destination)
map = W.map;
source = W.boxes(i).place;
from = map.stops(map.names == source,:);
to = map.stops(destination,:);
free = find(W.robotJobs == 0);
travel = zeros(size(free));
for j = 1:numel(free)
    travel(j) = map.travel(W.robotCells(free(j),:),from);
end
[distance,first] = min(travel);
robot = free(first);
at = W.timeS+map.time.cellS*distance+map.time.pickS;
W = record(W,kind,i,destination,robot,from,to,at);
end

function W = record(W,kind,i,destination,robot,from,to,at)
W.jobs(end+1) = struct('kind',kind,'robot',robot,'boxId',W.ids(i), ...
    'fromCell',from,'toCell',to,'assignedS',W.timeS,'pickedS',NaN,'droppedS',NaN, ...
    'fromPlace',W.boxes(i).place,'toPlace',W.map.names(destination));
W.robotJobs(robot) = numel(W.jobs);
W.assigned(i) = numel(W.jobs);
W = rap.warehouseEvent(W,at,"Pick",W.ids(i),"","R"+string(robot));
end

function W = restoreTraffic(W)
t = W.timeS;
n = numel(W.paths);
for r = 1:n
    p = W.paths{r};
    W.robotCells(r,:) = p(min(t+1,end),:);
end
if W.resetRoutes
    W = invalidate(W);
end
goals = cell(1,n);
pending = false(1,n);
for r = find(~W.failed)
    j = W.robotJobs(r);
    if j==0
        pending(r) = size(W.paths{r},1)<=t+1 && any(W.robotCells(r,:)~=W.map.robots(r,:));
    elseif isnan(W.jobs(j).pickedS) && isnan(W.pickDue(r))
        pending(r) = true;
        goals{r} = [W.jobs(j).fromCell;W.jobs(j).toCell];
    elseif isfinite(W.jobs(j).pickedS) && isnan(W.dropDue(r))
        pending(r) = true;
        goals{r} = W.jobs(j).toCell;
    end
end
if ~any(pending)
    return
end
[W.paths,done,scheduled] = rap.settleRoutes(W.map,t,W.paths,goals,find(pending));
for r = scheduled
    if isempty(done{r})
        continue
    end
    job = W.jobs(W.robotJobs(r));
    W.dropDue(r) = done{r}(end);
    kind = "Drop";
    if numel(done{r})==2
        kind = "Pick";
        W.pickDue(r) = done{r}(1);
    end
    W = rap.warehouseEvent(W,done{r}(1),kind,job.boxId,"","R"+string(r));
end
end

function W = invalidate(W)
% Retain only the ongoing service of each healthy robot, including its ID.
W.reroutes = W.reroutes+1;
W.resetRoutes = false;
t = W.timeS;
holdUntil = t*ones(size(W.robotJobs));
for r = 1:numel(W.paths)
    pendingPick = isfinite(W.pickDue(r));
    if pendingPick
        due = W.pickDue(r);
        dwell = W.map.time.pickS;
        W.dropDue(r) = NaN;
    else
        due = W.dropDue(r);
        dwell = W.map.time.dropS;
    end
    if ~W.failed(r) && due>t && due-dwell<=t
        holdUntil(r) = due;
    else
        W.pickDue(r) = NaN;
        W.dropDue(r) = NaN;
    end
    p = W.paths{r};
    W.paths{r} = p(min(1:holdUntil(r)+1,size(p,1)),:);
end
cancel = false(size(W.events));
for i = find([W.events.type]=="TaskCompletion")
    a = W.events(i).payload;
    if a.kind=="Pick" || a.kind=="Drop"
        r = str2double(extractAfter(a.robotId,1));
        cancel(i) = holdUntil(r)==t;
    end
end
W.events(cancel) = [];
end

function W = dispatchTraffic(W,active)
skip = false(size(W.assigned));
while true
    free = find(~W.failed & W.robotJobs==0);
    if isempty(free)
        return
    end
    [W,tasks] = reserveBatch(W,active,skip,numel(free));
    if isempty(tasks)
        return
    end
    distances = zeros(numel(free),numel(tasks));
    for j = 1:numel(tasks)
        for k = 1:numel(free)
            distances(k,j) = W.map.travel(W.robotCells(free(k),:),tasks(j).fromCell);
        end
    end
    robots = free(rap.assignRobots(distances));
    retry = false;
    for j = 1:numel(tasks)
        a = tasks(j);
        r = robots(j);
        [path,due] = rap.planRoute(W.map,W.timeS,r,W.paths,[a.fromCell;a.toCell]);
        if isempty(path)
            % A supply task can still occupy its source rack. Release only
            % the destination we just reserved, never that source.
            if a.kind=="Supply"
                W.feed(W.feed==a.box) = 0;
            elseif a.kind=="Store"
                W.shelf(W.shelf==a.box) = 0;
            end
            skip(a.box) = true;
            retry = true;
            continue
        end
        W.paths{r} = path;
        W.pickDue(r) = due(1);
        W.dropDue(r) = due(2);
        W = record(W,a.kind,a.box,a.destination,r,a.fromCell,a.toCell,due(1));
    end
    if ~retry
        return
    end
end
end

function [W,tasks] = reserveBatch(W,active,skip,limit)
tasks = struct('kind',{},'box',{},'destination',{},'fromCell',{},'toCell',{});
available = W.assigned==0 & ~skip;
for p = active
    lane = find(W.lanes==p);
    filled = numel(W.pallets(p).boxIds);
    sequence = W.sequence{p};
    for i = sequence(filled+1:min(filled+6,numel(sequence)))
        if available(i) && (W.boxes(i).state=="Stored" || startsWith(W.boxes(i).place,"IN-"))
            positions = (lane-1)*6+(1:6);
            pos = positions(find(W.feed(positions)==0,1));
            W.feed(pos) = i;
            tasks(end+1) = request(W,"Supply",i,2+numel(W.shelf)+pos);
            if numel(tasks)==limit
                return
            end
        end
    end
end
incoming = W.arrivalOrder(available(W.arrivalOrder));
if isempty(incoming)
    return
end
incoming = incoming(startsWith([W.boxes(incoming).place],"IN-"));
if isempty(incoming)
    return
end
reject = [W.boxes(incoming).handoff]~="";
for i = incoming(reject)
    tasks(end+1) = request(W,"Reject",i,numel(W.map.names));
    if numel(tasks)==limit
        return
    end
end
for i = incoming(~reject)
    if W.orders(W.owner(i)).state=="Expected"
        slot = rap.chooseSlot(W,i);
        if slot>0
            W.shelf(slot) = i;
            tasks(end+1) = request(W,"Store",i,2+slot);
            if numel(tasks)==limit
                return
            end
        end
    end
end
end

function a = request(W,kind,i,dest)
a = struct('kind',kind,'box',i,'destination',dest, ...
    'fromCell',W.map.stops(W.map.names==W.boxes(i).place,:),'toCell',W.map.stops(dest,:));
end
