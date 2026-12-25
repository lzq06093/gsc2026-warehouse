function issues = palletIssues(ledger,palletId)
%PALLETISSUES Project the current deck onto the single-pallet P1 contract.
p = find([ledger.pallets.palletId] == palletId,1);
if isempty(p)
    error('rap:UnknownPallet','Pallet not found.');
end
deck = ledger.pallets(p);
if isempty(deck.boxIds)
    issues = strings(0,1);
    return
end
[known,index] = ismember(deck.boxIds,[ledger.boxes.boxId]);
if ~all(known)
    error('rap:UnknownBox','Deck member not found.');
end
boxes = ledger.boxes(index);
c = rap.config();
order = struct('orderId',deck.orderId,'destination',boxes(1).destination, ...
    'schemaVersion',c.schemaVersion,'boxes',boxes);
alias = deck.orderId+"-P01";
deck.palletId = alias;
deck.state = "Closed";
placements = struct('boxId',{boxes.boxId},'palletId',alias, ...
    'sequence',num2cell(1:numel(boxes)),'xyzMm',{boxes.positionMm}, ...
    'rotationDeg',{boxes.rotationDeg});
plan = struct('pallets',deck,'placements',placements);
issues = rap.checkPlan(order,plan);
if ~isempty(issues) && alias ~= palletId
    issues = replace(issues,alias,palletId);
end
end
