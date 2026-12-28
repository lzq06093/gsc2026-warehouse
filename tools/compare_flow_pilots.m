function folder = compare_flow_pilots(input,indices)
%COMPARE_FLOW_PILOTS Replay anonymous synthetic schedules with no reference output.
root = fileparts(fileparts(mfilename('fullpath')));
prior = path;
restore = onCleanup(@() path(prior));
addpath(fullfile(root,'src'));
raw = readlines(input,Encoding="UTF-8",EmptyLineRule="skip");
assert(isrow(indices) && ~isempty(indices) && all(diff(indices)>0) && ...
    indices(1)>=1 && indices(end)<=numel(raw) && all(indices==fix(indices)));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"warehouse-pilot-"+indices(1)+"-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
file = fopen(fullfile(folder,'observed.jsonl'),'wt','n','UTF-8');
assert(file>=0);
close = onCleanup(@() fclose(file));
clock = tic;
bad = 0;
for i = indices
    x = jsondecode(raw(i));
    assert(x.index==i);
    try
        data = trial(x);
    catch ex
        data = struct('index',i,'error',string(ex.identifier));
        fprintf(2,'Synthetic %d: %s\n',i,getReport(ex,'extended','hyperlinks','off'));
        bad = bad+1;
    end
    fprintf(file,'%s\n',jsonencode(data));
    if mod(i,50)<=1 || i==indices(end)
        fprintf('pilot %d bad=%d elapsed=%.3f\n',i,bad,toc(clock));
    end
end
assert(~bad,'test:FlowPilots','%d errors',bad);
end

function row = trial(x)
for j = 1:5
    b = x.cargo(x.cargo(:,1)==j,2:end);
    groups(j) = rap.pilotBoxes([b ones(size(b,1),1)],j);
end
[in,opts,meta] = rap.flowPilotInput(reshape(x.control,1,[]),groups);
opts.supply = string(x.method);
row.index = x.index;
[row.primary,row.plain,W] = rap.flowObservation(in,opts,meta);
assert(~ismember(row.primary.status,["invalid" "error"]),'test:Trial','Bad baseline.');
if x.position>0 && row.primary.status=="ok"
    row.targets = rap.flowPilotTargets(rap.flowDwell(W,meta.plan.knownS),W.owner,meta.control(end));
    choice = row.targets(x.position,:);
    if choice(3)>0
        opts.recalls = struct('boxId',W.ids(choice(3)),'timeS',choice(6));
        [row.secondary,row.recall] = rap.flowObservation(in,opts,meta);
        assert(~ismember(row.secondary.status,["invalid" "error"]),'test:Trial','Bad recall.');
    end
end
end
