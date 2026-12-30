function issues = validateWarehouse(W)
%VALIDATEWAREHOUSE Check one snapshot, including reservations made before pickup.
issues = strings(0,1);
try
    inspect(W);
catch ex
    issues(end+1,1) = string(ex.message);
end
end

function inspect(W)
map = W.map;
flow = isfield(W,'requests');
ids = [W.boxes.boxId];
n = numel(W.owner);
require(numel(ids) == n && numel(unique(ids)) == n && isequal(ids,W.ids),'box inventory');
require(numel(unique([W.orders.orderId])) == numel(W.orders),'order identity');
if isfield(W,'edit')
    disabled = W.edit.removed | W.edit.kept;
    require(~any(disabled & ismember([W.boxes.state],["Loaded" "Shipped"])),'removed shipment');
    require(isequal([W.orders.state]=="Cancelled",W.edit.cancelled),'cancelled state');
    require(~any(W.edit.kept & [W.boxes.state]=="Stored" & W.retrieving & W.request==0), ...
        'moving retained inventory');
    if isempty(W.events)
        require(all(ismember([W.orders.state],["Cancelled" "Shipped"])) && ...
            all(isfinite([W.edit.work.endedS])),'unfinished change');
        stocked = W.edit.kept & W.request==0 & [W.boxes.handoff]=="";
        if isfield(W,'fault')
            % A rescued parcel is independently reconciled in manual custody.
            stocked = stocked & ~W.fault.manual;
        end
        require(all(string({W.boxes(stocked).state})=="Stored"),'missing kept inventory');
    end
end
require(isequal(sort([W.members{:}]),1:n),'order partitions');
for m = 1:numel(W.orders)
    require(all(W.owner(W.members{m}) == m),'order assignment');
end
require(islogical(W.known) && numel(W.known)==numel(W.orders),'order status');
require(numel(W.assigned)==n && numel(W.shelf)==numel(map.slots) && ...
    numel(W.feed)==size(map.lanes,1) && ~any(W.shelf(W.slotCount+1:end)), 'address inventory');
assigned = reshape(W.assigned(W.assigned>0),1,[]);
busy = reshape(W.robotJobs(W.robotJobs>0),1,[]);
require(isequal(sort(assigned),sort(busy)) && numel(unique(busy))==numel(busy), ...
    'robot assignment');
shelf = zeros(size(W.shelf));
feed = zeros(size(W.feed));
onRobot = false(size(W.robotJobs));
member = zeros(1,n);
require(numel(W.pallets)==numel(W.sequence),'pallet count');
if ~isempty(W.pallets)
    require(numel(unique([W.pallets.palletId]))==numel(W.pallets),'duplicate pallet');
end
for p = 1:numel(W.pallets)
    deck = W.pallets(p);
    m = find([W.orders.orderId] == deck.orderId,1);
    require(~isempty(m) && any(W.orders(m).palletIds == deck.palletId),'pallet order');
    if flow
        seq = W.sequence{p};
        require(all(W.owner(seq)==m) && numel(unique(seq))==numel(seq),'current deck plan');
        require(~W.cancelled(p) || (isempty(seq) && isempty(deck.boxIds)),'cancelled deck');
        % An Extract precedes the final rebuild. Ignore the returned members
        % of the old prefix until the atomic plan replacement.
        if (~isempty(W.take) && W.take.p==p) || deck.needsHuman
            seq = seq([W.boxes(seq).state]~="Returned");
        end
        require(isequal(deck.boxIds,reshape(ids(seq(1:numel(deck.boxIds))),1,[])),'live membership');
        require(ismember(deck.state,["Open" "Closed" "Loaded" "Shipped"]) && ...
            (deck.state=="Open" || numel(deck.boxIds)==numel(seq)),'live deck status');
        require(~deck.needsHuman || deck.state=="Open",'handed deck');
    else
        plan = W.plans{m};
        planned = plan.pallets([plan.pallets.palletId] == deck.palletId);
        seq = W.sequence{p};
        require(isscalar(planned) && isequal(planned.boxIds,ids(seq)) && ...
            isequal(deck.boxIds,reshape(ids(seq(1:numel(deck.boxIds))),1,[])),'pallet order or membership');
        require(ismember(deck.state,["Open" "Closed" "Loaded" "Shipped"]) && ...
            (deck.state == "Open") == (numel(deck.boxIds) < numel(seq)),'pallet status');
    end
    weight = 0;
    top = 0;
    for i = seq(1:numel(deck.boxIds))
        b = W.boxes(i);
        member(i) = member(i)+1;
        address = deck.palletId;
        if flow
            pos = struct('xyzMm',W.xyz(i,:),'rotationDeg',W.rotation(i));
            if deck.needsHuman
                address = "HOLD";
            end
        else
            pos = plan.placements([plan.placements.boxId] == b.boxId);
        end
        require(isequal(b.palletId,deck.palletId) && b.place == address && ...
            b.positionFrame == "Pallet" && isequal(b.positionMm,pos.xyzMm) && ...
            b.rotationDeg == pos.rotationDeg && b.orderId == deck.orderId,'pallet pose');
        if ismember(deck.state,["Loaded" "Shipped"])
            require(b.state == deck.state,'outbound state');
        else
            require(b.state == "OnPallet",'deck state');
        end
        weight = weight+b.weightKg;
        top = max(top,b.positionMm(3)+b.heightMm);
    end
    require(abs(weight-deck.totalWeightKg) <= 1e-9 && abs(top-deck.topMm) <= 1e-6,'pallet totals');
