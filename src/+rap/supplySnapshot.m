function s = supplySnapshot(W,lane,idx)
%SUPPLYSNAPSHOT Immutable facts visible before reserving new sorting spots.
m = W.map;
t = W.timeS;
late = t+m.time.limitS;
s = struct('now',t,'start',t,'lane',lane,'window',idx,'booked',0);
s.racks = repmat(t,size(m.rackIn));
active = zeros(size(s.racks));
for event = W.events
    if event.type~="TaskCompletion"
        continue
    end
    e = event.payload;
    if any(e.kind==["Retrieve" "Shelve" "ManualRack" "ManualStore"])
        k = str2double(extractAfter(e.robotId,"K"));
        s.racks(k) = event.timeS;
        if any(e.kind==["Retrieve" "ManualRack"])
            active(k) = W.racking(k);
        end
    elseif e.robotId=="A"+lane && ismember(e.kind,["Scan" "Place" "Recall" "Return" "Fetch" "Sort" "NewPallet"])
        s.start = max(s.start,event.timeS+m.time.placeS*(e.kind=="Scan"));
    end
end
if isfield(W,'fault')
    s.racks(rap.offline(W,"K"+string(m.blockOrder)) & ~active) = late;
end
s.fleet = zeros(numel(W.paths),2);
due = -ones(numel(W.paths),2);
for r = 1:numel(W.paths)
    next = W.robotCells(r,:);
    at = t;
    q = W.robotJobs(r);
    if q
        next = W.jobs(q).toCell;
        at = W.dropDue(r);
        if ~isfinite(at)
            at = late;
        end
        due(r,:) = [W.pickDue(r) at];
        if isfield(W,'jitter') && W.jitter.padding(r)>0
            % A missed nominal deadline is visible. Its future release is not.
            if isfinite(W.pickDue(r))
                due(r,1) = t;
            else
                at = t;
                due(r,2) = t;
            end
        end
        if ~isfinite(due(r,1))
            due(r,1) = late;
        end
        path = W.paths{r};
        s.booked = s.booked+nnz(any(diff(path(t+1:min(end,at+1),:),1,1),2))*m.time.cellS;
    end
    if W.failed(r)
        at = late;
    elseif isfield(W,'power') && W.power.forced(r)
        home = m.robots(r,:);
        at = at+m.travel(next,home)*m.time.cellS+max(0,ceil((m.battery.high-W.power.level(r))/m.battery.rate));
        next = home;
    end
    s.fleet(r,:) = [at node(next)];
end
s.locations = W.robotCells;
prefix = zeros(1,0);
for k = m.blockOrder
    line = W.belt{numel(m.belts)+numel(m.rackIn)+k};
    prefix = [prefix line];
    if active(k)
        prefix(end+1) = active(k);
    end
end
ahead = zeros(1,0);
dest = zeros(1,numel(W.ids));
for j = find(W.lanes>0)
    p = W.lanes(j);
    first = numel(W.pallets(p).boxIds)+1;
    line = W.sequence{p}(first:end);
    line = line(ismember(line,W.supply.held));
    dest(line) = j;
    if lane~=j
        ahead = [ahead line];
    end
end
dest(idx) = lane;
for j = 1:numel(m.belts)
    line = W.belt{j};
    prefix = [prefix line(dest(line)>0 & W.assigned(line)>0)];
end
prior = unique([prefix ahead],'stable');
list = unique([idx prior],'stable');
[~,s.ahead] = ismember(prior,list);
s.jobs = zeros(numel(list),7);
s.local = zeros(numel(idx),3);
s.items = list;
s.source = string({W.boxes(list).place});
for a = 1:numel(list)
    i = list(a);
    if dest(i)
        target = node(m.lanes(m.feeds(dest(i),1),:));
    elseif any(W.feed==i)
        target = node(m.lanes(W.feed==i,:));
    else
        target = node(m.returns);
    end
    place = W.boxes(i).place;
    address = target;
    rack = find(m.rackIn==place,1);
    if isempty(rack)
        rack = 0;
        if W.boxes(i).state=="Stored"
            rack = W.slotIsland(find(W.shelf==i,1));
        end
    end
    outlet = find(m.rackOut==place,1);
    if isempty(outlet)
        outlet = 0;
    end
    roll = startsWith(place,"R") && place~="RET";
    feed = startsWith(place,"F");
    eta = t;
    booked = -1;
    picked = -1;
    if outlet || any(m.belts==place)
        address = node(m.stops(m.names==place,:));
    elseif rack
        address = node(m.dispatch(rack,:));
    elseif feed
        booked = t;
    elseif roll
        address = node(W.robotCells(str2double(extractAfter(place,1)),:));
    else
        door = find(m.names(1:numel(m.belts))==place,1);
        if isempty(door)
            door = 1;
        end
        address = node(m.inbound(door,:));
        eta = max(t,W.supply.arrivals(i))+m.time.handleS;
    end
    if a<=numel(idx)
        travel = m.distance(address,target)*m.time.cellS;
        delay = (eta-t+travel+m.time.dropS+m.time.pickS*(~roll))*(~feed);
        group = rack;
        if rack && any(active(rack)==idx)
            delay = delay+m.time.rackS;
            group = rack*(active(rack)~=i);
        end
        s.local(a,:) = [delay travel group];
    end
    if W.assigned(i)
        job = W.jobs(W.assigned(i));
        picked = due(job.robot,1);
        booked = due(job.robot,2);
        if job.kind=="Store"
            rack = find(m.rackIn==job.toPlace,1);
            eta = booked;
            booked = -1;
            address = node(m.dispatch(rack,:));
        end
    end
    if rack
        outlet = rack;
        if active(rack)==i
            eta = s.racks(rack);
            rack = 0;
        end
    end
    s.jobs(a,:) = [address target eta rack outlet booked picked];
end

    function r = node(xy)
        r = m.index(xy(2),xy(1));
    end
end
