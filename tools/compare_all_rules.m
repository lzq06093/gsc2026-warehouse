function folder = compare_all_rules(input,indices,gateFile)
%COMPARE_ALL_RULES Score synthetic orders and optionally replay the recorded gate CSV.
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
folder = fullfile(root,'out',"all-rules-"+indices(1)+"-"+stamp+"-JST");
rap.claimAnalysisOutput(folder);
fprintf('Output: %s\n',folder);
fid = fopen(fullfile(folder,'observed.jsonl'),'wb');
assert(fid>0);
finish = onCleanup(@() fclose(fid));
if nargin>2
    recorded(fid,gateFile,folder);
end
start = tic;
for k = indices
    q = jsondecode(raw(k));
    assert(q.index==k && strcmp(q.label,'synthetic'),'test:PoolInput','Wrong synthetic index.');
    a = q.table;
    count = reshape(a.counts,1,[]);
    cost = reshape(a.costs,1,[]);
    picks = rap.poolChoices(count,cost,a.free);
    more = rap.allRules(count,cost,a.free);
    rap.auditAllRules(count,cost,a.free,picks,more);
    assert(isequal(more,a.additional) && isequal(picks,a.choices),'test:PoolInput','Table mismatch at %d.',k);
    order = rap.pilotBoxes(reshape(q.boxes,[],5),k);
    b = rap.budgetExperiment(order,k,true,true);
    rap.auditPoolBudget(b,k,numel(order.boxes),true);
    for j = 1:4
        actual = b.pools(j).choices;
        expected = q.expected.choices(j);
        assert(isequal(actual.columns,expected.columns) && isequal(actual.basis,expected.basis) && ...
            all(abs(actual.picks-expected.picks)<=1e-12,'all'),'test:PoolInput','Order %d, rate %d.',k,j);
        added = b.pools(j).additional;
        expect = q.expected.additional(j);
        assert(isequal(added.columns,expect.columns) && all(abs(added.picks-expect.picks)<=1e-12,'all'), ...
            'test:PoolInput','All-rules order %d, rate %d.',k,j);
    end
    line = struct('index',k,'label',"synthetic",'choices',picks,'additional',more,'result',b);
    fprintf(fid,'%s\n',jsonencode(line));
    if mod(k,25)==0 || k==indices(end)
        fprintf('Orders through %d of %d, %.3f seconds\n',k,indices(end),toc(start));
    end
end
end

function recorded(fid,file,folder)
raw = fileread(file,Encoding="UTF-8");
assert(rap.gate4Hash(raw)=="5df07947ec4e8a75e02d1de10403dbf638541637fd1c3894a2ec2f4aff51a82a", ...
    'test:PoolGate','The Gate 1 candidate report differs.');
lines = splitlines(string(raw));
lines(lines=="") = [];
assert(numel(lines)==3401 && lines(1)=="gateIndex,configId,pallets,erc", ...
    'test:PoolGate','Wrong gate roster.');
entries = split(lines(2:end),",");
[~,cfg] = rap.frozenSettings();
costs = zeros(200,5,4);
for i = 1:200
    z = entries(17*(i-1)+(1:17),:);
    assert(all(str2double(z(:,1))==i) && isequal(z(:,2).',[cfg.configId]), ...
        'test:PoolGate','Gate index or frozen column order.');
    count = str2double(z(:,3)).';
    cost = str2double(z(:,4)).';
    bound = max(count);
    picks = rap.poolChoices(count,cost,bound);
    more = rap.allRules(count,cost,bound);
    rap.auditAllRules(count,cost,bound,picks,more);
    for cap = 1:4
        idx = 2*cap;
        costs(i,:,cap) = [more.picks(idx-1,5) picks.picks(idx,5) picks.picks(idx-1,5) ...
            cost(picks.basis(cap,1)) more.picks(idx,5)];
    end
    row = struct('label',"exploratory",'index',i,'counts',count,'costs',cost,'choices',picks,'additional',more);
    fprintf(fid,'%s\n',jsonencode(row));
end
plan = rap.analysisPlan();
ids = ["E2AllRules" "E2AddB2" "E2VsB1" "E2Equal13"];
evidence = zeros(16,12);
for cap = 1:4
    for k = 1:4
        spec = plan.allRulesAmendment.contrasts.(ids(k));
        r = rap.pairedSummary(costs(:,1,cap),costs(:,k+1,cap),spec.seed,spec.confidence);
        evidence(4*(cap-1)+k,:) = [cap k r.n r.mean r.better spec.confidence r.percentile r.bca r.studentized];
    end
end
out = fopen(fullfile(folder,'gate_intervals.json'),'wb');
assert(out>0);
release = onCleanup(@() fclose(out));
fprintf(out,'%s\n',jsonencode(evidence));
fprintf('Gate 1 exploratory 200 recorded orders, 3 percent, all four caps.\n');
end
