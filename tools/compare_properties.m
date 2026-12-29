function folder = compare_properties(file,indices)
%COMPARE_PROPERTIES Compare paired simulations with the independent synthetic bank.
% Typical ranges are 1:500 and 501:1000 in separate local MATLAB sessions.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'),fullfile(root,'tests'));
lines = readlines(file,Encoding="UTF-8",EmptyLineRule="skip");
assert(numel(lines)==1000 && isnumeric(indices) && isrow(indices) && ~isempty(indices) && ...
    all(ismember(indices,1:numel(lines))) && all(diff(indices)>0),'test:PropertyBank','Invalid selection.');
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"properties-"+string(indices(1))+"-"+string(stamp)+"-JST");
assert(~isfolder(folder) && ~isfile(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
m = rap.warehouseMap("islands");
h = fopen(fullfile(folder,'results.jsonl'),'wt','n','UTF-8');
assert(h>=0);
close = onCleanup(@() fclose(h));
started = tic;
counts = zeros(5,4);
for k = 1:numel(indices)
    i = indices(k);
    x = jsondecode(lines(i));
    assert(x.index==i,'test:PropertyBank','Wrong pair index.');
    try
        [a,b,used] = propertyTest.evaluate(m,x);
        facts = rap.propertyPair(string(x.kind),x.value,a,b,used);
        assert(isequal(facts,x.facts(:).'),'test:PropertyBank','Independent prediction differs.');
    catch problem
        fprintf('Disagreement at %d: %s\n',i,problem.identifier);
        rethrow(problem)
    end
    result = struct('index',i,'digest',rap.gate4Hash(lines(i)),'facts',facts,'checked',true,'reserved',used, ...
        'original',capture(a),'variant',capture(b));
    fprintf(h,'%s\n',jsonencode(result));
    g = 1+mod(i-1,5);
    counts(g,:) = counts(g,:)+[1 facts(1) facts(2) sum(facts(3:4))];
    if mod(k,25)==0 || k==numel(indices)
        fprintf('Compared %d / %d pairs in %.3f s\n',k,numel(indices),toc(started));
    end
end
fprintf('Pairs, literal, predicted, events %s\n',mat2str(counts));
end

function out = capture(w)
% Export actual MATLAB observations for a separate read-only Python replay.
out.events = cell(1,numel(w.log));
for k = 1:numel(w.log)
    e = w.log(k);
    kind = e.kind;
    if kind==""
        kind = e.type;
    end
    outcome = e.outcome;
    if outcome=="done"
        outcome = "";
    end
    number = str2double(extractAfter(e.eventId,3));
    assert(number>=1 && e.eventId=="ev-"+compose("%06d",number),'test:PropertyBank','Event identifier.');
    out.events{k} = join([string([number e.timeS]) kind e.robotId e.boxId e.palletId e.orderId e.place outcome],"|");
end
out.jobs = cell(1,numel(w.jobs));
for k = 1:numel(w.jobs)
    a = w.jobs(k);
    times = [a.assignedS a.pickedS a.droppedS];
    out.jobs{k} = join([a.kind string(a.robot) a.boxId string([a.fromCell a.toCell times]) a.fromPlace a.toPlace],"|");
end
out.tracks = cell(1,numel(w.paths));
for k = 1:numel(w.paths)
    path = w.paths{k};
    steps = diff(path,1,1);
    assert(isequal(path(1,:),w.map.robots(k,:)) && size(steps,1)==w.timeS && all(sum(abs(steps),2)<=1));
    letters = 'SW.EN';
    symbols = letters(3+steps(:,1)+2*steps(:,2));
    start = [1 find(diff(double(symbols))~=0)+1];
    count = diff([start numel(symbols)+1]);
    out.tracks{k} = join(string(count)+string(cellstr(symbols(start).')).',"");
end
end
