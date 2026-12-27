function W = batteryCancel(W,j)
%BATTERYCANCEL Preserve the lifetime of a revoked, unfinished assignment.
job = W.jobs(j);
W.batteryLog.cancelled(end+1) = struct('boxId',job.boxId,'robot',job.robot, ...
    'assignedS',job.assignedS,'endedS',W.timeS);
end
