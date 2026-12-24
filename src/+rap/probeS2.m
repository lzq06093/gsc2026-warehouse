function record = probeS2(name, folder)
%PROBES2 Independently read each input. Export only identifiers and aggregates.
timer = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
stopFile = fullfile(folder,'resource_stop.txt');
if isfile(stopFile)
    record.diagnostic = "Prior resource limit reached. Stop for review.";
    record.seconds = toc(timer);
    return
end
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
file = fullfile(fileparts(root),'p1_data','bed-bpp_v1.json');
try
    started = tic;
    orders = rap.loadBedBpp(file,78279099);
    readSeconds = toc(started);
    record.details.readSeconds = readSeconds;
    fprintf('S2 %s read time %.6f seconds.\n',name,readSeconds);
    if readSeconds > 600
        error('rap:ReadTimeout','Read exceeded ten minutes.');
    end
    groups = rap.splitOrders(orders);
    switch name
        case "data"
            [details,ok] = dataCheck(orders,groups);
        case "recall"
            ids = [groups.tuning.orderId; groups.gate1.orderId];
            ranks = [groups.tuning.shuffledIndex; groups.gate1.shuffledIndex];
            [details,ok] = recallCheck(orders,ids,ranks);
        otherwise
            error('rap:UnknownProbe','Unknown S2 check.');
    end
    details.readSeconds = readSeconds;
    record.details = details;
    if ok
        record.status = "passed";
    else
        record.diagnostic = "S2 check failed. Inspect the counts and validation criteria.";
    end
catch ex
    % Do not include the JSON input, offending box or article in diagnostics.
    if strcmp(ex.identifier,'rap:ReadTimeout') || contains(lower(ex.identifier),'nomem') || ...
            contains(lower(ex.identifier),'outofmemory') || contains(lower(ex.message),'out of memory')
        record.diagnostic = "Read timeout or insufficient memory. Stop for review.";
        rap.StageStore.writeText(stopFile,record.diagnostic,"S2");
    else
        record.diagnostic = "S2 check failed (" + string(ex.identifier) + ").";
    end
end
record.seconds = toc(timer);
end

function [details,ok] = dataCheck(orders,groups)
details.orderCount = numel(orders.orderId);
details.boxCount = sum(orders.boxCount);
details.articleCount = numel(orders.articles);
details.dimensionCount = size(unique(orders.dimensionsMm,'rows'),1);
details.minBoxCount = min(orders.boxCount);
details.maxBoxCount = max(orders.boxCount);
details.rollcontainerCount = nnz(orders.destination == "rollcontainer");
details.euroPalletCount = nnz(orders.destination == "euro-pallet");
details.eligibleCount = groups.counts.eligible;
details.uniqueCount = groups.counts.unique;
details.uniqueIds = groups.uniqueIds;
details.tuningIds = groups.tuning.orderId;
details.gate1Ids = groups.gate1.orderId;
details.finalIds = groups.final.orderId;
observed = [details.orderCount details.boxCount details.articleCount details.dimensionCount ...
    details.minBoxCount details.maxBoxCount details.rollcontainerCount details.euroPalletCount ...
    details.eligibleCount details.uniqueCount];
ok = isequal(observed,[10003 428718 2621 974 14 123 5471 4532 4437 2467]);
end

function [details,ok] = recallCheck(orders,ids,ranks)
% Only tuning and gate1 IDs reach this function. Use synthetic recall probabilities.
if ~isequal(ranks,(1:250).') || numel(ids) ~= 250
    error('rap:RecallRanks','Expected consecutive development ranks.');
end
details.checkedOrders = 0;
details.checkedBoxes = 0;
details.maxMeanError = 0;
details.highRiskCounts = zeros(250,1);
details.highRiskSequenceSums = zeros(250,1);
ok = true;
for i = 1:250
    order = rap.makeOrder(orders,ids(i),ranks(i),0.03);
    issues = rap.validateOrder(order);
    repeated = rap.makeOrder(orders,ids(i),ranks(i),0.03);
    deviation = abs(mean([order.boxes.recallProbability])-0.03);
    high = find([order.boxes.isHighRisk]);
    details.checkedOrders = details.checkedOrders+1;
    details.checkedBoxes = details.checkedBoxes+numel(order.boxes);
    details.maxMeanError = max(details.maxMeanError,deviation);
    details.highRiskCounts(i) = numel(high);
    details.highRiskSequenceSums(i) = sum(high);
    if ~isempty(issues) || ~(deviation <= 1e-12) || ~isequaln(order,repeated)
        ok = false;
    end
end
end
