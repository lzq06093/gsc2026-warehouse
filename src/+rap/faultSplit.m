function W = faultSplit(W,j)
%FAULTSPLIT Preserve the exact built prefix. Queue only the unfinished suffix.
p = W.lanes(j);
if ~p
    return
end
W.lanes(j) = 0;
W.admissions(W.admissions==p) = [];
d = W.pallets(p);
n = numel(d.boxIds);
if ~n
    W.waiting = [p W.waiting];
    W.fault.front = unique([p W.fault.front],'stable');
    return
end
rows = rap.flowDeck(W,p);
W = rap.flowRecord(W,p,"faultSeal",rows(1:n,:),n);
W.pallets(p).state = "Closed";
m = find([W.orders.orderId]==d.orderId,1);
W.orders(m).closedS = W.timeS;
W = rap.warehouseEvent(W,W.timeS+W.map.time.conveyS,"Convey","",d.palletId);
if size(rows,1)==n
    return
end
[first,rest] = rap.splitPallet(W.boxes,zeros(0,5),rows(n+1:end,:));
groups = [{first} rest];
fresh = numel(W.pallets)+(1:numel(groups));
for k = 1:numel(groups)
    q = fresh(k);
    id = d.orderId+compose("-P%02d",numel(W.orders(m).palletIds)+1);
    W.orders(m).palletIds(end+1) = id;
    W.pallets(q) = struct('palletId',id,'orderId',d.orderId,'state',"Open", ...
        'boxIds',strings(1,0),'totalWeightKg',0,'topMm',0,'needsHuman',false);
    W.outbound(q) = false;
    W.loading(q) = false;
    W.cancelled(q) = false;
    W.reworked(q) = false;
    W = rap.flowRecord(W,q,"split",groups{k},0);
end
W.metrics.splitPallets = W.metrics.splitPallets+numel(fresh);
W.waiting = [fresh W.waiting];
W.fault.front = [fresh W.fault.front];
end
