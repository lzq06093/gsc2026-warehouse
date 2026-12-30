function [W,e] = faultEvent(W,e,a)
%FAULTEVENT Act on observed outages, repairs, closures and alarm events.
if any(e.type==["AisleClosure" "AisleReopening"])
    pos = W.map.closures(a.incident).cells;
    cells = unique(W.map.index(sub2ind(size(W.map.index),pos(:,2),pos(:,1))));
    W.map.blocked(cells) = W.map.blocked(cells)+2*(e.type=="AisleClosure")-1;
    W.resetRoutes = true;
    e.place = "Z"+string(a.incident);
    return
end
u = a.robotId;
e.robotId = u;
index = find(W.map.faultUnits==u,1);
if W.fault.retired(index)
    return
end
kind = extractBefore(u,2);
j = str2double(extractAfter(u,1));
if e.type=="RobotFailure"
    if isfinite(W.fault.down(index))
        % Touching intervals each get an alarm. The prior recovery follows
        % failures at this timestamp in the approved queue.
        W.fault.elapsed(index) = W.fault.elapsed(index)+W.timeS-W.fault.down(index);
        W.fault.rescued(index) = false;
        W = clearAlarm(W,u);
        W.fault.down(index) = W.timeS;
        W = rap.warehouseEvent(W,W.timeS+W.map.time.rescueS,"Rescue","","",u);
        return
    end
    [W,item] = interrupt(W,u,kind,j);
    W.fault.down(index) = W.timeS;
    W = rap.warehouseEvent(W,W.timeS+W.map.time.rescueS,"Rescue","","",u);
    if item~=""
        W.faultLog.interrupted(end+1) = struct('timeS',W.timeS,'unit',u,'item',item,'delayS',-1);
    end
elseif e.type=="RobotRecovery"
    if W.fault.down(index)==W.timeS
        return
    end
    W = clearAlarm(W,u);
    W.fault.elapsed(index) = W.fault.elapsed(index)+W.timeS-W.fault.down(index);
    W.fault.down(index) = NaN;
    W.fault.rescued(index) = false;
    switch kind
        case "R"
            W.failed(j) = false;
            W.resetRoutes = true;
        case "A"
            for event = W.fault.pause{j}
                payload = event.payload;
                W = rap.warehouseEvent(W,W.timeS+event.timeS,payload.kind,payload.boxId,payload.palletId,u);
            end
            W.fault.pause{j} = [];
            W.fault.start(j) = W.timeS;
        case "E"
            W.resetRoutes = true;
            if W.cart.mode=="swap"
                W = rap.warehouseEvent(W,W.timeS+W.map.time.swapS,"CartSwap","",W.pallets(W.cart.p).palletId,u);
            end
    end
else
    assert(W.timeS-W.fault.down(index)==W.map.time.rescueS && ~W.fault.rescued(index));
    W.fault.rescued(index) = true;
    if kind=="R" || kind=="E"
        W.fault.retired(index) = true;
        W.faultLog.retiredAt(index) = W.timeS;
        W.fault.elapsed(index) = W.fault.elapsed(index)+W.map.time.rescueS;
        W.fault.down(index) = NaN;
    end
    switch kind
        case "R"
            W.map.withdrawn(j) = true;
            W.resetRoutes = true;
            if W.robotJobs(j)
                [W,b] = revoke(W,j,false);
                W = hold(W,b,u);
            end
            e.outcome = "robot";
        case "E"
            W.map.cartGone = true;
            W = park(W,u);
            W.resetRoutes = true;
            e.outcome = "cart";
        case "U"
            if isfield(W,'cart') && j==W.map.bigDoor && W.cart.m && W.cart.mode=="dock"
                W = park(W,u);
            end
            from = W.map.names(j);
            other = W.map.names(find((1:numel(W.map.belts))~=j,1));
            for i = W.arrivalOrder([W.boxes(W.arrivalOrder).place]==from)
                if isfield(W,'big') && W.big(i)
                    continue
                end
                W.boxes(i).place = other;
                W.boxes(i).positionMm = W.map.positions(W.map.names==other,:);
                W.faultLog.handling(end+1) = join([string(W.timeS) u W.ids(i) other],"|");
            end
            e.outcome = "intake";
        case "K"
            e.outcome = "rack";
        case "A"
            arm = W.arms(j);
            W.fault.pause{j} = [];
            switch arm.mode
                case "Fetch"
                    W.outbound(arm.p) = true;
                case {"Recall","Stand"}
                    W = manualDeck(W,arm.p,u);
                    W.take = [];
                    W.stand = 0;
                case "Sort"
                    W = hold(W,arm.i,u);
            end
            if any(arm.mode==["Recall" "Sort"])
                W.qStock(j).geometry = zeros(0,6);
                W.qStock(j).mass = 0;
                W.qStock(j).number = W.qStock(j).number+1;
            end
            W.arms(j).mode = "Idle";
            W = rap.faultSplit(W,j);
            e.outcome = "outbound";
    end
end
end

function W = clearAlarm(W,u)
skip = arrayfun(@(e) e.type=="TaskCompletion" && e.payload.kind=="Rescue" && e.payload.robotId==u,W.events);
W.events(skip) = [];
end

