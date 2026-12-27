function W = openSupply(W,in,o)
%OPENSUPPLY The fixed policy has no extra mutable state.
if ~isfield(o,'supply')
    return
end
method = o.supply;
if ~isstring(method) || ~isscalar(method) || ~ismember(method,["fixed" "oneway" "twoway"]) || ...
        (method~="fixed" && ~isfield(W,'islands'))
    error('rap:WarehouseInput','Unsupported supply policy.');
end
if method=="fixed"
    return
end
W.map.supply = method;
W.supply = struct('last',zeros(W.map.armCount,3),'arrivals',[in.arrivalS], ...
    'begin',W.timeS,'epochs',zeros(0,2+2*W.map.armCount));
W.bargains = struct('timeS',{},'lane',{},'palletId',{},'window',{},'rounds',{}, ...
    'asked',{},'originalJ',{},'chosenJ',{},'chosen',{},'offers',{},'seconds',{});
W.supplyTrace = cell(1,0);
end
