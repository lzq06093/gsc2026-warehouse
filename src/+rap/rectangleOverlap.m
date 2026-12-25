function depth = rectangleOverlap(p,q)
%RECTANGLEOVERLAP Signed interval intersection for [cx cy length width yawDeg].
if nargin ~= 2 || ~valid(p) || ~valid(q)
    error('rap:ArmInput','Expected two finite rectangle rows with positive dimensions.');
end
angle = [p(5);p(5)+90;q(5);q(5)+90];
axes = [cosd(angle) sind(angle)];
centers = axes*(q(1:2)-p(1:2)).';
r = abs(axes*axes(1:2,:).')*p(3:4).'/2;
s = abs(axes*axes(3:4,:).')*q(3:4).'/2;
depth = min(min(r,centers+s)-max(-r,centers-s));
end

function ok = valid(x)
ok = isa(x,'double') && isreal(x) && isequal(size(x),[1 5]) && ...
    all(isfinite(x)) && all(x(3:4) > 0);
end
