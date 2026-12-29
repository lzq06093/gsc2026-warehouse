function folder = compare_ci(inputs,indices)
%COMPARE_CI Reproduce synthetic histories and split each challenge log without loss.
if nargin<2
    indices = 1:1000;
end
assert(isvector(indices) && ~isempty(indices) && numel(unique(indices))==numel(indices) && all(ismember(indices,1:1000)));
indices = reshape(indices,1,[]);
root = fileparts(fileparts(mfilename('fullpath')));
original = path;
restore = onCleanup(@()path(original));
addpath(fullfile(root,'src'));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',sprintf('ci-check-%04d-%04d-%s-JST',indices(1),indices(end),stamp));
rap.claimAnalysisOutput(folder);
fprintf('Output: %s\n',folder);
f = fopen(fullfile(folder,'observed.jsonl'),'wb');
assert(f>=0);
guard = onCleanup(@()fclose(f));
t = tic;
for j = 1:numel(indices)
    i = indices(j);
    s = rap.readScenario(fullfile(inputs,compose("m%04d.json",i)));
    x = rap.weakCase(s,i);
    events = x.challenge.data.events;
    order = rap.seededOrder(16,202751000+i);
    n = min(numel(events),order(1));
    verdict = mod(i,2)==0;
    names = compose("p%05d",1:numel(events));
    if verdict
        names(end+1) = "gate";
    end
    groups = cell(1,n);
    lengths = zeros(1,n);
    for k = 1:n
        [at,terminal] = rap.ciPartition(numel(names),n,k,verdict);
        groups{k} = names(at);
        lengths(k) = numel(at);
    end
    allNames = rap.ciRoster(names,groups,lengths,n,verdict);
    assert(isequal(names,allNames));
    proof = struct('count',numel(events),'parts',n,'terminal',terminal,'groups',{groups});
    item = struct('attempt',i,'valid',true,'rejection',"",'outcome',x,'partition',proof);
    fprintf(f,'%s\n',jsonencode(item));
    if mod(j,50)==0
        fprintf('Checked %d elapsed %.3f\n',j,toc(t));
    end
end
fprintf('Checked %d complete paired controls.\n',numel(indices));
end
