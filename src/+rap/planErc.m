function [total, perPallet] = planErc(order, plan)
%PLANERC Check the entire plan before evaluating any individual pallet.
issues = rap.checkPlan(order,plan);
if ~isempty(issues)
    error('rap:InvalidPlan','%s',strjoin(issues,newline));
end
rows = plan.placements;
[~,index] = ismember([rows.boxId],[order.boxes.boxId]);
perPallet = zeros(1,numel(plan.pallets));
for k = 1:numel(plan.pallets)
    onPallet = find([rows.palletId] == plan.pallets(k).palletId);
    [~,bySequence] = sort([rows(onPallet).sequence]);
    members = onPallet(bySequence);
    boxes = order.boxes(index(members));
    spans = [[boxes.lengthMm].' [boxes.widthMm].' [boxes.heightMm].'];
    turned = [rows(members).rotationDeg] == 90;
    spans(turned,1:2) = spans(turned,[2 1]);
    placed = [vertcat(rows(members).xyzMm) spans];
    perPallet(k) = rap.erc(rap.blockers(placed),[boxes.recallProbability].');
end
total = sum(perPallet);
end
