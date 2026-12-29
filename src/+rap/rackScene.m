function [boxes,support] = rackScene(column,level,lane)
%RACKSCENE Sorted lower corner and extent rows, plus the active support index.
%   Inputs - Rack column, level and target lane.
%   Outputs - Obstacle rows and index of the active support.
%   Units - indices and mm.
%   Errors - Local identifiers include rap:RackInput.
if nargin~=3 || ~index(column,11) || ~index(level,5) || ~index(lane,4) || ...
        (column==0)~=(level==0) || (column>0 && lane>0)
    error('rap:RackInput','Select a slot, a single belt or the closed station.');
end
s = rap.rackStation();
boxes = s.fixed;
support = 3*(lane>0);
for i = 1:4
    if i~=lane
        boxes(end+1,:) = [1200 s.lane(i)-240 700 s.load 430];
    end
end
for face = s.face.'
    psi = face(1);
    lo = face(2);
    hi = face(3);
    if column==0 || psi~=s.heading(column)
        rows = [1240 lo hi 0 2630];
    else
        t = s.offset(column);
        z = s.level(level);
        rows = [1250 lo t-280 0 2630;1250 t+280 hi 0 2630; ...
            1250 t-280 t+280 0 z;1250 t-280 t+280 z+460 2630; ...
            1240 lo t-360 0 2630;1240 t+360 hi 0 2630; ...
            1240 t-360 t+360 0 z-70;1240 t-360 t+360 z+500 2630];
    end
    R = [cosd(psi) sind(psi);-sind(psi) cosd(psi)];
    for j = 1:size(rows,1)
        r = rows(j,:);
        if r(3)<=r(2) || r(5)<=r(4)
            continue
        end
        corners = [r(1:2);1950 r(3)]*R;
        boxes(end+1,:) = [min(corners) r(4) abs(diff(corners)) r(5)-r(4)];
        if j==3
            support = size(boxes,1);
        end
    end
end
[boxes,order] = sortrows(boxes);
if support>0
    support = find(order==support);
end
end

function ok = index(x,n)
ok = isa(x,'double') && isreal(x) && isscalar(x) && x>=0 && x<=n && x==fix(x);
end
