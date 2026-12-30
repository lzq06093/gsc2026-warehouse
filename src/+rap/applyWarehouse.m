function W = applyWarehouse(W,e)
%APPLYWAREHOUSE Apply one scheduled event and append one observation.
if ~isempty(rap.validateEvent(e)) || e.timeS < W.timeS || e.timeS ~= fix(e.timeS)
    error('rap:WarehouseInput','Invalid event or clock.');
end
W.timeS = e.timeS;
changing = isfield(W,'edit');
if changing
    W = rap.returnContext(W,true);
end
t = W.map.time;
dual = isfield(W,'twoArms');
islands = isfield(W,'islands');
a = e.payload;
entry = struct('eventId',e.eventId,'timeS',e.timeS,'type',e.type,'kind',"",'robotId',"", ...
    'boxId',"",'palletId',"",'orderId',"",'place',"",'outcome',"done");
if isfield(a,'battery')
    entry.robotId = a.robotId;
    entry.kind = a.kind;
elseif isfield(a,'incident') || (e.type=="TaskCompletion" && a.kind=="Rescue")
    entry.kind = "";
    if e.type=="TaskCompletion"
        entry.kind = "Rescue";
    end
    [W,entry] = rap.faultEvent(W,entry,a);
else
switch e.type
    case {"RobotFailure","RobotRecovery"}
        entry.robotId = a.robotId;
        r = str2double(extractAfter(a.robotId,1));
        W.failed(r) = e.type == "RobotFailure";
        W.resetRoutes = true;
    case "OrderChange"
        [W,entry] = rap.applyChange(W,entry,a.index);
    case "RecallRequest"
        i = find(W.ids==a.boxId,1);
        entry.boxId = a.boxId;
        entry.place = W.boxes(i).place;
        if changing && W.request(i) && W.requests(W.request(i)).stage=="dropped"
            k = W.request(i);
            W.requests(k).stage = "returning";
            W.requests(k).timeS = W.timeS;
            if isfinite(W.requests(k).endedS)
                W.requests(k).endedS = W.timeS;
            end
            W.boxes(i).recallState = W.requests(k).state;
            entry.outcome = "accepted";
        else
            [W,entry.outcome] = receive(W,i);
        end
        if changing && entry.outcome~="duplicate"
            W.edit.public(end+1) = W.request(i);
        end
    case "OrderArrival"
        entry.orderId = a.orderId;
        W.known([W.orders.orderId] == a.orderId) = true;
    case "BoxArrival"
        i = find(W.ids == a.boxId,1);
        entry.boxId = a.boxId;
        entry.orderId = W.orders(W.owner(i)).orderId;
        places = [W.boxes.place];
        port = 1+(nnz(places == "IN-1") > nnz(places == "IN-2"));
        reason = rap.inspectBox(W.map,W.boxes(i));
        W.boxes(i).arrived = true;
        W.boxes(i).handoff = reason;
        if isfield(W,'big') && W.big(i)
            port = W.map.bigDoor;
        end
        if isfield(W,'cart') && (W.cart.eligible(W.owner(i)) || W.cart.selected(W.owner(i)))
            port = W.map.bigDoor;
        end
        if isfield(W,'fault') && reason==""
            special = isfield(W,'big') && W.big(i);
            required = special || (isfield(W,'cart') && W.cart.m==W.owner(i));
            offline = rap.offline(W,["U1" "U2"]);
            if ~required && offline(2) && ~offline(1)
                port = 1;
                if isfield(W,'cart')
                    W.cart.eligible(W.owner(i)) = false;
                end
            elseif offline(1) && ~offline(2)
                port = 2;
            elseif isfield(W.map,'cartGone') && ~special && ~any(offline)
                port = 1+(nnz(places=="IN-1")>nnz(places=="IN-2"));
            end
        end
        if islands && reason~=""
            port = find(W.map.names=="HOLD",1);
        end
        W.boxes(i) = deposit(W.map,W.boxes(i),port);
        entry.place = W.boxes(i).place;
        entry.outcome = "accepted";
        if reason ~= ""
            entry.outcome = reason;
            if isfield(W,'requests') && W.request(i)
                W = rap.flowState(W,i,"HandedToHuman");
            end
        end
    case "TaskCompletion"
        entry.kind = a.kind;
        entry.robotId = a.robotId;
        entry.boxId = a.boxId;
        entry.palletId = a.palletId;
        if a.boxId ~= ""
            i = find(W.ids == a.boxId,1);
        end
        if a.palletId ~= "" && a.kind~="Collect"
            p = find([W.pallets.palletId] == a.palletId,1);
        end
        if dual && startsWith(a.robotId,"A")
            station = str2double(extractAfter(a.robotId,1));
        end
        if a.kind=="ServiceWait"
            error('rap:WarehouseInput','A service overrun must be observed at pickup or drop.');
        end
        if isfield(W,'jitter') && any(a.kind==["Pick" "Drop"])
            [W,wait] = rap.jitterStep(W,i,a.kind);
            if wait
                a.kind = "ServiceWait";
                entry.kind = a.kind;
            end
        end
        switch a.kind
            case "ServiceWait"
                entry.place = W.boxes(i).place;
            case {"Collect","CartGo","CartSwap","CartBack","CartRetry"}
                if changing && a.kind=="Collect" && W.edit.kept(i)
                    W.cart.lift = 0;
                    W.unloading(W.map.bigDoor) = 0;
                    W.edit.aborted = W.edit.aborted+1;
                    entry.palletId = "";
                    entry.kind = "CartStay";
                    entry.place = W.boxes(i).place;
                else
                    [W,entry] = rap.cartComplete(W,entry);
                end
            case {"ManualRack","ManualStore"}
                k = str2double(extractAfter(a.robotId,2));
                W.fault.help(k) = false;
                entry.robotId = extractAfter(a.robotId,1);
                entry.kind = "Retrieve";
                if a.kind=="ManualStore"
                    entry.kind = "Shelve";
                end
                old = W.rackStats(k);
                [W,entry] = rap.islandHandling(W,entry,i);
                W.rackStats(k) = old;
                W.faultLog.handling(end+1) = join([string(W.timeS) entry.robotId a.boxId entry.place],"|");
                entry.outcome = "done";
                entry.kind = a.kind;
                entry.robotId = a.robotId;
            case {"Unload","Shelve","Retrieve"}
                [W,entry] = rap.islandHandling(W,entry,i);
                if isfield(a,'putAway')
                    entry.outcome = "redirected";
                end
            case "Pick"
                j = W.assigned(i);
                job = W.jobs(j);
                W.jobs(j).pickedS = W.timeS;
                if islands
                    q = find(W.map.queueNames==job.fromPlace,1);
                    if ~isempty(q)
                        assert(W.belt{q}(1)==i,'rap:WarehouseInput','Robot belt order.');
                        W.belt{q}(1) = [];
                    end
                end
                if job.kind == "Supply" || job.kind=="Return"
                    if job.kind=="Return"
                        W.feed(W.feed==i) = 0;
                    elseif dual && W.boxes(i).state=="Staged"
                        W.feed(W.map.feeds(W.map.feedNames==job.fromPlace)) = 0;
                    end
                    if ~islands || W.boxes(i).state~="InTransit"
                        W.boxes(i) = advance(W.boxes(i),"InTransit","box");
                    end
                    W.shelf(W.shelf == i) = 0;
                end
                W.boxes(i).place = a.robotId;
                W.boxes(i).positionFrame = "Unknown";
                W.boxes(i).positionMm = NaN(1,3);
                W.boxes(i).robotId = a.robotId;
                entry.place = a.robotId;
                if isfield(W,'traffic')
                    W.pickDue(job.robot) = NaN;
                    due = W.dropDue(job.robot);
                else
                    due = W.timeS+W.map.travel(job.fromCell,job.toCell)*t.cellS+t.dropS;
                end
                if isfinite(due)
                    W = rap.warehouseEvent(W,due,"Drop",a.boxId,"",a.robotId);
                end
            case "Drop"
                j = W.assigned(i);
                job = W.jobs(j);
                W.jobs(j).droppedS = W.timeS;
                W.robotJobs(job.robot) = 0;
                if isfield(W,'fault')
                    W.fault.inService(job.robot) = false;
                end
                if isfield(W,'traffic')
                    W.dropDue(job.robot) = NaN;
                end
                W.robotCells(job.robot,:) = job.toCell;
                W.assigned(i) = 0;
                address = find(W.map.names == job.toPlace,1);
                W.boxes(i) = deposit(W.map,W.boxes(i),address);
                entry.place = job.toPlace;
                if job.kind == "Supply"
                    W.boxes(i) = advance(W.boxes(i),"Staged","box");
                elseif job.kind=="Return"
                    W.boxes(i) = advance(W.boxes(i),"Returned","box");
                    if W.request(i)
                        W = rap.flowState(W,i,"Completed");
                    else
                        assert(isfield(W,'cart') && W.cart.rejectRank(i)>0, ...
                            'rap:WarehouseInput','Missing return authority.');
                    end
                elseif job.kind == "Store"
                    if islands
                        q = find(W.map.queueNames==job.toPlace,1);
                        assert(numel(W.belt{q})<W.map.beltCount,'rap:WarehouseInput','Full intake belt.');
                        W.belt{q}(end+1) = i;
                    else
                        W.boxes(i) = advance(W.boxes(i),"Stored","box");
                    end
                else
                    entry.outcome = W.boxes(i).handoff;
                end
            case "Scan"
                entry.place = W.boxes(i).place;
                if isfield(W,'cart') && a.robotId=="U"+string(W.map.bigDoor)
                    [W,entry.outcome] = intakeScan(W,i);
                else
                    [W,entry.outcome] = scan(W,station,i);
                end
            case "Sort"
                W.feed(W.feed==i) = 0;
                W.arms(station).mode = "Idle";
                W.boxes(i) = advance(W.boxes(i),"InTransit","box");
                W.boxes(i) = advance(W.boxes(i),"Returned","box");
                W = setAside(W,station,i);
                entry.place = W.boxes(i).place;
            case "Place"
                W.feed(W.feed == i) = 0;
                b = advance(W.boxes(i),"OnPallet","box");
                b.place = a.palletId;
                b.palletId = a.palletId;
                b.positionFrame = "Pallet";
                b.positionMm = W.xyz(i,:);
                b.rotationDeg = W.rotation(i);
                W.boxes(i) = b;
                entry.place = a.palletId;
                deck = W.pallets(p);
                deck.boxIds(end+1) = a.boxId;
                deck.totalWeightKg = deck.totalWeightKg+b.weightKg;
                deck.topMm = max(deck.topMm,b.positionMm(3)+b.heightMm);
                W.armBusy = numel(deck.boxIds) == numel(W.sequence{p});
                W.pallets(p) = deck;
                if dual
                    W.arms(station).mode = "Idle";
                    W.armStats(station).placed = W.armStats(station).placed+1;
                    W.armBusy = false;
                    if numel(deck.boxIds)==numel(W.sequence{p})
                        [W,entry.outcome] = rap.flowSeal(W,p,station);
                    end
                elseif isfield(W,'requests')
                    W.placing = 0;
                    if W.armBusy
                        [W,entry.outcome] = rap.flowSeal(W,p);
                    end
                elseif W.armBusy
                    deck = advance(deck,"Closed","pallet");
                    W.lanes(W.lanes == p) = 0;
                    entry.outcome = "closed";
                    W = rap.warehouseEvent(W,W.timeS+t.swapS,"NewPallet");
                    W = rap.warehouseEvent(W,W.timeS+t.conveyS,"Convey","",a.palletId);
                    m = W.owner(i);
                    if W.orders(m).palletIds(end) == a.palletId
                        W.orders(m).closedS = W.timeS;
                    end
                    W.pallets(p) = deck;
                end
            case "Return"
                if isfield(W,'fault')
                    W.fault.start(station) = W.timeS;
                end
                W = extract(W,p,i);
                entry.place = W.boxes(i).place;
            case "Recall"
                [W,entry.outcome] = finishTake(W,p);
            case "Fetch"
                assert(any(rap.nextStates(W.pallets(p).state,"pallet",true)=="Open"), ...
                    'rap:WarehouseInput','Invalid deck for fetch.');
                W.pallets(p).state = "Open";
                W.stand = p;
                W.armBusy = false;
                entry.place = "CELL";
                if dual
                    W.arms(station).mode = "Stand";
                    entry.place = "CELL"+string(station);
                end
            case "NewPallet"
                W.armBusy = false;
                if dual
                    W.arms(station).mode = "Idle";
                end
            case "Convey"
                if isfield(W,'cart') && a.robotId==W.map.express.id
                    assert(all(W.labels(W.sequence{p})==""),'rap:WarehouseInput','Bad label on express deck.');
                    W.cart.awaiting(W.cart.awaiting==a.palletId) = [];
                end
                W.outbound(p) = true;
                entry.place = "OUT";
                if dual && W.reworked(p) && isempty(rap.flowPending(W,p))
                    W = joinTruck(W,p);
                end
            case "TruckReady"
                W = truck(W);
            case "Load"
                task = struct('kind',"Load",'actor',"system",'palletId',a.palletId, ...
                    'boxId',string(missing),'xyzMm',NaN(1,3),'rotationDeg',NaN);
                if W.pallets(p).state ~= "Closed" || isempty(W.pallets(p).boxIds) || ...
                        ~W.outbound(p) || ~rap.safetyGate(W,task).accepted
                    error('rap:LoadRefused','Pallet failed the pre-load check.');
                end
                if isfield(W,'requests')
                    assert(W.loading(p) && isempty(rap.flowPending(W,p)), ...
                        'rap:LoadRefused','Unexpected or recalled deck.');
                    W.loading(p) = false;
                end
                W = moveDeck(W,p,"Loaded");
                W.outbound(p) = false;
                entry.place = "TRUCK";
            case "Depart"
                if isfield(W,'requests')
                    W = depart(W);
                else
                    for m = find([W.orders.state] == "Loading")
                        decks = find([W.pallets.orderId] == W.orders(m).orderId);
                        assert(all([W.pallets(decks).state] == "Loaded"),'rap:LoadRefused','Incomplete load.');
                        for p = decks
                            W = moveDeck(W,p,"Shipped");
                        end
                        W.orders(m).state = "Shipped";
                        W.orders(m).shippedS = W.timeS;
                    end
                    if any(~ismember([W.orders.state],["Empty" "Shipped"]))
                        W = rap.warehouseEvent(W,W.timeS+t.truckS-t.openS,"TruckReady");
                    end
                end
            otherwise
                error('rap:WarehouseInput','Unrecognized completion.');
        end
    otherwise
        error('rap:WarehouseInput','Unrecognized arrival.');
