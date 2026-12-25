function [list,polygons] = openSpots(placed,sizeMm,rotationsDeg,loadKg,weightKg)
%OPENSPOTS Keep stable candidates in their original order on any one deck.
if nargin ~= 5
    error('rap:CellInput','Expected geometry, rotations and masses.');
end
try
    list = rap.candidates(placed,sizeMm,rotationsDeg,loadKg,weightKg);
catch ex
    if strcmp(ex.identifier,'rap:PlacementInput')
        error('rap:CellInput','Invalid geometry, rotations or masses.');
    end
    rethrow(ex);
end
polygons = cell(0,1);
for i = 1:size(placed,1)
    polygons{i,1} = rap.supportPolygon(placed(1:i-1,:),polygons,placed(i,:));
end
keep = false(size(list,1),1);
for i = 1:size(list,1)
    [~,~,keep(i)] = rap.supportPolygon(placed,polygons,list(i,1:6));
end
list = list(keep,:);
end
