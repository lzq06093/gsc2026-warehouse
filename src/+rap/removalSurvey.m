function rows = removalSurvey(order,decks)
%REMOVALSURVEY Delete one carton in a copy. Keep lift obstructions separate.
rows = zeros(0,7);
for j = 1:numel(decks)
    deck = decks{j};
    L = rap.repairLedger(order,deck,[]);
    geometry = deck(:,2:7);
    above = rap.blockers(geometry);
    weights = [L.boxes.weightKg].';
    task = struct('kind',"Load",'actor',"system",'palletId',L.pallets.palletId, ...
        'boxId',string(missing),'xyzMm',NaN(1,3),'rotationDeg',NaN);
    for k = 1:numel(weights)
        after = L;
        after.pallets.boxIds(k) = [];
        keep = (1:numel(weights))~=k;
        after.pallets.totalWeightKg = sum(weights(keep));
        after.pallets.topMm = max([0;geometry(keep,3)+geometry(keep,6)]);
        if any(keep)
            verdict = rap.safetyGate(after,task);
            supported = verdict.accepted;
        else
            supported = isempty(rap.palletIssues(after,task.palletId));
        end
        [balanced,residual] = rap.forceBalance(geometry(keep,:),weights(keep,:));
        rows(end+1,:) = [j k deck(k,1) any(above(k,:)) supported balanced residual];
    end
end
end
