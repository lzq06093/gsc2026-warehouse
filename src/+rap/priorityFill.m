function W = priorityFill(W)
%PRIORITYFILL Take the highest-ranked eligible deck on each free lane.
if isfield(W,'fault') && ~isempty(W.fault.front)
    first = W.fault.front(ismember(W.fault.front,W.waiting));
    W.waiting = [first W.waiting(~ismember(W.waiting,first))];
end
for j = find(W.lanes==0)
    if isfield(W,'fault') && rap.offline(W,"A"+string(j))
        continue
    end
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
        if isfield(W,'big') || isfield(W,'fault')
            W.admitLog(end+1,:) = row;
        end
    end
end
end
