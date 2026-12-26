function W = priorityOrder(W)
%PRIORITYORDER Stable sorting keeps split decks first within their order.
rank(W.lexical) = 1:numel(W.orders);
[~,p] = sortrows([W.levels(:) [W.orders.dueS].' rank.']);
W.priority = p.';
if ~isempty(W.waiting)
    [~,q] = ismember([W.pallets(W.waiting).orderId],[W.orders(W.priority).orderId]);
    [~,ix] = sort(q);
    W.waiting = W.waiting(ix);
end
end
