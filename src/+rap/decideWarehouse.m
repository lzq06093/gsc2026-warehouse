function W = decideWarehouse(W)
%DECIDEWAREHOUSE Assign lanes, the packing arm and finally all free robots.
t = W.map.time;
if isfield(W,'requests')
    if isfield(W,'edit')
        W = rap.returnContext(W,true);
    end
    if isfield(W,'fault')
        W = rap.faultPrune(W);
    end
    W = handleRequests(W);
    if isfield(W,'power')
        W = rap.batteryQueue(W);
    end
    W = restoreTraffic(W);
    if isfield(W,'cart') && ~rap.offline(W,"E1") && (W.cart.mode=="route" || ~rap.offline(W,"U2"))
        W = rap.cartStep(W);
    end
    if isfield(W,'islands')
        if isfield(W,'supply')
            W.supply.held = W.feed;
        end
        W = rap.islandDispatch(W);
    end
    if isfield(W,'levels')
        W = rap.priorityStep(W,@releaseOrder);
    end
    if isfield(W,'twoArms')
        repeat = true;
        while repeat
            W = fillLanes(W);
            if isfield(W,'fault')
                W = rap.exchangeFullFeeds(W);
            end
            if isfield(W,'supply')
                W = rap.supplyRound(W);
            end
            [W,repeat] = rap.decideArms(W);
        end
        active = W.admissions(ismember(W.admissions,W.lanes));
        if isfield(W,'levels') && ~isempty(active)
            [~,owners] = ismember([W.pallets(active).orderId],[W.orders.orderId]);
            fast = W.levels(owners)==1;
            active = [active(fast) active(~fast)];
        end
        if isfield(W,'islands')
            W = rap.islandDispatch(W,active);
        end
    else
        [W,active] = admit(W);
    end
    W = dispatchTraffic(W,active);
    if isfield(W,'fault')
        W.faultLog.finalPlaces = [W.boxes.place];
    end
    if isfield(W,'edit')
        W.edit.cancelled = W.edit.cancelled | [W.orders.state]=="Empty";
        for m = find(W.edit.cancelled)
            W.orders(m).state = "Cancelled";
        end
        W.changeTrace = struct('states',[W.orders.state],'dueS',[W.orders.dueS],'classes',W.edit.classes);
        W = rap.returnContext(W,false);
    end
    return
end
if isfield(W,'traffic')
    W = restoreTraffic(W);
end
W = fillLanes(W);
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
    for i = sequence(filled+1:min(filled+W.map.feedCount,numel(sequence)))
        if W.assigned(i) || ~(W.boxes(i).state == "Stored" || startsWith(W.boxes(i).place,"IN-"))
            continue
        end
        positions = W.map.feeds(lane,:);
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
if isfield(W,'requests')
    idx = idx([W.boxes(idx).arrived] & ~W.returning(idx));
    if isfield(W,'edit')
        idx = idx(~W.edit.kept(idx));
    end
end
if isfield(W,'fault')
    idx = idx(~W.fault.manual(idx));
    if isfield(W,'cart')
        idx = idx(~W.cart.collected(idx));
    end
end
if isempty(idx)
    W.orders(m).state = "Empty";
    if isfield(W,'fault') && ~isempty(rap.flowRemaining(W,m))
        W.orders(m).state = "Released";
    end
    return
end
order = W.headers(m);
order.boxes = W.boxes(idx);
plan = W.planner(order);
rap.makeLedger(order,plan);
if ~isfield(W,'requests') && numel(plan.pallets) > floor(W.map.time.openS/W.map.time.loadS)
    error('rap:TruckCapacity','An order cannot be split across departures.');
end
W.plans{m} = plan;
W.orders(m).state = "Released";
if isfield(W,'fault') && ~isempty(W.orders(m).palletIds)
    for key = 1:numel(plan.pallets)
        plan.pallets(key).palletId = order.orderId+compose("-P%02d",numel(W.orders(m).palletIds)+key);
    end
