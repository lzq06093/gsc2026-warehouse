function ledger = applyEvent(ledger, event)
%APPLYEVENT Commit a single request, completion or safety decision by value.
if ~isempty(rap.validateEvent(event)) || strlength(event.eventId) ~= 9 || ...
        isempty(regexp(event.eventId,'^ev-[0-9]{6}$','once'))
    error('rap:EventInput','Malformed event envelope or ID.');
end
type = event.type;
[kind,actor,pid,bid] = parsePayload(type,event.payload);
if event.timeS < ledger.timeS || (~isempty(ledger.events) && any([ledger.events.eventId] == event.eventId))
    error('rap:EventOrder','Time decreased or ID was already used.');
end
if ~ismember(type,["RecallRequest" "TaskCompletion" "SafetyGateRejection"])
    error('rap:UnsupportedEvent','This station cannot process that event type.');
end
p = [];
j = [];
if ~ismissing(pid)
    p = find([ledger.pallets.palletId] == pid,1);
    if isempty(p)
        error('rap:UnknownPallet','Pallet not found.');
    end
end
if ~ismissing(bid)
    j = find([ledger.boxes.boxId] == bid,1);
    if isempty(j)
        error('rap:UnknownBox','Box not found.');
    end
end
switch type
    case "RecallRequest"
        pid = ledger.boxes(j).palletId;
        if ledger.boxes(j).recallState ~= "None"
            outcome = "duplicate";
        else
            ledger.requestIds(end+1) = bid;
            ledger = advanceRecall(ledger,j,"Requested","system");
            p = find([ledger.pallets.palletId] == pid,1);
            if ledger.pallets(p).needsHuman || ismember(ledger.boxes(j).state,["Loaded" "Shipped"])
                ledger = advanceRecall(ledger,j,"HandedToHuman","system");
                outcome = "handedToHuman";
            else
                outcome = "waiting";
            end
        end
    case "SafetyGateRejection"
        if kind == "Load"
            legal(canLoad(ledger,p));
        else
            legal(ismember(kind,["Buffer" "Extract" "PlaceBack" "Close"]) && listed(ledger,kind,pid,bid));
        end
        outcome = "rejected";
        if event.payload.final
            if kind == "Load"
                ledger = movePallet(ledger,p,"Open");
            else
                members = [ledger.boxes.palletId] == pid & [ledger.boxes.recallState] == "InProgress";
                for i = reshape(find(members),1,[])
                    ledger = advanceRecall(ledger,i,"HandedToHuman","system");
                end
                ledger.activePalletId = string(missing);
            end
            ledger.pallets(p).needsHuman = true;
            outcome = "handedToHuman";
        end
    case "TaskCompletion"
        if actor == "human"
            checkManual(ledger,p,j,kind);
        elseif kind == "Load"
            legal(canLoad(ledger,p));
        elseif kind == "NewPallet"
            here = [ledger.boxes.palletId] == pid;
            stored = here & [ledger.boxes.state] == "Buffered";
            legal(isequal(pid,ledger.activePalletId) && ~isempty(ledger.pallets(p).boxIds) && ...
                any(stored) && all([ledger.boxes(stored).recallState] == "None") && ...
                ~any(here & [ledger.boxes.state] == "InTransit") && isempty(parked(ledger)));
        elseif kind == "Close"
            here = [ledger.boxes.palletId] == pid;
            legal(listed(ledger,kind,pid,bid) || (isequal(pid,ledger.activePalletId) && ...
                ~isempty(ledger.pallets(p).boxIds) && isscalar(parked(ledger)) && ...
                all([ledger.boxes(here).recallState] == "None") && ...
                ~any(here & [ledger.boxes.state] == "InTransit")));
        elseif kind == "Ship"
            legal(ledger.pallets(p).state == "Loaded");
        else
            legal(listed(ledger,kind,pid,bid));
        end
        ledger = finish(ledger,p,j,event.payload);
        outcome = "done";
end
ledger = dispatch(ledger);
if outcome == "waiting" && ledger.boxes(j).recallState == "InProgress"
    outcome = "started";
end
ledger.timeS = event.timeS;
ledger.events(end+1) = struct('eventId',event.eventId,'timeS',event.timeS,'type',type, ...
    'kind',kind,'actor',actor,'palletId',pid,'boxId',bid,'outcome',outcome);
end

