function slot = chooseSlot(W,boxIndex)
%CHOOSESLOT Prefer a sibling's block, then protect space for earlier orders.
slot = 0;
map = W.map;
candidate = map.slotOrder;
candidate = candidate(candidate <= W.slotCount & W.shelf(candidate) == 0 & ...
    [map.slots(candidate).clearMm] >= W.boxes(boxIndex).heightMm);
if isempty(candidate)
    return
end
groups = [map.slots.block];
enabled = map.blockOrder(ismember(map.blockOrder,groups(candidate)));
occupied = find(W.shelf > 0);
m = W.owner(boxIndex);
same = occupied(W.owner(W.shelf(occupied)) == m);
preferred = enabled(ismember(enabled,groups(same)));
if ~isempty(preferred)
    target = preferred(1);
else
    fresh = enabled(~ismember(enabled,groups(occupied)));
    if ~isempty(fresh)
        enabled = fresh;
    end
    earlier = W.priority(1:find(W.priority==m,1)-1);
    k = nnz(W.known(earlier) & isnan([W.orders(earlier).releaseS]));
    target = enabled(min(k+1,numel(enabled)));
end
slot = candidate(find(groups(candidate)==target,1));
end
