function out = supplyMetrics(W)
%SUPPLYMETRICS Time a paired pilot with no withdrawals or lane interruptions.
% Count idle seconds only while a live pallet occupies the arm's lane.
m = W.map;
t = [W.log.timeS];
type = [W.log.kind];
owner = [W.log.robotId];
placed = type=="Place";
out.lastPlaceS = max(t(placed));
waiting = false(W.timeS,m.armCount);
for entry = W.priorityTrace.admissions.'
    id = W.pallets(entry(3)).palletId;
    final = max(t(placed & [W.log.palletId]==id));
    assert(isscalar(final) && final>entry(1));
    waiting(entry(1)+1:final,entry(2)) = true;
end
for j = 1:m.armCount
    mask = owner=="A"+string(j);
    for i = find(mask)
        switch type(i)
            case "Scan"
                duration = m.time.scanS;
            case "Place"
                duration = m.time.placeS;
            case "NewPallet"
                duration = m.time.swapS;
            otherwise
                error('rap:SupplyMetric','Pilot contains unexpected arm work.');
        end
        waiting(t(i)-duration+1:t(i),j) = false;
    end
end
out.waitS = nnz(waiting);
distance = 0;
for j = 1:numel(W.paths)
    empty = any(diff(W.paths{j},1,1),2);
    for job = W.jobs([W.jobs.robot]==j)
        empty(job.pickedS+1:job.droppedS) = false;
    end
    distance = distance+nnz(empty);
end
out.emptyS = distance*m.time.cellS;
end
