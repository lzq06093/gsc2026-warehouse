function info = supplyFair(W)
%SUPPLYFAIR Reconcile order-independent placements and ERC in canonical ID order.
[pid,order] = sort(string({W.pallets.palletId}));
poses = strings(1,0);
cost = zeros(size(pid));
for k = 1:numel(order)
    p = order(k);
    members = sort(W.pallets(p).boxIds);
    [ok,idx] = ismember(members,W.ids);
    assert(all(ok) && numel(unique(idx))==numel(idx));
    if isempty(idx)
        continue
    end
    rows = [idx(:) W.xyz(idx,:) reshape(W.rotation(idx),[],1)];
    shape = rap.supplyShapes(rows,W.boxes);
    cost(k) = rap.erc(rap.blockers(shape),[W.boxes(idx).recallProbability].');
    for j = 1:numel(idx)
        poses(end+1) = join([pid(k) members(j) string(rows(j,2:end))],",");
    end
end
info = struct('pallets',numel(pid),'poses',poses,'erc',sum(cost));
end