end
if isfield(W,'twoArms')
    require(numel(W.arms)==map.armCount && ...
        nnz(ismember([W.arms.mode],["Stand" "Fetch" "Recall"]))<=1,'station occupancy');
    diverted = false(size(ids));
    for q = W.problems
        i = find(ids==q.boxId,1);
        b = W.boxes(i);
        if q.palletId==""
            require(isfield(W,'cart') && W.cart.rejectRank(i)>0 && ~diverted(i) && ...
                W.labels(i)==q.reason && q.reason~="" && W.cart.scans(i)==map.time.scanTries && ...
                W.returning(i) && ~W.cart.collected(i) && isequal(q,W.qPlan(i)) && ...
                q.timeS<=W.timeS && (b.place==map.names(map.bigDoor) || b.place==map.belts(map.bigDoor) || ...
                redirected(W,i,q.timeS) || ...
                ~ismissing(b.robotId) || b.place=="RET"),'express label custody');
            diverted(i) = true;
            continue
        end
        member(i) = member(i)+1;
        require(b.state=="Returned" && b.positionFrame=="Pallet" && ...
            b.place==q.palletId && b.palletId==q.palletId && isequal(b.positionMm,q.xyzMm) && ...
            b.rotationDeg==q.rotationDeg && q.timeS<=W.timeS && ...
            isequal(rmfield(q,'timeS'),rmfield(W.qPlan(i),'timeS')),'problem pallet');
    end
    if isfield(W,'cart')
        require(isequal(diverted,W.cart.rejectRank>0),'express problem inventory');
    end