function [W,item] = interrupt(W,u,code,j)
item = "";
switch code
    case "R"
        W.resetRoutes = true;
        W.failed(j) = true;
        if W.robotJobs(j)
            job = W.jobs(W.robotJobs(j));
            item = job.boxId;
            if isfinite(job.pickedS) || W.pickDue(j)-W.map.time.pickS<=W.timeS || W.fault.inService(j) || ...
                    (isfield(W,'jitter') && W.jitter.padding(j)>0)
                W.fault.inService(j) = true;
            else
                W = revoke(W,j,true);
            end
        end
    case "U"
        i = W.unloading(j);
        if i
            item = W.ids(i);
            if isfield(W,'cart') && W.cart.lift==i
                W = cancelLift(W);
            else
                W = cancel(W,u,"Unload");
                W.unloading(j) = 0;
            end
        end
    case "K"
        i = W.racking(j);
        if i && ~W.fault.help(j)
            item = W.ids(i);
            W = cancel(W,u,["Retrieve" "Shelve"]);
            W.racking(j) = 0;
            W.retrieving(i) = false;
        end
    case "A"
        job = W.arms(j);
        if job.mode=="Idle"
            return
        end
        if job.i
            item = W.ids(job.i);
        elseif job.p
            item = W.pallets(job.p).palletId;
        end
        [W,parts] = cancel(W,u,["Scan" "Place" "Return" "Recall" "Sort" "Fetch" "NewPallet"]);
        if any(job.mode==["Scan" "Place" "NewPallet"])
            % A request accepted during Place protected that commitment.
            % Cancellation leaves the carton at the feed. Let the next
            % ordinary request pass remove it from the unbuilt suffix.
            if job.mode=="Place" && job.i && W.processed(job.i) && ~W.returning(job.i) && ...
                    W.request(job.i) && isnan(W.requests(W.request(job.i)).endedS) && ...
                    W.boxes(job.i).state=="Staged"
                W.processed(job.i) = false;
            end
            W.arms(j).mode = "Idle";
        elseif job.mode~="Stand"
            parts = rap.sortEvents(parts);
            for k = 1:numel(parts)
                parts(k).timeS = parts(k).timeS-W.fault.start(j);
            end
            W.fault.pause{j} = parts;
        end
    case "E"
        if W.cart.p
            item = W.pallets(W.cart.p).palletId;
        elseif W.cart.lift
            item = W.ids(W.cart.lift);
        end
        W = cancelLift(W);
        W = cancel(W,u,["CartGo" "CartBack" "CartSwap" "CartRetry"]);
        steps = W.map.express.moves;
        W.map.express.moves = steps(steps(:,1)+W.map.express.moveS<=W.timeS,:);
        W.cartTrace.moves = W.map.express.moves;
        if any(W.cart.mode==["CartGo" "CartBack" "pause"])
            W.cart.mode = "route";
        end
        W.resetRoutes = true;
end
end

function W = cancelLift(W)
if W.cart.lift
    if W.labels(W.cart.lift)==""
        W = cancel(W,W.map.express.id,"Collect");
    else
        W = cancel(W,"U"+string(W.map.bigDoor),"Scan");
    end
    W.cart.lift = 0;
    W.unloading(W.map.bigDoor) = 0;
end
end

function [W,held] = cancel(W,u,kinds)
skip = arrayfun(@(e) e.type=="TaskCompletion" && e.payload.robotId==u && ismember(e.payload.kind,kinds),W.events);
held = W.events(skip);
W.events(skip) = [];
end

function [W,i] = revoke(W,r,keep)
j = W.robotJobs(r);
job = W.jobs(j);
i = find(W.assigned==j,1);
W = cancel(W,"R"+string(r),["Pick" "Drop"]);
if isfield(W,'power')
    W = rap.batteryCancel(W,j);
end
W.jobs(j) = [];
W.assigned(i) = 0;
W.robotJobs(r) = 0;
W.assigned(W.assigned>j) = W.assigned(W.assigned>j)-1;
W.robotJobs(W.robotJobs>j) = W.robotJobs(W.robotJobs>j)-1;
W.dropDue(r) = NaN;
W.pickDue(r) = NaN;
if keep
    W.faultLog.reassignments(end+1) = join([string(W.timeS) "R"+string(r) job.boxId job.kind job.toPlace],"|");
    if job.kind=="Store"
        W.fault.reserve(i) = true;
    elseif job.kind=="Supply"
        W.fault.claimed(i) = true;
    end
end
end

function W = manualDeck(W,p,u)
W.outbound(p) = false;
W.pallets(p).needsHuman = true;
W.pallets(p).state = "Open";
for i = W.sequence{p}
    if W.boxes(i).place==W.pallets(p).palletId
        W = hold(W,i,u);
    end
end
end

function W = park(W,u)
if W.cart.p
    W = manualDeck(W,W.cart.p,u);
    W.cart.awaiting(W.cart.awaiting==W.pallets(W.cart.p).palletId) = [];
end
m = W.cart.m;
if m && ~W.cart.complete(m)
    W.cart.eligible(m) = false;
    W.cart.selected(m) = false;
    W.orders(m).state = "Expected";
end
W.cart.p = 0;
W.cart.m = 0;
W.cart.stock = zeros(0,6);
W.cart.mode = "dock";
end

function W = hold(W,i,u)
if W.fault.manual(i)
    return
end
W.fault.manual(i) = true;
W.fault.prune(end+1) = i;
W.faultLog.handling(end+1) = join([string(W.timeS) u W.ids(i) "HOLD"],"|");
for q = 1:numel(W.belt)
    W.belt{q}(W.belt{q}==i) = [];
end
W.shelf(W.shelf==i) = 0;
W.feed(W.feed==i) = 0;
b = W.boxes(i);
b.place = "HOLD";
b.robotId = string(missing);
if ismissing(b.palletId)
    b.positionFrame = "Warehouse";
    b.positionMm = W.map.positions(W.map.names=="HOLD",:);
end
W.boxes(i) = b;
if W.request(i) && isnan(W.requests(W.request(i)).endedS)
    W = rap.flowState(W,i,"HandedToHuman");
end
end