end
W.orders(m).palletIds = [W.orders(m).palletIds plan.pallets.palletId];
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
    fresh = struct('palletId',deck.palletId,'orderId',deck.orderId,'state',"Open", ...
        'boxIds',strings(1,0),'totalWeightKg',0,'topMm',0);
    if isfield(W,'requests')
        fresh.needsHuman = false;
        W.loading(p) = false;
        W.cancelled(p) = false;
        if isfield(W,'twoArms')
            W.reworked(p) = false;
        end
    end
    W.pallets(p) = fresh;
    if isfield(W,'requests')
        W = rap.flowRecord(W,p,"plan",rap.flowDeck(W,p),0);
    end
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
if isfield(W,'fault')
    W.fault.reserve(i) = false;
    W.fault.claimed(i) = false;
    W.faultLog.started(end+1) = struct('timeS',W.timeS,'robot',robot,'boxId',W.ids(i), ...
        'kind',kind,'target',W.map.names(destination),'pickS',at);
end
if isfield(W,'power')
    W.batteryLog.starts(end+1) = struct('boxId',W.ids(i),'robot',robot,'assignedS',W.timeS, ...
        'fromCell',from,'toCell',to);
end
W.robotJobs(robot) = numel(W.jobs);
W.assigned(i) = numel(W.jobs);
if kind=="Return" && W.request(i)
    W = rap.flowState(W,i,"InProgress");
end
W = rap.warehouseEvent(W,at,"Pick",W.ids(i),"","R"+string(robot));
end

function W = restoreTraffic(W)
t = W.timeS;
n = numel(W.paths);
for r = 1:n
    p = W.paths{r};
    W.robotCells(r,:) = p(min(t+1,end),:);
end
forced = isfield(W,'cart') && ~rap.offline(W,"E1") && W.cart.mode=="route" && ~W.cart.escalated && ...
    t-W.cart.since>=W.map.express.escalateS;
if W.resetRoutes || forced
    W = invalidate(W);
    if isfield(W,'cart') && ~rap.offline(W,"E1")
        W = rap.cartReset(W,forced);
    end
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
    if isfield(W,'jitter')
        if W.failed(r)
            W.jitter.padding(r) = 0;
        end
        dwell = dwell+W.jitter.padding(r);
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
for i = find(string({W.events.type})=="TaskCompletion")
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
    if isfield(W,'power')
        free = free(~W.power.forced(free));
    end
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
    if isfield(W,'power')
        [W,declined] = rap.batteryReserve(W,tasks,robots);
        if declined
            continue
        end
    end
    retry = false;
    for j = 1:numel(tasks)
        a = tasks(j);
        r = robots(j);
        [path,due] = rap.planRoute(W.map,W.timeS,r,W.paths,[a.fromCell;a.toCell]);
        if isempty(path)
            % A supply task can still occupy its source rack. Release only
            % the destination we just reserved, never that source.
            if a.kind=="Supply" && ~isfield(W,'islands')
                W.feed(W.map.feeds(W.map.feedNames==W.map.names(a.destination))) = 0;
            elseif a.kind=="Store" && ~(isfield(W,'fault') && W.fault.reserve(a.box))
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
if isfield(W,'islands')
    [W,tasks] = rap.islandBatch(W,skip,limit);
    return
end
tasks = struct('kind',{},'box',{},'destination',{},'fromCell',{},'toCell',{});
available = W.assigned==0 & ~skip;
recall = isfield(W,'requests');
if recall
    for k = find(isnan([W.requests.endedS]))
        i = find(W.request==k,1);
        if available(i) && W.returning(i) && (~isfield(W,'twoArms') || W.boxes(i).state~="Staged")
            tasks(end+1) = request(W,"Return",i,find(W.map.names=="RET",1));
            if numel(tasks)==limit
                return
            end
        end
    end
    available = available & ~W.returning;
