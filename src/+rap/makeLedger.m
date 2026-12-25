function ledger = makeLedger(order, plan)
%MAKELEDGER Start with the audited plan, preserving the order's box sequence.
if ~isempty(rap.checkPlan(order,plan))
    error('rap:InvalidPlan','The order and plan must pass the placement audit.');
end
boxes = reshape(order.boxes,1,[]);
pallets = plan.pallets;
[~,index] = ismember([boxes.boxId],[plan.placements.boxId]);
for i = 1:numel(boxes)
    a = plan.placements(index(i));
    boxes(i).state = "OnPallet";
    boxes(i).recallState = "None";
    boxes(i).palletId = a.palletId;
    boxes(i).positionMm = a.xyzMm;
    boxes(i).positionFrame = "Pallet";
    boxes(i).rotationDeg = a.rotationDeg;
end
for p = 1:numel(pallets)
    pallets(p).needsHuman = false;
end
event = struct('eventId',"",'timeS',0,'type',"",'kind',"",'actor',"", ...
    'palletId',"",'boxId',"",'outcome',"");
ledger = struct('timeS',0,'boxes',boxes,'pallets',pallets, ...
    'activePalletId',string(missing),'requestIds',strings(1,0), ...
    'bufferIds',strings(1,0),'events',repmat(event,1,0));
end
