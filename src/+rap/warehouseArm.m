function [reply,proof] = warehouseArm(deck,wanted)
%WAREHOUSEARM Execute a single-deck station in isolation and count actions.
map = rap.warehouseMap();
id = deck(1).orderId;
pid = id+"-P01";
n = numel(deck);
order = struct('orderId',id,'schemaVersion',rap.config().schemaVersion, ...
    'destination',deck(1).destination,'boxes',deck);
pallet = struct('orderId',id,'palletId',pid,'state',"Closed",'boxIds',[deck.boxId], ...
    'totalWeightKg',sum([deck.weightKg]),'topMm',max(arrayfun(@(b) b.positionMm(3)+b.heightMm,deck)));
placements = struct('boxId',{deck.boxId},'palletId',pid,'sequence',num2cell(1:n), ...
    'xyzMm',{deck.positionMm},'rotationDeg',{deck.rotationDeg});
ledger = rap.makeLedger(order,struct('pallets',pallet,'placements',placements));
for k = 1:numel(wanted)
    event = struct('type',"RecallRequest",'eventId',string(sprintf('ev-%06d',k)), ...
        'timeS',0,'payload',struct('boxId',wanted(k)));
    ledger = rap.applyEvent(ledger,event);
end
[cellState,steps] = rap.runRecall(rap.recallStation(),ledger);
if nargout>1
    [audit,issues] = rap.auditRecall(rap.recallStation(),ledger,steps,cellState.ledger);
    proof = struct('audit',audit,'issues',issues,'steps',rap.flowRecordArm(ledger,steps), ...
        'outcome',cellState.status,'finalDeg',cellState.qDeg);
end
reply.takesS = 0;
reply.back = repmat(struct('boxId',"",'afterS',0),1,0);
for s = steps
    if ismember(s.kind,["Extract" "Buffer" "Shift" "MakeRoom" "PlaceBack"])
        reply.takesS = reply.takesS+map.time.placeS;
    elseif s.kind=="NewPallet"
        reply.takesS = reply.takesS+map.time.swapS;
    end
    if s.kind=="Extract"
        reply.back(end+1) = struct('boxId',s.boxId,'afterS',reply.takesS);
    end
end
reply.ok = cellState.status~="handedToHuman" && ...
    isequal(sort([reply.back.boxId]),sort(wanted));
reply.decks = cell(1,0);
if ~reply.ok
    return
end
final = cellState.ledger;
for p = final.pallets
    [~,idx] = ismember(p.boxIds,[final.boxes.boxId]);
    boxes = final.boxes(idx);
    poses = struct('boxId',{boxes.boxId},'xyzMm',{boxes.positionMm}, ...
        'rotationDeg',{boxes.rotationDeg});
    reply.decks{end+1} = reshape(poses,1,[]);
end
end
