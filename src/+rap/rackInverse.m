function q = rackInverse(wristMm,flangeZMm,headingDeg,mode,side)
%RACKINVERSE Unwrapped side pick for one specified shoulder and wrist branch.
%   Inputs - Wrist position, flange height, heading, branch and side.
%   Outputs - Unwrapped six-angle side-grip solution.
%   Units - mm and degrees.
%   Errors - Local identifiers include rap:RackInput.
if nargin~=5 || ~isa(wristMm,'double') || ~isreal(wristMm) || ...
        ~isequal(size(wristMm),[1 2]) || ~all(isfinite(wristMm)) || ...
        ~scalar(flangeZMm) || ~scalar(headingDeg) || ~scalar(side) || abs(side)~=1 || ...
        ~isstring(mode) || ~isscalar(mode) || ismissing(mode) || ~(mode=="low" || mode=="high")
    error('rap:RackInput','Invalid wrist target, mode or side.');
end
q = zeros(0,6);
s = rap.rackStation();
d = s.arm.dMm;
L = -s.arm.aMm(2:3);
r = hypot(wristMm(1),wristMm(2));
if r<=d(4)
    return
end
e = 2*(mode=="high")-1;
q1 = atan2d(wristMm(2),wristMm(1))+side*acosd(d(4)/r)+90;
u = wristMm*[cosd(q1);sind(q1)];
H = flangeZMm-d(5)*e-s.base(3)-d(1);
K = (u^2+H^2-sum(L.^2))/(2*prod(L));
if ~isfinite(K) || abs(K)>=1
    return
end
q3 = side*acosd(K);
q2 = atan2d(-H,-u)-atan2d(L(2)*sind(q3),L(1)+L(2)*cosd(q3));
q4 = 90*(e+1)-q2-q3;
q5 = atan2d(e*cosd(q1-headingDeg),sind(q1-headingDeg));
q = [q1 q2 q3 q4 q5 0];
end

function ok = scalar(v)
ok = isa(v,'double') && isreal(v) && isscalar(v) && isfinite(v);
end
