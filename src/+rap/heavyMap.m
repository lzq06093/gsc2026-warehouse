function map = heavyMap(map)
%HEAVYMAP Equip only the final member of each island arm bank.
if map.layout~="islands"
    error('rap:WarehouseInput','The heavy zone requires the islands map.');
end
map.heavyZone = true;
map.bigDoor = numel(map.belts);
map.bigLane = map.armCount;
map.armModels.door = repmat("UR20",1,numel(map.belts));
map.armModels.rack = repmat("UR20",1,numel(map.rackIn));
map.armModels.outbound = repmat("UR20",1,map.armCount);
a = rap.bigArm();
map.armModels.door(map.bigDoor) = a.model;
map.armModels.rack(map.strongIsland) = a.model;
map.armModels.outbound(map.bigLane) = a.model;
end
