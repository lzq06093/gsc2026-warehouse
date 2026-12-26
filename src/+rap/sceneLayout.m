function L = sceneLayout(map)
%SCENELAYOUT Map positions in cell units. Arm and dock offsets are schematic.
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
end
