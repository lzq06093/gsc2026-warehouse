function W = bookArm(W,j,kind,delay,p,i,swapDeck)
%BOOKARM Reserve a station through completion, including any exchange delay.
if isfield(W,'fault')
    W.fault.start(j) = W.timeS;
end
W.arms(j) = struct('mode',kind,'p',p,'i',i);
W.armStats(j).busyS = W.armStats(j).busyS+delay;
if isfield(W,'big') && j==W.map.bigLane
    if i
        m = W.owner(i);
    else
        id = p;
        if ~id
            id = swapDeck;
        end
        m = find([W.orders.orderId]==W.pallets(id).orderId,1);
    end
    if ~W.heavyOrders(m)
        W.ordinaryS = W.ordinaryS+delay;
    end
end
pid = "";
bid = "";
if p
    pid = W.pallets(p).palletId;
end
if i
    bid = W.ids(i);
end
W = rap.warehouseEvent(W,W.timeS+delay,kind,bid,pid,"A"+string(j));
end
