function rows = flowRecordArm(ledger,steps)
%FLOWRECORDARM Retain local indices, origins, directions and all motion angles.
empty = struct('kind',"",'boxNumber',0,'fromMm',[],'toMm',[],'rotationDeg',[], ...
    'route',[],'yawDeg',[],'legs',[],'palletNumber',0,'reason',"",'riseToMm',[]);
rows = repmat(empty,1,numel(steps));
for i = 1:numel(steps)
    step = steps(i);
    rows(i).kind = step.kind;
    rows(i).palletNumber = str2double(extractAfter(step.palletId,strlength(ledger.boxes(1).orderId)+2));
    rows(i).reason = step.reason;
    if step.kind=="Home"
        rows(i).route = step.plan.route;
        rows(i).legs = step.plan.legs;
        if isfinite(step.plan.riseToMm)
            rows(i).riseToMm = step.plan.riseToMm;
        end
    elseif ~ismissing(step.boxId)
        rows(i).boxNumber = find([ledger.boxes.boxId]==step.boxId,1);
        rows(i).fromMm = step.fromMm(1:3);
        rows(i).toMm = step.toMm(1:3);
        rows(i).rotationDeg = step.rotationDeg;
        rows(i).route = step.plan.route;
        rows(i).yawDeg = step.plan.yawDeg;
        rows(i).legs = step.plan.legs;
    end
end
end
