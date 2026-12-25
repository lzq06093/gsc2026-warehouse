function [scenario,ledger] = recallScenario(orders,s)
%RECALLSCENARIO Choose a box from the loose M1R layout in gate order.
validateattributes(s,{'double'},{'scalar','integer','>=',1,'<=',20});
[~,configs] = rap.frozenSettings();
tiers = ["lower" "middle" "upper"];
tier = tiers(1+mod(s-1,3));
station = rap.recallStation();
skipped = 0;
for k = 10*s-5:min(10*s-1,numel(orders))
    order = orders(k);
    [baseline,base] = rap.runConfig(order,configs(1));
    if base.issueCount ~= 0
        error('rap:ScenarioPlan','Invalid baseline.');
    end
    [~,simple] = select(order,configs([configs.method] == "B1"),baseline,base,base.palletCount+1);
    [plan,choice] = select(order,configs([configs.method] == "M1R"),baseline,base,simple.palletCount);
    initial = rap.makeLedger(order,plan);
    options = zeros(0,4);
    for p = 1:numel(plan.pallets)
        deck = plan.pallets(p).boxIds;
        [~,index] = ismember(deck,[initial.boxes.boxId]);
        b = initial.boxes(index);
        if any(arrayfun(@(box) rap.loadMargin(station,box.weightKg,box.heightMm) < -1e-6,b))
            skipped = skipped+1;
            continue
        end
        sides = [[b.lengthMm].' [b.widthMm].'];
        turn = [b.rotationDeg] == 90;
        sides(turn,:) = sides(turn,[2 1]);
        xyz = vertcat(b.positionMm);
        blockers = sum(rap.blockers([xyz sides [b.heightMm].']),2);
        match = (tier == "lower" & xyz(:,3) == 0 & blockers > 0) | ...
            (tier == "middle" & xyz(:,3) > 0 & blockers > 0) | ...
            (tier == "upper" & xyz(:,3) > 0 & blockers == 0);
        for j = find(match).'
            options(end+1,:) = [p index(j) numel(deck) blockers(j)];
        end
    end
    if ~isempty(options)
        permutation = rap.seededOrder(size(options,1),20270220+s);
        row = options(permutation(1),:);
        scenario = struct('index',s,'tier',tier,'orderIndex',k,'palletNumber',row(1), ...
            'boxNumber',row(2),'configId',choice.configId,'pallets',choice.palletCount, ...
            'boxesOnPallet',row(3),'blockers',row(4),'skipped',skipped);
        request = struct('eventId',"ev-000001",'timeS',0,'type',"RecallRequest", ...
            'payload',struct('boxId',initial.boxes(row(2)).boxId));
        ledger = rap.applyEvent(initial,request);
        return
    end
end
error('rap:EmptyTier','No eligible box in this gate window.');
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
