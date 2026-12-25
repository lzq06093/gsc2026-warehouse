function gap = poseGap(station,qDeg,loadMm,obstacles)
%POSEGAP Reduce the four v21 matrices with conservative broad-phase pruning.
if nargin ~= 4 || ~isstruct(station) || ~isscalar(station) || ...
        ~all(isfield(station,{'arm','baseMm','toolMm'})) || ...
        ~isstruct(station.arm) || ~isscalar(station.arm) || ~isfield(station.arm,'name') || ...
        ~isequal(station.arm.name,"UR20") || ~isa(loadMm,'double') || ~isa(obstacles,'double')
    error('rap:MoveInput','Expected a UR20 station, joints, load and obstacles.');
end
scene = struct('baseMm',station.baseMm,'toolMm',station.toolMm,'loadMm',loadMm, ...
    'loadOffsetMm',[0 0],'loadYawDeg',0,'obstacles',obstacles);
try
    s = rap.armShapes(station.arm,qDeg,scene);
catch ex
    if strcmp(ex.identifier,'rap:ArmInput')
        error('rap:MoveInput','Invalid workcell, joint row or flange orientation.');
    end
    rethrow(ex);
end
a = vertcat(s.capsules.aMm);
b = vertcat(s.capsules.bMm);
r = [s.capsules.radiusMm].';
outside = minBox(a(2:8,:),b(2:8,:),r(2:8),obstacles);
% The tool and the centered load have identical yaw. One basis suffices.
c = cosd(s.yawDeg);
v = sind(s.yawDeg);
R = [c -v 0;v c 0;0 0 1];
dims = s.held(:,4:6);
local = [(s.held(:,1:3)-s.flangeMm)*R-dims/2 dims];
held = minBox((a(1:5,:)-s.flangeMm)*R,(b(1:5,:)-s.flangeMm)*R,r(1:5),local);
between = minPair(a,b,r);
overlap = maxOverlap(s.held,obstacles,R);
gap = struct('linkObstacleMm',outside,'linkHeldMm',held, ...
    'linkLinkMm',between,'heldOverlapMm',overlap);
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

function deepest = maxOverlap(held,boxes,R)
deepest = -Inf;
if isempty(boxes)
    return
end
% Four horizontal axes and vertical z, with interval containment preserved.
axes = [R(:,1:2) eye(3)];
delta = (boxes(:,1:3)+boxes(:,4:6)/2-held(1,1:3))*axes;
radii = boxes(:,4:6)*abs(axes)/2;
for k = 1:size(held,1)
    center = delta;
    center(:,5) = center(:,5)+held(1,3)-held(k,3);
    radius = held(k,4:6)*abs(R.'*axes)/2;
    lengths = min(radius,center+radii)-max(-radius,center-radii);
    deepest = max(deepest,max(min(lengths,[],2)));
end
end
