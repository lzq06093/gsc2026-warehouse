function rows = checkpointRows(folder, stage, jobs)
%CHECKPOINTROWS Load only passed results for this stage, release of MATLAB and platform.
if isstruct(stage)
    stage = stage.name;
end
stage = string(stage);
[~,versions] = rap.codeVersion();
expected = versions.(stage);
items = cell(1,numel(jobs));
for i = 1:numel(jobs)
    name = jobs(i);
    file = fullfile(folder,char(name + ".mat"));
    if ~isfile(file)
        error('rap:MissingCheckpoint','Missing order checkpoint.');
    end
    saved = load(file,'record');
    r = saved.record;
    if ~isstruct(r) || ~isscalar(r) || ~isequal(r.name,name) || ~isequal(r.stage,stage) || ...
            ~isequal(r.status,"passed") || ~isequal(r.computeVersion,expected) || ...
            ~isequal(r.matlabVersion,string(version)) || ~isequal(r.platform,string(computer)) || ...
            ~isstruct(r.details) || ~isscalar(r.details)
        error('rap:InvalidCheckpoint','Incompatible order checkpoint.');
    end
    items{i} = r.details;
end
rows = [items{:}];
end
