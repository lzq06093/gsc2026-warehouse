function [placed, rotationsDeg, indices, rest] = packPallet(boxes, sequence)
%PACKPALLET Load one empty pallet in input order, deferring individual misses.
n = numel(sequence);
placed = zeros(n,6);
rotationsDeg = zeros(n,1);
indices = zeros(n,1);
rest = zeros(n,1);
polygons = cell(n,1);
used = 0;
deferred = 0;
loadKg = 0;
for k = 1:n
    index = sequence(k);
    box = boxes(index);
    sizeMm = [box.lengthMm box.widthMm box.heightMm];
    rows = rap.candidates(placed(1:used,:),sizeMm,box.allowedRotationsDeg,loadKg,box.weightKg);
    accepted = false;
    for j = 1:size(rows,1)
        [polygon,~,ok] = rap.supportPolygon(placed(1:used,:),polygons(1:used,:),rows(j,1:6));
        if ok
            used = used+1;
            placed(used,:) = rows(j,1:6);
            rotationsDeg(used) = rows(j,7);
            polygons{used} = polygon;
            indices(used) = index;
            loadKg = loadKg+box.weightKg;
            accepted = true;
            break
        end
    end
    if ~accepted
        deferred = deferred+1;
        rest(deferred) = index;
    end
end
placed = placed(1:used,:);
rotationsDeg = rotationsDeg(1:used,:);
indices = indices(1:used,:);
rest = rest(1:deferred,:);
end
