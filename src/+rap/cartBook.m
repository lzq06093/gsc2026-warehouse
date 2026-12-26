function W = cartBook(W)
%CARTBOOK Book an outbound or empty return trip. Retry on the next second.
a = W.map.express;
goal = a.dock;
pid = "";
if W.cart.target=="CartGo"
    goal = a.out;
    pid = W.pallets(W.cart.p).palletId;
end
steps = rap.cartRoute(W.map,W.paths,W.timeS,goal);
if isempty(steps)
    W.cart.mode = "pause";
    if isnan(W.cart.since)
        W.cart.since = W.timeS;
    end
    W.cartTrace.retries = W.cartTrace.retries+1;
    W = rap.warehouseEvent(W,W.timeS+1,"CartRetry","","",a.id);
else
    W.cart.mode = W.cart.target;
    W.cart.since = NaN;
    W.cart.escalated = false;
    W.map.express.moves = [a.moves;steps];
    W.cartTrace.moves = W.map.express.moves;
    W = rap.warehouseEvent(W,steps(end,1)+a.moveS,W.cart.mode,"",pid,a.id);
end
end
