function result = comparePlans(runs, tuned)
%COMPAREPLANS Compare paired costs using the simple plan's actual pallet count.
rap.gateSettings(runs);
columns = selectedColumns(runs.configId,tuned);
simpleIndex = find([tuned.choices.method] == tuned.simpleRule,1);
budgets = ["loose" "tight"];
proposals = [4 3];
n = numel(runs.orderId);
blank = struct('budget',"",'proposal',"",'simpleRule',tuned.simpleRule, ...
    'orderCount',n,'simpleMeanErc',0,'proposalMeanErc',0,'meanDifference',0, ...
    'bootstrapLow',0,'bootstrapHigh',0,'tLow',0,'tHigh',0,'overLimitCount',0,'orders',struct());
result = repmat(blank,1,4);
differences = zeros(n,4);
for b = 1:2
    limit = double(runs.pallets(:,1))+(b == 1);
    [simpleId,ns,simpleCost] = select(runs,columns(simpleIndex,:),limit);
    for j = 1:2
        index = 2*(b-1)+j;
        method = proposals(j);
        [proposalId,np,proposalCost,over] = select(runs,columns(method,:),ns);
        difference = proposalCost-simpleCost;
        differences(:,index) = difference;
        result(index).budget = budgets(b);
        result(index).proposal = tuned.choices(method).method;
        result(index).simpleMeanErc = mean(simpleCost);
        result(index).proposalMeanErc = mean(proposalCost);
        result(index).meanDifference = mean(difference);
        result(index).overLimitCount = nnz(over);
        result(index).orders = struct('orderId',runs.orderId,'simpleConfigId',simpleId, ...
            'simplePallets',ns,'simpleErc',simpleCost,'proposalConfigId',proposalId, ...
            'proposalPallets',np,'proposalErc',proposalCost,'difference',difference,'overLimit',over);
    end
end
[bootLow,bootHigh] = rap.bootstrapMean(differences);
[tLow,tHigh] = rap.tInterval(differences);
for k = 1:4
    result(k).bootstrapLow = bootLow(k);
    result(k).bootstrapHigh = bootHigh(k);
    result(k).tLow = tLow(k);
    result(k).tHigh = tHigh(k);
end
end

function columns = selectedColumns(ids,tuned)
if ~isstruct(tuned) || ~isscalar(tuned) || ~all(isfield(tuned,{'simpleRule','choices'})) || ...
        ~isstring(tuned.simpleRule) || ~isscalar(tuned.simpleRule) || ...
        ~ismember(tuned.simpleRule,["B1" "B2"]) || ~isstruct(tuned.choices) || ...
        ~isequal(size(tuned.choices),[1 4]) || ~all(isfield(tuned.choices,{'method','configIds'}))
    error('rap:RunTable','Expected four tuned families and a simple rule.');
end
names = ["B1" "B2" "M1" "M1R"];
columns = ones(4,5);
for k = 1:4
    choice = tuned.choices(k);
    if ~isequal(choice.method,names(k)) || ~isstring(choice.configIds) || ...
            ~isequal(size(choice.configIds),[1 4]) || any(ismissing(choice.configIds))
        error('rap:RunTable','Invalid tuned selection.');
    end
    [found,where] = ismember(choice.configIds,ids);
    if ~all(found)
        error('rap:RunTable','A selected configuration is missing.');
    end
    columns(k,2:5) = where;
end
if numel(unique(columns)) ~= 17
    error('rap:RunTable','Expected 16 distinct selected IDs in addition to B0.');
end
end

function [id,pallets,cost,over] = select(runs,columns,limit)
[chosen,over] = rap.pickPlan(runs.pallets(:,columns),runs.erc(:,columns),limit);
absolute = reshape(columns(chosen),[],1);
index = sub2ind(size(runs.erc),(1:numel(limit)).',absolute);
id = reshape(runs.configId(absolute),[],1);
pallets = double(runs.pallets(index));
cost = double(runs.erc(index));
end
