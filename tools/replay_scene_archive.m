function folder = replay_scene_archive(archive,baseline,indices)
%REPLAY_SCENE_ARCHIVE Project the existing 20 switch-off records at all event times.
% Does not schedule a move, load orders or rerun a gate.
if nargin<3
    indices = 1:20;
end
assert(isrow(indices) && ~isempty(indices) && all(diff(indices)>0) && all(ismember(indices,1:20)));
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
[ok,where] = fileattrib(baseline);
assert(ok && where.directory,'scene:BenchmarkSource','Missing comparison folder.');
addpath(fullfile(root,'src'),where.Name);
scene_baseline(where.Name);
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"scene-archive-"+string(stamp)+"-JST");
assert(~isfolder(folder) && ~isfile(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
map = rap.warehouseMap("islands");
h = fopen(fullfile(folder,'archive.jsonl'),'wt','n','UTF-8');
assert(h>=0);
close = onCleanup(@() fclose(h));
for i = indices
    started = tic;
    pathIn = fullfile(archive,compose("f%02d-off.json",i));
    source = fileread(pathIn,Encoding="UTF-8");
    data = jsondecode(source);
    W = project(map,data);
    ticks = unique([W.log.timeS]);
    assert(numel(ticks)==data.checks.ticks && numel(W.log)==data.checks.events);
    prior = before59.warehouseScene(W,ticks);
    actual = rap.warehouseScene(W,ticks);
    assert(isequaln(prior,actual) && all(sum(vertcat(actual.counts),2)==numel(W.ids)), ...
        'scene:BenchmarkMismatch','Scene projection changed in archive %d.',i);
    a = jsonencode(prior);
    b = jsonencode(actual);
    assert(isequal(unicode2native(a,'UTF-8'),unicode2native(b,'UTF-8')), ...
        'scene:BenchmarkMismatch','Scene bytes changed in archive %d.',i);
    receipt = struct('index',i,'source',rap.gate4Hash(source),'events',numel(W.log),'samples',numel(ticks), ...
        'bytes',numel(unicode2native(a,'UTF-8')),'before',rap.gate4Hash(a),'after',rap.gate4Hash(b));
    fprintf(h,'%s\n',jsonencode(receipt));
    fprintf('Archive %d ticks %d elapsed %.3f\n',i,numel(ticks),toc(started));
end
end

function w = project(map,d)
w = struct('twoArms',true,'map',map,'timeS',d.report.endS,'ids',string(d.ids(:).'));
entries = split(string(d.events(:)),"|");
assert(size(entries,2)==9 && numel(d.tracks)==size(map.robots,1));
plain = ["OrderArrival" "BoxArrival" "RobotFailure" "RobotRecovery" "RecallRequest"];
types = entries(:,3);
kind = types;
basic = ismember(types,plain);
kind(basic) = "";
types(~basic) = "TaskCompletion";
col = @(x) num2cell(x(:).');
w.log = struct('timeS',col(str2double(entries(:,2))),'type',col(types),'kind',col(kind), ...
    'robotId',col(entries(:,4)),'boxId',col(entries(:,5)),'palletId',col(entries(:,6)), ...
    'place',col(entries(:,8)),'outcome',col(entries(:,9)));
w.deckLog = repmat(struct('timeS',0,'palletId',"",'why',"",'boxes',[]),1,numel(d.decks));
for k = 1:numel(d.decks)
    parts = split(string(d.decks{k}),"|");
    w.deckLog(k).timeS = str2double(parts(1));
    w.deckLog(k).palletId = parts(2);
    w.deckLog(k).why = parts(3);
    w.deckLog(k).boxes = struct('boxId',col(extractBefore(parts(5:end),",")));
end
w.armCalls = d.calls;
if iscell(w.armCalls)
    w.armCalls = [w.armCalls{:}];
end
w.requests = reshape(d.requests,1,[]);
if isempty(w.requests)
    w.requests = struct('boxId',{},'timeS',{},'endedS',{});
end
w.paths = cell(1,numel(d.tracks));
steps = [0 -1;-1 0;0 0;1 0;0 1];
for k = 1:numel(d.tracks)
    code = d.tracks{k};
    assert(~isempty(regexp(code,'^([1-9][0-9]*[SW.EN])+$','once')));
    lengths = str2double(regexp(code,'[0-9]+','match'));
    [found,dirs] = ismember(code(isletter(code) | code=='.'),'SW.EN');
    assert(all(found) && sum(lengths)==w.timeS);
    moves = repelem(steps(dirs,:),lengths,1);
    w.paths{k} = cumsum([map.robots(k,:);moves],1);
end
end
