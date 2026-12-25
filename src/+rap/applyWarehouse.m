function W = applyWarehouse(W,e)
%APPLYWAREHOUSE Apply one scheduled event and append one observation.
if ~isempty(rap.validateEvent(e)) || e.timeS < W.timeS || e.timeS ~= fix(e.timeS)
    error('rap:WarehouseInput','Invalid event or clock.');
end
W.timeS = e.timeS;
t = W.map.time;
a = e.payload;
entry = struct('eventId',e.eventId,'timeS',e.timeS,'type',e.type,'kind',"",'robotId',"", ...
    'boxId',"",'palletId',"",'orderId',"",'place',"",'outcome',"done");
switch e.type
    case {"RobotFailure","RobotRecovery"}
        entry.robotId = a.robotId;
        r = str2double(extractAfter(a.robotId,1));
        W.failed(r) = e.type == "RobotFailure";
        W.resetRoutes = true;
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
        W.boxes(i) = deposit(W.map,W.boxes(i),port);
        entry.place = W.boxes(i).place;
        entry.outcome = "accepted";
        if reason ~= ""
            entry.outcome = reason;
        end
    case "TaskCompletion"
        entry.kind = a.kind;
        entry.robotId = a.robotId;
        entry.boxId = a.boxId;
        entry.palletId = a.palletId;
        if a.boxId ~= ""
            i = find(W.ids == a.boxId,1);
        end
        if a.palletId ~= ""
            p = find([W.pallets.palletId] == a.palletId,1);
        end
        switch a.kind
            case "Pick"
                j = W.assigned(i);
                job = W.jobs(j);
                W.jobs(j).pickedS = W.timeS;
                if job.kind == "Supply"
                    W.boxes(i) = advance(W.boxes(i),"InTransit","box");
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
                elseif job.kind == "Store"
                    W.boxes(i) = advance(W.boxes(i),"Stored","box");
                else
                    entry.outcome = W.boxes(i).handoff;
                end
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
                if W.armBusy
                    deck = advance(deck,"Closed","pallet");
                    W.lanes(W.lanes == p) = 0;
                    entry.outcome = "closed";
                    W = rap.warehouseEvent(W,W.timeS+t.swapS,"NewPallet");
                    W = rap.warehouseEvent(W,W.timeS+t.conveyS,"Convey","",a.palletId);
                    m = W.owner(i);
                    if W.orders(m).palletIds(end) == a.palletId
                        W.orders(m).closedS = W.timeS;
                    end
                end
                W.pallets(p) = deck;
            case "NewPallet"
                W.armBusy = false;
            case "Convey"
                W.outbound(p) = true;
                entry.place = "OUT";
            case "TruckReady"
                W = truck(W);
            case "Load"
                task = struct('kind',"Load",'actor',"system",'palletId',a.palletId, ...
                    'boxId',string(missing),'xyzMm',NaN(1,3),'rotationDeg',NaN);
                if W.pallets(p).state ~= "Closed" || isempty(W.pallets(p).boxIds) || ...
                        ~W.outbound(p) || ~rap.safetyGate(W,task).accepted
                    error('rap:LoadRefused','Pallet failed the pre-load check.');
                end
                W = moveDeck(W,p,"Loaded");
                W.outbound(p) = false;
                entry.place = "TRUCK";
            case "Depart"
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
            otherwise
                error('rap:WarehouseInput','Unrecognized completion.');
        end
    otherwise
        error('rap:WarehouseInput','Unrecognized arrival.');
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
    if W.orders(m).state ~= "Released"
        continue
    end
    decks = find([W.pallets.orderId] == W.orders(m).orderId);
    if ~all(W.outbound(decks))
        continue
    end
    if n+numel(decks) > floor(t.openS/t.loadS)
        break
    end
    W.orders(m).state = "Loading";
    for p = decks
        n = n+1;
        W = rap.warehouseEvent(W,W.timeS+n*t.loadS,"Load","",W.pallets(p).palletId);
    end
end
W = rap.warehouseEvent(W,W.timeS+t.openS,"Depart");
end
