function tuned = tuneSettings(runs)
%TUNESETTINGS Evaluate every group of four with the common baseline and budget.
settings = rap.gateSettings(runs);
configs = rap.methodConfigs();
if ~isequal(runs.configId,[configs.configId])
    error('rap:RunTable','Tuning requires the full catalog in its original order.');
end
families = ["B1" "B2" "M1" "M1R"];
groups = nchoosek(1:8,4);
n = numel(runs.orderId);
limit = double(runs.pallets(:,1))+1;
blank = struct('method',"",'configIds',strings(1,4),'meanErc',0,'tiedCount',0, ...
    'allMeans',zeros(size(groups,1),1));
choices = repmat(blank,1,numel(families));
for j = 1:numel(families)
    pool = find([configs.method] == families(j));
    means = zeros(size(groups,1),1);
    for k = 1:size(groups,1)
        columns = [1 pool(groups(k,:))];
        costs = double(runs.erc(:,columns));
        pick = rap.pickPlan(runs.pallets(:,columns),costs,limit);
        means(k) = mean(costs(sub2ind(size(costs),(1:n).',pick)));
    end
    tied = means-min(means) <= settings.tieTolerance;
    first = find(tied,1);
    choices(j).method = families(j);
    choices(j).configIds = runs.configId(pool(groups(first,:)));
    choices(j).meanErc = means(first);
    choices(j).tiedCount = nnz(tied);
    choices(j).allMeans = means;
end
simple = "B1";
if choices(1).meanErc-choices(2).meanErc > settings.tieTolerance
    simple = "B2";
end
tuned = struct('simpleRule',simple,'choices',choices);
end
