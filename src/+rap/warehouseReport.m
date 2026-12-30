function r = warehouseReport(W)
%WAREHOUSEREPORT Return completion times and resource use without input geometry.
for m = 1:numel(W.orders)
    a = W.orders(m);
    idx = W.members{m};
    late = NaN;
    if ~isnan(a.shippedS)
        late = max(0,a.shippedS-a.dueS);
    end
    orders(m) = struct('orderId',a.orderId,'boxes',numel(idx), ...
        'held',nnz([W.boxes(idx).handoff] ~= ""),'pallets',numel(a.palletIds), ...
        'releaseS',a.releaseS,'closedS',a.closedS,'shippedS',a.shippedS,'dueS',a.dueS,'lateS',late);
end
busy = zeros(size(W.robotJobs));
direct = 0;
for j = W.jobs
    busy(j.robot) = busy(j.robot)+j.droppedS-j.assignedS;
    if isfield(W,'islands')
        direct = direct+(j.kind=="Supply" && any(j.fromPlace==W.map.belts));
    else
        direct = direct+(j.kind == "Supply" && startsWith(j.fromPlace,"IN-"));
    end
end
for reason = ["invalid" "size" "weight" "armLoad"]
    handoffs.(reason) = nnz([W.boxes.handoff] == reason);
end
if isfield(W,'big')
    handoffs.bigArm = nnz([W.boxes.handoff]=="bigArm");
end
r = struct('orders',orders,'endS',W.timeS,'events',numel(W.log),'jobs',numel(W.jobs), ...
    'busyS',busy,'peakStored',W.peakStored,'peakInbound',W.peakInbound, ...
    'directSupply',direct,'handoffs',handoffs);
if isfield(W,'traffic')
    tracks = rap.robotTracks(W);
    extra = 0;
    for j = W.jobs
        origin = tracks{j.robot}(j.assignedS+1,:);
        travel = W.map.travel(origin,j.fromCell)+W.map.travel(j.fromCell,j.toCell);
        extra = extra+j.droppedS-j.assignedS-travel-W.map.time.pickS-W.map.time.dropS;
    end
    r.extraS = extra;
    r.reroutes = W.reroutes;
    r.moves = cellfun(@(p) nnz(any(diff(p,1,1)~=0,2)),tracks);
end
if isfield(W,'requests')
    for m = 1:numel(W.orders)
        b = W.boxes(W.members{m});
        orders(m).state = W.orders(m).state;
        orders(m).returned = nnz([b.state]=="Returned");
        orders(m).withHuman = nnz([b.state]=="OnPallet" & [b.place]=="HOLD");
        orders(m).shipped = nnz([b.state]=="Shipped");
        orders(m).pallets = 0;
        if ~isempty(W.pallets)
            orders(m).pallets = nnz([W.pallets.orderId]==W.orders(m).orderId & ~W.cancelled);
        end
        orders(m).departures = W.departures(m);
    end
    r.orders = orders;
    counts = W.metrics;
    counts.accepted = numel(W.requests);
    counts.completed = nnz(arrayfun(@(q) q.state=="Completed",W.requests));
    counts.handedToHuman = nnz(arrayfun(@(q) q.state=="HandedToHuman",W.requests));
    r.recalls = counts;
    if isfield(W,'twoArms')
        reasons = string({W.problems.reason});
        for key = ["recall" "unreadable" "mismatch"]
            r.problems.(key) = nnz(reasons==key);
        end
        physical = string({W.problems.palletId});
        r.problems.pallets = numel(unique(physical(physical~="")));
        r.arms = W.armStats;
        if isfield(W,'islands')
            r.doorArms = W.doorStats;
            r.rackArms = W.rackStats;
            if isfield(W,'big')
                admissions = strings(1,size(W.admitLog,1));
                for k = 1:numel(admissions)
                    row = W.admitLog(k,:);
                    admissions(k) = join([string(row(1:2)) W.pallets(row(3)).palletId],"|");
                end
                r.heavyZone = struct('admissions',admissions,'ordinaryS',W.ordinaryS, ...
                    'boxes',sort(W.ids(W.big)),'heavyOrders',W.heavyOrders);
            end
        end
        labels = string({W.problems(reasons~="recall").boxId});
        for m = 1:numel(W.orders)
            count = nnz(ismember(W.ids(W.members{m}),labels));
            r.orders(m).problems = count;
            r.orders(m).returned = r.orders(m).returned-count;
        end
    end
end
if isfield(W,'power')
    r.battery = rap.batteryReport(W);
end
if isfield(W,'fault')
    r.faults = rap.faultReport(W);
    for k = 1:numel(W.orders)
        g = W.members{k};
        r.orders(k).withHuman = nnz([W.boxes(g).place]=="HOLD" & [W.boxes(g).handoff]=="");
    end
end
if isfield(W,'edit')
    r.changes = rap.changeReport(W);
    r.problems.dropped = nnz(reasons=="dropped");
    for k = 1:numel(W.orders)
        g = W.members{k};
        r.orders(k).problems = nnz(ismember(W.ids(g),string({W.problems(ismember(reasons,["unreadable" "mismatch"])).boxId})));
        r.orders(k).returned = nnz([W.boxes(g).state]=="Returned" & ~W.edit.removed(g))-r.orders(k).problems;
    end
end
if isfield(W,'levels')
    records = strings(1,numel(W.promotions));
    for k = 1:numel(records)
        e = W.promotions(k);
        records(k) = join([string(e.timeS) e.orderId string([e.estimatedS e.latestS])],"|");
    end
    a = W.priorityTrace.admissions;
    admissions = strings(1,size(a,1));
    for k = 1:numel(admissions)
        admissions(k) = join([string(a(k,1:2)) W.pallets(a(k,3)).palletId],"|");
    end
    r.priority = struct('promotions',records,'admissions',admissions,'levels',W.levels);
end
if isfield(W,'cart') && (~isempty(W.cartTrace.claims) || W.map.time.scanS>0)
    r.expressCart = rap.cartReport(W);
end
if isfield(W,'oversize')
    side = W.oversize;
    r.sentAsItem = side.sentAsItem;
    transferred = ismember(W.ids,r.sentAsItem);
    for k = find(transferred)
        reason = W.boxes(k).handoff;
        r.handoffs.(reason) = r.handoffs.(reason)-1;
        m = W.owner(k);
        r.orders(m).held = r.orders(m).held-1;
    end
    for m = 1:numel(r.orders)
        r.orders(m).sentAsItem = nnz(transferred & W.owner==m);
    end
    if isfield(r,'recalls')
        requests = W.requests(~ismember(string({W.requests.boxId}),r.sentAsItem));
        r.recalls.accepted = numel(requests);
        r.recalls.completed = nnz(string({requests.state})=="Completed");
        r.recalls.handedToHuman = nnz(string({requests.state})=="HandedToHuman");
    end
    r.oversize = struct('items',numel(side.items),'transferred',nnz(transferred), ...
        'sent',nnz(side.summary(:,1)==side.map.sent),'returned',nnz(side.summary(:,1)==side.map.ret), ...
        'rejected',nnz(side.summary(:,1)==side.map.human),'manual',nnz(side.summary(:,6)), ...
        'busyS',side.busyS,'endS',side.endS);
end
end
