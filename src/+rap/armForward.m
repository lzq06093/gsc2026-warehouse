function frames = armForward(arm,qDeg)
%ARMFORWARD Standard DH transforms in millimeters, including the base page.
if nargin ~= 2 || ~isstruct(arm) || ~isscalar(arm) || ~isfield(arm,'name') || ...
        ~isequal(arm,rap.armModel(arm.name)) || ~isa(qDeg,'double') || ~isreal(qDeg) || ...
        ~isequal(size(qDeg),[1 6]) || ~all(isfinite(qDeg))
    error('rap:ArmInput','Expected an arm model and a finite six-angle row.');
end
cq = cosd(qDeg);
sq = sind(qDeg);
ca = cosd(arm.alphaDeg);
sa = sind(arm.alphaDeg);
frames = zeros(4,4,7);
frames(:,:,1) = eye(4);
for k = 1:6
    transform = [cq(k) -sq(k)*ca(k) sq(k)*sa(k) arm.aMm(k)*cq(k); ...
        sq(k) cq(k)*ca(k) -cq(k)*sa(k) arm.aMm(k)*sq(k); ...
        0 sa(k) ca(k) arm.dMm(k);0 0 0 1];
    frames(:,:,k+1) = frames(:,:,k)*transform;
end
end
