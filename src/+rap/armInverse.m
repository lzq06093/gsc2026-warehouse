function angles = armInverse(arm,positionMm,yawDeg)
%ARMINVERSE All principal solutions for a vertical, downward-facing flange.
if nargin ~= 3 || ~isstruct(arm) || ~isscalar(arm) || ~isfield(arm,'name') || ...
        ~isequal(arm,rap.armModel(arm.name)) || ~isa(positionMm,'double') || ...
        ~isreal(positionMm) || ~isequal(size(positionMm),[1 3]) || ~all(isfinite(positionMm)) || ...
        ~isa(yawDeg,'double') || ~isreal(yawDeg) || ~isscalar(yawDeg) || ~isfinite(yawDeg)
    error('rap:ArmInput','Expected an arm, a finite position row and a scalar yaw.');
end
angles = zeros(0,6);
d = arm.dMm;
lengths = -arm.aMm(2:3);
x = positionMm(1);
y = positionMm(2);
r = hypot(x,y);
if r == 0 || ~isfinite(r)
    return
end
% The lateral component is -d4 for either wrist branch.
tilt = angleOf(d(4)/r);
if isnan(tilt)
    return
end
height = d(1)-d(6)-positionMm(3);
for q1 = atan2d(y,x)+90+[-tilt tilt]
    radial = x*cosd(q1)+y*sind(q1);
    for q5 = [90 -90]
        % Reverse the two negative DH lengths to solve the planar triangle.
        reach = d(5)*sind(q5)-radial;
        elbow = angleOf((reach^2+height^2-sum(lengths.^2))/(2*prod(lengths)));
        if isnan(elbow)
            continue
        end
        for q3 = [-elbow elbow]
            q2 = atan2d(height,reach)-atan2d(lengths(2)*sind(q3),lengths(1)+lengths(2)*cosd(q3));
            row = [q1 q2 q3 q5-q2-q3 q5 q1-q5-yawDeg];
            row = 180-mod(180-row,360);
            delta = abs(angles-row);
            if ~any(all(min(delta,360-delta) < 1e-6,2))
                angles(end+1,:) = row;
            end
        end
    end
end
[~,order] = sortrows(round(angles,6));
angles = angles(order,:);
end

function angle = angleOf(value)
if ~isfinite(value) || abs(value) >= 1+1e-12
    angle = NaN;
else
    angle = acosd(min(1,max(-1,value)));
end
end
