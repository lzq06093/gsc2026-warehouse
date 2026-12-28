function decks = pilotDecks(order,plan)
%PILOTDECKS Rows are order index, corner xyz, oriented spans and rotation.
decks = cell(1,numel(plan.pallets));
ids = [order.boxes.boxId];
for k = 1:numel(decks)
    records = plan.placements([plan.placements.palletId]==plan.pallets(k).palletId);
    [~,idx] = sort([records.sequence]);
    records = records(idx);
    [ok,pos] = ismember([records.boxId],ids);
    assert(all(ok));
    b = order.boxes(pos);
    spans = [[b.lengthMm].' [b.widthMm].' [b.heightMm].'];
    turn = [records.rotationDeg]==90;
    spans(turn,1:2) = spans(turn,[2 1]);
    decks{k} = [pos(:) vertcat(records.xyzMm) spans [records.rotationDeg].'];
end
end
