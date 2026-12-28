function [choice,decks] = pilotPlan(order)
%PILOTPLAN Freeze the v24 loose B1 to M1R selection, including B0 in both choices.
[~,configs] = rap.frozenSettings();
options = [1:5 14:17];
plans = cell(1,17);
count = zeros(1,17);
cost = count;
for j = options
    [plans{j},r] = rap.runConfig(order,configs(j));
    assert(r.issueCount==0,'rap:PilotPlan','Invalid candidate layout.');
    count(j) = r.palletCount;
    cost(j) = r.erc;
end
baseline = rap.pickPlan(count(1:5),cost(1:5),count(1)+1);
ids = [1 14:17];
choice = ids(rap.pickPlan(count(ids),cost(ids),count(baseline)));
decks = rap.pilotDecks(order,plans{choice});
end
