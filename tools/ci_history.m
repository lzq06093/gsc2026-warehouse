function ci_history(work)
%CI_HISTORY Rebuild exactly the three authorized v35 scenarios needed for S17.
%   Inputs - No argument in the manual job. A separate local scratch root may be used for rehearsal.
%   Outputs - Three unexported S9 observations for the independent projection and checksum step.
%   Units - Gate ranks, millimetres, kilograms and model seconds.
%   Errors - test:HistoryContext, test:HistoryRoster or test:HistoryProbe.
here = fileparts(fileparts(mfilename('fullpath')));
if nargin==0
    assert(isunix && ~ismac && strcmp(version('-release'),'2026b') && ...
        strcmp(getenv('GITHUB_ACTIONS'),'true') && strcmp(getenv('GITHUB_EVENT_NAME'),'workflow_dispatch'), ...
        'test:HistoryContext','Manual E7 job required.');
    work = fullfile(here,'out','ci','work');
else
    assert(ispc && ~strcmp(getenv('GITHUB_ACTIONS'),'true') && ...
        strcmp(work,fullfile(here,'out','autopilot','v66-history')), ...
        'test:HistoryContext','Use the independent Windows history rehearsal only.');
end
root = fullfile(work,'history','p1');
home = pwd;
base = path;
guard = onCleanup(@()restore(home,base));
cd(root);
addpath(fullfile(root,'src'),'-begin');
assert(strcmp(which('rap.probeS9'),fullfile(root,'src','+rap','probeS9.m')) && ...
    strcmp(which('rap.makeOrder'),fullfile(root,'src','+rap','makeOrder.m')), ...
    'test:HistoryContext','Expected the historical package.');
reg = rap.stageRegistry();
s = reg.stages([reg.stages.name]=="S9");
assert(reg.codeVersion=="v35" && s.computeVersion=="c3b1eaf4a9f9d47c8" && rap.flowAttempts()=="gate", ...
    'test:HistoryContext','Wrong frozen S9 source.');
bank = jsondecode(fileread(fullfile(root,'out','selected.json'),Encoding="UTF-8"));
assert(isequal([bank.rank],[4:8 13:17 49:53]),'test:HistoryRoster','The gate window has changed.');
% Index by global rank. Only the 15 authorized slots have cartons.
for k = 1:numel(bank)
    v = bank(k).boxes;
    n = size(v,1);
    x = struct('orderId',"sample",'destination',"Test",'boxCount',n,'firstBox',1, ...
        'articles',compose("A%04d",(1:n).'),'articleIndex',v(:,5), ...
        'dimensionsMm',v(:,1:3),'weightKg',v(:,4));
    a = rap.makeOrder(x,"sample",50+bank(k).rank,0.03);
    if k==1
        empty = a;
        empty.boxes = empty.boxes([]);
        orders = repmat(empty,1,60);
    end
    orders(bank(k).rank) = a;
end
folder = fullfile(root,'out','replay');
assert(~isfolder(folder),'test:HistoryContext','History rehearsal already exists.');
mkdir(folder);
for k = [2 5 17]
    name = compose("f%02d",k);
    ref = jsondecode(fileread(fullfile(root,'out','flow-reference',name+".json"),Encoding="UTF-8"));
    ranks = 1+mod(3*(k-1)+(0:4),60);
    assert(all(ismember(ranks,[bank.rank])) && ref.plan.index==k && s.jobs(k)==name, ...
        'test:HistoryRoster','Unexpected input or solver job.');
    row = rap.probeS9(name,folder,@()orders,ref);
    assert(row.status=="passed",'test:HistoryProbe','v35 probe %s failed.',name);
    output = fullfile(folder,compose("g%02d.json",k));
    fid = fopen(output,'wb');
    assert(fid>0,'test:HistoryProbe','Cannot write private history.');
    finish = onCleanup(@()fclose(fid));
    fprintf(fid,'%s\n',jsonencode(row));
    clear finish
    fprintf('v35 %s measured in %.3f seconds.\n',name,row.seconds);
end
end

function restore(home,base)
cd(home);
path(base);
end