end
for p = active
    lane = find(W.lanes==p);
    filled = numel(W.pallets(p).boxIds);
    sequence = W.sequence{p};
    positions = W.map.feeds(lane,:);
    free = nnz(W.feed(positions)==0);
    if recall && ~isempty(W.take) && W.take.p==p && W.take.early
        sequence = W.take.rest(:,1).';
        filled = 0;
    end
    for i = sequence(filled+1:min(filled+W.map.feedCount,numel(sequence)))
        if recall
            if any(W.feed(positions)==i)
                continue
            end
            if free<=0
                break
            end
            % A missing predecessor keeps a place even if its route failed.
            free = free-1;
        end
        if available(i) && (W.boxes(i).state=="Stored" || startsWith(W.boxes(i).place,"IN-") || ...
                (isfield(W,'twoArms') && W.boxes(i).state=="Staged"))
            pos = positions(find(W.feed(positions)==0,1));
            W.feed(pos) = i;
            tasks(end+1) = request(W,"Supply",i,size(W.map.inbound,1)+numel(W.shelf)+pos);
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

function W = fillLanes(W)
if isfield(W,'levels')
    W = rap.priorityFill(W);
    return
end
if isfield(W,'big')
    W = rap.heavyFill(W,@releaseOrder);
    return
end
available = true(1,numel(W.lanes));
if isfield(W,'fault')
    available = ~rap.offline(W,"A"+string(1:numel(W.lanes)));
end
while any(W.lanes == 0 & available)
    if isempty(W.waiting)
        ready = 0;
        for m = W.priority
            present = [W.boxes(W.members{m}).arrived];
            if isfield(W,'islands')
                present = present & ~startsWith([W.boxes(W.members{m}).place],"IN-");
            end
            if isfield(W,'requests')
                present = present | W.request(W.members{m})>0;
            end
            if W.known(m) && W.orders(m).state == "Expected" && all(present)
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
    slot = find(W.lanes == 0 & available,1);
    W.lanes(slot) = W.waiting(1);
    if isfield(W,'fault')
        W.admitLog(end+1,:) = [W.timeS slot W.waiting(1) numel(W.deckLog)];
    end
    if isfield(W,'twoArms')
        W.admissions(end+1) = W.waiting(1);
    end
    W.waiting(1) = [];
end
end

function W = handleRequests(W)
dual = isfield(W,'twoArms');
queue = zeros(1,0);
placing = W.placing;
if dual
    queue = W.badScans(W.badScans>0);
    W.badScans(:) = 0;
    placing = [W.arms([W.arms.mode]=="Place").i];
end
for k = find(isnan([W.requests.endedS]))
    queue(end+1) = find(W.request==k,1);
end
for i = queue
    k = W.request(i);
    b = W.boxes(i);
    if W.processed(i) || ~b.arrived || (isfield(W,'cart') && W.cart.lift==i)
        continue
    end
    p = find(cellfun(@(s) any(s==i),W.sequence),1);
    if isempty(p)
        W.returning(i) = true;
    elseif b.state=="OnPallet" || any(placing==i)
        if W.loading(p)
            pid = W.pallets(p).palletId;
            j = find(arrayfun(@(e) e.type=="TaskCompletion" && e.payload.kind=="Load" && ...
                e.payload.palletId==pid,W.events),1);
            assert(~isempty(j),'rap:WarehouseInput','Missing scheduled load.');
            W.events(j) = [];
            W.loading(p) = false;
            W.metrics.cancelledLoads = W.metrics.cancelledLoads+1;
        end
    elseif dual
        W = rap.removePlanned(W,p,i);
    elseif ~isempty(W.take) && W.take.p==p
        continue
    else
        rows = rap.flowDeck(W,p);
        n = numel(W.pallets(p).boxIds);
        built = n+any(rows(:,1)==W.placing);
        rest = rows(built+1:end,:);
        rest(rest(:,1)==i,:) = [];
        [fitted,ok] = rap.refitPallet(W.boxes,rows(1:built,:),rest);
        if ok
            W.returning(i) = true;
            W = rap.flowRecord(W,p,"removed",[rows(1:built,:);fitted],n);
            if isempty(W.sequence{p})
                W = rap.flowCancel(W,p);
            end
        else
            W.requests(k).deferred = true;
        end
    end
    W.processed(i) = true;
