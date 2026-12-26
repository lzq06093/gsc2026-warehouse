function W = bookArm(W,j,kind,delay,p,i)
%BOOKARM Reserve a station through completion, including any exchange delay.
W.arms(j) = struct('mode',kind,'p',p,'i',i);
W.armStats(j).busyS = W.armStats(j).busyS+delay;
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
