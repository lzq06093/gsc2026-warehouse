function issues = validateLedger(ledger)
%VALIDATELEDGER Audit the snapshot and its event history without running tasks.
issues = strings(0,1);
try
    inspect(ledger);
catch ex
    % A malformed field can prevent safely interpreting dependent records.
    issues(end+1,1) = string(ex.message);
end
end

function inspect(L)
fields = {'timeS';'boxes';'pallets';'activePalletId';'requestIds';'bufferIds';'events'};
must(isstruct(L) && isscalar(L) && isequal(fieldnames(L),fields),'ledger fields');
must(scalar(L.timeS) && L.timeS >= 0,'clock');
must(id(L.activePalletId,true) && idList(L.requestIds) && idList(L.bufferIds),'station lists');
b = L.boxes;
p = L.pallets;
must(isstruct(b) && isrow(b) && ~isempty(b) && isstruct(p) && isrow(p) && ~isempty(p),'records');
must(all(isfield(b,{'positionFrame','rotationDeg'})),'box position fields');
for i = 1:numel(b)
    a = b(i);
    must(isempty(rap.validateBox(a)) && id(a.boxId,false) && id(a.orderId,false) && ...
        a.orderId == b(1).orderId,'box record');
    must(id(a.positionFrame,false) && isa(a.rotationDeg,'double') && ...
        isscalar(a.rotationDeg) && isreal(a.rotationDeg),'pose type');
    switch a.state
        case {"OnPallet","Loaded","Shipped"}
            must(~ismissing(a.palletId) && a.positionFrame == "Pallet" && ...
                all(isfinite(a.positionMm)) && any(a.rotationDeg == a.allowedRotationsDeg),'deck pose');
        case {"Buffered","InTransit","Returned"}
            must(ismissing(a.palletId) == (a.state == "Returned") && a.positionFrame == "Unknown" && ...
                all(isnan(a.positionMm)) && isnan(a.rotationDeg),'off-deck pose');
        otherwise
            must(false,'box state outside the station');
    end
    must((a.recallState == "Completed") == (a.state == "Returned"),'completion and return');
