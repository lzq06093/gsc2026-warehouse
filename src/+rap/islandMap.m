function map = islandMap(map)
%ISLANDMAP Directed floor, transfer addresses and nominal arm-relative slots.
map.armCount = 3;
map.window = 6;
map.beltCount = 2;
map.time.handleS = 18;
map.time.rackS = 42;
map.inbound = [6 1;17 1];
map.doorBaseMm = [4500 500 0;17500 500 0];
map.robots = [(8:14).' ones(7,1)];
map.lanes = [(3:20).' 14*ones(map.armCount*map.feedCount,1)];
map.feeds = reshape(1:size(map.lanes,1),map.feedCount,map.armCount).';
map.feedNames = "F"+string((1:map.armCount).')+"-"+string(1:map.feedCount);
map.feedList = reshape(map.feedNames.',1,[]);
map.parking = [[1:4 19:22].' 2*ones(8,1);[1:4 8:15 19:22].' 12*ones(16,1)];
corners = [1 4;8 4;12 4;19 4;1 8;8 8;12 8;19 8];
map.islands = corners;
n = size(corners,1);
map.strongIsland = n;
map.facing = (-1).^(0:n-1).';
map.rackBaseMm = [(corners+1)*map.cellMm 1100*ones(n,1)];
map.intake = [corners(:,1)+1.5+2.5*map.facing corners(:,2)+1];
map.dispatch = map.intake+[0 1];
map.belts = "B"+string(1:size(map.inbound,1));
map.rackIn = "K"+string(1:n)+"-IN";
map.rackOut = "K"+string(1:n)+"-OUT";
map.queueNames = [map.belts map.rackIn map.rackOut];
walk = false(map.height,map.width);
walk(1:14,:) = true;
walk(1,[4 5 18 19]) = false;
for k = 1:n
    walk(corners(k,2)+(0:3),corners(k,1)+(0:3)) = false;
end
map.walkable = walk;
[y,x] = find(walk);
map.cells = [x y];
index = zeros(size(walk));
index(walk) = 1:numel(x);
map.index = index;
d = abs(x-x.')+abs(y-y.');
d(d>1) = Inf;
north = ismember(x,[5 16]) & y>=3 & y<=11;
south = ismember(x,[7 18]) & y>=4 & y<=12;
d((north & y.'==y+1) | (south & y.'==y-1)) = Inf;
for i = 1:numel(x)
    d = min(d,d(:,i)+d(i,:));
end
map.distance = d;
map.travel = @(a,b) d(index(a(2),a(1)),index(b(2),b(1)));
levels = [200 700 1200 1700 2200];
u = [-900 -300 300 900 -1600 -1600 -1600 -900 -300 300 900];
v = [-1600*ones(1,4) -600 0 600 1600*ones(1,4)];
count = n*numel(levels)*numel(u);
map.slotCount = count;
slots = repmat(struct('slotId',"",'cell',[0 0],'access',[0 0],'level',0,'block',0, ...
    'floorMm',0,'clearMm',430,'exit',0),1,count);
xyz = zeros(count,3);
i = 0;
for col = 1:numel(u)
    for level = 1:numel(levels)
        for k = 1:n
            i = i+1;
            xyz(i,:) = [map.rackBaseMm(k,1:2)+[map.facing(k)*u(col) v(col)] levels(level)];
            slots(i).slotId = string(sprintf('K%d-%02d-%d',k,col,level));
            slots(i).cell = floor(xyz(i,1:2)/map.cellMm)+1;
            slots(i).access = map.intake(k,:);
            slots(i).level = level;
            slots(i).block = k;
            slots(i).floorMm = levels(level);
            slots(i).exit = map.travel(map.dispatch(k,:),map.exit);
        end
    end
end
map.slots = slots;
map.slotOrder = 1:count;
map.blockOrder = 1:n;
map.names = ["IN-1" "IN-2" map.queueNames [slots.slotId] map.feedList "RET" "HOLD"];
map.stops = [map.inbound;map.inbound;map.intake;map.dispatch;vertcat(slots.access); ...
    map.lanes;map.returns;map.hold];
map.positions = [(map.stops-0.5)*map.cellMm zeros(numel(map.names),1)];
map.positions(1:2,:) = [3500 500 0;18500 500 0];
points = map.rackBaseMm(:,1:2)+[1440*map.facing zeros(n,1)];
map.positions(ismember(map.names,map.rackIn),1:2) = points-[0 450];
map.positions(ismember(map.names,map.rackOut),1:2) = points+[0 450];
map.positions(ismember(map.names,[slots.slotId]),:) = xyz;
map.positions(ismember(map.names,[map.feedList "RET" "HOLD"]),2) = ...
    (map.exit(2)+0.5)*map.cellMm;
end
