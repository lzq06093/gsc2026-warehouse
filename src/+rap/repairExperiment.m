function result = repairExperiment(order,rank,includeAmple)
%REPAIREXPERIMENT One common layout per pilot order, and one draw per available class.
if nargin<3
    includeAmple = false;
end
[column,decks] = rap.pilotPlan(order);
[cases,skipped] = rap.repairRequests(order,decks,rank);
survey = rap.removalSurvey(order,decks);
for k = 1:numel(cases)
    c = cases(k);
    L = rap.repairLedger(order,decks{c.deck},c.ids);
    cases(k).plans = rap.repairPlans(L,includeAmple);
end
result = struct('column',column,'pallets',numel(decks),'skipped',skipped,'cases',cases, ...
    'survey',survey,'disagree',nnz(survey(:,5)~=survey(:,6)));
end
