function W = openIslands(W)
%OPENISLANDS Check static capacity once, before scheduling any transfers.
map = W.map;
W.map.slotCount = W.slotCount;
W.heavy = false(size(W.ids));
enabled = isfield(map,'heavyZone') && map.heavyZone;
if enabled
    W.big = false(size(W.ids));
    W.heavyOrders = false(size(W.orders));
    W.admitLog = zeros(0,4);
    W.ordinaryS = 0;
    W.armCalls = struct('timeS',{},'palletId',{},'wanted',{},'reply',{},'arm',{},'moves',{});
end
accepted = 0;
for i = 1:numel(W.boxes)
    b = W.boxes(i);
    [reason,big] = rap.inspectBox(map,b);
    if reason~=""
        continue
    end
    accepted = accepted+1;
    if enabled && big
        W.big(i) = true;
        W.heavyOrders(W.owner(i)) = true;
        W.heavy(i) = true;
        continue
    end
    loadCheck = rap.rackLoad(b);
    W.heavy(i) = loadCheck.islandEightOnly;
end
W.slotIsland = [map.slots(1:W.slotCount).block];
W.lightLimit = nnz(W.slotIsland==map.strongIsland)-nnz(W.heavy);
if accepted>W.slotCount || W.lightLimit<0
    error('rap:WarehouseInput','Insufficient slots for accepted boxes or side-lift loads.');
end
W.islands = true;
W.belt = repmat({zeros(1,0)},1,numel(map.queueNames));
W.unloading = zeros(1,numel(map.belts));
W.racking = zeros(1,numel(map.rackIn));
W.retrieving = false(size(W.ids));
W.doorStats = repmat(struct('unloaded',0,'busyS',0),size(W.unloading));
W.rackStats = repmat(struct('shelved',0,'retrieved',0,'passed',0,'busyS',0),size(W.racking));
W.transfers = zeros(0,2);
end