function [kind,actor,pid,bid] = parsePayload(type,a)
kind = string(missing);
actor = "system";
pid = string(missing);
bid = string(missing);
if ~isstruct(a) || ~isscalar(a)
    badInput();
end
switch type
    case "RecallRequest"
        exact(a,{'boxId'});
        if ~label(a.boxId)
            badInput();
        end
        bid = a.boxId;
        return
    case "TaskCompletion"
        exact(a,{'kind','actor','palletId','boxId','xyzMm','rotationDeg'});
        if ~label(a.actor) || ~ismember(a.actor,["system" "human"]) || ...
                ~isa(a.xyzMm,'double') || ~isreal(a.xyzMm) || ~isequal(size(a.xyzMm),[1 3]) || ...
                ~isa(a.rotationDeg,'double') || ~isreal(a.rotationDeg) || ~isscalar(a.rotationDeg)
            badInput();
        end
        actor = a.actor;
        if isequal(a.kind,"PlaceBack")
            if ~all(isfinite(a.xyzMm)) || ~isfinite(a.rotationDeg)
                badInput();
            end
        elseif ~all(isnan(a.xyzMm)) || ~isnan(a.rotationDeg)
            badInput();
        end
    case "SafetyGateRejection"
        exact(a,{'kind','palletId','boxId','final','reason'});
        if ~islogical(a.final) || ~isscalar(a.final) || ~label(a.reason)
            badInput();
        end
    otherwise
        return
end
kind = a.kind;
pid = a.palletId;
bid = a.boxId;
if ~label(pid) || ~label(kind) || ~isstring(bid) || ~isscalar(bid)
    badInput();
end
if ismember(kind,["Buffer" "Extract" "Return" "PlaceBack" "MakeRoom"])
    if ~label(bid)
        badInput();
    end
elseif ~ismember(kind,["Close" "Load" "Ship" "Release" "NewPallet"]) || ~ismissing(bid)
    badInput();
end
end

function exact(a,names)
if numel(fieldnames(a)) ~= numel(names) || ~all(isfield(a,names))
    badInput();
end
end

function ok = label(x)
ok = isstring(x) && isscalar(x) && ~ismissing(x) && strlength(strip(x)) > 0;
end

function badInput()
error('rap:EventInput','Malformed event payload.');
end

function legal(ok)
if ~ok
    error('rap:IllegalTask','The action is not enabled for this pallet, box and actor.');
end
end

function yes = canLoad(L,p)
deck = L.pallets(p);
yes = deck.state == "Closed" && ~isempty(deck.boxIds) && ...
    ~any([L.boxes.palletId] == deck.palletId & [L.boxes.recallState] ~= "None");
end

function yes = listed(ledger,kind,pid,bid)
yes = false;
if ledger.activePalletId ~= pid || ismissing(ledger.activePalletId)
    return
end
if kind == "MakeRoom"
    [~,~,enabled] = rap.recallTasks(ledger);
else
    enabled = rap.recallTasks(ledger);
end
for task = enabled
    if kind == task.kind && (bid == task.boxId || (ismissing(bid) && ismissing(task.boxId)))
        yes = true;
        return
    end
end
end

function checkManual(ledger,p,j,kind)
pid = ledger.pallets(p).palletId;
legal(ledger.pallets(p).needsHuman);
members = [ledger.boxes.palletId] == pid;
held = find(members & [ledger.boxes.state] == "InTransit");
if ~isempty(held)
    legal(kind == "Return" && isequal(j,held));
    return
end
if kind == "Release"
    legal(~any(members & [ledger.boxes.recallState] == "HandedToHuman"));
    return
end
legal(~isempty(j) && members(j));
box = ledger.boxes(j);
if kind == "PlaceBack"
    legal(box.state == "Buffered" && box.recallState == "None");
    return
end
% Inspect this manual pallet without changing the automatic station assignment.
ledger.activePalletId = pid;
[~,clearIds] = rap.recallTasks(ledger);
clear = any(clearIds == box.boxId);
legal((kind == "Buffer" && clear && box.recallState == "None") || ...
      (kind == "Extract" && (clear || box.state == "Buffered") && box.recallState == "HandedToHuman"));
end

function p = parked(L)
p = find([L.pallets.state] == "Open" & ~[L.pallets.needsHuman] & ...
    [L.pallets.palletId] ~= L.activePalletId);
end

function L = assignBuffer(L,source,target)
stored = [L.boxes.palletId] == source & [L.boxes.state] == "Buffered";
for i = reshape(find(stored),1,[])
    L.boxes(i).palletId = target;
