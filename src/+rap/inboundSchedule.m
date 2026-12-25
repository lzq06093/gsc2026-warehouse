function inbound = inboundSchedule(orders,seed)
%INBOUNDSCHEDULE Assign deadlines and box arrivals without changing input order.
map = rap.warehouseMap();
t = map.time;
n = numel(orders);
inbound = repmat(struct('order',struct(),'knownS',0,'dueS',0,'arrivalS',[]),1,n);
due = rap.seededOrder(n,seed);
for m = 1:n
    inbound(m).order = orders(m);
    inbound(due(m)).dueS = t.firstDueS+t.truckS*(m-1);
    count = numel(orders(m).boxes);
    permutation = rap.seededOrder(count,seed+m);
    inbound(m).arrivalS(permutation) = t.openS*(m-1)+t.arrivalGapS*(1:count);
end
end
