function q = cellReference(row,t)
%CELLREFERENCE Evaluate one padded-table row without a variable-size IK output.
if t <= 0
    q = row(1:6);
    return
elseif t >= row(15)
    q = row(7:12);
    return
end
L = row(14);
a = row(19);
ramp = min(row(18)/a,row(15)/2);
remaining = row(15)-t;
if t < ramp
    distance = a*t*t/2;
elseif remaining < ramp
    distance = L-a*remaining*remaining/2;
else
    distance = a*ramp*(t-ramp/2);
end
fraction = distance/L;
if row(13) == 0
    q = row(1:6)+fraction*(row(7:12)-row(1:6));
    return
end
% Same positive radial, elbow-up solution as armPosture, fixed to the pickup yaw.
xy = row(20:21)-row(25:26);
z = row(22)+fraction*(row(23)-row(22));
radius = hypot(xy(1),xy(2));
u = sqrt(radius^2-row(29)^2)-row(30);
h = z-row(27)+row(31)-row(28);
a2 = row(32);
a3 = row(33);
k = (u^2+h^2-a2^2-a3^2)/(2*a2*a3);
phi = atan2d(xy(2),xy(1));
if phi == -180
    phi = 180;
end
q1 = phi-acosd(row(29)/radius)+90;
q3 = -acosd(k);
q2 = atan2d(h,u)-atan2d(-a3*sind(q3),-a2-a3*cosd(q3));
q2 = mod(q2+270,360)-270;
q = [q1 q2 q3 -270-q2-q3 90 q1-90-row(24)];
end
