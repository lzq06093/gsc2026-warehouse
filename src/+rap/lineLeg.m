function leg = lineLeg(station,xyMm,zFrom,zTo,yawDeg,loadMm,obstacles)
%LINELEG Check the swept prisms first, then certify the links in height.
if nargin ~= 7 || ~isequal(station,rap.recallStation()) || ~row(xyMm,2) || ...
        ~row(zFrom,1) || ~row(zTo,1) || ~row(yawDeg,1) || ...
        abs(yawDeg-90*round(yawDeg/90)) > 1e-6 || ...
        ~isa(loadMm,'double') || ~isreal(loadMm) || ...
        ~(isequal(loadMm,zeros(0,3)) || (row(loadMm,3) && all(loadMm > 0))) || ...
        ~isa(obstacles,'double') || ~isreal(obstacles) || ~ismatrix(obstacles) || ...
        size(obstacles,2) ~= 6 || ~all(isfinite(obstacles),'all') || any(obstacles(:,4:6) <= 0,'all')
    error('rap:MoveInput','Expected a vertical translation with quarter-turn yaw and valid prisms.');
end
leg = struct('accepted',false,'linkMm',Inf,'heldMm',NaN,'poses',0);
sizes = [station.toolMm;loadMm];
top = 0;
for i = 1:size(sizes,1)
    low = min(zFrom,zTo)-top-sizes(i,3);
    high = max(zFrom,zTo)-top;
    crossing = min(high,obstacles(:,3)+obstacles(:,6))-max(low,obstacles(:,3)) > 1e-6;
    for j = reshape(find(crossing),1,[])
        b = obstacles(j,:);
        if rap.rectangleOverlap([xyMm sizes(i,1:2) yawDeg],[b(1:2)+b(4:5)/2 b(4:5) 0]) > 1e-6
            return
        end
    end
    top = top+sizes(i,3);
end
d = station.arm.dMm;
level = station.baseMm(3)+d(1)-d(6);
z = zFrom;
q = rap.armPosture(station,[xyMm z],yawDeg);
while ~isempty(q)
    gap = rap.poseGap(station,q,loadMm,obstacles);
    leg.poses = leg.poses+1;
    links = [gap.linkObstacleMm gap.linkHeldMm gap.linkLinkMm];
    leg.linkMm = min(leg.linkMm,min(links));
    slack = min((links-station.linkMarginMm)./[1 2 2]);
    if slack < -1e-6
        return
    end
    if z == zTo
        leg.accepted = true;
        return
    end
    L = max(10,slack);
    step = min(L,abs(zTo-z));
    while true
        zNext = z+sign(zTo-z)*step;
        if step == abs(zTo-z)
            zNext = zTo;
        end
        if zNext == z
            return
        end
        newQ = rap.armPosture(station,[xyMm zNext],yawDeg);
        m = min(elbow(q),elbow(newQ));
        if min(z,zNext) < level && level < max(z,zNext)
            m = min(m,elbow(rap.armPosture(station,[xyMm level],yawDeg)));
        end
        if m >= 0.1 && step <= L*m
            break
        end
        if step < 0.5
            return
        end
        step = step/2;
    end
    z = zNext;
    q = newQ;
end
end

function value = elbow(q)
value = 0;
if ~isempty(q)
    value = abs(sind(q(3)));
end
end

function yes = row(x,n)
yes = isa(x,'double') && isreal(x) && isequal(size(x),[1 n]) && all(isfinite(x));
end
