function W = openIslands(W)
%OPENISLANDS Check static capacity once, before scheduling any transfers.
map = W.map;
W.map.slotCount = W.slotCount;
W.heavy = false(size(W.ids));
accepted = 0;
for i = 1:numel(W.boxes)
    b = W.boxes(i);
    if rap.inspectBox(map,b)~=""
        continue
    end
    accepted = accepted+1;
    m = b.weightKg+1.7;
    z = (b.weightKg*(200+max(b.lengthMm,b.widthMm)/2)+170)/m;
    W.heavy(i) = 0.95*min(20,24-z/50)-m < -1e-6;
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
