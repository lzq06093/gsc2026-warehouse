function q = armPosture(station,positionMm,yawDeg)
%ARMPOSTURE Positive radial branch, elbow up, with the unwrapped wrist angle.
if nargin ~= 3 || ~isstruct(station) || ~isscalar(station) || ...
        ~all(isfield(station,{'arm','baseMm'})) || ~isequal(station.arm,rap.armModel("UR20")) || ...
        ~row(station.baseMm,3) || ~row(positionMm,3) || ~row(yawDeg,1)
    error('rap:MoveInput','Expected the station, a finite position row and a scalar yaw.');
end
q = zeros(0,6);
p = positionMm-station.baseMm;
d = station.arm.dMm;
A = -station.arm.aMm(2:3);
r = hypot(p(1),p(2));
if r <= d(4)
    return
end
u = sqrt(r^2-d(4)^2)-d(5);
h = p(3)+d(6)-d(1);
k = (u^2+h^2-sum(A.^2))/(2*prod(A));
if u <= 0 || abs(k) > 1 || 1-k^2 < 0.01
    return
end
phi = atan2d(p(2),p(1));
if phi == -180
    phi = 180;
end
q1 = phi-acosd(d(4)/r)+90;
q3 = -acosd(k);
q2 = atan2d(h,u)-atan2d(-A(2)*sind(q3),-A(1)-A(2)*cosd(q3));
q2 = mod(q2+270,360)-270;
q4 = -270-q2-q3;
q6 = q1-90-yawDeg;
if abs(q4) <= 360 && abs(q6) <= 360
    q = [q1 q2 q3 q4 90 q6];
end
end

function ok = row(x,n)
ok = isa(x,'double') && isreal(x) && isequal(size(x),[1 n]) && all(isfinite(x));
end
