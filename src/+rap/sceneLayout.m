function L = sceneLayout(map)
%SCENELAYOUT Map positions in cell units. Arm and dock offsets are schematic.
%   Inputs - Warehouse map.
%   Outputs - Display coordinates for lanes, arms and loading points.
%   Units - grid cells.
%   Errors - No named project error is declared here.
L.size = [map.width map.height];
L.robots = map.robots;
L.inbound = map.inbound;
L.returns = map.returns;
L.hold = map.hold;
L.lanes = map.lanes;
[y,x] = find(map.walkable);
L.floor = [x y];
L.racks = unique(vertcat(map.slots.cell),'rows');
L.levels = max([map.slots.level]);
L.slots = vertcat(map.slots.cell);
L.slots(:,1) = L.slots(:,1)+0.84*(([map.slots.level].'-0.5)/L.levels-0.5);
L.arms = zeros(map.armCount,2);
for j = 1:map.armCount
    L.arms(j,:) = mean(map.lanes(map.feeds(j,:),:),1)+[0 2.45];
end
offset = min(2,map.feedCount/3);
L.order = L.arms-[offset 0];
L.problem = L.arms+[offset 0];
L.out = [(map.width+1)/2 max(L.arms(:,2))+1.58];
L.truck = L.out+[0 1.35];
L.capacity = floor(map.time.openS/map.time.loadS);
if map.layout=="islands"
    L.size = [map.width max(L.floor(:,2))];
    L.centers = map.rackBaseMm(:,1:2)/map.cellMm+0.5;
    L.doors = map.doorBaseMm(:,1:2)/map.cellMm+0.5;
    centers = L.centers([map.slots.block],:);
    [~,pos] = ismember([map.slots.slotId],map.names);
    L.slots = map.positions(pos,1:2)/map.cellMm+0.5;
    L.rear = abs(L.slots(:,1)-centers(:,1))>abs(L.slots(:,2)-centers(:,2));
    shift = (([map.slots.level].'-0.5)/L.levels-0.5)*0.53;
    L.slots = L.slots+shift.*[~L.rear L.rear];
    L.belts = [map.inbound;L.centers+[1.32*map.facing -0.60*ones(size(map.facing))]; ...
        L.centers+[1.32*map.facing 0.60*ones(size(map.facing))]];
    L.beltSlots = repelem(L.belts,map.beltCount,1);
    k = (1:map.beltCount)-(map.beltCount+1)/2;
    row = repelem(ismember(map.queueNames,map.belts).',map.beltCount);
    L.beltSlots = L.beltSlots+repmat(k.',size(L.belts,1),1).*[0.39*row 0.41*~row];
    L.beltSlots(row,2) = L.beltSlots(row,2)-0.33;
    L.arms(:,2) = max(map.lanes(:,2))+1.47;
    L.order = L.arms-[1.75 0];
    L.problem = L.arms+[1.75 0];
    L.out = [0.3125*map.width L.arms(1,2)+1.55];
    L.truck = [0.81*map.width L.out(2)];
end
end
