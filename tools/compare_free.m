function folder = compare_free(file,indices)
%COMPARE_FREE Replay a fixed subset of the 1000 independent synthetic decks.
%   Inputs - Private reference JSONL and increasing one-based indices.
%   Outputs - A fresh directory with the MATLAB receipts.
%   Units - mm, seconds and transfers.
%   Errors - test:FreeInput or test:FreeMismatch on a bad example.
root = fileparts(fileparts(mfilename('fullpath')));
before = path;
restore = onCleanup(@() path(before));
addpath(fullfile(root,'src'));
raw = readlines(file,Encoding="UTF-8",EmptyLineRule="skip");
if nargin<2
    indices = 1:numel(raw);
end
assert(numel(raw)==1000 && isrow(indices) && ~isempty(indices) && all(diff(indices)>0) ...
    && all(indices==fix(indices) & indices>=1 & indices<=numel(raw)),'test:FreeInput','Invalid subset.');
stamp = string(datetime('now',TimeZone="Asia/Tokyo",Format="yyyyMMdd-HHmmss-SSS"));
folder = fullfile(root,'out',"free-"+indices(1)+"-"+indices(end)+"-"+stamp+"-JST");
rap.claimAnalysisOutput(folder);
fprintf('Output: %s\n',folder);
fid = fopen(fullfile(folder,'observed.jsonl'),'wb');
assert(fid>0);
finish = onCleanup(@() fclose(fid));
start = tic;
for k = indices
    x = jsondecode(raw(k));
    assert(x.index==k,'test:FreeInput','Sequence mismatch.');
    ids = reshape(x.ids,1,[]);
    [base,L] = rap.repairExample(x.rows,ids);
    free = rap.rebuildFree(L);
    summary = rap.repairBound(numel(L.boxes),numel(ids),base.local.moves,base.local.manual);
    r = struct('index',k,'local',base.local,'free',free,'comparison',summary);
    fprintf(fid,'%s\n',jsonencode(r));
    for role = ["local" "free"]
        fields = ["trace" "moves" "seconds" "minMarginMm" "manual" "restoreFailed" "added"];
        if role=="free"
            fields = [fields "targets" "trials"];
        end
        for name = fields
            a = r.(role).(name);
            b = x.(role).(name);
            if isvector(b) && isrow(a)
                b = b(:).';
            end
            assert((isempty(a) && isempty(b)) || (isequal(size(a),size(b)) && all(abs(a-b)<=1e-7,'all')), ...
                'test:FreeMismatch','Example %d %s %s',k,role,name);
        end
    end
    assert(free.stage==string(x.free.stage) && free.reason==string(x.free.reason) && ...
        isequal(summary,x.comparison),'test:FreeMismatch','Example %d disposition or charge.',k);
    if mod(k,25)==0 || k==indices(end)
        fprintf('Free comparison through %d, elapsed %.3f seconds\n',k,toc(start));
    end
end
end
