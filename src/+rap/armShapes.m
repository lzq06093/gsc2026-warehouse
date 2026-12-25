function scene = armShapes(arm,qDeg,cell)
%ARMSHAPES Build the pallet-frame capsules, tool, load and obstacles.
if nargin ~= 3 || ~validCell(cell)
    error('rap:ArmInput','Invalid workcell geometry.');
end
frames = rap.armForward(arm,qDeg);
tip = frames(:,:,7);
if any(abs(tip(1:3,3)-[0;0;-1]) > 1e-6)
    error('rap:ArmInput','Only a downward-facing flange is supported.');
end
flange = cell.baseMm+tip(1:3,4).';
yaw = atan2d(tip(2,1),tip(1,1));
caps = arm.capsules;
for j = 1:numel(caps)
    T = frames(:,:,caps(j).frame+1);
    points = [caps(j).aMm;caps(j).bMm]*T(1:3,1:3).'+T(1:3,4).'+cell.baseMm;
    caps(j).aMm = points(1,:);
    caps(j).bMm = points(2,:);
end
% Each held row is [centerX centerY centerZ length width height yawDeg].
bottom = flange-[0 0 cell.toolMm(3)];
held = [(flange+bottom)/2 cell.toolMm yaw];
if ~isempty(cell.loadMm)
    R = [cosd(yaw) -sind(yaw);sind(yaw) cosd(yaw)];
    offset = cell.loadOffsetMm*R.';
    center = bottom+[offset -cell.loadMm(3)/2];
    held(2,:) = [center cell.loadMm yaw+cell.loadYawDeg];
end
scene = struct('capsules',caps,'flangeMm',flange,'yawDeg',yaw, ...
    'held',held,'obstacles',cell.obstacles);
end

function ok = validCell(x)
fields = {'baseMm','toolMm','loadMm','loadOffsetMm','loadYawDeg','obstacles'};
ok = isstruct(x) && isscalar(x) && all(isfield(x,fields)) && ...
    rows(x.baseMm,3) && isrow(x.baseMm) && rows(x.toolMm,3) && isrow(x.toolMm) && ...
    all(x.toolMm > 0) && rows(x.loadMm,3) && size(x.loadMm,1) <= 1 && all(x.loadMm > 0,'all') && ...
    rows(x.loadOffsetMm,2) && isrow(x.loadOffsetMm) && rows(x.loadYawDeg,1) && ...
    isscalar(x.loadYawDeg) && rows(x.obstacles,6) && all(x.obstacles(:,4:6) > 0,'all');
end

function ok = rows(x,n)
ok = isa(x,'double') && isreal(x) && ismatrix(x) && size(x,2) == n && all(isfinite(x),'all');
end
