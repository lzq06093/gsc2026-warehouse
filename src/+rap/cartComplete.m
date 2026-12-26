function [W,e] = cartComplete(W,e)
%CARTCOMPLETE Finish a vehicle operation before this timestamp's new decisions.
a = W.map.express;
assert(e.robotId==a.id);
switch e.kind
    case "Collect"
        b = W.cart.lift;
        j = W.map.bigDoor;
        assert(e.boxId==W.ids(b) && W.unloading(j)==b && W.boxes(b).place==W.map.names(j));
        W.unloading(j) = 0;
        W.cart.lift = 0;
        W.cart.collected(b) = true;
        m = W.cart.m;
        p = W.cart.p;
        if ~p
            p = numel(W.pallets)+1;
            W.cart.p = p;
            W.cart.awaiting(end+1) = e.palletId;
            W.orders(m).palletIds(end+1) = e.palletId;
            W.pallets(p) = struct('palletId',e.palletId,'orderId',W.orders(m).orderId, ...
                'state',"Open",'boxIds',strings(1,0),'totalWeightKg',0,'topMm',0,'needsHuman',false);
            W.outbound(p) = false;
            W.loading(p) = false;
            W.cancelled(p) = false;
            W.reworked(p) = false;
            W.sequence{p} = zeros(1,0);
        end
        assert(W.pallets(p).palletId==e.palletId && W.owner(b)==m);
        for state = ["InTransit" "Staged" "OnPallet"]
            assert(any(rap.nextStates(W.boxes(b).state)==state));
            W.boxes(b).state = state;
        end
        W.boxes(b).positionFrame = "Pallet";
        row = W.cart.next;
        W.cart.stock(end+1,:) = row(1:6);
        W = rap.flowRecord(W,p,"collect",[rap.flowDeck(W,p);b row([1:3 7])],size(W.cart.stock,1));
        e.place = e.palletId;
    case "CartGo"
        W.cart.mode = "swap";
        e.place = "E-OUT";
        W = rap.warehouseEvent(W,W.timeS+W.map.time.swapS,"CartSwap","",e.palletId,a.id);
    case "CartSwap"
        W = rap.warehouseEvent(W,W.timeS+W.map.time.conveyS,"Convey","",e.palletId,a.id);
        W.cart.p = 0;
        W.cart.stock = zeros(0,6);
        W.cart.mode = "route";
        W.cart.target = "CartBack";
        e.place = "E-OUT";
    case "CartBack"
        W.cart.mode = "dock";
        if W.cart.complete(W.cart.m)
            W.cart.m = 0;
        end
        e.place = "E-DOCK";
    case "CartRetry"
        W.cart.mode = "route";
end
end
