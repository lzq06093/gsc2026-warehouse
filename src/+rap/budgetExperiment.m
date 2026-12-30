function out = budgetExperiment(order,rank,includePools)
%BUDGETEXPERIMENT Evaluate every frozen candidate and full capacity frontier.
if nargin<3
    includePools = false;
end
assert(islogical(includePools) && isscalar(includePools),'rap:PoolOption','Use a scalar logical pool option.');
[~,cfg] = rap.frozenSettings();
params = rap.config();
capacity = prod(params.palletSizeMm)*params.maxHeightMm;
b = order.boxes;
volume = [b.lengthMm].*[b.widthMm].*[b.heightMm];
labels = ["B0" "B1" "B2" "M1" "M1R"];
raw = zeros(0,4);
fills = zeros(0,4);
selection = zeros(0,11);
front = zeros(0,5);
unchanged = cell(1,numel(cfg));
pools = struct('rate',{},'choices',{},'timing',{},'runs',{});
for rate = [1 3 5 10]
    [probs,flags] = rap.assignRecall(numel(b),rate/100,100000+rank);
    assert(isequal(flags(:),[b.isHighRisk].'));
    for j = 1:numel(b)
        order.boxes(j).recallProbability = probs(j);
    end
    count = zeros(1,numel(cfg));
    costs = count;
    for j = 1:numel(cfg)
        if cfg(j).lambdaMm==0 && ~isempty(unchanged{j})
            plan = unchanged{j};
            cost = rap.planErc(order,plan);
        else
            [plan,result] = rap.runConfig(order,cfg(j));
            assert(result.issueCount==0,'rap:PilotPlan','Invalid candidate.');
            cost = result.erc;
            if cfg(j).lambdaMm==0
                unchanged{j} = plan;
            end
        end
        count(j) = numel(plan.pallets);
        costs(j) = cost;
        raw(end+1,:) = [rate j count(j) cost];
        for k = 1:count(j)
            [found,at] = ismember(plan.pallets(k).boxIds,[b.boxId]);
            assert(all(found));
            fills(end+1,:) = [rate j k sum(volume(at))/capacity];
        end
    end
    if includePools
        record = rap.poolChoices(count,costs,numel(b));
        [timing,runs] = measure(order,cfg,mod(rank+numel(pools)+1,2));
        pools(end+1) = struct('rate',rate,'choices',record,'timing',timing,'runs',runs);
    end
    caps = [count(1) count(1)+1 count(1)-1 numel(b)];
    for k = 1:numel(caps)
        simple = rap.pickPlan(count(1:5),costs(1:5),caps(k));
        for family = 1:5
            columns = find([cfg.method]==labels(family) | [cfg.method]=="B0");
            limit = caps(k);
            if family>=4 && k<4
                limit = count(simple);
            end
            [pos,miss] = rap.pickPlan(count(columns),costs(columns),limit);
            which = columns(pos);
            selection(end+1,:) = [rate k family which count(which) costs(which) ...
                which==1 && family>1 caps(k) limit count(which)>caps(k) miss];
        end
    end
    for family = 1:5
        columns = find([cfg.method]==labels(family) | [cfg.method]=="B0");
        for number = reshape(unique(count(columns)),1,[])
            at = columns(count(columns)==number);
            best = min(costs(at));
            position = at(find(costs(at)-best<=1e-12,1));
            front(end+1,:) = [rate family number best position];
        end
    end
end
density = sum(volume)/(capacity*raw(1,3));
out = struct('density',density,'stratum',rap.pilotStratum(density),'raw',raw,'fill',fills, ...
    'selection',selection,'front',front);
if includePools
    out.pools = pools;
end
end

function [timing,runs] = measure(order,cfg,reverse)
% A fresh evaluation of each group. Neither shares cached plans or earlier rates.
groups = {[1 14:17],[1:5 14:17]};
sequence = [1 2];
if reverse
    sequence = [2 1];
end
timing = zeros(2,4);
runs = zeros(14,4);
offset = 0;
for turn = 1:2
    group = sequence(turn);
    ids = groups{group};
    start = tic;
    for j = ids
        [~,r] = rap.runConfig(order,cfg(j));
        assert(r.issueCount==0,'rap:PilotPlan','Invalid timed candidate.');
        offset = offset+1;
        runs(offset,:) = [4+group j r.palletCount r.erc];
    end
    timing(turn,:) = [turn 4+group numel(ids) toc(start)];
end
end
