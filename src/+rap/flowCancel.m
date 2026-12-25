function W = flowCancel(W,p)
%FLOWCANCEL Retire a pallet without reusing its number.
W.lanes(W.lanes==p) = 0;
W.waiting(W.waiting==p) = [];
W.cancelled(p) = true;
W.metrics.cancelledPallets = W.metrics.cancelledPallets+1;
W = rap.flowRecord(W,p,"cancelled",zeros(0,5),0);
end