end
end
if changing
    if entry.boxId~="" && W.edit.removed(i) && (any(entry.kind==["Return" "Sort"]) || ...
            (entry.kind=="Drop" && entry.place=="RET"))
        entry.outcome = "dropped";
    end
    W = rap.returnContext(W,false);
end
W.log(end+1) = entry;
W.peakStored = max(W.peakStored,nnz([W.boxes.state] == "Stored"));
W.peakInbound = max(W.peakInbound,nnz(ismember([W.boxes.place],["IN-1" "IN-2"])));
end

function b = deposit(map,b,address)
b.place = map.names(address);
b.positionFrame = "Warehouse";
b.positionMm = map.positions(address,:);
b.robotId = string(missing);
end

function x = advance(x,state,kind)
assert(ismember(state,rap.nextStates(x.state,kind)),'rap:WarehouseInput','Invalid state change.');
x.state = state;
end

function W = moveDeck(W,p,state)
W.pallets(p) = advance(W.pallets(p),state,"pallet");
for i = W.sequence{p}
    W.boxes(i) = advance(W.boxes(i),state,"box");
end
end

function W = truck(W)
t = W.map.time;
n = 0;
for m = W.priority
    if W.orders(m).state ~= "Released" || (isfield(W,'cart') && W.cart.selected(m) && ...
            any(ismember(W.orders(m).palletIds,W.cart.awaiting)))
        continue
    end
    decks = find([W.pallets.orderId] == W.orders(m).orderId);
    if isfield(W,'requests')
        decks = rap.flowRemaining(W,m);
        if isfield(W,'twoArms') && ~isempty(decks)
            pending = arrayfun(@(p) ~isempty(rap.flowPending(W,p)),decks);
            ready = W.outbound(decks) & ~pending;
            excused = W.reworked(decks) | ([W.pallets(decks).state]=="Closed" & pending);
            if ~all(ready | excused)
                continue
            end
            decks = decks(ready);
        end
        if isempty(decks) || ~all(W.outbound(decks)) || any(arrayfun(@(p) ~isempty(rap.flowPending(W,p)),decks))
            continue
        end
        if n==0
            decks = decks(1:min(end,floor(t.openS/t.loadS)));
        end
    end
    if ~all(W.outbound(decks))
        continue
    end
    if n+numel(decks) > floor(t.openS/t.loadS)
        break
    end
    W.orders(m).state = "Loading";
    for p = decks
        if isfield(W,'requests')
            W.loading(p) = true;
        end
        n = n+1;
        W = rap.warehouseEvent(W,W.timeS+n*t.loadS,"Load","",W.pallets(p).palletId);
    end
