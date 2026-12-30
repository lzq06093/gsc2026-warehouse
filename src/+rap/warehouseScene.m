function S = warehouseScene(W,times)
%WAREHOUSESCENE Sample completed two-arm histories after all same-second decisions.
if nargin==2 && isstruct(W) && isscalar(W) && isfield(W,'oversize')
    W.timeS = W.oversize.combinedEndS;
end
if nargin~=2 || ~isstruct(W) || ~isscalar(W) || ~isfield(W,'twoArms') || ...
        ~isequal(W.twoArms,true) || ~any(W.map.layout==["rows" "islands"]) || ...
        ~isnumeric(times) || ~isreal(times) || ...
        ~isrow(times) || isempty(times) || any(~isfinite(times) | times<0 | ...
        times>W.timeS | times~=fix(times)) || any(diff(double(times))<=0)
    error('rap:SceneInput','Expected a two-arm run and increasing integer sample times within the run.');
end
times = double(times);
events = W.log;
extra = isfield(W,'oversize');
incidents = isfield(W,'faultLog');
if incidents
    machines = W.map.faultUnits;
    down = false(size(machines));
    calls = 0;
end
if extra
    side = rap.oversizeScene(W.oversize,times);
    transferred = ismember(W.ids,W.oversize.sentAsItem);
end
revisions = W.deckLog;
ranked = isfield(W,'priorityTrace');
if ranked
    namesByArrival = unique(string({revisions.palletId}),'stable');
    trail = W.priorityTrace;
end
tracks = rap.robotTracks(W);
if isfield(W.map,'battery')
    [energy,atHome,goneAt,failedAt] = rap.batteryProfile(W.map,tracks);
end
ids = W.ids;
names = "R"+string(1:numel(tracks));
stations = "A"+string(1:W.map.armCount);
pids = unique(string({revisions.palletId}));
pids = reshape(pids,1,[]);
[~,box] = ismember([events.boxId],ids);
[~,deck] = ismember([events.palletId],pids);
[~,robot] = ismember([events.robotId],names);
[~,arm] = ismember([events.robotId],stations);
[~,change] = ismember(string({revisions.palletId}),pids);
% Work intervals are half open. The next completion identifies a job even
% if its target pallet was removed while the scanner was reading.
[activity,departures] = intervals(W.map,events,W.armCalls,arm,times);
where = strings(size(ids));
shipped = false(size(ids));
location = strings(size(pids));
held = zeros(size(pids));
failed = false(size(names));
cargo = strings(size(names));
current = "Q"+string(1:W.map.armCount)+"-P01";
qty = zeros(size(current));
truck = 0;
event = 1;
revision = 1;
fetch = 1;
requestIds = string({W.requests.boxId});
start = [W.requests.timeS];
finish = [W.requests.endedS];
S = repmat(struct('timeS',0,'robots',[],'arms',[],'pallets',[],'problem',[], ...
    'truck',0,'pending',[],'counts',[],'boxes',[]),1,numel(times));
island = W.map.layout=="islands";
if island
    [doors,racks] = service(W.map,events,times);
    belts = num2cell(W.map.queueNames(:));
    [~,dest] = ismember([events.place],W.map.queueNames);
    % Slot labels are constant for this replay. Avoid sorting the whole bank per sample.
    slotLabels = [W.map.slots.slotId];
    shelves = dictionary(slotLabels,1:numel(slotLabels));
