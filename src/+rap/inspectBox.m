function [reason,heavyLoad] = inspectBox(map,box)
%INSPECTBOX First failing intake check in the specified order.
reason = "";
heavyLoad = false;
if ~isempty(rap.validateBox(box))
    reason = "invalid";
elseif map.layout=="islands" && (max(box.lengthMm,box.widthMm)>670 || ...
        min(box.lengthMm,box.widthMm)>480 || box.heightMm>430)
    reason = "size";
elseif max(box.lengthMm,box.widthMm) > 800 || min(box.lengthMm,box.widthMm) > 580 || ...
        box.heightMm > map.slots(1).clearMm
    reason = "size";
elseif box.weightKg > 250
    reason = "weight";
elseif rap.loadMargin(rap.recallStation(),box.weightKg,box.heightMm) < -1e-6
    reason = "armLoad";
    if isfield(map,'heavyZone') && map.heavyZone
        result = rap.bigArmLoad(box);
        heavyLoad = result.ok;
        if heavyLoad
            reason = "";
        else
            reason = "bigArm";
        end
    end
end
end
