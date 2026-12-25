function idx = flowPending(W,p)
%FLOWPENDING Requests on this pallet, in arrival order.
idx = find(isnan([W.requests.endedS]));
if ~isempty(idx)
    idx = idx(ismember([W.requests(idx).boxId],W.pallets(p).boxIds));
end
end
