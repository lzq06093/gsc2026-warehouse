function map = warehouseMap(layout)
%WAREHOUSEMAP One-based [column row] pairs, masks indexed by (row,column).
if nargin==0
    layout = "rows";
end
if ~isstring(layout) || ~isscalar(layout) || ismissing(layout) || ~any(layout==["rows" "islands"])
    error('rap:WarehouseInput','Unknown warehouse layout.');
end
map.layout = layout;
map.width = 22;
map.height = 20;
map.cellMm = 1000;
map.inbound = [6 1;14 1];
map.robots = [(18:22).' ones(5,1)];
map.armCount = 2;
map.feedCount = 6;
map.lanes = [[5:10 13:18].' 14*ones(map.armCount*map.feedCount,1)];
map.feeds = reshape(1:size(map.lanes,1),map.feedCount,map.armCount).';
map.feedNames = "F"+string((1:map.armCount).')+"-"+string(1:map.feedCount);
map.returns = [2 14];
map.hold = [21 14];
map.exit = [11 14];
map.time = struct('cellS',1,'pickS',8,'dropS',8,'placeS',18,'swapS',30,'scanS',2,'scanTries',3, ...
    'conveyS',60,'loadS',60,'truckS',1800,'openS',600,'limitS',86400, ...
    'firstDueS',5400,'arrivalGapS',10);
if layout=="islands"
    map = rap.islandMap(map);
    return
end
map.parking = [repmat((1:17).',4,1) repelem([2;3;12;13],17)];
columns = [3 4 7 8 11 12 15 16 19 20];
walk = false(map.height,map.width);
walk(1:14,:) = true;
walk(4:11,columns) = false;
map.walkable = walk;
[y,x] = find(walk);
map.cells = [x y];
n = numel(x);
index = zeros(size(walk));
index(walk) = 1:n;
d = abs(x-x.')+abs(y-y.');
d(d > 1) = Inf;
for i = 1:n
    d = min(d,d(:,i)+d(i,:));
end
map.index = index;
map.distance = d;
map.travel = @(a,b) d(index(a(2),a(1)),index(b(2),b(1)));
floorMm = [0 1400 1950 2500];
clearance = [1300 450 450 450];
slot = struct('slotId',"",'cell',[0 0],'access',[0 0],'level',0,'block',0, ...
    'floorMm',0,'clearMm',0,'exit',0);
slots = repmat(slot,1,320);
keys = zeros(numel(slots),4);
nearest = Inf(5,1);
k = 0;
for i = 1:numel(columns)
    c = columns(i);
    block = ceil(i/2);
    for r = 4:11
        access = [c+1-2*mod(i,2) r];
        distance = map.travel(access,map.exit);
        nearest(block) = min(nearest(block),distance);
        for level = 1:4
            k = k+1;
            slots(k) = struct('slotId',string(sprintf('S%02d-%02d-%d',c,r,level)), ...
                'cell',[c r],'access',access,'level',level,'block',block, ...
                'floorMm',floorMm(level),'clearMm',clearance(level),'exit',distance);
            keys(k,:) = [distance mod(level-2,4) c r];
        end
    end
end
map.slots = slots;
[~,order] = sortrows(keys);
map.slotOrder = order.';
[~,order] = sortrows([nearest (1:5).']);
map.blockOrder = order.';
% One address per port, rack position and staging position. HOLD accepts many boxes.
map.names = ["IN-1" "IN-2" [slots.slotId] reshape(map.feedNames.',1,[]) "RET" "HOLD"];
map.stops = [map.inbound;vertcat(slots.access);map.lanes;map.returns;map.hold];
map.positions = [(map.stops-0.5)*map.cellMm zeros(numel(map.names),1)];
map.positions(1:2,2) = 0;
map.positions(3:322,:) = [(vertcat(slots.cell)-0.5)*map.cellMm [slots.floorMm].'];
map.positions(323:end,2) = 14.5*map.cellMm;
end