end
W = rap.warehouseEvent(W,W.timeS+t.openS,"Depart");
end

function [W,outcome] = receive(W,i)
if W.request(i)
    outcome = "duplicate";
    return
end
b = W.boxes(i);
if isfield(W,'twoArms') && any(W.qPlan(i).reason==["unreadable" "mismatch"])
    stage = "problem";
elseif ~b.arrived
    stage = "expected";
elseif b.handoff~=""
    stage = "rejected";
elseif b.place=="HOLD"
    stage = "withHuman";
elseif b.state=="Loaded" || b.state=="Shipped"
    stage = lower(b.state);
elseif b.state=="OnPallet"
    p = find([W.pallets.palletId]==b.palletId,1);
    if W.loading(p)
        stage = "loading";
    elseif W.pallets(p).state=="Closed"
        stage = "closed";
    else
        stage = "stacking";
    end
elseif ~ismissing(b.robotId)
    stage = "storing";
    if W.jobs(W.assigned(i)).kind=="Supply"
        stage = "supplying";
    end
elseif startsWith(b.place,"IN-") || (isfield(W,'islands') && any(b.place==W.map.belts))
    stage = "inbound";
elseif isfield(W,'islands') && any(b.place==W.map.rackIn)
    stage = "storing";
elseif isfield(W,'islands') && any(b.place==W.map.rackOut)
    stage = "supplying";
