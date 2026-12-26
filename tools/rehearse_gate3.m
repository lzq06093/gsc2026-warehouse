function folder = rehearse_gate3(indices)
%REHEARSE_GATE3 Run only tuning orders in an isolated rehearsal tree.
if nargin<1
    indices = 1:20;
end
assert(isrow(indices) && ~isempty(indices) && all(ismember(indices,1:20)) && all(diff(indices)>0));
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"rehearsal-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
timer = tic;
orders = rap.tuningOrders(50);
fprintf('Rehearsal input ready after %.3f s\n',toc(timer));
for s = indices
    started = tic;
    try
        row = rap.flowCase(orders,s,"rehearsal");
        file = fullfile(folder,compose("f%02d.json",s));
        fid = fopen(file,'wt','n','UTF-8');
        assert(fid>=0);
        cleanup = onCleanup(@() fclose(fid));
        fprintf(fid,'%s\n',jsonencode(row));
        clear cleanup
        r = row.report;
        fprintf('Rehearsal %02d local=%s events=%d jobs=%d arm=%d seconds=%.3f total=%.3f\n', ...
            s,mat2str(double(row.conditions(1:5))),r.events,r.jobs,numel(row.calls),toc(started),toc(timer));
        if any(~row.conditions(1:5))
            disp(row.checks);
            disp(row.requests);
        end
    catch ex
        fprintf('Rehearsal %02d error %s\n',s,getReport(ex,'extended','hyperlinks','off'));
        rethrow(ex);
    end
end
end
