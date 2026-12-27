function batch = faultActions(batch)
%FAULTACTIONS Apply the threshold tie using only events arriving this second.
restore = strings(1,0);
for e = batch
    if e.type=="RobotRecovery"
        restore(end+1) = e.payload.robotId;
    end
end
if ~isempty(restore)
    skip = arrayfun(@(e) e.type=="TaskCompletion" && e.payload.kind=="Rescue" && ...
        any(e.payload.robotId==restore),batch);
    batch(skip) = [];
end
end
