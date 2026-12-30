function result = repairExperiment(order,rank,includeAmple,includeFree)
%REPAIREXPERIMENT One common layout per pilot order, and one draw per available class.
if nargin<3
    includeAmple = false;
end
if nargin<4
    includeFree = false;
end
assert(islogical(includeFree) && isscalar(includeFree) && islogical(includeAmple) && ...
    isscalar(includeAmple) && ~(includeFree && includeAmple), ...
    'rap:RepairInput','Select at most one extended rebuild.');
[column,decks] = rap.pilotPlan(order);
[cases,skipped] = rap.repairRequests(order,decks,rank);
survey = rap.removalSurvey(order,decks);
for k = 1:numel(cases)
    c = cases(k);
    L = rap.repairLedger(order,decks{c.deck},c.ids);
    cases(k).plans = rap.repairPlans(L,includeAmple);
    if includeFree
        cases(k).plans.rebuildFree = rap.rebuildFree(L);
        local = cases(k).plans.local;
        cases(k).comparison = rap.repairBound(numel(L.boxes),numel(c.ids),local.moves,local.manual);
        cases(k).localReason = "none";
        if local.manual
            [~,events] = rap.runRecall(rap.recallStation(),L);
            assert(events(end).kind=="Handover",'rap:RepairInput','Missing local handoff.');
            cases(k).localReason = events(end).reason;
        end
    end
end
result = struct('column',column,'pallets',numel(decks),'skipped',skipped,'cases',cases, ...
    'survey',survey,'disagree',nnz(survey(:,5)~=survey(:,6)));
end
