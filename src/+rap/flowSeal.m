function [W,outcome] = flowSeal(W,p)
%FLOWSEAL Leave a pending deck at the arm, or close it and start exchange.
W.lanes(W.lanes==p) = 0;
W.armBusy = false;
if ~isempty(rap.flowPending(W,p))
    W.stand = p;
    outcome = "done";
    return
end
deck = W.pallets(p);
assert(any(rap.nextStates(deck.state,"pallet")=="Closed"),'rap:WarehouseInput','Cannot seal this deck.');
W.pallets(p).state = "Closed";
W.orders([W.orders.orderId]==deck.orderId).closedS = W.timeS;
W.armBusy = true;
W = rap.warehouseEvent(W,W.timeS+W.map.time.swapS,"NewPallet");
W = rap.warehouseEvent(W,W.timeS+W.map.time.conveyS,"Convey","",deck.palletId);
outcome = "closed";
end