end
for i = 1:n
    b = W.boxes(i);
    require(isequal(b.orderId,W.orders(W.owner(i)).orderId) && islogical(b.arrived) && ...
        isscalar(b.arrived) && b.arrived == (b.place ~= ""),'box identity or arrival');
    if flow && W.request(i)
        q = W.requests(W.request(i));
        require(q.boxId==b.boxId && q.state==b.recallState && ...
            (q.state=="Completed")== (b.state=="Returned") && ...
            isfinite(q.endedS)==ismember(q.state,["Completed" "HandedToHuman"]),'request status');
    end
    require(member(i) <= 1 && (member(i)==1) == ~ismissing(b.palletId),'exclusive deck membership');
    riding = ~ismissing(b.robotId);
    if isfield(W,'fault') && W.fault.manual(i)
        require(b.place=="HOLD" && ~riding && ~W.assigned(i) && ~any(W.feed==i) && ~any(W.shelf==i), ...
            'manual custody');
        continue
    end
    if member(i)
        require(~riding && ~W.assigned(i) && b.handoff == "",'pallet exclusivity');
        continue
    end
    require(isscalar(b.rotationDeg) && isnan(b.rotationDeg),'orientation outside a pallet');
    if W.assigned(i)
        j = W.assigned(i);
        job = W.jobs(j);
        require(W.robotJobs(job.robot)==j && job.boxId==ids(i) && isnan(job.droppedS) && ...
            riding==isfinite(job.pickedS) && (riding || b.place == job.fromPlace),'active job');
        if isfield(W,'traffic')
            % An interrupted carry retains both the box and its reservation.
            % Drop can remain unscheduled until a later route is found.
            r = job.robot;
            require(~riding || isnan(W.pickDue(r)),'pickup already completed');
            require(isnan(W.dropDue(r)) || W.dropDue(r)>=W.timeS,'expired drop');
        end
        [shelf,feed] = reserve(map,job.toPlace,i,shelf,feed);
    end
    if riding || ~b.arrived
        require(b.positionFrame == "Unknown" && isequaln(b.positionMm,NaN(1,3)),'unknown pose');
        if riding
            require(W.assigned(i)>0 && ~onRobot(job.robot) && b.robotId=="R"+string(job.robot) && ...
                b.place==b.robotId,'robot exclusivity');
            onRobot(job.robot) = true;
            require((ismember(job.kind,["Supply" "Return"]) && b.state=="InTransit") || ...
                (ismember(job.kind,["Store" "Reject"]) && b.state=="Received"),'carried state');
        else
            require(b.state == "Received" && ~W.assigned(i) && b.handoff == "",'expected box');
        end
    else
        a = find(map.names==b.place,1);
        require(~isempty(a) && b.positionFrame=="Warehouse" && ...
            isequal(b.positionMm,map.positions(a,:)),'warehouse pose');
        [shelf,feed] = reserve(map,b.place,i,shelf,feed);
        if isfield(W,'islands') && any(map.rackOut==b.place)
            require(b.state=="InTransit" && b.handoff=="",'outgoing belt');
        elseif isfield(W,'islands') && any([map.slots.slotId]==b.place)
            require(b.state=="Stored" && b.handoff=="" && ~W.assigned(i),'island slot');
        elseif startsWith(b.place,"S")
            require(b.state=="Stored" && b.handoff=="" && b.heightMm <= map.slots(a-2).clearMm,'rack state');
        elseif startsWith(b.place,"F")
            require(b.state=="Staged" && b.handoff=="" && (~W.assigned(i) || ...
                (flow && job.kind=="Return") || (isfield(W,'twoArms') && job.kind=="Supply")),'staging state');
        elseif flow && b.place=="RET"
            require(b.state=="Returned" && ((b.recallState=="Completed" && W.request(i)>0) || ...
                (isfield(W,'edit') && W.edit.removed(i)) || (isfield(W,'cart') && diverted(i))) && ...
                ~W.assigned(i) && b.handoff=="",'returned box');
        else
            require(b.state=="Received" && (b.place~="HOLD" || ...
                ((ismember(b.handoff,["invalid" "size" "weight" "armLoad"]) || ...
                (isfield(W,'big') && b.handoff=="bigArm")) && ~W.assigned(i))),'intake state');
        end
    end
end
if isfield(W,'islands')
    rap.islandCheck(W,shelf,feed);
else
    require(isequal(shelf,W.shelf) && isequal(feed,W.feed),'stock and reservations');
end
end

function yes = redirected(W,i,stamp)
% Only an observed alarm can transfer a waiting light parcel to another port.
yes = false;
if ~isfield(W,'fault')
    return
end
for row = W.faultLog.handling
    f = split(row,"|");
    j = find(W.map.names(1:numel(W.map.belts))==f(4),1);
    if ~isempty(j) && f(3)==W.ids(i) && str2double(f(1))>stamp && ...
            any(W.boxes(i).place==[f(4) W.map.belts(j)])
        yes = true;
        return
    end
end
end

function [shelf,feed] = reserve(map,place,i,shelf,feed)
if map.layout=="islands" && startsWith(place,"K") && ~any(place==map.queueNames)
    slot = find([map.slots.slotId]==place,1);
    require(~isempty(slot) && shelf(slot)==0,'island slot collision');
    shelf(slot) = i;
elseif startsWith(place,"S")
    slot = find(map.names==place,1)-2;
    require(shelf(slot)==0,'rack collision');
    shelf(slot) = i;
elseif startsWith(place,"F")
    pos = map.feeds(map.feedNames==place);
    require(feed(pos)==0,'staging collision');
    feed(pos) = i;
else
    require(any(map.names == place),'unknown address');
end
end

function require(condition,detail)
if ~condition
    error('rap:WarehouseState','Invalid %s.',detail);
end
end