end
for k = 1:numel(times)
    t = times(k);
    prior = [event revision fetch];
    % Merge the three streams in the prescribed tie order, even for sparse queries.
    while true
        next = [Inf Inf Inf];
        if event<=numel(events)
            next(1) = events(event).timeS;
        end
        if revision<=numel(revisions)
            next(2) = revisions(revision).timeS;
        end
        if fetch<=size(departures,1)
            next(3) = departures(fetch,1);
        end
        [at,source] = min(next);
        if at>t
            break
        end
        if source==3
            location(deck(departures(fetch,2))) = "MOVE";
            fetch = fetch+1;
        elseif source==2
            edit = revisions(revision);
            if edit.why=="extra"
                where(ismember(ids,[edit.boxes.boxId])) = edit.palletId;
            end
            if edit.why=="extra" || edit.why=="closed" || edit.why=="faultSeal"
                location(change(revision)) = "MOVE";
            end
            revision = revision+1;
        else
            e = events(event);
            i = box(event);
            p = deck(event);
            r = robot(event);
            j = arm(event);
            event = event+1;
            switch e.type
                case "BoxArrival"
                    where(i) = e.place;
                case "RobotFailure"
                    if incidents
                        down(machines==e.robotId) = true;
                    end
                    if r>0
                        failed(r) = true;
                    end
                case "RobotRecovery"
                    if incidents
                        down(machines==e.robotId) = false;
                    end
                    if r>0
                        failed(r) = false;
                    end
                case "TaskCompletion"
                    if island && i>0 && any(e.kind==["Pick" "Drop" "Unload" "Shelve" "Retrieve" "ManualRack" "ManualStore"])
                        from = find(W.map.queueNames==where(i),1);
                        if ~isempty(from)
                            assert(numel(belts{from})>=2 && belts{from}(2)==ids(i),'rap:SceneInput','Broken FIFO.');
                            belts{from}(2) = [];
                        end
                        target = dest(event-1);
                        if target>0
                            belts{target}(end+1) = ids(i);
                        end
                        where(i) = e.place;
                    end
                    switch e.kind
                        case "Rescue"
                            calls = calls+1;
                            for receipt = W.faultLog.handling
                                parts = split(receipt,"|");
                                if str2double(parts(1))~=e.timeS || parts(2)~=e.robotId
                                    continue
                                end
                                key = parts(3);
                                source = where(ids==key);
                                q = find(W.map.queueNames==source,1);
                                if ~isempty(q)
                                    belts{q}(belts{q}==key) = [];
                                end
                                cargo(cargo==key) = "";
                                where(ids==key) = parts(4);
                                if parts(4)=="HOLD"
                                    location(pids==source) = "";
                                end
                            end
                        case "Pick"
                            where(i) = e.place;
                            cargo(r) = e.boxId;
                        case "Drop"
                            where(i) = e.place;
                            cargo(r) = "";
                        case {"Return","Sort"}
                            where(i) = e.place;
                            if current(j)~=e.place
                                current(j) = e.place;
                                qty(j) = 0;
                            end
                            qty(j) = qty(j)+1;
                        case {"Place","Fetch","Recall"}
                            if e.kind=="Place"
                                where(i) = e.place;
                            end
                            switch e.outcome
                                case "closed"
                                    location(p) = "MOVE";
                                case "empty"
                                    location(p) = "";
                                case "handedToHuman"
                                    location(p) = "HOLD";
                                    mask = where==e.palletId;
                                    held(p) = nnz(mask);
                                    where(mask) = "HOLD";
                                otherwise
                                    location(p) = e.robotId;
                            end
                        case "Collect"
                            where(i) = e.palletId;
                            location(p) = e.robotId;
                        case "CartSwap"
                            location(p) = "MOVE";
                        case {"Convey","Load"}
                            location(p) = e.place;
                            if e.outcome=="handedToHuman"
                                mask = where==e.palletId;
                                held(p) = nnz(mask);
                                where(mask) = "HOLD";
                            end
                        case "TruckReady"
                            truck = 1;
                        case "Depart"
                            truck = 0;
                            leaving = location=="TRUCK";
                            sent = ismember(where,pids(leaving));
                            shipped(sent) = true;
                            where(sent) = "";
                            location(leaving) = "";
                    end
            end
        end
    end
    if isfield(W,'cartTrace')
        S(k).cart = rap.cartScene(W.map.express,W.cartTrace,t);
    end
    if incidents
        cells = zeros(0,2);
        for c = W.map.closures
            if c.startS<=t && c.startS+c.lengthS>t
                cells = [cells;c.cells];
            end
        end
        S(k).faults = struct('calls',calls,'down',down,'gone',W.faultLog.retiredAt<=t, ...
            'cells',unique(cells,'rows'));
    end
    % A time sample alone cannot change carton locations, shipment flags or deck counts.
    % Keep all time-dependent vehicle, failure, arm and request fields outside the cache.
    if k==1 || ~island || any([event revision fetch]~=prior)
        live = where~="";
        onDeck = false(size(ids));
        active = find(location~="");
        pallets = cell(numel(active),3);
        for m = 1:numel(active)
            p = active(m);
            mask = where==pids(p);
            onDeck = onDeck | mask;
            pallets(m,:) = {pids(p),location(p),nnz(mask)+held(p)};
        end
        loose = where(live & ~onDeck);
        counts = [nnz(~live & ~shipped) nnz(startsWith(loose,"IN-")) ...
            nnz(startsWith(loose,"S")) matchesAny(loose,names) nnz(startsWith(loose,"F")) ...
            nnz(onDeck) nnz(startsWith(loose,"Q")) nnz(loose=="RET") nnz(loose=="HOLD") nnz(shipped)];
        if island
            counts = [counts(1:2) matchesAny(loose,W.map.belts) counts(4) ...
                matchesAny(loose,W.map.rackIn) nnz(isKey(shelves,loose)) ...
                matchesAny(loose,W.map.rackOut) counts(5:end)];
        end
        visible = [reshape(ids(live),[],1) reshape(where(live),[],1)];
    end
    poses = zeros(numel(tracks),2);
    for r = 1:numel(tracks)
        poses(r,:) = tracks{r}(min(t+1,end),:);
    end
    S(k).timeS = t;
    if isfield(W.map,'battery')
        value = energy(t+1,:);
        charging = atHome(t+1,:) & value<W.map.battery.capacity & t<goneAt;
        if t<size(failedAt,1)
            charging = charging & ~failedAt(t+1,:);
        end
        S(k).battery = struct('level',value,'charging',charging,'retired',goneAt<=t);
    end
    S(k).robots = [num2cell(poses) num2cell(cargo.') num2cell(double(failed.'))];
    S(k).arms = reshape(activity(:,:,k),W.map.armCount,3);
    S(k).pallets = pallets;
    S(k).problem = [num2cell(current.') num2cell(qty.')];
    S(k).truck = truck;
    S(k).pending = reshape(requestIds(start<=t & (isnan(finish) | finish>t)),1,[]);
    S(k).counts = counts;
    S(k).boxes = visible;
    if extra
        S(k).oversize = side(k);
        S(k).counts(end-1) = S(k).counts(end-1)-nnz(transferred & where=="HOLD");
        S(k).boxes(ismember(S(k).boxes(:,1),W.oversize.sentAsItem),:) = [];
        S(k).pending = S(k).pending(~ismember(S(k).pending,W.oversize.sentAsItem));
    end
    if ranked
        S(k).priority = rap.priorityScene(trail,namesByArrival,t);
    end
    if island
        if isfield(W,'big')
            S(k).heavy = W.ids(W.big);
        end
        S(k).doors = doors(:,:,k);
        S(k).racks = racks(:,:,k);
        S(k).belts = belts;
    end
