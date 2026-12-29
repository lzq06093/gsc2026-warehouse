function line = sceneLine(scene)
%SCENELINE Keep singleton rows and variable-length FIFO entries as JSON arrays.
%   Inputs - One display snapshot.
%   Outputs - One serialized row preserving array shapes.
%   Units - JSON text.
%   Errors - No named project error is declared here.
for key = ["robots" "arms" "pallets" "problem" "boxes" "doors" "racks"]
    a = scene.(key);
    scene.(key) = mat2cell(a,ones(1,size(a,1)),size(a,2));
end
scene.pending = cellstr(scene.pending);
for k = 1:numel(scene.belts)
    scene.belts{k} = cellstr(scene.belts{k});
end
line = string(jsonencode(scene));
end
