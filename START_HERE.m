function START_HERE()
%START_HERE Run the single S1 environment stage of the T1 Online package.
% Use MATLAB Online from the extracted p1 folder. No input data is needed.
clockStart = tic;
started = jstNow();
root = fileparts(mfilename('fullpath'));
if ispc || ismac
    error('rap:OnlineOnly', 'Use MATLAB Online. / MATLAB Online で実行してください。');
end
previousPath = path;
restorePath = onCleanup(@() path(previousPath)); %#ok<NASGU>
addpath(fullfile(root, 'src'), '-begin');
c = rap.config();
verId = char(c.codeVersion);
stage = 'S1';
folder = fullfile(root, 'out', stage, verId);
if ~isfolder(folder)
    mkdir(folder);
end
id = char(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd_HHmmss_SSS'));
jobs = ["environment" "memory" "integerSolver" "statistics" "image" "tests" "simulink"];
logFile = fullfile(folder, 'session_log.csv');
summaryFile = fullfile(folder, 'summary.json');
errorsFile = fullfile(folder, 'errors.txt');
data = cell(1,numel(jobs));
status = "ERROR";
errors = "";
attempts = 0;
reused = 0;
spent = 0;
try
    spent = previousSeconds(logFile);
    for k = 1:numel(jobs)
        file = fullfile(folder, char(jobs(k) + ".mat"));
        data{k} = savedResult(file, jobs(k), c.codeVersion);
        if jobs(k) == "image" && ~isfile(fullfile(folder,'probe.png'))
            data{k} = [];
        end
    end
    reused = nnz(~cellfun(@isempty, data));
    pending = numel(jobs) - reused;
    fprintf('S1 environment / 環境確認 | estimate / 予想 %d s | remaining / 残り %d\n', ...
        min(60 * pending, c.sessionSeconds - c.reserveSeconds), pending);
    budget = min(c.sessionSeconds, c.stageSeconds - spent);
    for k = 1:numel(jobs)
        if ~isempty(data{k})
            continue
        end
        if spent >= c.stageSeconds
            error('rap:StageBudget', 'S1 has consumed its 30-minute budget. Return the latest result ZIP for review.');
        end
        if toc(clockStart) >= budget - c.reserveSeconds
            if budget <= c.reserveSeconds
                error('rap:StageBudget', 'Too little S1 budget remains for another safe attempt. Return the result ZIP.');
            end
            break
        end
        attempts = attempts + 1;
        fprintf('S1 %d/%d  %s\n', k, numel(jobs), jobs(k));
        record = rap.probeS1(jobs(k), folder);
        record.codeVersion = c.codeVersion;
        record.matlabVersion = string(version);
        record.checkedJST = string(jstNow());
        writeRecord(folder, record);
        data{k} = record;
    end
    state = strings(size(jobs));
    for k = 1:numel(jobs)
        if isempty(data{k})
            state(k) = "pending";
        else
            state(k) = data{k}.status;
            if strlength(data{k}.diagnostic) > 0
                errors = errors + jobs(k) + " [" + state(k) + "]" + newline + ...
                    data{k}.diagnostic + newline + newline;
            end
        end
    end
    if any(state == "failed")
        status = "ERROR";
    elseif any(state == "pending")
        status = "CONTINUE";
    else
        status = "COMPLETE";
    end
catch ex
    status = "ERROR";
    errors = errors + string(getReport(ex,'extended','hyperlinks','off')) + newline;
end

remaining = nnz(cellfun(@isempty,data));
for k = 1:numel(data)
    if ~isempty(data{k}) && data{k}.status == "failed"
        remaining = remaining + 1;
    end
end
summary = struct('codeVersion', c.codeVersion, 'stage', stage, ...
    'startedJST', started, 'status', status, 'attempted', attempts, ...
    'reused', reused, 'remaining', remaining, ...
    'reviewRequired', true, 'matlabVersion', version);
summary.probes = data;
summary.secondsBeforeExport = toc(clockStart);
writeText(summaryFile, [jsonencode(summary,'PrettyPrint',true) newline]);
if strlength(errors) == 0
    errors = "No diagnostics." + newline;
end
writeText(errorsFile, errors);
if status == "ERROR" || ~startsWith(errors,"No diagnostics.")
    writeText(fullfile(folder, ['diagnostics_' id '.txt']), errors);
end

header = 'start_jst,end_jst,stage,attempted,reused,remaining,matlab_version,code_version,status,seconds';
row = sprintf('%s,%s,%s,%d,%d,%d,"%s",%s,%s,%.3f', started, jstNow(), stage, ...
    attempts, reused, summary.remaining, strrep(version,'"','""'), verId, status, toc(clockStart));
appendRow(logFile, header, row);
appendRow(fullfile(root,'out','session_log.csv'), header, row);

% Allow only the current version's known outputs. Never archive a directory.
members = {'session_log.csv','summary.json','errors.txt'};
history = dir(fullfile(folder,'diagnostics_*.txt'));
for j = 1:numel(history)
    if ~isempty(regexp(history(j).name,'^diagnostics_[0-9]{8}_[0-9]{6}_[0-9]{3}\.txt$','once'))
        members{end+1} = history(j).name; %#ok<AGROW>
    end
end
for k = 1:numel(jobs)
    if ~isempty(data{k})
        members{end+1} = char(jobs(k) + ".mat"); %#ok<AGROW>
        if jobs(k) == "image" && data{k}.status == "passed"
            members{end+1} = 'probe.png'; %#ok<AGROW>
        end
    end
end
archive = ['results_' verId '_' id '_JST.zip'];
try
    tmp = [tempname(root) '.zip'];
    zip(tmp, members, folder);
    movefile(tmp,fullfile(root,archive));
catch ex
    writeText(fullfile(folder, ['diagnostics_' id '.txt']), ...
        errors + newline + string(getReport(ex,'extended','hyperlinks','off')));
    fprintf(2,'S1 ERROR / エラー: ZIP export failed. Run START_HERE again.\n');
    rethrow(ex)
end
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

function t = jstNow()
t = [char(datetime('now','TimeZone','Asia/Tokyo','Format','yyyy-MM-dd HH:mm:ss.SSS')) ' JST'];
end

function record = savedResult(file, name, codeVersion)
record = [];
if ~isfile(file)
    return
end
try
    s = load(file, 'record');
    x = s.record;
    if x.name == name && x.codeVersion == codeVersion && ...
            x.matlabVersion == string(version) && isfield(x,'diagnostic') && ...
            (x.status == "passed" || (x.status == "unavailable" && ...
            ismember(name, ["memory" "simulink"])))
        record = x;
    end
catch
    % A partial or incompatible checkpoint is never evidence of a pass.
    record = [];
end
end

function writeRecord(folder, record)
tmp = [tempname(folder) '.mat'];
save(tmp, 'record', '-v7');
movefile(tmp, fullfile(folder,char(record.name + ".mat")), 'f');
end

function writeText(file, content)
folder = fileparts(file);
tmp = [tempname(folder) '.txt'];
[fid,msg] = fopen(tmp,'w','n','UTF-8');
if fid < 0
    error('rap:WriteFailed', '%s', msg);
end
closeFile = onCleanup(@() fclose(fid));
count = fprintf(fid,'%s',char(content));
if count < 0
    error('rap:WriteFailed', 'Cannot write %s.', file);
end
clear closeFile
movefile(tmp,file,'f');
end

function appendRow(file, header, row)
if isfile(file)
    prior = fileread(file);
else
    prior = [header newline];
end
writeText(file,[prior row newline]);
end

function total = previousSeconds(file)
total = 0;
if ~isfile(file)
    return
end
lines = splitlines(strtrim(string(fileread(file))));
for k = 2:numel(lines)
    fields = split(lines(k),',');
    duration = str2double(fields(end));
    if ~isfinite(duration) || duration < 0
        error('rap:BadLog', 'Invalid session duration. Preserve the log for review.');
    end
    total = total + duration;
end
end
