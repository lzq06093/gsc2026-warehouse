function result = packSearch(order,rank,extra,method,steps)
%PACKSEARCH Compare a single permutation walk with its frozen fallback menu.
%   Inputs - One risk-labelled order, rank, extra pallets (0 or 1), method and trial count.
%   Outputs - Candidate, trace and selected full plan at trial 30 and at the end.
%   Units - Millimetres, pallet counts, expected moves and cumulative wall seconds.
%   Errors - rap:SearchInput, rap:SearchMenu or rap:SearchPlan.
clock = tic;
if nargin<5
    steps = 100;
end
aware = isequal(method,"M1RS");
assert((aware || isequal(method,"B1B2S")) && ...
    isnumeric(rank) && isscalar(rank) && isreal(rank) && rank==fix(rank) && rank>=1 && rank<=1000000 && ...
    (isequal(extra,0) || isequal(extra,1)) && ...
    isnumeric(steps) && isscalar(steps) && isreal(steps) && steps==fix(steps) && steps>=1 && steps<=100, ...
    'rap:SearchInput','Expected a rank, a zero or one increment, a search method and 1 to 100 trials.');
[~,settings] = rap.frozenSettings();
starts = 1:5;
menu = 1:9;
if aware
    starts = [starts 14:17];
    menu = [menu 14:17];
end
% Compute this method's full menu afresh, including fallback and B1. No shared timer.
plans = cell(1,17);
count = zeros(1,17);
cost = count;
for col = menu
    [plans{col},obs] = rap.runConfig(order,settings(col));
    assert(obs.issueCount==0,'rap:SearchPlan','Invalid menu placement.');
    count(col) = obs.palletCount;
    cost(col) = obs.erc;
end
requested = count(1)+double(extra);
simple = rap.pickPlan(count(1:5),cost(1:5),requested);
bound = count(simple);
initial = starts(rap.pickPlan(count(starts),cost(starts),bound));
reserve = menu(rap.pickPlan(count(menu),cost(menu),bound));
assert(count(initial)<=bound && count(reserve)<=bound && bound<=requested, ...
    'rap:SearchMenu','Expected feasible start and fallback under the B1 count.');
current = frozen(order,settings(initial),plans{initial},cost(initial),initial);
fallback = frozen(order,settings(reserve),plans{reserve},cost(reserve),reserve);
best = current;
high = [order.boxes.isHighRisk];
steps = double(steps);
draws = reshape(rap.seededUniform(5*steps,2027690000+double(rank)),5,[]).';
trace = zeros(steps,4+numel(high));
accepted = 0;
over = 0;
answers = struct('trials',{},'accepted',{},'overLimit',{},'searchBest',{}, ...
    'searchFound',{},'selected',{},'seconds',{});
for k = 1:steps
    [seq,weight] = rap.searchMove(current.sequence,high,current.lambdaMm,method,draws(k,:));
    placed = rap.packOrder(order,seq,[weight 0]);
    erc = rap.planErc(order,placed);
    pallets = numel(placed.pallets);
    take = pallets<=bound && erc<=current.erc+1e-9;
    trace(k,:) = [take pallets erc weight seq];
    over = over+(pallets>bound);
    if take
        accepted = accepted+1;
        current = entry(seq,weight,0,placed,erc,k,0);
        if best.erc-erc>1e-9
            best = current;
        end
    end
    if k==30 || k==steps
        selected = fallback;
        if fallback.erc-best.erc>1e-9
            selected = best;
        end
        answers(end+1) = struct('trials',k,'accepted',accepted,'overLimit',over, ...
            'searchBest',best.erc,'searchFound',best.found,'selected',selected,'seconds',toc(clock));
    end
end
result = struct('method',method,'extra',double(extra),'requested',requested,'bound',bound, ...
    'simpleColumn',simple,'startColumn',initial,'startErc',cost(initial), ...
    'fallback',fallback,'trace',trace,'answers',answers);
end

function item = frozen(order,config,plan,cost,col)
item = entry(rap.boxOrder(order,config.theta),config.lambdaMm,config.muMm,plan,cost,0,col);
end

function item = entry(sequence,lambda,mu,plan,cost,attempt,col)
item = struct('sequence',sequence,'lambdaMm',lambda,'muMm',mu, ...
    'pallets',numel(plan.pallets),'erc',cost,'found',attempt,'column',col,'plan',plan);
end
