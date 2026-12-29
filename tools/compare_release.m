function folder = compare_release(inputs,indices)
%COMPARE_RELEASE Verify pairs of synthetic warehouses and sample presentation clocks.
% Inputs are generated cases and an increasing subset of 1:1000.
% Return an exclusive result path. Invalid cases or side-custody errors fail.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
again = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
if nargin<2
    indices = 1:1000;
end
assert(isrow(indices) && ~isempty(indices) && all(diff(indices)>0) && all(ismember(indices,1:1000)));
id = string(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS'));
folder = fullfile(root,'out',compose("release-%04d-%04d-",indices(1),indices(end))+id+"-JST");
rap.claimAnalysisOutput(folder);
fprintf('Output: %s\n',folder);
f = fopen(fullfile(folder,'observed.jsonl'),'wb');
assert(f>0);
done = onCleanup(@() fclose(f));
w = rap.demoWarehouse();
side = w.oversize;
ticks = 0:side.combinedEndS;
scene = rap.demoAisle(side,ticks);
original = rap.oversizeScene(side,ticks);
m = side.map;
different = ~arrayfun(@isequal,scene,original);
projection = struct('seconds',ticks,'reported',vertcat(scene.counts),'load',[scene.load], ...
    'asks',[scene.asks],'outside',[scene.outside],'shipped',[scene.sent],'different',ticks(different));
p = fopen(fullfile(folder,'aisle.json'),'w','n','UTF-8');
assert(p>0);
stop = onCleanup(@() fclose(p));
fprintf(p,'%s\n',jsonencode(projection));
clear stop
timer = tic;
for k = 1:numel(indices)
    i = indices(k);
    input = rap.readScenario(fullfile(inputs,compose("m%04d.json",i)));
    x = rap.weakCase(input,i);
    order = rap.seededOrder(60,202752000+i);
    % Steps of 60 and 12 frames partition each timeline into sixty slots.
    frame = (order(1:3)-1).*[60;12;12]+mod(i,10);
    keys = ["overview","cart","aisle"];
    evidence = zeros(9,5+numel(m.places)+4);
    for j = 1:3
        [t,chapter] = rap.demoClock(keys(j),frame(j,:));
        y = rap.demoTravel(side.legs,m.centerMm(m.in),t);
        state = scene(floor(t)+1);
        evidence(3*j-2:3*j,:) = [repmat(j,3,1) frame(j,:).' t.' chapter.' y.' vertcat(state.counts) ...
            [state.load].' [state.asks].' [state.outside].' [state.sent].'];
    end
    record = struct('attempt',i,'valid',true,'rejection',"",'outcome',x,'view',evidence);
    fprintf(f,'%s\n',jsonencode(record));
    if mod(k,50)==0
        fprintf('Release %d elapsed %.2f s\n',k,toc(timer));
    end
end
fprintf('Checked %d complete pairs and %d samples.\n',numel(indices),9*numel(indices));
end
