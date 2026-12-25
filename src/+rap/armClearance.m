function result = armClearance(arm,qDeg,cell)
%ARMCLEARANCE Signed geometric quantities only. No clearance policy.
if nargin ~= 3
    error('rap:ArmInput','Expected an arm, joint angles and workcell.');
end
s = rap.armShapes(arm,qDeg,cell);
links = s.capsules;
n = size(s.obstacles,1);
m = size(s.held,1);
obstacle = zeros(7,n);
held = zeros(5,m);
overlap = zeros(m,n);
for i = 2:8
    cap = links(i);
    for j = 1:n
        obstacle(i-1,j) = rap.segmentBox(cap.aMm,cap.bMm,s.obstacles(j,:))-cap.radiusMm;
    end
end
for j = 1:m
    h = s.held(j,:);
    % Transform a link into the held solid's local, axis-aligned frame.
    R = [cosd(h(7)) -sind(h(7)) 0;sind(h(7)) cosd(h(7)) 0;0 0 1];
    local = [-h(4:6)/2 h(4:6)];
    for i = 1:5
        cap = links(i);
        ends = ([cap.aMm;cap.bMm]-h(1:3))*R;
        held(i,j) = rap.segmentBox(ends(1,:),ends(2,:),local)-cap.radiusMm;
    end
    for k = 1:n
        box = s.obstacles(k,:);
        xy = rap.rectangleOverlap(h([1 2 4 5 7]),[box(1:2)+box(4:5)/2 box(4:5) 0]);
        z = min(h(3)+h(6)/2,box(3)+box(6))-max(h(3)-h(6)/2,box(3));
        overlap(j,k) = min(xy,z);
    end
end
pairs = [ones(4,1) (5:8).';2*ones(4,1) (5:8).';3*ones(3,1) (6:8).'];
self = zeros(size(pairs,1),1);
for k = 1:numel(self)
    a = links(pairs(k,1));
    b = links(pairs(k,2));
    self(k) = rap.segmentPair(a.aMm,a.bMm,b.aMm,b.bMm)-a.radiusMm-b.radiusMm;
end
result = struct('linkObstacle',obstacle,'linkHeld',held,'linkLink',self,'heldObstacle',overlap);
end
