function W = flowRecord(W,p,why,rows,n)
%FLOWRECORD Replace a plan and reconcile its physically stacked prefix.
idx = reshape(rows(:,1),1,[]);
W.sequence{p} = idx;
W.xyz(idx,:) = rows(:,2:4);
W.rotation(idx) = rows(:,5);
deck = W.pallets(p);
deck.boxIds = reshape(W.ids(idx(1:n)),1,[]);
deck.topMm = 0;
deck.totalWeightKg = 0;
poses = repmat(struct('boxId',"",'xyzMm',zeros(1,3),'rotationDeg',0),1,numel(idx));
for k = 1:numel(idx)
    i = idx(k);
    poses(k) = struct('boxId',W.ids(i),'xyzMm',W.xyz(i,:),'rotationDeg',W.rotation(i));
    if k<=n
        W.boxes(i).palletId = deck.palletId;
        W.boxes(i).place = deck.palletId;
        W.boxes(i).positionMm = W.xyz(i,:);
        W.boxes(i).rotationDeg = W.rotation(i);
        deck.topMm = max(deck.topMm,W.xyz(i,3)+W.boxes(i).heightMm);
        deck.totalWeightKg = deck.totalWeightKg+W.boxes(i).weightKg;
    end
end
W.pallets(p) = deck;
W.deckLog(end+1) = struct('timeS',W.timeS,'palletId',deck.palletId,'why',why,'stacked',n,'boxes',poses);
end
