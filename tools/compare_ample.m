function folder = compare_ample(file,indices)
%COMPARE_AMPLE Compare synthetic motions or recheck force residuals without motion planning.
root = fileparts(fileparts(mfilename('fullpath')));
prior = path;
restore = onCleanup(@() path(prior));
addpath(fullfile(root,'src'));
if nargin==1 && (isequal(file,"balance") || isequal(file,'balance'))
    folder = balanceReceipt(root);
    return
end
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

function folder = balanceReceipt(root)
% Replay the 50 authorized tuning removal surveys, without repair policies.
stamp = string(datetime('now',TimeZone="Asia/Tokyo",Format="yyyyMMdd-HHmmss-SSS"));
folder = fullfile(root,'out',"balance-"+stamp+"-JST");
rap.claimAnalysisOutput(folder);
fprintf('Output: %s\n',folder);
fprintf('Max threads %d\n',maxNumCompThreads);
f = fopen(fullfile(folder,'balance.csv'),'wb');
assert(f>0);
finish = onCleanup(@() fclose(f));
count = 0;
for rank = 1:50
    order = rap.pilotOrder(compose("o%03d",rank));
    [~,decks] = rap.pilotPlan(order);
    rows = rap.removalSurvey(order,decks);
    assert(size(rows,1)==numel(order.boxes));
    for i = 1:size(rows,1)
        fprintf(f,'%d,%d,%d,%d,%d,%d,%d,%s\n',rank,rows(i,1),rows(i,2),rows(i,3), ...
            rows(i,4),rows(i,5),rows(i,6),num2hex(rows(i,7)));
    end
    count = count+size(rows,1);
    if mod(rank,10)==0
        fprintf('Balance pilot rank %d rows %d\n',rank,count);
    end
end
end
