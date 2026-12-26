function [d,W,in,opts] = changeSynthetic(row)
%CHANGESYNTHETIC Read a fixed edit script and compare all physical histories.
[in,opts,plan,choices] = rap.syntheticInputs(row);
opts.expressCart = row.vehicle;
opts.changes = struct('timeS',{},'kind',{},'value',{},'orderId',{});
for i = 1:numel(row.edits)
    x = row.edits(i);
    value = x.value;
    if any(string(x.kind)==["drop" "class"])
        value = reshape(string(value),1,[]);
    end
    opts.changes(end+1) = struct('timeS',x.timeS,'kind',string(x.kind),'value',value,'orderId',string(x.orderId));
end
[d,W] = rap.flowRun(in,opts,plan,choices);
[match,key] = rap.flowCrosscheck(d,row.reference);
d.conditions = rap.flowCondition(d,match);
if ~match && key=="events"
    wanted = reshape(string(row.reference.events),1,[]);
    n = min(numel(d.events),numel(wanted));
    j = find(d.events(1:n)~=wanted(1:n),1);
    if isempty(j)
        j = n+1;
    end
    disp(wanted(max(1,j-2):min(end,j+2)));
    disp(d.events(max(1,j-2):min(end,j+2)));
end
assert(match,'test:Changes','Case %d differs at %s.',row.index,key);
if ~isempty(opts.changes)
    a = d.report.changes;
    b = row.reference.report.changes;
    for key = ["records" "classes" "kept" "dropped" "cancelled"]
        assert(isequal(a.(key)(:),reshape(string(b.(key)),[],1)),'test:Changes','%d %s differs',row.index,key);
    end
end
end
