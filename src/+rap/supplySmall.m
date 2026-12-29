function result = supplySmall(row)
%SUPPLYSMALL Rerun real transfers for every legal static order on one pallet.
%   Inputs - Synthetic single-pallet order and fleet settings.
%   Outputs - Observed transfers for each legal static sequence.
%   Units - grid cells for positions and model seconds for times.
%   Errors - Local identifiers include test:Single.
m = rap.warehouseMap("islands");
x = row.order.boxes;
n = size(x,1);
key = string(row.order.orderId);
raw = struct('orderId',key,'destination',"Test",'boxCount',n,'firstBox',1,'articles',"Test", ...
    'articleIndex',ones(n,1),'dimensionsMm',x(:,1:3),'weightKg',x(:,4));
order = rap.makeOrder(raw,key,1,0.03);
one = struct('order',order,'knownS',row.order.knownS,'arrivalS',x(:,5).','dueS',row.order.dueS);
o = struct('traffic',true,'twoArms',true,'robots',row.robots);
original = rap.warehousePlan(order);
assert(isscalar(original.pallets) && n>=3 && n<=m.window);
[~,by] = sort([original.placements.sequence]);
items = original.placements(by);
[~,id] = ismember([items.boxId],[order.boxes.boxId]);
bodies = rap.supplyShapes([id.' vertcat(items.xyzMm) [items.rotationDeg].'],order.boxes);
seq = rap.supplyOrders(bodies,1,n);
result = struct('index',row.index,'sequences',strings(1,size(seq,1)), ...
    'finish',zeros(1,size(seq,1)),'methods',zeros(1,3));
% Clone the common pre-notice history. No task is on a lane before this cut.
initial = rap.openWarehouse(m,one,o);
while min([initial.events.timeS])<one.knownS
    initial = advance(initial);
end
assert(all([initial.boxes.state]=="Stored") && numel(unique(initial.slotIsland(initial.shelf>0)))==n);
for a = 1:size(seq,1)
    p = original;
    entries = items(seq(a,:));
    for j = 1:n
        entries(j).sequence = j;
    end
    p.placements = entries;
    p.pallets.boxIds = [entries.boxId];
    w = initial;
    w.planner = @(unused) p;
    result.finish(a) = complete(w,one,n);
    result.sequences(a) = join(string(seq(a,:)),"");
end
result.methods(1) = result.finish(1);
modes = ["oneway" "twoway"];
for a = 1:2
    w = rap.openSupply(initial,one,struct('supply',modes(a)));
    w.supply.begin = one.knownS;
    w.planner = @(unused) original;
    result.methods(a+1) = complete(w,one,n);
end
end

function w = advance(w)
times = [w.events.timeS];
t = min(times);
assert(t<=w.map.time.limitS);
batch = rap.sortEvents(w.events(times==t));
w.events(times==t) = [];
for e = batch
    w = rap.applyWarehouse(w,e);
end
w = rap.decideWarehouse(w);
assert(isempty(rap.validateWarehouse(w)),'test:Single','Invalid state at %d.',t);
end

function t = complete(w,in,n)
while ~isempty(w.events)
    w = advance(w);
end
w.paths = rap.robotTracks(w);
placed = w.log([w.log.kind]=="Place");
assert(numel(placed)==n && all([placed.robotId]=="A1") && isscalar(w.pallets) && ...
    w.orders.state=="Shipped" && isempty(rap.auditTraffic(w.map,w)));
recalls = struct('timeS',{},'boxId',{});
labels = struct('boxId',{},'problem',{});
assert(isempty(rap.auditIslands(w.map,in,recalls,labels,w)));
if isfield(w,'bargains')
    assert(isempty(rap.auditSupply(w.map,in,w.log,w.deckLog,w.paths,w.supply,w.bargains,w.supplyTrace)));
end
t = placed(end).timeS;
end
