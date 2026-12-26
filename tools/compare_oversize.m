function totals = compare_oversize(input,output)
%COMPARE_OVERSIZE Replay synthetic inputs and export observed histories only.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
assert(~isfile(output) && ~isfolder(output));
lines = readlines(input,Encoding="UTF-8",EmptyLineRule="skip");
assert(numel(lines)==2010);
fid = fopen(output,'wt','n','UTF-8');
assert(fid>=0);
closer = onCleanup(@() fclose(fid));
totals = zeros(1,4);
timer = tic;
for k = 1:numel(lines)
    row = jsondecode(lines(k));
    assert(row.index==k);
    [o,items] = rap.oversizeCase(row);
    issues = rap.auditOversize(items,o.map,o);
    assert(isempty(issues),'test:Aisle','Group %d rejected: %s.',k,join(issues));
    result = struct('index',k,'items',o.summary,'log',o.log,'legs',o.legs,'endS',o.endS, ...
        'busyS',o.busyS,'issues',issues);
    fprintf(fid,'%s\n',jsonencode(result));
    totals = totals+[1 numel(items) size(o.log,1) size(o.legs,1)];
    if mod(k,250)==0 || k==numel(lines)
        fprintf('AISLE groups=%d items=%d events=%d legs=%d seconds=%.3f\n',totals,toc(timer));
    end
end
end
