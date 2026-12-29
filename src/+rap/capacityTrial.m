function row = capacityTrial(group,index)
%CAPACITYTRIAL Execute one matched local trial, without changing any shared map.
% Inputs - A specified group and one-based trial index.
% Outputs - Pilot control, identity, status, trace and metrics on success.
% Units - Seconds and counts. Plan positions use mm.
% Errors - rap:Capacity on inconsistent completion. A stall stays recorded.
spec = rap.capacityDesign(group,index);
c = spec.control;
if group=="synthetic"
    orders = smallOrders(c(end));
else
    for j = 1:5
        orders(j) = rap.pilotOrder(compose("o%03d",5*(c(1)-1)+j));
    end
end
[in,opts,meta] = rap.flowPilotInput(c,orders);
m = rap.warehouseMap("islands");
m.time.rackS = spec.rackS;
signature = rap.gate4Hash(join([spec.label group string(index) string(spec.rackS) meta.inputSha],"|"));
row = struct('spec',spec,'caseSha',signature,'status',"ok");
try
    W = rap.runWarehouse(m,in,opts);
catch ex
    if strcmp(ex.identifier,'rap:WarehouseStalled')
        row.status = "stalled";
        return
    end
    rethrow(ex);
end
[d,checks] = rap.flowPilotTrace(W,in,opts,meta);
d.checks = checks;
row.trace = d;
if ~isempty(W.events) || any(checks.flags) || ~isempty(checks.issues) || ...
        any([checks.lost checks.duplicate checks.collisions checks.unstable checks.mismatches]) || ...
        ~isempty(W.requests) || ~isempty(W.armCalls) || ~isempty(W.problems)
    row.status = "invalid";
    return
end
W.priorityTrace.admissions = W.admitLog;
use = rap.supplyMetrics(W);
r = d.report;
o = r.orders;
active = [o.state]~="Empty";
assert(all([o(active).state]=="Shipped") && all(isfinite([o(active).lateS])), ...
    'rap:Capacity','Unfinished order.');
rack = [r.rackArms.busyS];
ops = nnz(ismember([W.log.kind],["Retrieve" "Shelve"]));
assert(sum(rack)==ops*spec.rackS,'rap:Capacity','Rack service accounting.');
row.metrics = [r.endS max([0 o(active).shippedS]) max([0 o.closedS],[],'omitmissing') ...
    sum([o(active).lateS]) use.waitS use.emptyS sum(r.busyS) ops sum(rack) max(rack) ...
    r.jobs r.events sum([o.pallets]) sum([o.held]) sum([o.shipped])];
end

function orders = smallOrders(seed)
pool = rap.seededOrder(512,seed+30);
pos = 1;
for j = 1:5
    n = 1+mod(pool(pos),3);
    values = reshape(pool(pos+(1:n*4)),4,n).';
    cargo = [500 340 100 2]+mod(values,[101 61 121 6]);
    orders(j) = rap.pilotBoxes([cargo ones(n,1)],j);
    pos = pos+1+4*n;
end
end
