function record = probeS6(name, folder, source, settings)
%PROBES6 Evaluate one order or compare exclusively from compatible checkpoints.
timer = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
if nargin < 3
    source = @rap.gateOrders;
end
if nargin < 4
    settings = @rap.frozenSettings;
end
try
    stage = rap.stageS6();
    jobs = stage.jobs(1:end-1);
    [tuned,configs] = settings();
    if name == "compare"
        rows = rap.checkpointRows(folder,stage.name,jobs);
        runs = rap.collectRuns(rows);
        if ~isequal(runs.configId,[configs.configId])
            error('rap:RunTable','Unexpected gate settings or setting order.');
        end
        record.details.comparisons = rap.comparePlans(runs,tuned);
        record.status = "passed";
    else
        index = find(jobs == name,1);
        if isempty(index)
            error('rap:UnknownProbe','Unknown gate job.');
        end
        orders = source(200);
        row = rap.runSettings(orders(index),configs);
        record.details = row;
        count = nnz(row.issueCounts);
        if count == 0
            record.status = "passed";
        else
            record.diagnostic = string(count) + " settings with issues.";
        end
    end
catch ex
    record.diagnostic = "Gate probe failed (" + string(ex.identifier) + ").";
end
record.seconds = toc(timer);
end
