function W = faultPrune(W)
%FAULTPRUNE Remove manual goods while preserving already placed boxes.
for i = W.fault.prune
    for p = rap.flowRemaining(W,W.owner(i))
        if any(W.sequence{p}==i)
            W = rap.removePlanned(W,p,i);
            break
        end
    end
    W.returning(i) = false;
end
W.fault.prune = zeros(1,0);
end
