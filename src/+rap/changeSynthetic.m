function [d,W,in,opts] = changeSynthetic(row)
%CHANGESYNTHETIC Read a fixed edit script and compare all physical histories.
%   Inputs - Synthetic schedule with edit, disruption and optional energy fields.
%   Outputs - Verified evidence, warehouse, decoded manifest and settings.
%   Units - grid cells for positions and model seconds for times.
%   Errors - Local identifiers include test:Battery, test:Changes, test:FaultReport, test:Supply.
[in,opts,plan,choices] = rap.syntheticInputs(row);
opts.expressCart = row.vehicle;
if isfield(row,'supply')
    opts.supply = string(row.supply);
end
if isfield(row,'battery')
    opts.robots = row.robots;
    opts.battery = row.battery;
    if isfield(opts.battery,'start')
        opts.battery.start = reshape(opts.battery.start,1,[]);
    end
end
opts.changes = struct('timeS',{},'kind',{},'value',{},'orderId',{});
for i = 1:numel(row.edits)
    x = row.edits(i);
    value = x.value;
    if any(string(x.kind)==["drop" "class"])
        value = reshape(string(value),1,[]);
    end
    opts.changes(end+1) = struct('timeS',x.timeS,'kind',string(x.kind),'value',value,'orderId',string(x.orderId));
end
if isfield(row,'outages')
    opts = rap.faultInputs(opts,row);
end
[d,W] = rap.flowRun(in,opts,plan,choices);
[match,key] = rap.flowCrosscheck(d,row.reference);
if isfield(d,'bargains')
    assert(isequal(d.bargains(:),reshape(string(row.reference.bargains),[],1)), ...
        'test:Supply','Case %d differs in negotiation.',row.index);
end
d.conditions = rap.flowCondition(d,match);
if isfield(row,'outages')
    d.faultChecks = rap.faultCondition(d,match);
    assert(isfield(d.report,'faults')==isfield(row.reference.report,'faults'));
    if isfield(d.report,'faults')
        a = d.report.faults;
        b = row.reference.report.faults;
        assert(isequal(a.calls,b.calls) && a.manualMoves==b.manualMoves);
        for name = ["handling" "held" "downtime" "restart" "reassignments" "retired"]
            assert(isequal(a.(name)(:),reshape(string(b.(name)),[],1)),'test:FaultReport','%d %s',row.index,name);
        end
    end
end
if isfield(row,'battery')
    a = d.report.battery;
    b = row.reference.report.battery;
    for name = ["holds" "ready" "denials"]
        assert(isequal(a.(name)(:),reshape(string(b.(name)),[],1)),'test:Battery','%d %s',row.index,name);
    end
    for name = ["last" "minimum" "seconds" "sessions"]
        assert(isequal(a.(name)(:),b.(name)(:)),'test:Battery','%d %s',row.index,name);
    end
end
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
