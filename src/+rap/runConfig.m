function [plan, result] = runConfig(order, config)
%RUNCONFIG Apply one setting to a single order and retain the audit verdict.
fields = {'configId','method','theta','lambdaMm','muMm'};
if ~isstruct(config) || ~isscalar(config) || ~all(isfield(config,fields)) || ...
        ~validLabel(config.configId) || ~validLabel(config.method) || ...
        ~validValue(config.theta) || config.theta > 1 || ...
        ~validValue(config.lambdaMm) || ~validValue(config.muMm)
    error('rap:MethodConfig','Expected two string labels, a share in [0,1] and nonnegative weights.');
end
sequence = rap.boxOrder(order,config.theta);
plan = rap.packOrder(order,sequence,[config.lambdaMm config.muMm]);
issues = rap.checkPlan(order,plan);
cost = NaN;
if isempty(issues)
    cost = rap.planErc(order,plan);
end
result = struct('orderId',order.orderId,'configId',config.configId, ...
    'boxCount',numel(order.boxes),'palletCount',numel(plan.pallets), ...
    'erc',cost,'issueCount',numel(issues));
end

function ok = validLabel(x)
ok = isstring(x) && isscalar(x) && ~ismissing(x) && strlength(strip(x)) > 0;
end

function ok = validValue(x)
ok = isa(x,'double') && isscalar(x) && isreal(x) && isfinite(x) && x >= 0;
end
