function ci_ample(code,jobs)
%CI_AMPLE Record the existing ample option beside the ordinary flexible S13 checkpoints.
%   Inputs - The current source copy and a worker's ordered tuning names.
%   Outputs - One private comparison record per selected rank. Joins never run this function.
%   Units - Ranks, millimetres, modeled seconds and transport counts.
%   Errors - test:AmpleWorker if the roster, destination or output is invalid.
jobs = reshape(string(jobs),1,[]);
assert(strcmp(pwd,code) && ~isempty(jobs) && numel(unique(jobs))==numel(jobs) && ...
    all(ismember(jobs,compose("o%03d",1:50))) && ...
    strcmp(which('rap.repairExperiment'),fullfile(code,'src','+rap','repairExperiment.m')), ...
    'test:AmpleWorker','Expected a current worker and tuning ranks.');
folder = fullfile(code,'out','ci-ample');
assert(~isfolder(folder),'test:AmpleWorker','Refuse reused auxiliary inputs.');
mkdir(folder);
for job = jobs
    [order,rank] = rap.pilotOrder(job);
    result = rap.repairExperiment(order,rank,true,false);
    fid = fopen(fullfile(folder,job+".json"),'wb');
    assert(fid>0,'test:AmpleWorker','Cannot write an ample observation.');
    guard = onCleanup(@()fclose(fid));
    fprintf(fid,'%s\n',jsonencode(result));
    clear guard
    fprintf('Companion ample run %s complete.\n',job);
end
end
