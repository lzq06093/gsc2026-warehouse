function a = flowPilotCosts(truth,boxes,decks)
%FLOWPILOTCOSTS Score initial plans under both actual and assumed probabilities.
a = struct('initial',0,'trueErc',0,'estimatedErc',0,'layoutSha',"");
keys = [truth.boxId];
rows = strings(1,0);
for x = decks
    if x.why~="plan"
        continue
    end
    [found,idx] = ismember([x.boxes.boxId],keys);
    assert(all(found) && numel(unique(idx))==numel(idx),'rap:FlowPilot','Bad plan identity.');
    poses = [idx(:) vertcat(x.boxes.xyzMm) [x.boxes.rotationDeg].'];
    graph = rap.blockers(rap.supplyShapes(poses,truth));
    a.initial = a.initial+1;
    a.trueErc = a.trueErc+rap.erc(graph,[truth(idx).recallProbability].');
    a.estimatedErc = a.estimatedErc+rap.erc(graph,[boxes(idx).recallProbability].');
    for b = x.boxes
        rows(end+1) = join([x.palletId b.boxId string([b.xyzMm b.rotationDeg])],",");
    end
end
a.layoutSha = rap.gate4Hash(join(sort(rows),newline)+newline);
end
