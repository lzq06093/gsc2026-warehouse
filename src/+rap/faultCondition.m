function pass = faultCondition(d,matched)
%FAULTCONDITION Count reported manual outcomes explicitly in recovery tests.
% Preserve the six ordinary gate conditions separately.
c = d.checks;
r = d.report;
if ~isfield(r,'faults')
    pass = rap.flowCondition(d,matched);
    return
end
done = d.states=="Shipped";
reject = d.rejected~="" & d.where=="HOLD";
manual = d.where=="HOLD" & ~reject;
inventory = false(size(done));
if isfield(r,'changes')
    inventory = d.states=="Stored" & ismember(d.ids,r.changes.kept);
end
back = d.states=="Returned" & (d.where=="RET" | ismember(d.ids,d.problemIds));
pass = false(1,6);
pass(1) = c.queueEmpty && all(ismember(d.orderStates,["Empty" "Shipped" "Cancelled"])) && ...
    c.events==numel(d.events) && r.events==c.events && r.jobs==numel(d.jobs);
pass(2) = c.lost==0 && c.duplicate==0 && numel(unique(d.ids))==numel(d.ids) && ...
    sum([r.orders.boxes])==numel(d.ids) && all(done+reject+manual+inventory+back==1);
pass(3) = isempty(c.island) && isempty(c.issues) && isempty(c.traffic) && ...
    c.collisions==0 && c.unstable==0 && c.mismatches==0 && c.replayed==numel(d.calls) && ...
    all(cellfun(@(a) isempty(a.issues) && a.same,d.calls));
pass(4) = numel(d.requests)==size(d.choices,1);
for j = 1:numel(d.requests)
    a = d.requests(j);
    i = d.choices(j,3);
    pass(4) = pass(4) && a.boxId==d.ids(i) && a.timeS==d.choices(j,6) && isfinite(a.endedS) && ...
        ((a.state=="Completed" && back(i)) || (a.state=="HandedToHuman" && (manual(i) || reject(i)))) && ~done(i);
end
pass(5) = nnz(manual)==sum([r.orders.withHuman]) && ...
    all(ismember(r.faults.held,d.ids(manual))) && r.faults.manualMoves==numel(r.faults.handling);
pass(6) = isequal(matched,true);
end
