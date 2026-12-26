function [W,outcome] = flowSeal(W,p,j)
%FLOWSEAL Leave a pending deck at the arm, or close it and start exchange.
W.lanes(W.lanes==p) = 0;
W.armBusy = false;
dual = isfield(W,'twoArms');
if dual
    W.arms(j).mode = "Idle";
end
if ~isempty(rap.flowPending(W,p)) && ...
        (~dual || ~any(ismember([W.arms.mode],["Stand" "Fetch" "Recall"])))
    if dual
        W.arms(j) = struct('mode',"Stand",'p',p,'i',0);
        W.reworked(p) = true;
    end
    W.stand = p;
    outcome = "done";
    return
end
deck = W.pallets(p);
assert(any(rap.nextStates(deck.state,"pallet")=="Closed"),'rap:WarehouseInput','Cannot seal this deck.');
W.pallets(p).state = "Closed";
W.orders([W.orders.orderId]==deck.orderId).closedS = W.timeS;
if dual
    W = rap.bookArm(W,j,"NewPallet",W.map.time.swapS,0,0,p);
else
    W.armBusy = true;
    W = rap.warehouseEvent(W,W.timeS+W.map.time.swapS,"NewPallet");
end
W = rap.warehouseEvent(W,W.timeS+W.map.time.conveyS,"Convey","",deck.palletId);
outcome = "closed";
end
