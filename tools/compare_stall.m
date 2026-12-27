function folder = compare_stall(pathName,indices)
%COMPARE_STALL Replay each numbered selection and keep the observed traces.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
input = readlines(pathName,EmptyLineRule="skip",Encoding="UTF-8");
if nargin<2
    indices = 1:numel(input);
end
assert(isrow(indices) && ~isempty(indices) && all(diff(indices)>0));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"stall-"+string(indices(1))+"-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
fid = fopen(fullfile(folder,'observed.jsonl'),'wt','n','UTF-8');
assert(fid>=0);
closer = onCleanup(@() fclose(fid));
timer = tic;
used = 0;
miss = 0;
source = [];
for k = indices
    row = jsondecode(input(k));
    assert(row.number==k);
    if string(row.family)=="large" && isempty(source)
        source = rap.tuningOrders(50);
    end
    try
        [d,w] = rap.stallCase(row,source);
        p = d.progress;
        ref = row.progress;
        assert(isequal(p.quietS,ref.quietS) && isequal(p.startS,ref.startS) && isequal(p.endS,ref.endS) && ...
            isequal(p.movingS,ref.movingS) && isequal(p.flags(:),ref.flags(:)) && ...
            isequal(p.robots(:),string(ref.robots(:))) && isequal(p.belts(:),string(ref.belts(:))), ...
            'test:StallProgress','Progress report mismatch.');
        if ~all(d.faultChecks) || any(d.progress.flags)
            disp(d.checks);
            error('test:Stall','Inventory, timeline or progress check failed.');
        end
        result = struct('number',k,'data',d);
    catch ex
        miss = miss+1;
        fprintf('ERROR case=%d family=%s index=%d %s %s\n',k,row.family,row.index,ex.identifier,ex.message);
        for loc = ex.stack.'
            fprintf('%s-%d ',loc.name,loc.line);
        end
        fprintf('\n');
        result = struct('number',k,'error',ex.identifier);
    end
    fprintf(fid,'%s\n',jsonencode(result));
    used = used+1;
    if mod(used,25)==0 || k==indices(end) || string(row.family)=="large"
        fprintf('STALL count=%d failed=%d seconds=%.3f\n',used,miss,toc(timer));
    end
end
assert(miss==0,'test:Stall','%d selections did not validate.',miss);
end