end
ids = [b.boxId];
must(idList(ids),'duplicate box');
members = strings(1,0);
for k = 1:numel(p)
    x = p(k);
    must(id(x.orderId,false) && x.orderId == b(1).orderId && id(x.palletId,false) && ...
        x.palletId == x.orderId+string(sprintf('-P%02d',k)),'pallet identity');
    must(id(x.state,false) && ismember(x.state,["Open" "Closed" "Loaded" "Shipped"]) && ...
        islogical(x.needsHuman) && isscalar(x.needsHuman) && ...
        (~x.needsHuman || x.state == "Open"),'pallet status');
    must(idList(x.boxIds) && scalar(x.totalWeightKg) && scalar(x.topMm),'pallet fields');
    [found,loc] = ismember(x.boxIds,ids);
    must(all(found),'unknown deck member');
    members = [members x.boxIds];
    onDeck = b(loc);
    top = 0;
    weight = 0;
    if ~isempty(onDeck)
        must(all([onDeck.palletId] == x.palletId),'wrong pallet');
        pos = vertcat(onDeck.positionMm);
        top = max(pos(:,3)+[onDeck.heightMm].');
        weight = sum([onDeck.weightKg]);
    end
    must(abs(weight-x.totalWeightKg) <= 1e-9 && abs(top-x.topMm) <= 1e-6,'pallet totals');
    if isempty(onDeck)
        must(x.totalWeightKg == 0 && x.topMm == 0 && ...
            ~ismember(x.state,["Loaded" "Shipped"]),'empty pallet');
    end
end
on = ismember([b.state],["OnPallet" "Loaded" "Shipped"]);
must(isequal(sort(members),sort(reshape(ids(on),1,[]))),'deck membership');
must(isequal(sort(L.bufferIds),sort(reshape(ids([b.state] == "Buffered"),1,[]))),'buffer membership');
must(isequal(sort(L.requestIds),sort(reshape(ids([b.recallState] ~= "None"),1,[]))),'request membership');
auditHistory(L,ids,[p.palletId]);
end

function auditHistory(L,ids,pids)
% Infer original owners even for returned boxes, then replay only discrete facts.
e = L.events;
fields = {'eventId';'timeS';'type';'kind';'actor';'palletId';'boxId';'outcome'};
must(isstruct(e) && isrow(e) && isequal(fieldnames(e),fields),'event log fields');
owner = [L.boxes.palletId];
seen = false(size(ids));
created = numel(pids);
clock = 0;
for k = 1:numel(e)
    r = e(k);
    must(id(r.eventId,false) && strlength(r.eventId) == 9 && ...
        ~isempty(regexp(r.eventId,'^ev-[0-9]{6}$','once')) && ...
        scalar(r.timeS) && r.timeS >= clock,'event ID or time');
    must(id(r.type,false) && id(r.kind,true) && id(r.actor,false) && ...
        id(r.palletId,true) && id(r.boxId,true) && id(r.outcome,false),'event fields');
    clock = r.timeS;
    if ~ismissing(r.palletId) && ~ismissing(r.boxId)
        first = ids == r.boxId & ~seen;
        owner(first) = r.palletId;
        seen(first) = true;
    end
    if r.type == "TaskCompletion" && r.kind == "NewPallet"
        created = created-1;
    end
end
must(clock == L.timeS && (isempty(e) || idList([e.eventId])),'clock or repeated event');
[known,home] = ismember(owner,pids);
must(all(known) && all(home <= created) && numel(unique(home)) == created,'original pallet membership');
state = repmat("OnPallet",size(ids));
rec = repmat("None",size(ids));
mode = repmat("Closed",size(pids));
manual = false(size(pids));
requests = zeros(1,0);
buffer = zeros(1,0);
returnedToDeck = zeros(size(ids));
active = 0;
for t = 1:numel(e)
    r = e(t);
    j = find(ids == r.boxId,1);
    p = find(pids == r.palletId,1);
    must(isempty(p) || p <= created,'pallet not yet created');
    parked = find(mode == "Open" & ~manual & (1:numel(pids)) ~= active);
    manualTask = r.actor == "human";
    must(manualTask || r.actor == "system",'event actor');
    if ~ismissing(r.boxId)
        must(~isempty(j) && ((state(j) == "Returned" && ismissing(r.palletId)) || ...
            (state(j) ~= "Returned" && isequal(p,home(j)))),'event ownership');
    else
        must(~isempty(p),'event pallet');
    end
    expected = "done";
    switch r.type
        case "RecallRequest"
            must(~manualTask && ismissing(r.kind) && ~isempty(j),'request record');
            if rec(j) ~= "None"
                expected = "duplicate";
            else
                requests(end+1) = j;
                if manual(p) || mode(p) == "Loaded" || mode(p) == "Shipped"
                    rec(j) = "HandedToHuman";
                    expected = "handedToHuman";
                else
                    rec(j) = "Requested";
                    expected = "waiting";
                end
            end
        case "SafetyGateRejection"
            loadRefusal = r.kind == "Load";
            must(~manualTask && (loadRefusal || ...
                (r.kind == "Close" && isempty(j) && isequal(active,p)) || (~isempty(j) && isequal(active,p) && ...
                ismember(r.kind,["Buffer" "Extract" "PlaceBack"]))),'rejected task');
            if loadRefusal
                deck = home == p & state ~= "Returned";
                must(ismissing(r.boxId) && mode(p) == "Closed" && any(deck) && ...
                    all(rec(deck) == "None"),'rejected load');
            elseif r.kind == "Close"
                must(~any(home == p & (rec == "InProgress" | ismember(state,["Buffered" "InTransit"]))), ...
                    'rejected close not offered');
            elseif r.kind == "Extract"
                must(rec(j) == "InProgress" && ismember(state(j),["OnPallet" "Buffered"]),'rejected extraction');
            elseif r.kind == "Buffer"
                must(state(j) == "OnPallet" && rec(j) == "None",'rejected buffer');
            else
                must(state(j) == "Buffered" && rec(j) == "None",'rejected replacement');
            end
            expected = "rejected";
            if r.outcome == "handedToHuman"
                manual(p) = true;
                if loadRefusal
                    mode(p) = "Open";
                else
                    rec(home == p & rec == "InProgress") = "HandedToHuman";
                    active = 0;
                end
                expected = r.outcome;
            end
        case "TaskCompletion"
            must(~isempty(p) && manual(p) == manualTask,'task ownership');
            group = home == p;
            held = group & state == "InTransit";
            must(~any(held) || r.kind == "Return",'outstanding return');
            if ismember(r.kind,["Buffer" "Extract" "Return" "PlaceBack" "MakeRoom"])
                must(~isempty(j) && (manualTask || p == active),'box task');
                progress = "InProgress";
                if manualTask
                    progress = "HandedToHuman";
                end
                switch r.kind
                    case {"Buffer","MakeRoom"}
                        if r.kind == "MakeRoom"
                            must(~manualTask && any(group & (rec == "InProgress" | ...
                                state == "Buffered")),'access move without automatic work');
                        end
                        must(state(j) == "OnPallet" && rec(j) == "None",'buffer action');
                        buffer(end+1) = j;
                        state(j) = "Buffered";
                    case "Extract"
                        must(rec(j) == progress && (state(j) == "Buffered" || ...
                            state(j) == "OnPallet"),'extraction');
                        buffer(buffer == j) = [];
                        state(j) = "InTransit";
                    case "Return"
                        must(held(j) && rec(j) == progress,'return action');
                        state(j) = "Returned";
                        rec(j) = "Completed";
                    case "PlaceBack"
                        must(state(j) == "Buffered" && rec(j) == "None",'replacement');
                        buffer(buffer == j) = [];
                        returnedToDeck(j) = t;
                        state(j) = "OnPallet";
                end
            else
                must(isempty(j),'unexpected box ID');
                deck = group & state ~= "Returned";
                switch r.kind
                    case "Release"
                        must(manualTask && ~any(group & rec == "HandedToHuman"),'premature release');
                        manual(p) = false;
                    case "NewPallet"
                        stored = group & state == "Buffered";
                        must(~manualTask && p == active && isempty(parked) && any(stored) && ...
                            all(rec(stored) == "None") && any(group & state == "OnPallet"),'invalid exchange');
                        created = created+1;
                        mode(created) = "Open";
                        home(stored) = created;
                        if all(rec(deck) == "None")
                            mode(p) = "Closed";
                        end
                        active = created;
                    case "Close"
                        must(~manualTask && p == active && all(rec(deck) == "None"),'premature close');
                        if ~all(state(deck) == "OnPallet")
                            must(isscalar(parked) && any(deck & state == "OnPallet") && ...
                                all(ismember(state(deck),["Buffered" "OnPallet"])),'orphaned buffer');
                            home(group & state == "Buffered") = parked;
                        end
                        mode(p) = "Closed";
                        active = 0;
                    case "Load"
                        must(mode(p) == "Closed" && any(deck) && all(rec(deck) == "None"),'load');
                        mode(p) = "Loaded";
                        state(deck) = "Loaded";
                    case "Ship"
                        must(mode(p) == "Loaded",'ship');
                        mode(p) = "Shipped";
                        state(deck) = "Shipped";
                    otherwise
                        must(false,'unknown completion');
                end
            end
        otherwise
            must(false,'unknown event');
    end
    if active == 0
        open = find(mode == "Open" & ~manual,1);
        waiting = requests(rec(requests) == "Requested");
        if ~isempty(open)
            active = open;
        elseif ~isempty(waiting)
            active = home(waiting(1));
            mode(active) = "Open";
        end
    end
    rec(home == active & rec == "Requested") = "InProgress";
    if expected == "waiting" && rec(j) == "InProgress"
        expected = "started";
    end
    must(expected == r.outcome,'event outcome');
end
live = state ~= "Returned";
must(created == numel(pids) && (~any(live) || all([L.boxes(live).palletId] == pids(home(live)))),'final ownership');
must(isequal([L.boxes.state],state) && isequal([L.boxes.recallState],rec),'box history');
must(isequal([L.pallets.state],mode) && isequal([L.pallets.needsHuman],manual),'pallet history');
must((active == 0 && ismissing(L.activePalletId)) || ...
    (active > 0 && pids(active) == L.activePalletId),'active pallet');
must(isequal(L.requestIds,reshape(ids(requests),1,[])) && ...
    isequal(L.bufferIds,reshape(ids(buffer),1,[])),'queue order');
for k = 1:numel(pids)
    [~,indices] = ismember(L.pallets(k).boxIds,ids);
    must(all(diff(returnedToDeck(indices)) >= 0),'placement order');
end
end

function ok = idList(x)
ok = isstring(x) && isrow(x) && ~any(ismissing(x)) && ...
    all(strlength(strip(x)) > 0) && numel(unique(x)) == numel(x);
end

function ok = id(x,allowMissing)
ok = isstring(x) && isscalar(x) && ((allowMissing && ismissing(x)) || ...
    (~ismissing(x) && strlength(strip(x)) > 0));
end

function ok = scalar(x)
ok = isa(x,'double') && isscalar(x) && isreal(x) && isfinite(x);
end

function must(ok,reason)
if ~ok
    error('rap:LedgerInvariant','Invalid %s.',reason);
end
end
