function control = flowPilotSpec(stage,index)
%FLOWPILOTSPEC [group draw variant robots maxS feeds stock stress level seed].
map = rap.warehouseMap("islands");
base = [size(map.robots,1) 4 map.feedCount 0];
design = repmat(base,12,1);
design(1:5,1) = (3:base(1)).';
design(6:8,2) = [0;8;16];
design(9:11,3) = [2;3;4];
design(12,4) = 1;
entries = [size(design,1)*3 numel(rap.stressLevels()) 1];
assert(isstring(stage) && isscalar(stage) && ismember(stage,["S14" "S15" "S16"]), ...
    'rap:FlowPilot','Expected one flow pilot.');
width = entries(["S14" "S15" "S16"]==stage);
assert(isa(index,'double') && isscalar(index) && ismember(index,1:10*width),'rap:FlowPilot','Invalid checkpoint.');
group = ceil(index/width);
row = index-width*(group-1);
draw = 1;
variant = 0;
stress = 0;
level = 0;
base(2) = 0;
if stage=="S14"
    draw = ceil(row/size(design,1));
    variant = row-(draw-1)*size(design,1);
    base = design(variant,:);
elseif stage=="S15"
    stress = ceil(row/4);
    level = mod(row-1,4);
end
control = [group draw variant base stress level 2027470000+100*(3*(group-1)+draw)];
end
