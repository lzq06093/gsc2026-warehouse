function [summary, archive] = runS1(root, probe)
%RUNS1 Execute at most one stage. Tests supply a local stand-in for each probe.
timer = tic;
started = rap.S1Store.nowJST();
c = rap.config();
store = rap.S1Store(root,c.codeVersion,version);
jobs = c.s1Jobs;
attempts = 0;
reused = 0;
spent = 0;
fatal = "";
warnings = "";
data = cell(size(jobs));
fprintf('Folder / 現在のフォルダー: %s | Version / 版: %s\n',pwd,c.codeVersion);
try
    store.cleanup();
    [data,reuse] = store.loadAll(jobs);
    if isfile(store.Marker)
        store.recover(rap.S1Store.nowJST());
        [data,reuse] = store.loadAll(jobs);
    end
    reused = nnz(reuse);
    pending = numel(jobs) - reused;
    fprintf('S1 environment / 環境確認 | estimate / 予想 %d s | remaining / 残り %d\n', ...
        min(60 * pending,c.sessionSeconds-c.reserveSeconds),pending);
    [spent,warnings] = store.previousSeconds();
    halted = any(cellfun(@(r) ~isempty(r) && r.halted,data));
    for k = 1:numel(jobs)
        if halted
            break
        end
        if reuse(k)
            continue
        end
        [allowed, exhausted] = rap.s1Budget(spent,toc(timer));
        if exhausted
            error('rap:StageBudget','Too little S1 budget remains for another safe attempt. Return the result ZIP.');
        end
        if ~allowed
            break
        end
        count = 0;
        if ~isempty(data{k})
            count = data{k}.interruptions;
        end
        fprintf('S1 %d/%d  %s\n',k,numel(jobs),jobs(k));
        attempts = attempts + 1;
        m = store.beginProbe(jobs(k),rap.S1Store.nowJST(),count);
        t = tic;
        try
            result = probe(jobs(k),store.Folder);
        catch ex
            result = struct('status',rap.s1Failure(jobs(k)), ...
                'diagnostic',string(getReport(ex,'extended','hyperlinks','off')), ...
                'details',struct(),'seconds',toc(t));
        end
        data{k} = store.finish(m,result);
    end
catch ex
    fatal = string(getReport(ex,'extended','hyperlinks','off')) + newline;
end

% Aggregate even on a budget, storage or other orchestration error.
[status,remaining,errors,notes] = rap.s1Summary(data);
if strlength(fatal) > 0
    status = "ERROR";
    errors = errors + fatal;
end
notes = notes + warnings;
summary = struct('codeVersion',c.codeVersion,'stage','S1', ...
    'startedJST',rap.S1Store.stamp(started),'status',status,'attempted',attempts, ...
    'reused',reused,'remaining',remaining,'reviewRequired',true, ...
    'matlabVersion',version,'platform',computer,'priorSeconds',spent,'logWarnings',warnings);
summary.probes = data;
summary.secondsBeforeExport = toc(timer);
store.logSession(started,rap.S1Store.nowJST(),attempts,reused,remaining, ...
    status,summary.secondsBeforeExport,store.Release);
archive = exportResults(store,summary,errors,notes);
fprintf('Result / 結果: %s\n', archive);
switch status
    case "COMPLETE"
        fprintf('S1 COMPLETE / 完了. T1 stops here. / T1 はここで終了です。\n');
    case "CONTINUE"
        fprintf('S1 CONTINUE / つづきがあります. Run START_HERE again. / 再実行してください。\n');
    otherwise
        fprintf(2,'S1 ERROR / エラー. Return the ZIP for review. / 結果の ZIP を渡してください。\n');
end
end

function archive = exportResults(store,summary,errors,notes)
folder = store.Folder;
id = char(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd_HHmmss_SSS'));
archive = ['results_' char(store.Code) '_' summary.platform '_' id '_JST.zip'];
rap.S1Store.writeText(fullfile(folder,'summary.json'), ...
    [jsonencode(summary,'PrettyPrint',true) newline]);
if strlength(errors) == 0
    errors = "No errors." + newline;
else
    rap.S1Store.writeText(fullfile(folder,['diagnostics_' id '.txt']),errors);
end
if strlength(notes) == 0
    notes = "No notes." + newline;
end
rap.S1Store.writeText(fullfile(folder,'errors.txt'),errors);
rap.S1Store.writeText(fullfile(folder,'notes.txt'),notes);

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
    tmp = rap.S1Store.temporary(store.Root,'.zip');
    zip(tmp, members, folder);
    movefile(tmp,fullfile(store.Root,archive));
catch ex
    rap.S1Store.writeText(fullfile(folder,['diagnostics_' id '.txt']), ...
        [getReport(ex,'extended','hyperlinks','off') newline]);
    fprintf(2,'S1 ERROR / エラー: ZIP export failed. Run START_HERE again.\n');
    rethrow(ex)
end
end
