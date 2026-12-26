function W = removePlanned(W,p,i)
%REMOVEPLANNED Keep physical and in-flight poses, then split overflow in order.
rows = rap.flowDeck(W,p);
n = numel(W.pallets(p).boxIds);
fixed = n;
j = find(W.lanes==p,1);
if ~isempty(j)
    a = W.arms(j);
    if a.p==p && (a.mode=="Place" || a.mode=="Scan") && a.i~=i && rows(n+1,1)==a.i
        fixed = fixed+1;
    end
end
prefix = rows(1:fixed,:);
rest = rows(fixed+1:end,:);
rest(rest(:,1)==i,:) = [];
[suffix,more] = rap.splitPallet(W.boxes,prefix,rest);
W.returning(i) = true;
W = rap.flowRecord(W,p,"removed",[prefix;suffix],n);
m = W.owner(i);
oid = W.orders(m).orderId;
fresh = numel(W.pallets)+(1:numel(more));
for k = 1:numel(more)
    u = fresh(k);
    pid = oid+string(sprintf('-P%02d',numel(W.orders(m).palletIds)+1));
    W.orders(m).palletIds(end+1) = pid;
    W.pallets(u) = struct('palletId',pid,'orderId',oid,'state',"Open",'boxIds',strings(1,0), ...
        'totalWeightKg',0,'topMm',0,'needsHuman',false);
    W.outbound(u) = false;
    W.cancelled(u) = false;
    W.loading(u) = false;
    W.reworked(u) = false;
    W = rap.flowRecord(W,u,"split",more{k},0);
end
W.waiting = [fresh W.waiting];
W.metrics.splitPallets = W.metrics.splitPallets+numel(more);
if isempty(W.sequence{p})
    W = rap.flowCancel(W,p);
end
end
