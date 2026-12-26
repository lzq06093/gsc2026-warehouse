function W = priorityFill(W)
%PRIORITYFILL Take the highest-ranked eligible deck on each free lane.
for j = find(W.lanes==0)
    if isempty(W.waiting)
        return
    end
    take = 1;
    if isfield(W,'big') && j~=W.map.bigLane
        [~,owners] = ismember([W.pallets(W.waiting).orderId],[W.orders.orderId]);
        take = find(~W.heavyOrders(owners),1);
    end
    if ~isempty(take)
        p = W.waiting(take);
        W.lanes(j) = p;
        W.waiting(take) = [];
        W.admissions(end+1) = p;
        row = [W.timeS j p numel(W.deckLog)];
        W.priorityTrace.admissions(end+1,:) = row;
        if isfield(W,'big')
            W.admitLog(end+1,:) = row;
        end
    end
end
end
