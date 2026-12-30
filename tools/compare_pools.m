function folder = compare_pools(input,indices,gateFile)
%COMPARE_POOLS Score synthetic orders and optionally replay the recorded gate CSV.
%   Inputs - Private synthetic JSONL, increasing indices and optional original Gate 1 table.
%   Outputs - A fresh comparison directory. Gate rows are labelled exploratory.
%   Units - Cartons, pallets, expected moves and seconds.
%   Errors - test:PoolInput or test:PoolGate if evidence is missing or incorrect.
root = fileparts(fileparts(mfilename('fullpath')));
previous = path;
restore = onCleanup(@() path(previous));
addpath(fullfile(root,'src'));
raw = readlines(input,Encoding="UTF-8",EmptyLineRule="skip");
assert(numel(raw)==1000 && isrow(indices) && ~isempty(indices) && all(diff(indices)>0) && ...
    all(indices==fix(indices) & indices>=1 & indices<=1000),'test:PoolInput','Synthetic input roster.');
stamp = string(datetime('now',TimeZone="Asia/Tokyo",Format="yyyyMMdd-HHmmss-SSS"));
folder = fullfile(root,'out',"pools-"+indices(1)+"-"+stamp+"-JST");
rap.claimAnalysisOutput(folder);
fprintf('Output: %s\n',folder);
fid = fopen(fullfile(folder,'observed.jsonl'),'wb');
assert(fid>0);
finish = onCleanup(@() fclose(fid));
if nargin>2
    recorded(fid,gateFile);
end
start = tic;
for k = indices
    q = jsondecode(raw(k));
    assert(q.index==k && strcmp(q.label,'synthetic'),'test:PoolInput','Wrong synthetic index.');
    a = q.table;
    count = reshape(a.counts,1,[]);
    cost = reshape(a.costs,1,[]);
    picks = rap.poolChoices(count,cost,a.free);
    rap.auditPools(count,cost,a.free,picks);
    assert(isequal(picks,a.choices),'test:PoolInput','Table mismatch at %d.',k);
    order = rap.pilotBoxes(reshape(q.boxes,[],5),k);
    b = rap.budgetExperiment(order,k,true);
    rap.auditPoolBudget(b,k,numel(order.boxes));
    for j = 1:4
        actual = b.pools(j).choices;
        expected = q.expected.choices(j);
        assert(isequal(actual.columns,expected.columns) && isequal(actual.basis,expected.basis) && ...
            all(abs(actual.picks-expected.picks)<=1e-12,'all'),'test:PoolInput','Order %d, rate %d.',k,j);
    end
    line = struct('index',k,'label',"synthetic",'choices',picks,'result',b);
    fprintf(fid,'%s\n',jsonencode(line));
    if mod(k,25)==0 || k==indices(end)
        fprintf('Orders through %d of %d, %.3f seconds\n',k,indices(end),toc(start));
    end
end
end

function recorded(fid,file)
raw = fileread(file,Encoding="UTF-8");
assert(rap.gate4Hash(raw)=="5df07947ec4e8a75e02d1de10403dbf638541637fd1c3894a2ec2f4aff51a82a", ...
    'test:PoolGate','The Gate 1 candidate report differs.');
lines = splitlines(string(raw));
lines(lines=="") = [];
assert(numel(lines)==3401 && lines(1)=="gateIndex,configId,pallets,erc", ...
    'test:PoolGate','Wrong gate roster.');
entries = split(lines(2:end),",");
[~,cfg] = rap.frozenSettings();
for i = 1:200
    z = entries(17*(i-1)+(1:17),:);
    assert(all(str2double(z(:,1))==i) && isequal(z(:,2).',[cfg.configId]), ...
        'test:PoolGate','Gate index or frozen column order.');
    count = str2double(z(:,3)).';
    cost = str2double(z(:,4)).';
    bound = max(count);
    picks = rap.poolChoices(count,cost,bound);
    rap.auditPools(count,cost,bound,picks);
    row = struct('label',"exploratory",'index',i,'counts',count,'costs',cost,'choices',picks);
    fprintf(fid,'%s\n',jsonencode(row));
end
fprintf('Gate 1 exploratory 200 recorded orders, 3 percent, all four caps.\n');
end
