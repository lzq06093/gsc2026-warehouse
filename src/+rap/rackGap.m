function [gap,points,held,boxMm] = rackGap(qDeg,heightMm,obstacles,support,change)
%RACKGAP Link/world, link/tool, self and tool/world lower clearances.
%   Inputs - Joint row, item height, obstacles, support and change flag.
%   Outputs - Lower gaps, link points, held shape and carton geometry.
%   Units - mm and degrees.
%   Errors - Local identifiers include rap:RackInput.
if nargin<4
    support = 0;
end
if nargin<5
    change = false;
end
if nargin<3 || ~isa(qDeg,'double') || ~isreal(qDeg) || ~isequal(size(qDeg),[1 6]) || ...
        any(~isfinite(qDeg)) || ~isa(heightMm,'double') || ~isreal(heightMm) || ~isscalar(heightMm) || ...
        ~(heightMm==0 || (heightMm>=100 && heightMm<=430)) || ...
        ~isa(obstacles,'double') || ~isreal(obstacles) || ~ismatrix(obstacles) || ...
        size(obstacles,2)~=6 || any(~isfinite(obstacles),'all') || any(obstacles(:,4:6)<=0,'all') || ...
        ~isa(support,'double') || ~isreal(support) || ~isscalar(support) || ...
        ~(support>=0 && support<=size(obstacles,1) && support==fix(support)) || ...
        ~islogical(change) || ~isscalar(change) || (change && heightMm~=0)
    error('rap:RackInput','Invalid joints, held height, scene or support.');
end
s = rap.rackStation();
F = rap.armForward(s.arm,qDeg);
axis = F(1:3,3,7).';
flange = F(1:3,4,7).'+s.base;
caps = s.arm.capsules;
r = [caps.radiusMm].';
a = zeros(8,3);
b = a;
for k = 1:8
    T = F(:,:,caps(k).frame+1);
    ends = [caps(k).aMm;caps(k).bMm]*T(1:3,1:3).'+T(1:3,4).'+s.base;
    a(k,:) = ends(1,:);
    b(k,:) = ends(2,:);
end
gap = [minBox(a(2:8,:),b(2:8,:),r(2:8),obstacles) Inf minPair(a,b,r) Inf];
held = [];
boxMm = Inf;
points = [a;b];
if change
    tip = flange+200*axis;
    radius = hypot(150,100);
    for i = 1:5
        gap(2) = min(gap(2),rap.segmentPair(a(i,:),b(i,:),flange,tip)-r(i)-radius);
    end
    gap(4) = minBox(flange,tip,radius,obstacles);
    points(end+1:end+2,:) = [flange;tip];
    return
end
if abs(axis(3))>1e-7
    error('rap:RackInput','Use the empty change envelope for a tilted flange.');
end
axis(3) = 0;
axis = axis/norm(axis);
R = [axis; -axis(2) axis(1) 0; 0 0 1];
dims = s.tool;
if heightMm>0
    dims(3,:) = [s.load heightMm];
end
local = [[0;cumsum(dims(1:end-1,1))] -dims(:,2:3)/2 dims];
gap(2) = minBox((a(1:5,:)-flange)*R.',(b(1:5,:)-flange)*R.',r(1:5),local);
centers = flange+(local(:,1)+dims(:,1)/2)*axis;
axes = [eye(3) R(1:2,:).'];
world = obstacles(:,4:6)/2;
boxCenter = obstacles(:,1:3)+world;
radii = world*abs(axes);
projected = dims/2*abs(R*axes);
for i = 1:size(dims,1)
    separation = max(abs((boxCenter-centers(i,:))*axes)-radii-projected(i,:),[],2);
    if i==3 && support>0
        separation(support) = Inf;
    end
    if ~isempty(separation)
        if i==3
            boxMm = min(separation);
        end
        gap(4) = min(gap(4),min(separation));
    end
end
held = [centers projected(:,1:3)];
if nargout>=2
    signs = [1 1 1;1 -1 1;-1 1 1;-1 -1 1];
    for i = 1:size(dims,1)
        points(end+1:end+8,:) = centers(i,:)+([signs;-signs].*(dims(i,:)/2))*R;
    end
end
end

function best = minBox(a,b,r,boxes)
best = Inf;
if isempty(boxes)
    return
end
n = size(a,1);
left = reshape(boxes(:,1:3),1,[],3);
right = reshape(boxes(:,1:3)+boxes(:,4:6),1,[],3);
sep = max(0,max(left-reshape(max(a,b),n,1,3),reshape(min(a,b),n,1,3)-right));
bounds = sqrt(sum(sep.^2,3))-r;
[lower,order] = sort(bounds(:));
for k = 1:numel(order)
    if lower(k) >= best
        break
    end
    idx = order(k)-1;
    i = mod(idx,n)+1;
    j = floor(idx/n)+1;
    best = min(best,rap.segmentBox(a(i,:),b(i,:),boxes(j,:))-r(i));
end
end

function best = minPair(a,b,r)
i = [1 1 1 1 2 2 2 2 3 3 3];
j = [5 6 7 8 5 6 7 8 6 7 8];
lo = min(a,b);
hi = max(a,b);
sep = max(0,max(lo(i,:)-hi(j,:),lo(j,:)-hi(i,:)));
[lower,order] = sort(sqrt(sum(sep.^2,2))-r(i)-r(j));
best = Inf;
for k = 1:numel(order)
    if lower(k) >= best
        break
    end
    x = i(order(k));
    y = j(order(k));
    best = min(best,rap.segmentPair(a(x,:),b(x,:),a(y,:),b(y,:))-r(x)-r(y));
end
end
