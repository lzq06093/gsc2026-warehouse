function folder = compare_ample(file,indices)
%COMPARE_AMPLE Compare synthetic repair motions, then emit timing evidence.
root = fileparts(fileparts(mfilename('fullpath')));
prior = path;
restore = onCleanup(@() path(prior));
addpath(fullfile(root,'src'));
data = readlines(file,Encoding="UTF-8",EmptyLineRule="skip");
if nargin<2
    indices = 1:numel(data);
end
assert(isrow(indices) && ~isempty(indices) && all(diff(indices)>0));
stamp = string(datetime('now',TimeZone="Asia/Tokyo",Format="yyyyMMdd-HHmmss-SSS"));
folder = fullfile(root,'out',"ample-"+indices(1)+"-"+stamp+"-JST");
rap.claimAnalysisOutput(folder);
fprintf('Output: %s\n',folder);
fid = fopen(fullfile(folder,'observed.jsonl'),'wt','n','UTF-8');
assert(fid>0);
closeFile = onCleanup(@() fclose(fid));
start = tic;
total = zeros(1,4);
for index = indices
    a = jsondecode(data(index));
    assert(a.index==index);
    r = rap.repairExample(a.rows,a.ids(:).',true);
    fprintf(fid,'%s\n',jsonencode(struct('index',index,'plans',r)));
    for key = ["rebuild" "restore" "local" "rebuildAmple"]
        for name = ["moves" "seconds" "added" "manual" "minMarginMm" "restoreFailed" "trace"]
            x = r.(key).(name);
            y = a.expected.(key).(name);
            assert(isequal(size(x),size(y)) && all(abs(x-y)<=1e-7,'all'), ...
                'test:Ample','Sample %d differs in %s.%s.',index,key,name);
        end
    end
    p = r.rebuildAmple;
    total = total+[1 p.moves p.manual r.rebuild.manual];
    if mod(total(1),25)==0 || index==indices(end)
        fprintf('AMPLE cases=%d moves=%d handoffs=%d original=%d seconds=%.3f\n',total,toc(start));
    end
end
end
