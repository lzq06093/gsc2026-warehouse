function L = repairLedger(order,deck,wanted)
%REPAIRLEDGER Isolate one physical pallet. All later indices follow placement sequence.
order.boxes = order.boxes(deck(:,1));
ids = [order.boxes.boxId];
pid = order.orderId+"-P01";
for k = 1:numel(ids)
    placements(k) = struct('boxId',ids(k),'palletId',pid,'sequence',k, ...
        'xyzMm',deck(k,2:4),'rotationDeg',deck(k,8));
end
pallet = struct('palletId',pid,'orderId',order.orderId,'state',"Closed",'boxIds',ids, ...
    'totalWeightKg',sum([order.boxes.weightKg]),'topMm',max(deck(:,4)+deck(:,7)));
L = rap.makeLedger(order,struct('placements',placements,'pallets',pallet));
for k = 1:numel(wanted)
    e = struct('eventId',compose("ev-%06d",k),'timeS',0,'type',"RecallRequest", ...
        'payload',struct('boxId',ids(wanted(k))));
    L = rap.applyEvent(L,e);
end
end
