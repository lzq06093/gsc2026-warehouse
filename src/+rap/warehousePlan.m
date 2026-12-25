function plan = warehousePlan(order)
%WAREHOUSEPLAN Apply the two frozen five-way comparisons to the accepted boxes.
[~,configs] = rap.frozenSettings();
[baseline,base] = rap.runConfig(order,configs(1));
[~,simple] = select(order,configs([configs.method] == "B1"),baseline,base,base.palletCount+1);
plan = select(order,configs([configs.method] == "M1R"),baseline,base,simple.palletCount);
end

function [plan,result] = select(order,configs,baseline,base,limit)
if numel(configs) ~= 4
    error('rap:ScenarioPlan','Expected four frozen settings per method.');
end
% Both comparisons give B0 first priority in an equal-cost, equal-count tie.
plans = cell(1,5);
plans{1} = baseline;
values = base;
for i = 1:4
    [plans{i+1},values(i+1)] = rap.runConfig(order,configs(i));
end
if any([values.issueCount])
    error('rap:ScenarioPlan','Invalid gate plan.');
end
column = rap.pickPlan([values.palletCount],[values.erc],limit);
plan = plans{column};
result = values(column);
end
