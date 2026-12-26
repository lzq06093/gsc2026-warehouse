function W = cartReset(W,forced)
%CARTRESET Retain a move in progress and drop unstarted suffixes on disruption.
a = W.map.express;
if any(W.cart.mode==["CartGo" "CartBack"]) && a.moves(end,1)>=W.timeS
    pending = false(size(W.events));
    for j = find(string({W.events.type})=="TaskCompletion")
        pending(j) = W.events(j).payload.kind==W.cart.mode;
    end
    assert(nnz(pending)==1);
    W.events(pending) = [];
    W.map.express.moves = a.moves(a.moves(:,1)<W.timeS,:);
    W.cartTrace.moves = W.map.express.moves;
    W.cart.mode = "route";
    if ~isempty(W.cartTrace.moves) && W.cartTrace.moves(end,1)+a.moveS>W.timeS
        W.cart.mode = "pause";
        W = rap.warehouseEvent(W,W.timeS+1,"CartRetry","","",a.id);
    end
end
if forced
    W.cart.escalated = true;
    W.cartTrace.forced(end+1) = W.timeS;
    W = rap.cartBook(W);
end
end
