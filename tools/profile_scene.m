function folder = profile_scene(baseline)
%PROFILE_SCENE Profile a fixed synthetic replay, then measure alternating warm pairs.
% Run in a fresh MATLAB session. This clears the session profiler.
root = fileparts(fileparts(mfilename('fullpath')));
prior = path;
restore = onCleanup(@() path(prior));
[ok,where] = fileattrib(baseline);
assert(ok && where.directory,'scene:BenchmarkSource','Missing local comparison folder.');
addpath(fullfile(root,'src'),fullfile(root,'tests'),where.Name);
source = scene_baseline(where.Name);
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"profile-"+string(stamp)+"-JST");
assert(~isfolder(folder) && ~isfile(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
a = jsondecode(fileread(fullfile(root,'tests','fixtures','island_film.json')));
map = rap.warehouseMap("islands");
[W,~,~] = exercise(map,a.cases);
assert(numel(W.log)==648 && numel(W.jobs)==125 && W.timeS==1800);
times = {0:W.timeS,unique([W.log.timeS]),[0 1 4 5 12 33 298 430 600 777 888 1789 1800]};
names = ["dense" "events" "sparse"];
for n = 1:numel(times)
    [~,proof(n)] = paired(W,times{n},true);
    proof(n).mode = names(n);
end
turnOff = onCleanup(@() profile('off'));
for whichReader = 1:2
    profile clear
    profile on
    if whichReader==1
        s = before59.warehouseScene(W,times{1});
    else
        s = rap.warehouseScene(W,times{1});
    end
    profile off
    assert(rap.gate4Hash(jsonencode(s))==proof(1).digest);
    showProfile(profile('info'),whichReader);
end
profile clear
runs = 8;
rows = zeros(runs,8);
for k = 1:runs
    [again,rows(k,1),rows(k,2)] = exercise(map,a.cases);
    assert(isequaln(again.log,W.log) && isequaln(again.paths,W.paths) && ...
        isequaln(again.deckLog,W.deckLog) && isequaln(again.requests,W.requests));
    for n = 1:numel(times)
        [elapsed,check] = paired(again,times{n},mod(k,2)==1);
        assert(check.digest==proof(n).digest && check.bytes==proof(n).bytes);
        rows(k,2*n+(1:2)) = elapsed;
    end
    fprintf('Pair %d %s\n',k,mat2str(rows(k,:),7));
end
output = struct('version',string(version('-release')),'old',rap.gate4Hash(fileread(source)), ...
    'current',rap.gate4Hash(fileread(which('rap.warehouseScene'))),'cases',proof, ...
    'seconds',rows,'oldFirst',logical(mod(1:runs,2)));
h = fopen(fullfile(folder,'paired.json'),'wt','n','UTF-8');
assert(h>=0);
close = onCleanup(@() fclose(h));
fprintf(h,'%s\n',jsonencode(output));
fprintf('Median %s\n',mat2str(median(rows,1),7));
end

function [W,simulation,checks] = exercise(map,caseRow)
% decodeCase installs a stateful handler. Each run gets its own input instance.
[in,opts] = twoArmTest.decodeCase(caseRow);
started = tic;
W = rap.runWarehouse(map,in,opts);
simulation = toc(started);
started = tic;
issues = rap.auditIslands(map,in,opts.recalls,opts.labels,W);
traffic = rap.auditTraffic(map,W);
checks = toc(started);
assert(isempty(issues) && isempty(traffic));
end

function [elapsed,proof] = paired(W,t,oldFirst)
if oldFirst
    start = tic;
    a = before59.warehouseScene(W,t);
    first = toc(start);
    start = tic;
    b = rap.warehouseScene(W,t);
    second = toc(start);
else
    start = tic;
    b = rap.warehouseScene(W,t);
    second = toc(start);
    start = tic;
    a = before59.warehouseScene(W,t);
    first = toc(start);
end
elapsed = [first second];
left = jsonencode(a);
right = jsonencode(b);
assert(isequaln(a,b) && isequal(unicode2native(left,'UTF-8'),unicode2native(right,'UTF-8')), ...
    'scene:BenchmarkMismatch','A scene or a serialized byte changed.');
proof = struct('samples',numel(t),'bytes',numel(unicode2native(left,'UTF-8')), ...
    'digest',rap.gate4Hash(left),'mode',"");
end

function showProfile(p,index)
f = p.FunctionTable;
own = arrayfun(@(x) x.TotalTime-sum([x.Children.TotalTime]),f);
[~,order] = sort(own,'descend');
fprintf('Profile %d\n',index);
for i = reshape(order(1:min(end,8)),1,[])
    fprintf('%s exclusive %.6f inclusive %.6f calls %d\n',f(i).FunctionName,own(i),f(i).TotalTime,f(i).NumCalls);
    if ~isempty(f(i).ExecutedLines)
        lines = sortrows(f(i).ExecutedLines,-3);
        fprintf('Lines %s\n',mat2str(lines(1:min(end,4),:),7));
    end
end
end
