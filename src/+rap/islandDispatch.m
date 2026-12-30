function W = islandDispatch(W,active)
%ISLANDDISPATCH Cancel speculative reservations before admitting decks.
map = W.map;
if nargin==1
    for pos = find(W.feed>0)
        i = W.feed(pos);
        place = W.boxes(i).place;
        job = W.assigned(i);
        fixed = place==map.feedList(pos) || (job && W.jobs(job).toPlace==map.feedList(pos));
        moving = W.retrieving(i) || any(map.rackOut==place);
        if isfield(W,'fault') && W.fault.claimed(i)
            lane = any(map.feeds==pos,2);
            p = W.lanes(lane);
            if p && ~W.returning(i)
                n = numel(W.pallets(p).boxIds);
                seq = W.sequence{p};
                if any(seq(n+1:min(end,n+map.feedCount))==i)
                    continue
                end
            end
            W.fault.claimed(i) = false;
        end
        if ~fixed && ~(moving && ~W.returning(i))
            W.feed(pos) = 0;
        end
    end
    return
end
% Only a commitment for the current lane grants retrieval priority.
ready = zeros(1,0);
dest = zeros(size(W.ids));
for p = active
    lane = find(W.lanes==p,1);
    positions = map.feeds(lane,:);
    n = numel(W.pallets(p).boxIds);
    plan = W.sequence{p};
    held = 0;
    for i = plan(n+1:min(n+map.feedCount,numel(plan)))
        pos = positions(W.feed(positions)==i);
        if isempty(pos)
            vacant = positions(W.feed(positions)==0);
            if numel(vacant)<=held
                continue
            end
            if W.assigned(i) && W.jobs(W.assigned(i)).kind=="Supply"
                held = held+1;
                continue
            end
            if W.retrieving(i) || any(map.rackOut==W.boxes(i).place)
                W.feed(W.feed==i) = 0;
            end
            pos = vacant(1);
            W.feed(pos) = i;
        end
        ready(end+1) = i;
        dest(i) = pos;
    end
end
rank = W.request;
if isfield(W,'cart')
    rejected = W.cart.rejectRank>0;
    rank(rejected) = W.cart.rejectRank(rejected);
end
returned = find(W.returning & rank>0);
[~,order] = sort(rank(returned));
returned = returned(order);
head = zeros(size(W.belt));
for q = 1:numel(W.belt)
    if ~isempty(W.belt{q})
        head(q) = W.belt{q}(1);
    end
end
nd = numel(map.belts);
nk = numel(map.rackIn);
door = head(1:nd);
incoming = head(nd+(1:nk));
outgoing = head(nd+nk+(1:nk));
for d = find(~W.unloading)
    if isfield(W,'fault') && rap.offline(W,"U"+string(d))
        continue
    end
    if numel(W.belt{d})<map.beltCount
        at = W.arrivalOrder([W.boxes(W.arrivalOrder).place]==map.names(d));
        duration = map.time.handleS;
        if isfield(W,'cart')
            canUnload = W.owner(at)~=W.cart.m | rank(at)>0;
            if isfield(W,'edit')
                canUnload = canUnload | W.edit.kept(at);
            end
            at = at(canUnload);
            duration = duration+map.time.scanS;
        end
        if ~isempty(at)
            i = at(1);
            if isfield(W,'cart')
                W.cart.eligible(W.owner(i)) = false;
            end
            W.unloading(d) = i;
            W.doorStats(d).busyS = W.doorStats(d).busyS+duration;
            W = rap.warehouseEvent(W,W.timeS+duration,"Unload",W.ids(i),"","U"+string(d));
        end
    end
end
pick = [returned ready];
if isfield(W,'levels')
    urgent = W.levels(W.owner(pick))==1;
    pick = [pick(urgent) pick(~urgent)];
end
stock = zeros(size(W.ids));
occupied = find(W.shelf>0);
stock(W.shelf(occupied)) = W.slotIsland(occupied);
pick = pick(stock(pick)>0);
for k = find(~W.racking)
    i = 0;
    if numel(W.belt{nd+nk+k})<map.beltCount
        for b = pick
            if incoming(k)==b || (stock(b)==k && W.boxes(b).state=="Stored")
                i = b;
                break
            end
        end
    end
    if isfield(W,'fault') && rap.offline(W,"K"+string(k))
        if ~W.fault.rescued(map.faultUnits=="K"+string(k))
            continue
        end
        if i
            kind = "ManualRack";
            W.retrieving(i) = true;
        elseif incoming(k) && (numel(W.belt{nd+k})>=map.beltCount || ...
                (isfield(W,'edit') && W.edit.kept(incoming(k))))
            i = incoming(k);
            kind = "ManualStore";
        else
            continue
        end
        W.fault.help(k) = true;
        W.racking(k) = i;
        W = rap.warehouseEvent(W,W.timeS+map.time.manualS,kind,W.ids(i),"","HK"+string(k));
        continue
    end
    if i
        kind = "Retrieve";
        W.retrieving(i) = true;
    elseif incoming(k)
        i = incoming(k);
        kind = "Shelve";
    else
        continue
    end
    W.racking(k) = i;
    W.rackStats(k).busyS = W.rackStats(k).busyS+map.time.rackS;
    W = rap.warehouseEvent(W,W.timeS+map.time.rackS,kind,W.ids(i),"","K"+string(k));
end
% Rows of the candidate table are [box, feed]. Negative means RET, zero
% means a storage slot must be reserved at the time of batch selection.
front = [door outgoing];
tasks = zeros(0,2);
for i = returned
    assist = false;
    if isfield(W,'fault') && W.boxes(i).state=="Staged"
        lane = find(any(map.feedNames==W.boxes(i).place,2),1);
        assist = W.fault.rescued(map.faultUnits=="A"+string(lane));
    end
    if ~W.assigned(i) && (any(front==i) || assist)
        tasks(end+1,:) = [i -1];
    end
end
for i = ready
    if isfield(W,'fault') && W.fault.reserve(i)
        % An uncollected store job retains its original rack destination.
        continue
    end
    if ~W.assigned(i) && (any(front==i) || ...
            (W.boxes(i).state=="Staged" && W.boxes(i).place~=map.feedList(dest(i))))
        tasks(end+1,:) = [i dest(i)];
    end
end
for i = outgoing(outgoing>0)
    if ~W.assigned(i) && ~any(tasks(:,1)==i)
        pos = find(W.feed==i,1);
        assert(~isempty(pos),'rap:WarehouseInput','Outgoing box lacks a feed reservation.');
        tasks(end+1,:) = [i pos];
    end
end
for i = W.arrivalOrder(ismember(W.arrivalOrder,door))
    if ~W.assigned(i) && ~W.returning(i) && (~any(W.feed==i) || (isfield(W,'fault') && W.fault.reserve(i)))
        tasks(end+1,:) = [i 0];
    end
end
if isfield(W,'levels')
    first = tasks(:,2)>0 & reshape(W.levels(W.owner(tasks(:,1)))==1,[],1);
    tasks = [tasks(first,:);tasks(~first,:)];
    head = zeros(1,5);
    count = min(numel(W.waiting),numel(head));
    head(1:count) = W.waiting(1:count);
    W.priorityTrace.history(end+1,:) = [W.timeS W.levels W.lanes head];
    W.priorityTrace.feed(end+1,:) = W.feed;
    if isfield(W,'edit')
        W.priorityTrace.classHistory(end+1,:) = W.edit.classes;
    end
    W.priorityTrace.active{end+1} = active;
    W.priorityTrace.transfers{end+1} = tasks;
end
W.transfers = tasks;
end
