function record = probeS5(name, folder, source)
%PROBES5 Evaluate one order or tune exclusively from compatible checkpoints.
timer = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
if nargin < 3
    source = @rap.tuningOrders;
end
try
    stage = rap.stageS5();
    jobs = stage.jobs(1:end-1);
    if name == "tune"
        rows = checkpointRows(folder,jobs);
        runs = rap.collectRuns(rows);
        record.details = rap.tuneSettings(runs);
        record.status = "passed";
    else
        index = find(jobs == name,1);
        if isempty(index)
            error('rap:UnknownProbe','Unknown tuning job.');
        end
        orders = source(50);
        row = rap.runSettings(orders(index),rap.methodConfigs());
        record.details = row;
        count = nnz(row.issueCounts);
        if count == 0
            record.status = "passed";
        else
            record.diagnostic = string(count) + " settings with issues.";
        end
    end
catch ex
    record.diagnostic = "Tuning failed (" + string(ex.identifier) + ").";
end
record.seconds = toc(timer);
end

function rows = checkpointRows(folder,jobs)
[~,versions] = rap.codeVersion();
items = cell(1,numel(jobs));
for i = 1:numel(jobs)
    name = jobs(i);
    file = fullfile(folder,char(name + ".mat"));
    if ~isfile(file)
        error('rap:MissingCheckpoint','Missing tuning checkpoint.');
    end
    saved = load(file,'record');
    r = saved.record;
    if ~isstruct(r) || ~isscalar(r) || ~isequal(r.name,name) || ~isequal(r.stage,"S5") || ...
            ~isequal(r.status,"passed") || ~isequal(r.computeVersion,versions.S5) || ...
            ~isequal(r.matlabVersion,string(version)) || ~isequal(r.platform,string(computer)) || ...
            ~isstruct(r.details) || ~isscalar(r.details)
        error('rap:InvalidCheckpoint','Incompatible tuning checkpoint.');
    end
    items{i} = r.details;
end
rows = [items{:}];
end
