function [row, exact] = compareSmall(order, maxSeconds)
%COMPARESMALL Compare one-pallet plans to the grid lower bound.
% The optional second output exposes the same solve for timing and inspection.
if nargin < 2
    maxSeconds = 30;
end
exact = rap.smallExact(order,maxSeconds);
configs = rap.methodConfigs();
selected = [configs.method] == "B0" | [configs.method] == "M1R";
id = "";
best = NaN;
for config = configs(selected)
    [~,result] = rap.runConfig(order,config);
    if result.palletCount == 1 && result.issueCount == 0 && ...
            (isnan(best) || result.erc < best)
        best = result.erc;
        id = config.configId;
    end
end
gap = best-exact.erc;
if gap < -1e-6
    error('rap:ExactBound','Single-pallet ERC is below the grid lower bound.');
end
row = struct('orderId',order.orderId,'boxCount',numel(order.boxes), ...
    'status',exact.status,'exactErc',exact.erc,'configId',id,'methodErc',best,'gap',gap);
end