end
end

function count = matchesAny(values,group)
count = nnz(any(reshape(values,[],1)==reshape(group,1,[]),2));
end

function [doors,racks] = service(map,log,times)
doors = repmat(["idle" ""],numel(map.belts),1,numel(times));
racks = repmat(["idle" "" ""],numel(map.rackIn),1,numel(times));
shelves = find(ismember([log.kind],["Shelve" "ManualStore"]));
duration = map.time.handleS;
if isfield(map,'express')
    duration = duration+map.time.scanS;
    for j = find([log.kind]=="Scan" & [log.robotId]=="U"+string(map.bigDoor))
        e = log(j);
        active = times>=e.timeS-map.time.scanS & times<e.timeS;
        if any(active)
            doors(map.bigDoor,:,active) = repmat(["scan" e.boxId],1,1,nnz(active));
        end
    end
end
for j = find(ismember([log.kind],["Unload" "Shelve" "Retrieve" "Collect" "CartStay"]))
    e = log(j);
    k = str2double(extractAfter(e.robotId,1));
    if any(e.kind==["Unload" "Collect" "CartStay"])
        if any(e.kind==["Collect" "CartStay"])
            k = map.bigDoor;
        end
        at = times>=e.timeS-duration & times<e.timeS;
        if any(at)
            doors(k,:,at) = repmat([lower(e.kind) e.boxId],1,1,nnz(at));
        end
        continue
    end
    at = times>=e.timeS-map.time.rackS & times<e.timeS;
    if ~any(at)
        continue
    end
    if e.kind=="Shelve"
        row = ["shelve" e.boxId e.place];
    elseif e.outcome=="passed"
        row = ["pass" e.boxId map.rackIn(k)];
    else
        source = shelves(shelves<j);
        source = source([log(source).boxId]==e.boxId);
        assert(~isempty(source),'rap:SceneInput','No source shelf.');
        row = ["retrieve" e.boxId log(source(end)).place];
    end
    racks(k,:,at) = repmat(row,1,1,nnz(at));
end
end

function [activity,leaving] = intervals(map,events,calls,arm,times)
activity = repmat(["idle" "" ""],map.armCount,1,numel(times));
leaving = zeros(0,2);
last = NaN(1,map.armCount);
call = 0;
for idx = find(arm)
    e = events(idx);
    j = arm(idx);
    name = lower(e.kind);
    switch e.kind
        case "Scan"
            begin = e.timeS-map.time.scanS;
            last(j) = e.timeS;
        case {"Place","Sort"}
            begin = last(j);
        case "Fetch"
            begin = e.timeS-map.time.conveyS;
            leaving(end+1,:) = [begin idx];
        case "NewPallet"
            name = "swap";
            begin = e.timeS-map.time.swapS;
        case "Recall"
            name = "take";
            call = call+1;
            begin = calls(call).timeS;
        otherwise
            continue
    end
    samples = times>=begin & times<e.timeS;
    if any(samples)
        activity(j,:,samples) = repmat([name e.boxId e.palletId],1,1,nnz(samples));
    end
end
end
