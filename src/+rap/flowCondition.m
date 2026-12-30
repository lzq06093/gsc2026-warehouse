function pass = flowCondition(d,matched)
%FLOWCONDITION Independent evidence is mandatory for the sixth condition.
c = d.checks;
r = d.report;
n = numel(d.ids);
rejected = d.rejected~="";
states = d.states;
sent = states=="Shipped";
ret = states=="Returned" & d.where=="RET";
issue = states=="Returned" & ismember(d.ids,d.problemIds) & startsWith(d.where,"Q");
% A failed intake read has a physical return but no station pallet.
atDoor = false(size(ret));
if isfield(r,'expressCart') && any(ret & ismember(d.ids,d.problemIds))
    for row = d.events(contains(d.events,"|Scan|U"))
        f = split(row,"|");
        if any(f(9)==["mismatch" "unreadable"])
            atDoor(d.ids==f(5)) = true;
        end
    end
    atDoor = atDoor & ret & ismember(d.ids,d.problemIds);
end
held = rejected & d.where=="HOLD";
changed = isfield(r,'changes');
kept = false(size(sent));
if changed
    kept = states=="Stored" & ismember(d.ids,r.changes.kept);
end
pass = false(1,6);
ok = true;
for j = 1:numel(r.orders)
    order = r.orders(j);
    accounted = [string({d.requests.boxId}) d.ids(atDoor)];
    asked = nnz(startsWith(unique(accounted),order.orderId+"-"));
    ok = ok && (order.state=="Shipped" || (order.state=="Empty" && asked==order.boxes) || ...
        (changed && order.state=="Cancelled" && order.shipped==0 && ismember(order.orderId,r.changes.cancelled)));
end
pass(1) = c.queueEmpty && ok && c.events==numel(d.events) && c.ticks==numel(unique(eventTimes(d.events)));
pass(2) = c.lost==0 && c.duplicate==0 && numel(unique(d.ids))==n && ...
    all(sent+ret+issue+held+kept==1) && nnz(issue | atDoor)==numel(d.problemIds) && ...
    numel(unique(d.problemIds))==numel(d.problemIds) && sum([r.orders.boxes])==n;
pass(3) = isempty(c.traffic) && isempty(c.island) && isempty(c.issues) && c.replayed==numel(d.calls) && ...
    c.collisions==0 && c.unstable==0 && c.mismatches==0 && all(cellfun(@(x) isempty(x.issues) && x.same,d.calls));
ok = numel(d.requests)==size(d.choices,1) && r.recalls.handedToHuman==0 && all([r.orders.withHuman]==0);
for j = 1:numel(d.requests)
    a = d.requests(j);
    i = d.choices(j,3);
    ok = ok && a.state=="Completed" && a.timeS==d.choices(j,6) && ...
        a.boxId==d.ids(i) && isfinite(a.endedS) && (ret(i) || issue(i)) && ~sent(i);
end
pass(4) = ok;
pass(5) = d.plan.index>2 || (all(sent | held) && all([r.orders.withHuman]==0));
if changed
    pass(2) = pass(2) && nnz(kept)==r.changes.keptCount && ...
        ~any(ismember(d.ids(sent),[r.changes.kept r.changes.dropped]));
end
pass(6) = isequal(matched,true);
end

function times = eventTimes(events)
tokens = split(events(:),"|");
times = str2double(tokens(:,2));
end
