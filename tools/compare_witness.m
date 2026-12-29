function folder = compare_witness(file)
%COMPARE_WITNESS Replay 1000 synthetic interruptions and 1000 local approaches.
%   Input is the generated JSON lines file. Output retains ordered observations.
%   Positions are grid cells, clocks are seconds. Inconsistency raises test:Witness.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"witness-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
log = fopen(fullfile(folder,'observed.jsonl'),'wt','n','UTF-8');
assert(log>=0);
stop = onCleanup(@() fclose(log));
source = readlines(file,EmptyLineRule="skip",Encoding="UTF-8");
assert(numel(source)==1000);
map = rap.expressMap(rap.heavyMap(rap.warehouseMap("islands")));
timer = tic;
for k = 1:numel(source)
    row = jsondecode(source(k));
    assert(row.number==k && row.perturbation==268530000+k && row.anchor.seed==268532000+k && ...
        string(row.family)=="mixed" && ismember(row.index,[9070 16246 22777 99652]),'test:Witness','Wrong control.');
    d = rap.stallCase(row);
    assert(all(d.faultChecks) && ~any(d.progress.flags),'test:Witness','Incorrect ledger.');
    actual = approach(map,row.anchor);
    assert(isequal(actual,reshape(row.anchor.path,[],3)),'test:Witness','Approach mismatch at %d.',k);
    fprintf(log,'%s\n',jsonencode(struct('number',k,'data',d,'path',actual)));
    if mod(k,50)==0
        fprintf('WITNESS %d seconds=%.3f\n',k,toc(timer));
    end
end
end

function actual = approach(m,s)
a = m.express;
goal = s.goal(:).';
assert(isequal(goal,a.out) || isequal(goal,a.dock));
% Only the terminal anchor and the completion time of the retained
% prefix are needed to test a continuation in isolation.
origin = find(all(a.positions==goal,2),1);
previous = find(a.edges(:,origin),1);
m.express.moves = [0 goal union(a.cells(origin,:),a.cells(previous,:))];
m.blocked = zeros(1,size(m.cells,1));
m.withdrawn = false(1,numel(s.holds));
paths = cell(1,numel(s.holds));
for j = 1:numel(s.holds)
    q = s.holds(j);
    x = q.position(:).';
    paths{j} = repmat(x,q.until,1);
    if ~q.stay
        paths{j}(end+1,:) = q.release(:).';
    end
    if q.locked
        m.blocked(m.index(x(2),x(1))) = 1;
    end
end
moves = rap.cartRoute(m,paths,a.moveS,goal);
actual = moves(:,1:3);
if ~isempty(moves)
    assert(size(moves,1)==2 && moves(2,1)==moves(1,1)+a.moveS && ...
        all(moves(2,2:3)==goal) && sum(abs(moves(1,2:3)-goal))==1);
    cells = unique([goal+a.offset;moves(1,2:3)+a.offset],'rows');
    swept = sort(m.index(sub2ind(size(m.index),cells(:,2),cells(:,1))));
    assert(numel(swept)==6 && all(moves(:,4:9)==swept.','all') && ~any(m.blocked(swept)));
    for tick = moves(1,1):moves(end,1)+a.moveS
        for j = 1:numel(paths)
            occupied = paths{j}(min(end,tick+1),:);
            assert(~ismember(occupied,cells,'rows'),'test:Witness','Overlapping reservation.');
        end
    end
end
end
