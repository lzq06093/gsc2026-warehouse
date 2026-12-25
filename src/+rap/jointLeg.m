function leg = jointLeg(station,qFrom,qTo,loadMm,obstacles)
%JOINTLEG Certify an unwrapped joint segment with a downward flange.
if nargin ~= 5 || ~isequal(station,rap.recallStation()) || ~jointRow(qFrom) || ...
        ~jointRow(qTo) || qFrom(5) ~= qTo(5) || abs(sum(qFrom(2:4))-sum(qTo(2:4))) > 1e-9
    error('rap:MoveInput','Expected compatible, unwrapped downward poses.');
end
F = rap.armForward(station.arm,qTo);
if any(abs(F(1:3,3,7)-[0;0;-1]) > 1e-6)
    error('rap:MoveInput','The flange must face down.');
end
% The first gap also validates load and obstacle geometry before indexing.
gap = rap.poseGap(station,qFrom,loadMm,obstacles);
leg = struct('accepted',false,'linkMm',Inf,'heldMm',Inf,'poses',0);
arm = station.arm;
A = -arm.aMm(2:3);
shoulder = arm.capsules(2);
rho = hypot(sum(A)+arm.dMm(5),norm(shoulder.bMm-shoulder.aMm));
sizes = [station.toolMm;loadMm];
w = max(hypot(sizes(:,1),sizes(:,2)))/2;
delta = qTo-qFrom;
dq = deg2rad(delta);
M = abs(dq(1))*rho+abs(dq(2))*A(1)+abs(dq(2)+dq(3))*A(2)+abs(dq(1)-dq(6))*w;
t = 0;
while true
    leg.poses = leg.poses+1;
    links = [gap.linkObstacleMm gap.linkHeldMm gap.linkLinkMm];
    leg.linkMm = min(leg.linkMm,min(links));
    leg.heldMm = min(leg.heldMm,-gap.heldOverlapMm);
    slack = min([(links-station.linkMarginMm)./[1 2 2] ...
        -gap.heldOverlapMm-station.heldMarginMm]);
    if slack < -1e-6
        return
    end
    if t == 1
        leg.accepted = true;
        return
    end
    next = 1;
    if M > 0
        next = min(1,t+max(10,slack)/M);
    end
    if next <= t
        return
    end
    t = next;
    q = qTo;
    if t < 1
        q = qFrom+t*delta;
    end
    gap = rap.poseGap(station,q,loadMm,obstacles);
end
end

function yes = jointRow(x)
yes = isa(x,'double') && isreal(x) && isequal(size(x),[1 6]) && all(isfinite(x));
end