else
    stage = lower(b.state);
end
W.requests(end+1) = struct('boxId',b.boxId,'timeS',W.timeS,'stage',stage, ...
    'state',"Requested",'endedS',NaN,'deferred',false);
W.request(i) = numel(W.requests);
W.boxes(i).recallState = "Requested";
outcome = "accepted";
if stage=="problem"
    if b.state=="Returned"
        W = rap.flowState(W,i,"Completed");
    else
        W = rap.flowState(W,i,"InProgress");
    end
elseif ismember(stage,["withHuman" "loaded" "shipped" "rejected"])
    W = rap.flowState(W,i,"HandedToHuman");
    outcome = "handedToHuman";
end
end

function W = extract(W,p,i)
deck = W.pallets(p);
deck.boxIds(deck.boxIds==W.ids(i)) = [];
[~,idx] = ismember(deck.boxIds,W.ids);
deck.totalWeightKg = sum([W.boxes(idx).weightKg]);
deck.topMm = max([0 W.xyz(idx,3).'+[W.boxes(idx).heightMm]]);
W.pallets(p) = deck;
b = advance(W.boxes(i),"InTransit","box");
b = advance(b,"Returned","box");
if isfield(W,'twoArms')
    W.boxes(i) = b;
    W = setAside(W,W.take.arm,i);
    return
end
b.palletId = string(missing);
b.rotationDeg = NaN;
W.boxes(i) = deposit(W.map,b,find(W.map.names=="RET",1));
W = rap.flowState(W,i,"Completed");
end

function [W,outcome] = finishTake(W,p)
action = W.take;
W.take = [];
W.armBusy = false;
reply = action.reply;
jArm = 0;
if isfield(W,'twoArms')
    jArm = action.arm;
    W.arms(jArm).mode = "Idle";
end
if ~reply.ok
    W.metrics.failedRuns = W.metrics.failedRuns+1;
    W.pallets(p).needsHuman = true;
    [~,idx] = ismember(W.pallets(p).boxIds,W.ids);
    for i = idx
        W.boxes(i).place = "HOLD";
        if W.request(i) && isnan(W.requests(W.request(i)).endedS)
            W = rap.flowState(W,i,"HandedToHuman");
        end
    end
    if jArm
        W = rap.bookArm(W,jArm,"NewPallet",W.map.time.swapS,0,0,p);
    else
        W.armBusy = true;
        W = rap.warehouseEvent(W,W.timeS+W.map.time.swapS,"NewPallet");
    end
    outcome = "handedToHuman";
    return
end
primary = action.rows{1};
n = size(primary,1);
if action.early
    W = rap.flowRecord(W,p,"early",[primary;action.rest],n);
    outcome = "done";
    if isempty(action.rest)
        [W,outcome] = rap.flowSeal(W,p,jArm);
    end
    return
end
W = rap.flowRecord(W,p,"after",primary,n);
m = find([W.orders.orderId]==W.pallets(p).orderId,1);
for k = 2:numel(action.rows)
    j = numel(W.pallets)+1;
    oid = W.orders(m).orderId;
    pid = oid+string(sprintf('-P%02d',numel(W.orders(m).palletIds)+1));
    W.orders(m).palletIds(end+1) = pid;
    W.pallets(j) = struct('palletId',pid,'orderId',oid,'state',"Closed",'boxIds',strings(1,0), ...
        'totalWeightKg',0,'topMm',0,'needsHuman',false);
    W.outbound(j) = false;
    W.cancelled(j) = false;
    W.loading(j) = false;
    if jArm
        W.reworked(j) = true;
    end
    W = rap.flowRecord(W,j,"extra",action.rows{k},size(action.rows{k},1));
    W.metrics.extraPallets = W.metrics.extraPallets+1;
    W.orders(m).closedS = W.timeS;
    W = rap.warehouseEvent(W,W.timeS+W.map.time.conveyS,"Convey","",pid);
end
if n==0
    W = rap.flowCancel(W,p);
    outcome = "empty";
else
    [W,outcome] = rap.flowSeal(W,p,jArm);
end
end

function [W,why] = intakeScan(W,i)
j = W.map.bigDoor;
assert(W.unloading(j)==i && W.cart.lift==i && W.boxes(i).place==W.map.names(j) && ...
    W.labels(i)~="" && W.cart.scans(i)<W.map.time.scanTries,'rap:WarehouseInput','Invalid intake scan.');
W.unloading(j) = 0;
W.cart.lift = 0;
W.cart.scans(i) = W.cart.scans(i)+1;
if W.request(i)
    why = "recall";
elseif isfield(W,'edit') && W.edit.kept(i)
    why = "kept";
elseif W.cart.scans(i)<W.map.time.scanTries
    why = "again";
else
    why = W.labels(i);
    % Record the exception now. The physical trip uses the same queue as a
    % recall, between the last existing ticket and the next external one.
    q = W.qPlan(i);
    q.boxId = W.ids(i);
    q.reason = why;
    q.timeS = W.timeS;
    W.qPlan(i) = q;
    W.problems(end+1) = q;
    W.returning(i) = true;
    W.cart.rejectRank(i) = numel(W.requests)+numel(W.problems)/(numel(W.ids)+1);
end
end

function [W,why] = scan(W,j,i)
t = W.map.time;
p = W.arms(j).p;
W.armStats(j).scans = W.armStats(j).scans+1;
W.attempts(i) = W.attempts(i)+1;
if W.request(i) && isnan(W.requests(W.request(i)).endedS)
    why = "recall";
    if isfield(W,'edit') && W.edit.removed(i)
        why = "dropped";
    end
    W = rap.flowState(W,i,"InProgress");
elseif W.labels(i)==""
    why = "stack";
    W = rap.bookArm(W,j,"Place",t.placeS,p,i);
    return
elseif W.attempts(i)<t.scanTries
    why = "again";
    W = rap.bookArm(W,j,"Scan",t.scanS,p,i);
    return
else
    why = W.labels(i);
    W.badScans(j) = i;
end
[W,delay] = rap.reserveProblem(W,j,i,why);
W = rap.bookArm(W,j,"Sort",t.placeS+delay,0,i);
end

function W = setAside(W,j,i)
q = W.qPlan(i);
q.timeS = W.timeS;
W.problems(end+1) = q;
W.boxes(i).place = q.palletId;
W.boxes(i).palletId = q.palletId;
W.boxes(i).positionFrame = "Pallet";
W.boxes(i).positionMm = q.xyzMm;
W.boxes(i).rotationDeg = q.rotationDeg;
W.armStats(j).setAside = W.armStats(j).setAside+1;
if W.request(i)
    W = rap.flowState(W,i,"Completed");
end
end

function W = joinTruck(W,p)
t = W.map.time;
m = find([W.orders.orderId]==W.pallets(p).orderId,1);
if isfield(W,'cart') && W.cart.selected(m) && ~W.cart.complete(m)
    return
end
if (W.orders(m).state~="Loading" && numel(rap.flowRemaining(W,m))~=1) || ...
        nnz(W.loading)+nnz([W.pallets.state]=="Loaded")>=floor(t.openS/t.loadS)
    return
end
last = W.timeS;
departure = -Inf;
for e = W.events([W.events.type]=="TaskCompletion")
    if e.payload.kind=="Load"
        last = max(last,e.timeS);
    elseif e.payload.kind=="Depart"
        departure = e.timeS;
    end
end
if last+t.loadS<departure
    W.orders(m).state = "Loading";
    W.loading(p) = true;
    W.metrics.boarded = W.metrics.boarded+1;
    W = rap.warehouseEvent(W,last+t.loadS,"Load","",W.pallets(p).palletId);
end
end

function W = depart(W)
for m = find([W.orders.state]=="Loading")
    group = rap.flowRemaining(W,m);
    loaded = group;
    if ~isempty(group)
        loaded = group([W.pallets(group).state]=="Loaded");
    end
    if ~isempty(loaded)
        for p = loaded
            W = moveDeck(W,p,"Shipped");
        end
        W.departures(m) = W.departures(m)+1;
        W.orders(m).shippedS = W.timeS;
    end
    if ~isempty(rap.flowRemaining(W,m))
        W.orders(m).state = "Released";
    elseif W.departures(m)>0
        W.orders(m).state = "Shipped";
    else
        W.orders(m).state = "Empty";
    end
end
if any(~ismember([W.orders.state],["Empty" "Shipped" "Cancelled"])) || any(isnan([W.requests.endedS]))
    W = rap.warehouseEvent(W,W.timeS+W.map.time.truckS-W.map.time.openS,"TruckReady");
end
end
