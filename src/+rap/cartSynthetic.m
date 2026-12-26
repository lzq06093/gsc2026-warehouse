function [d,W,in,opts] = cartSynthetic(row)
%CARTSYNTHETIC Construct only from parcel geometry and the external schedule.
for j = 1:numel(row.orders)
    item = row.orders(j);
    key = string(item.orderId);
    b = reshape(item.boxes,[],5);
    n = size(b,1);
    x = struct('orderId',key,'destination',"Test",'boxCount',n,'firstBox',1,'articles',"Test", ...
        'articleIndex',ones(n,1),'dimensionsMm',b(:,1:3),'weightKg',b(:,4));
    o = rap.makeOrder(x,key,j,0.03);
    in(j) = struct('order',o,'class',string(item.class),'knownS',item.knownS,'dueS',item.dueS, ...
        'arrivalS',b(:,5).');
end
m = rap.warehouseMap("islands");
a = row.reference;
plan = struct('series',"rehearsal",'index',3,'knownS',0,'stock',false,'ranks',1:numel(in), ...
    'removed',zeros(1,0),'seed',20283900+row.index,'desired',repmat("inbound",1,numel(a.requests)));
opts = struct('traffic',true,'twoArms',true,'heavyZone',true,'priority',true,'expressCart',true, ...
    'robots',size(m.robots,1),'slotCount',numel(m.slots),'stops',reshape(a.stops,[],3), ...
    'labels',struct('boxId',{},'problem',{}),'recalls',struct('boxId',{},'timeS',{}));
for j = 1:numel(a.labels)
    opts.labels(j) = struct('boxId',string(a.labels(j).boxId),'problem',string(a.labels(j).problem));
end
choices = reshape(a.choices,[],8);
contents = [in.order];
boxes = [contents.boxes];
for j = 1:size(choices,1)
    opts.recalls(j) = struct('boxId',boxes(choices(j,3)).boxId,'timeS',choices(j,6));
end
[d,W] = rap.flowRun(in,opts,plan,choices);
[match,key] = rap.flowCrosscheck(d,a);
d.conditions = rap.flowCondition(d,match);
assert(match,'test:Cart','Case %d differs at %s.',row.index,key);
x = d.report.expressCart;
y = a.report.expressCart;
for key = ["claims" "cycles" "moves"]
    assert(isequal(reshape(x.(key),[],1),reshape(string(y.(key)),[],1)),'test:Cart','Vehicle %s differs.',key);
end
assert(isequal([x.retries x.forced x.collected x.scanS],[y.retries y.forced y.collected y.scanS]));
end
