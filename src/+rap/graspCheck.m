function [ok,hits] = graspCheck(station,boxMm,obstacles)
%GRASPCHECK Empty-tool access at the top center. Ignore tool/solid overlap.
if nargin ~= 3 || ~isequal(station,rap.recallStation()) || ...
        ~valid(boxMm) || ~isrow(boxMm) || ~valid(obstacles)
    error('rap:CellInput','Expected a station, one box and an obstacle matrix.');
end
p = [boxMm(1:2)+boxMm(4:5)/2 boxMm(3)+boxMm(6)+station.toolMm(3)];
q = rap.armPosture(station,p,0);
ok = false;
if isempty(q)
    hits = false(size(obstacles,1),1);
    return
end
empty = zeros(0,3);
limit = station.linkMarginMm-1e-6;
if nargout < 2
    g = rap.poseGap(station,q,empty,obstacles);
    ok = min([g.linkObstacleMm g.linkHeldMm g.linkLinkMm]) >= limit;
else
    scene = struct('baseMm',station.baseMm,'toolMm',station.toolMm,'loadMm',empty, ...
        'loadOffsetMm',[0 0],'loadYawDeg',0,'obstacles',obstacles);
    d = rap.armClearance(station.arm,q,scene);
    hits = any(d.linkObstacle < limit,1).';
    ok = ~any(hits) && all(d.linkHeld >= limit,'all') && all(d.linkLink >= limit);
end
end

function yes = valid(x)
yes = isa(x,'double') && isreal(x) && ismatrix(x) && size(x,2) == 6 && ...
    all(isfinite(x),'all') && all(x(:,4:6) > 0,'all');
end
