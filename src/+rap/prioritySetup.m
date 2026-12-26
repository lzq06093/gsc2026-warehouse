function W = prioritySetup(W,inbound,options)
%PRIORITYSETUP Activate ranking only for a nontrivial service mix.
if ~isfield(options,'priority')
    return
end
enabled = options.priority;
if ~islogical(enabled) || ~isscalar(enabled) || (enabled && W.map.layout~="islands")
    error('rap:WarehouseInput','Expected a logical island priority switch.');
end
if ~enabled || ~isfield(inbound,'class')
    return
end
names = ["urgent" "timed" "official" "normal"];
levels = zeros(size(inbound));
for k = 1:numel(inbound)
    label = inbound(k).class;
    if ~isstring(label) || ~isscalar(label) || ismissing(label) || ~ismember(label,names)
        error('rap:WarehouseInput','Invalid service class.');
    end
    levels(k) = find(label==names);
end
if all(levels==4)
    return
end
W.map.priority = true;
W.levels = levels;
[~,W.lexical] = sort([W.orders.orderId]);
W.promotions = struct('timeS',{},'orderId',{},'estimatedS',{},'latestS',{});
W.lastPriorityS = -Inf;
W.priorityTrace = struct('classes',[inbound.class],'admissions',zeros(0,4), ...
    'history',zeros(0,1+numel(levels)+W.map.armCount+5),'feed',zeros(0,numel(W.feed)));
W.priorityTrace.active = cell(1,0);
W.priorityTrace.transfers = cell(1,0);
W = rap.priorityOrder(W);
end
