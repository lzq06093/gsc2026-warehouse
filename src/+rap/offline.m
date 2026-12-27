function down = offline(W,unit)
%OFFLINE Only the current state is visible to dispatch.
down = false(size(unit));
if isfield(W,'fault')
    [valid,index] = ismember(unit,W.map.faultUnits);
    ix = index(valid);
    down(valid) = isfinite(W.fault.down(ix)) | W.fault.retired(ix);
end
end
