function plan = flowPilotPlan(order)
%FLOWPILOTPLAN Cache only packing-equivalent inputs to the frozen planner.
% Warehouse custody, previous travel and queue positions cannot affect packing.
persistent keys answers
if isempty(keys)
    keys = cell(1,0);
    answers = cell(1,0);
end
b = order.boxes;
key = {order.orderId,[b.boxId],[b.lengthMm],[b.widthMm],[b.heightMm], ...
    [b.isHighRisk],[b.weightKg],[b.recallProbability],{b.allowedRotationsDeg}};
found = find(cellfun(@(q)isequal(q,key),keys),1,'last');
if ~isempty(found)
    plan = answers{found};
    return
end
plan = rap.warehousePlan(order);
if numel(keys)>=64
    keys(1) = [];
    answers(1) = [];
end
keys{end+1} = key;
answers{end+1} = plan;
end
