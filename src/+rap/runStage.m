function [summary, archive] = runStage(root, probe, stage, mode, prior, elapsed, code)
%RUNSTAGE Execute at most one stage. Tests supply a local stand-in for each probe.
timer = tic;
started = rap.StageStore.nowJST();
c = rap.stageRegistry();
if nargin < 3
    stage = c.stages(1);
end
if nargin < 4
    mode = "explicit";
end
if nargin < 5
    prior = true;
end
if nargin < 6 || isempty(elapsed)
    elapsed = @() toc(timer);
end
if nargin < 7
    code = c.codeVersion;
end
store = rap.StageStore(root,code,version,stage);
jobs = stage.jobs;
attempts = 0;
reused = 0;
spent = 0;
fatal = "";
warnings = "";
data = cell(size(jobs));
fprintf('Folder / 現在のフォルダー: %s | Version / 版: %s\n',pwd,code);
try
    store.cleanup();
    [data,reuse] = store.loadAll(jobs);
    if isfile(store.Marker)
        store.recover(rap.StageStore.nowJST());
        [data,reuse] = store.loadAll(jobs);
    end
    reused = nnz(reuse);
    pending = numel(jobs) - reused;
    fprintf('%s | estimate / 予想 %d s | remaining / 残り %d\n', ...
        stage.name,min(60 * pending,stage.sessionSeconds-stage.reserveSeconds),pending);
    [spent,warnings] = store.previousSeconds();
    halted = any(cellfun(@(r) ~isempty(r) && r.halted,data));
    for k = 1:numel(jobs)
        if halted
            break
        end
        if reuse(k)
            continue
        end
        [allowed, exhausted] = rap.stageBudget(spent,elapsed(),stage);
        if exhausted
            error('rap:StageBudget','Too little %s budget remains for another safe attempt. Return the result ZIP.',stage.name);
        end
        if ~allowed
            break
        end
        count = 0;
        if ~isempty(data{k})
            count = data{k}.interruptions;
        end
        fprintf('%s %d/%d  %s\n',stage.name,k,numel(jobs),jobs(k));
        attempts = attempts + 1;
        m = store.beginProbe(jobs(k),rap.StageStore.nowJST(),count);
        t = tic;
        try
            result = probe(jobs(k),store.Folder);
        catch ex
            result = struct('status',rap.stageFailure(jobs(k),stage), ...
                'diagnostic',string(getReport(ex,'extended','hyperlinks','off')), ...
                'details',struct(),'seconds',toc(t));
        end
        data{k} = store.finish(m,result);
    end
catch ex
    fatal = string(getReport(ex,'extended','hyperlinks','off')) + newline;
end

% Aggregate even on a budget, storage or other orchestration error.
[status,remaining,errors,notes] = rap.stageSummary(data,stage);
if strlength(fatal) > 0
    status = "ERROR";
    errors = errors + fatal;
end
notes = notes + warnings;
summary = struct('codeVersion',code,'computeVersion',stage.computeVersion, ...
    'stage',stage.name,'selectionMode',mode,'previousStagesComplete',prior, ...
    'startedJST',rap.StageStore.stamp(started),'status',status,'attempted',attempts, ...
    'reused',reused,'remaining',remaining,'reviewRequired',true, ...
    'matlabVersion',version,'platform',computer,'frameworkVersion',store.FrameworkVersion, ...
    'priorSeconds',spent,'logWarnings',warnings);
summary.probes = data;
summary.secondsBeforeExport = elapsed();
store.logSession(started,rap.StageStore.nowJST(),attempts,reused,remaining, ...
    status,summary.secondsBeforeExport,store.Release);
id = char(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd_HHmmss_SSS'));
archive = ['results_' char(code) '_' char(stage.name) '_' summary.platform '_' id '_JST.zip'];
summary.resultZip = archive;
exportResults(store,summary,errors,notes,id);
fprintf('Result / 結果: %s\n', archive);
switch status
    case "COMPLETE"
        fprintf('%s COMPLETE / 完了.\n',stage.name);
    case "CONTINUE"
        fprintf('%s CONTINUE / つづきがあります. Run START_HERE again. / 再実行してください。\n',stage.name);
    otherwise
        fprintf(2,'%s ERROR / エラー. Return the ZIP for review. / 結果の ZIP を渡してください。\n',stage.name);
end
end

function exportResults(store,summary,errors,notes,id)
folder = store.Folder;
stageName = store.Stage.name;
write = @(file,content) rap.StageStore.writeText(file,content,stageName);
write(fullfile(folder,'summary.json'), ...
    [jsonencode(summary,'PrettyPrint',true) newline]);
if strlength(errors) == 0
    errors = "No errors." + newline;
else
    write(fullfile(folder,['diagnostics_' id '.txt']),errors);
end
if strlength(notes) == 0
    notes = "No notes." + newline;
end
write(fullfile(folder,'errors.txt'),errors);
write(fullfile(folder,'notes.txt'),notes);

% Only include known evidence files. Never zip the working directory.
members = {'session_log.csv','summary.json','errors.txt','notes.txt'};
if isfile(store.Marker)
    members{end+1} = 'active.mat';
end
history = dir(fullfile(folder,'diagnostics_*.txt'));
for j = 1:numel(history)
    if ~history(j).isdir && ~isempty(regexp(history(j).name, ...
            '^diagnostics_[0-9]{8}_[0-9]{6}_[0-9]{3}\.txt$','once'))
        members{end+1} = history(j).name; %#ok<AGROW>
    end
end
for k = 1:numel(summary.probes)
    item = summary.probes{k};
    if ~isempty(item)
        members{end+1} = char(item.name + ".mat"); %#ok<AGROW>
        if item.name == "image" && item.status == "passed"
            members{end+1} = 'probe.png'; %#ok<AGROW>
        end
    end
end
try
    tmp = rap.StageStore.temporary(store.Root,'.zip',stageName);
    zip(tmp, members, folder);
    movefile(tmp,fullfile(store.Root,summary.resultZip));
catch ex
    write(fullfile(folder,['diagnostics_' id '.txt']), ...
        [getReport(ex,'extended','hyperlinks','off') newline]);
    fprintf(2,'%s ERROR / エラー: ZIP export failed. Run START_HERE again.\n',stageName);
    rethrow(ex)
end
end
