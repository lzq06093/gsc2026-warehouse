function margin = loadMargin(station,weightKg,heightMm)
%LOADMARGIN Approximate payload headroom using the combined center of mass.
if nargin ~= 3 || ~isequal(station,rap.recallStation()) || ...
        ~positive(weightKg) || ~positive(heightMm)
    error('rap:MoveInput','Expected the station and positive finite mass and height.');
end
total = weightKg+station.toolMassKg;
toolHeight = station.toolMm(3);
center = (weightKg*(toolHeight+heightMm/2)+station.toolMassKg*toolHeight/2)/total;
margin = 0.95*min(station.arm.payloadKg,24-center/50)-total;
end

function ok = positive(x)
ok = isa(x,'double') && isreal(x) && isscalar(x) && isfinite(x) && x > 0;
end
