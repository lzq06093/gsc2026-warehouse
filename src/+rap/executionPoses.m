function pose = executionPoses(H,p)
%EXECUTIONPOSES World coordinates in metres and heading in radians.
idx = 5*p.agents+12*(0:p.robots-1);
pose = H(:,reshape(idx+(1:3).',1,[]));
pose(:,3:3:end) = pose(:,3:3:end)*p.angleUnit;
end