end
end

function L = finish(L,p,j,a)
pid = a.palletId;
bid = a.boxId;
switch a.kind
    case {"Buffer","Extract","MakeRoom"}
        L.pallets(p).boxIds(L.pallets(p).boxIds == bid) = [];
        if a.kind == "Buffer" || a.kind == "MakeRoom"
            L = moveBox(L,j,"Buffered");
            L.bufferIds(end+1) = bid;
        else
            L = moveBox(L,j,"InTransit");
            L.bufferIds(L.bufferIds == bid) = [];
        end
        L.boxes(j).positionMm = NaN(1,3);
        L.boxes(j).positionFrame = "Unknown";
        L.boxes(j).rotationDeg = NaN;
        L = totals(L,p);
    case "Return"
        L = moveBox(L,j,"Returned");
        L.boxes(j).palletId = string(missing);
        L = advanceRecall(L,j,"Completed",a.actor);
    case "PlaceBack"
        legal(any(L.boxes(j).allowedRotationsDeg == a.rotationDeg));
        L = moveBox(L,j,"OnPallet");
        L.boxes(j).positionMm = a.xyzMm;
        L.boxes(j).positionFrame = "Pallet";
        L.boxes(j).rotationDeg = a.rotationDeg;
        L.pallets(p).boxIds(end+1) = bid;
        L.bufferIds(L.bufferIds == bid) = [];
        L = totals(L,p);
    case "NewPallet"
        next = L.pallets(p);
        next.palletId = next.orderId+string(sprintf('-P%02d',numel(L.pallets)+1));
        next.boxIds = strings(1,0);
        next.totalWeightKg = 0;
        next.topMm = 0;
        next.needsHuman = false;
        next.state = "Open";
        L.pallets(end+1) = next;
        L = assignBuffer(L,pid,next.palletId);
        if ~any([L.boxes.palletId] == pid & [L.boxes.recallState] ~= "None")
            L = movePallet(L,p,"Closed");
        end
        L.activePalletId = next.palletId;
    case "Close"
        other = parked(L);
        if isscalar(other)
            L = assignBuffer(L,pid,L.pallets(other).palletId);
        end
        L = movePallet(L,p,"Closed");
        L.activePalletId = string(missing);
    case {"Load","Ship"}
        state = "Loaded";
        if a.kind == "Ship"
            state = "Shipped";
        end
        L = movePallet(L,p,state);
        members = [L.boxes.palletId] == pid;
        for i = reshape(find(members),1,[])
            L = moveBox(L,i,state);
        end
    case "Release"
        L.pallets(p).needsHuman = false;
end
end

function L = totals(L,p)
[~,index] = ismember(L.pallets(p).boxIds,[L.boxes.boxId]);
b = L.boxes(index);
L.pallets(p).totalWeightKg = sum([b.weightKg]);
L.pallets(p).topMm = 0;
if ~isempty(b)
    positions = vertcat(b.positionMm);
    L.pallets(p).topMm = max(positions(:,3)+[b.heightMm].');
end
end

function L = moveBox(L,i,state)
legal(any(rap.nextStates(L.boxes(i).state) == state));
L.boxes(i).state = state;
end

function L = movePallet(L,p,state)
legal(any(rap.nextStates(L.pallets(p).state,"pallet",true) == state));
L.pallets(p).state = state;
end

function L = advanceRecall(L,i,state,actor)
legal(any(rap.recallTargets(L.boxes(i).recallState,actor) == state));
L.boxes(i).recallState = state;
end

function L = dispatch(L)
if ismissing(L.activePalletId)
    p = find([L.pallets.state] == "Open" & ~[L.pallets.needsHuman],1);
    if isempty(p)
        [~,idx] = ismember(L.requestIds,[L.boxes.boxId]);
        for j = reshape(idx,1,[])
            if L.boxes(j).recallState == "Requested"
                p = find([L.pallets.palletId] == L.boxes(j).palletId,1);
                L = movePallet(L,p,"Open");
                break
            end
        end
    end
    if isempty(p)
        return
    end
    L.activePalletId = L.pallets(p).palletId;
end
starts = [L.boxes.palletId] == L.activePalletId & [L.boxes.recallState] == "Requested";
for i = reshape(find(starts),1,[])
    L = advanceRecall(L,i,"InProgress","system");
end
end
