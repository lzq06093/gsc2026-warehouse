function W = supplyRound(W)
%SUPPLYROUND Revisit each lane at admission, refit and placement boundaries.
held = [W.arms.i].*([W.arms.p]==W.lanes & ismember([W.arms.mode],["Scan" "Place"]));
W.supply.epochs(end+1,:) = [W.timeS numel(W.deckLog) W.lanes held];
for j = 1:numel(W.lanes)
    p = W.lanes(j);
    if p==0
        W.supply.last(j,:) = 0;
        continue
    end
    d = W.pallets(p);
    finished = numel(d.boxIds);
    removed = nnz([W.deckLog.palletId]==d.palletId & [W.deckLog.why]=="removed");
    token = [p finished removed];
    if isequal(W.supply.last(j,:),token)
        continue
    end
    W.supply.last(j,:) = token;
    a = W.arms(j);
    locked = double(a.p==p && any(a.mode==["Scan" "Place"]) && ...
        finished<numel(W.sequence{p}) && W.sequence{p}(finished+1)==a.i);
    W.supply.epochs(end,2+W.map.armCount+j) = locked*a.i;
    first = finished+locked+1;
    rows = rap.flowDeck(W,p);
    if first>size(rows,1)
        continue
    end
    timer = tic;
    range = first:min(first+W.map.window-1,size(rows,1));
    idx = rows(range,1).';
    snapshot = rap.supplySnapshot(W,j,idx);
    snapshot.first = first;
    snapshot.revision = numel(W.deckLog);
    snapshot.poses = rap.supplyShapes(rows,W.boxes);
    % The solver receives only value types. Preserve its exact input as a
    % receipt, independent of any later changes to the pending routes.
    proof = snapshot;
    answer = rap.supplyChoice(W.map,snapshot);
    assert(isequaln(proof,snapshot),'rap:Supply','Prediction changed its input.');
    item = struct('timeS',W.timeS,'lane',j,'palletId',d.palletId,'window',W.ids(idx), ...
        'rounds',answer.rounds,'asked',size(answer.offers,1),'originalJ',answer.initial, ...
        'chosenJ',answer.value,'chosen',answer.order,'offers',answer.offers,'seconds',toc(timer));
    W.bargains(end+1) = item;
    W.supplyTrace{end+1} = proof;
    if any(item.chosen~=1:numel(idx))
        rows(range,:) = rows(range(item.chosen),:);
        W = rap.flowRecord(W,p,"supply",rows,finished);
    end
end
end
