function ci_stage(key,part)
%CI_STAGE Inactive public verification entry. Keep outputs separate from historical runs.
assert(isunix && ~ismac && strcmp(getenv('GITHUB_ACTIONS'),'true') && ...
    strcmp(getenv('GITHUB_EVENT_NAME'),'workflow_dispatch'),'rap:CiContext','Manual verification only.');
here = fileparts(fileparts(mfilename('fullpath')));
work = fullfile(here,'out','ci','work');
req = jsondecode(fileread(fullfile(work,'request.json'),Encoding="UTF-8"));
assert(strcmp(key,req.key) && part==req.part && strcmp(req.identity.run,getenv('GITHUB_RUN_ID')) && ...
    strcmp(req.identity.commit,getenv('GITHUB_SHA')) && strcmp(version('-release'),'2026b'), ...
    'rap:CiContext','Wrong verification request.');
base = path;
home = pwd;
cleanup = onCleanup(@()restore(home,base));
addpath(fullfile(here,'src'),'-begin');
chosen = rap.ciSelection(req);
path(base);
code = fullfile(work,'p1');
cd(code);
addpath(fullfile(code,'src'),'-begin');
assert(strcmp(which('rap.stageRegistry'),fullfile(code,'src','+rap','stageRegistry.m')), ...
    'rap:CiContext','Wrong solver tree.');
c = rap.stageRegistry();
stage = c.stages([c.stages.name]==string(req.stage));
assert(isscalar(stage) && stage.computeVersion==string(req.computeVersion) && ...
    c.codeVersion==string(req.codeVersion) && isequal(reshape(stage.jobs,1,[]),reshape(string(req.all),1,[])), ...
    'rap:CiContext','The planned computation differs.');
stage.jobs = chosen;
store = rap.StageStore(code,c.codeVersion,version,stage);
[records,ready] = store.loadAll(stage.jobs);
assert(nnz(ready)==req.preloaded && all(cellfun(@isempty,records(~ready))), ...
    'rap:CiContext','Invalid imported checkpoints.');
if part==0
    assert(all(ready(1:req.preloaded)) && all(~ready(req.preloaded+1:end)), ...
        'rap:CiContext','Unexpected terminal reuse.');
end
remaining = numel(chosen)+1;
files = strings(0,1);
while true
    [state,file] = rap.runStage(code,stage.probe,stage,"explicit",false,[],c.codeVersion);
    files(end+1,1) = string(file);
    if state.status=="COMPLETE"
        break
    end
    assert(state.status=="CONTINUE" && state.attempted>0 && state.remaining<remaining && ...
        part~=0,'rap:CiContext','A failed, stopped or incomplete run requires review.');
    remaining = state.remaining;
end
assert(state.remaining==0 && state.attempted+state.reused==numel(chosen),'rap:CiContext','Incomplete job.');
if part==0
    assert(state.reused==req.preloaded,'rap:CiContext','A join repeated a checkpoint.');
end
if strcmp(key,'s13-current') && part>0
    ci_ample(code,chosen);
end
target = fullfile(work,'result-name.txt');
assert(~isfile(target),'rap:CiContext','Existing result name.');
writelines(files,target);
end

function restore(home,base)
cd(home);
path(base);
end
