function record = probeS4(name, folder, source)
%PROBES4 Keep timing and input checks only. Never log plan outcomes.
timer = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
if nargin < 3
    source = @rap.tuningOrders;
end
try
    stage = rap.stageS4();
    index = find(stage.jobs == name,1);
    if isempty(index)
        error('rap:UnknownProbe','Unknown timing job.');
    end
    readTimer = tic;
    orders = source(10);
    readSeconds = toc(readTimer);
    order = orders(index);
    configs = rap.methodConfigs();
    [~,warm] = rap.runConfig(order,configs(1));
    row = rap.runSettings(order,configs);
    details = rmfield(row,{'pallets','erc'});
    details.readSeconds = readSeconds;
    record.details = details;
    count = nnz(row.issueCounts)+double(warm.issueCount ~= 0);
    if count == 0
        record.status = "passed";
    else
        record.diagnostic = string(count) + " runs with issues.";
    end
catch ex
    record.diagnostic = "Timing failed (" + string(ex.identifier) + ").";
end
record.seconds = toc(timer);
end