end
if isfield(W,'edit')
    for i = W.edit.prune
        p = find(cellfun(@(s) any(s==i),W.sequence),1);
        if ~isempty(p)
            W = rap.removePlanned(W,p,i);
            W.returning(i) = false;
        end
    end
    W.edit.prune = zeros(1,0);
end
if isfield(W,'fault')
    gone = find(W.fault.reserve & W.returning);
    W.shelf(ismember(W.shelf,gone)) = 0;
    W.fault.reserve(gone) = false;
end
for r = find(W.robotJobs>0)
    j = W.robotJobs(r);
    job = W.jobs(j);
    i = find(W.assigned==j,1);
    if ~W.returning(i) || ~ismember(job.kind,["Supply" "Store"]) || ...
            (isfinite(job.pickedS) && W.dropDue(r)-W.map.time.dropS<=W.timeS) || ...
            (isfield(W,'jitter') && W.jitter.padding(r)>0 && isfinite(job.pickedS))
        continue
    end
    if job.kind=="Supply"
        W.feed(W.map.feeds(W.map.feedNames==job.toPlace)) = 0;
    else
        W.shelf(W.shelf==i) = 0;
    end
    W.jobs(j).kind = "Return";
    W.jobs(j).toCell = W.map.returns;
    W.jobs(j).toPlace = "RET";
    if isfinite(job.pickedS) && W.boxes(i).state~="InTransit"
        assert(any(rap.nextStates(W.boxes(i).state)=="InTransit"),'rap:WarehouseInput','Cannot divert.');
        W.boxes(i).state = "InTransit";
    end
    W = rap.flowState(W,i,"InProgress");
    W.resetRoutes = true;
end
for m = find([W.orders.state]=="Released")
    if isempty(rap.flowRemaining(W,m))
        W.orders(m).state = "Empty";
        if W.departures(m)>0
            W.orders(m).state = "Shipped";
        end
    end
end
end

function [W,active] = admit(W)
while true
    W = fillLanes(W);
    active = sort(W.lanes(W.lanes>0));
    if W.armBusy
        return
    end
    if W.stand
        p = W.stand;
        W.stand = 0;
        W = rap.beginTake(W,p,rap.flowPending(W,p),false);
        return
    end
    if ~isempty(active) && ~isempty(W.pallets(active(1)).boxIds)
        p = active(1);
        ids = rap.flowPending(W,p);
        ids = ids(~[W.requests(ids).deferred]);
        if ~isempty(ids)
            W = rap.beginTake(W,p,ids,true);
            if W.armBusy
                return
            end
        end
        n = numel(W.pallets(p).boxIds);
        if n==numel(W.sequence{p})
            [W,outcome] = rap.flowSeal(W,p);
            if outcome=="closed"
                W = rap.flowRecord(W,p,"closed",rap.flowDeck(W,p),n);
            end
            continue
        end
    else
        for k = find(isnan([W.requests.endedS]))
            i = find(W.request==k,1);
            if W.boxes(i).state~="OnPallet"
                continue
            end
            p = find([W.pallets.palletId]==W.boxes(i).palletId,1);
            if W.outbound(p) && ~W.loading(p)
                W.outbound(p) = false;
                W.armBusy = true;
                W = rap.warehouseEvent(W,W.timeS+W.map.time.conveyS,"Fetch","",W.pallets(p).palletId);
                return
            end
        end
    end
    if ~isempty(active)
        p = active(1);
        i = W.sequence{p}(numel(W.pallets(p).boxIds)+1);
        if W.boxes(i).state=="Staged"
            W.placing = i;
            W.armBusy = true;
            W = rap.warehouseEvent(W,W.timeS+W.map.time.placeS,"Place",W.ids(i),W.pallets(p).palletId);
        end
    end
    return
end
end
