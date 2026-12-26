function [folder,summary] = compare_islands(file,indices,sceneFile,offset)
%COMPARE_ISLANDS Compare an external synthetic corpus or one disjoint part.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'),fullfile(root,'tests'));
started = jst();
timer = tic;
raw = jsondecode(fileread(file,Encoding="UTF-8"));
cases = raw.cases;
if nargin<2
    indices = 1:numel(cases);
end
assert(isrow(indices) && ~isempty(indices) && all(diff(indices)>0) && ...
    all(indices>=1 & indices<=numel(cases) & indices==fix(indices)));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"islands-"+string(numel(cases))+"-"+string(indices(1))+"-"+string(stamp)+"-JST");
assert(~isfolder(folder) && ~isfile(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
fid = fopen(fullfile(folder,'cases.jsonl'),'wt','n','UTF-8');
assert(fid>=0);
closeFile = onCleanup(@() fclose(fid));
map = rap.warehouseMap("islands");
summary = struct('startedJST',started,'tested',0,'matched',0,'errors',0,'mismatches',0, ...
    'events',0,'jobs',0,'recoveriesLast',0,'trafficIssues',0,'auditIssues',0);
projection = nargin>=3;
if projection
    assert(nargin==4 && isscalar(offset) && offset>=0 && offset==fix(offset));
    lines = readlines(sceneFile,Encoding="UTF-8",EmptyLineRule="skip");
    assert(numel(lines)==200*21);
    summary.sceneCases = 0;
    summary.sceneSamples = 0;
end
for k = indices
    if iscell(cases)
        a = cases{k};
    else
        a = cases(k);
    end
    item = struct('number',k,'name',a.name,'status',"matched",'reason',"", ...
        'events',0,'jobs',0,'trafficIssues',0,'recoveriesLast',0,'auditIssues',0);
    one = tic;
    try
        [in,opts] = twoArmTest.decodeCase(a);
        % The configured slot limit is part of the auditor's input map.
        map.slotCount = opts.slotCount;
        a.report.doorArms = reshape(a.report.doorArms,1,[]);
        a.report.rackArms = reshape(a.report.rackArms,1,[]);
        W = rap.runWarehouse(map,in,opts);
        item.events = numel(W.log);
        item.jobs = numel(W.jobs);
        item.recoveriesLast = double(W.log(end).type=="RobotRecovery");
        detail = strings(1,0);
        try
            twoArmTest.checkCase(map,a,W,in,opts);
            if projection && k+offset<=996 && mod(k+offset-1,5)==0
                first = 1+21*((k+offset-1)/5);
                n = rap.checkSceneSamples(W,string(a.name),lines(first:first+20));
                assert(n==20);
                summary.sceneSamples = summary.sceneSamples+n;
                summary.sceneCases = summary.sceneCases+1;
            end
        catch ex
            if ~startsWith(ex.identifier,'test:') && ~strcmp(ex.identifier,'MATLAB:assertion:failed')
                rethrow(ex);
            end
            detail(end+1) = diagnostic(ex)+" "+firstDifference(W,a);
        end
        proof = struct('log',W.log,'jobs',W.jobs,'deckLog',W.deckLog, ...
            'armCalls',W.armCalls,'problems',W.problems);
        issues = rap.auditIslands(map,in,opts.recalls,opts.labels,proof);
        item.auditIssues = numel(issues);
        if ~isempty(issues)
            detail(end+1) = "Audit: "+join(issues,", ");
        end
        traffic = rap.auditTraffic(map,W);
        item.trafficIssues = numel(traffic);
        if ~isempty(traffic)
            detail(end+1) = "Traffic: "+join(traffic,", ");
        end
        if ~isempty(detail)
            item.status = "mismatches";
            item.reason = join(detail," | ");
        end
    catch ex
        item.status = "errors";
        item.reason = diagnostic(ex);
    end
    item.seconds = toc(one);
    fprintf(fid,'%s\n',jsonencode(item));
    summary.tested = summary.tested+1;
    summary.(item.status) = summary.(item.status)+1;
    for key = ["events" "jobs" "trafficIssues" "recoveriesLast" "auditIssues"]
        summary.(key) = summary.(key)+item.(key);
    end
    if item.status~="matched"
        fprintf('Case %d %s %s %s\n',k,item.name,item.status,item.reason);
    end
    if mod(summary.tested,25)==0 || k==indices(end)
        fprintf('%s checked=%d matched=%d errors=%d mismatches=%d seconds=%.3f\n', ...
            jst(),summary.tested,summary.matched,summary.errors,summary.mismatches,toc(timer));
    end
end
clear closeFile
summary.seconds = toc(timer);
summary.endedJST = jst();
out = fopen(fullfile(folder,'summary.json'),'wt','n','UTF-8');
assert(out>=0);
finish = onCleanup(@() fclose(out));
fprintf(out,'%s\n',jsonencode(summary));
fprintf('%s\n',jsonencode(summary));
end

function when = jst()
when = string(datetime('now','TimeZone','Asia/Tokyo','Format','yyyy-MM-dd HH:mm:ss.SSS'));
end

function message = diagnostic(ex)
message = string(ex.identifier)+" "+string(ex.message);
if ~isempty(ex.stack)
    message = message+" at "+string(ex.stack(1).name)+" line "+string(ex.stack(1).line);
end
end

function reason = firstDifference(W,a)
reason = "All events agree.";
for k = 1:max(numel(W.log),numel(a.events))
    if k>numel(W.log) || k>numel(a.events)
        reason = "First missing or surplus event "+string(k);
        return
    end
    e = W.log(k);
    kind = e.kind;
    if kind==""
        kind = e.type;
    end
    outcome = e.outcome;
    if outcome=="done"
        outcome = "";
    end
    actual = join([string(str2double(extractAfter(e.eventId,3))) string(e.timeS) kind ...
        e.robotId e.boxId e.palletId e.orderId e.place outcome],"|");
    if actual~=string(a.events{k})
        reason = "First difference at event "+string(k)+": "+actual+" expected "+string(a.events{k});
        return
    end
end
end
