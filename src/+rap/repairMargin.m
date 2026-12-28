function value = repairMargin(rows)
%REPAIRMARGIN Signed center clearance to an inherited support boundary in mm.
value = Inf;
regions = cell(0,1);
cfg = rap.config();
for i = 1:size(rows,1)
    a = rows(i,:);
    others = rows(1:i-1,:);
    if any(a(1:3)<0 | a(1:3)+a(4:6)>[cfg.palletSizeMm cfg.maxHeightMm]) || ...
            any(all(min(others(:,1:3)+others(:,4:6),a(1:3)+a(4:6))-max(others(:,1:3),a(1:3))>cfg.toleranceMm,2))
        value = -Inf;
        return
    end
    [poly,~,ok] = rap.supportPolygon(others,regions,a);
    if ~ok
        value = -Inf;
        return
    end
    regions{i,1} = poly;
    edge = poly([2:end 1],:)-poly;
    center = a(1:2)+a(4:5)/2-poly;
    gaps = (edge(:,1).*center(:,2)-edge(:,2).*center(:,1))./hypot(edge(:,1),edge(:,2));
    value = min([value;gaps]);
end
end
