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
    direct = direct+(j.kind == "Supply" && startsWith(j.fromPlace,"IN-"));
end
for reason = ["invalid" "size" "weight" "armLoad"]
    handoffs.(reason) = nnz([W.boxes.handoff] == reason);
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
end
