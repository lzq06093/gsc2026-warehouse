function [d,W,in,opts] = prioritySynthetic(row)
%PRIORITYSYNTHETIC Reproduce the seeded flow from sizes and a scenario index.
%   Inputs - Numeric synthetic trial definition.
%   Outputs - Completed trial, warehouse, input orders and options.
%   Units - grid cells for positions and model seconds for times.
%   Errors - Local identifiers include test:Priority, test:PriorityHistory.
s = row.reference.plan.index;
ranks = 1+mod(3*(s-1)+(0:4),60);
for j = 1:numel(ranks)
    b = reshape(row.boxes(j,:,:),[],4);
    n = size(b,1);
    x = struct('orderId',"example",'destination',"Test",'boxCount',n,'firstBox',1,'articles',"Test", ...
        'articleIndex',ones(n,1),'dimensionsMm',b(:,1:3),'weightKg',b(:,4));
    o = rap.makeOrder(x,"example",50+ranks(j),0.03);
    if j==1
        source = repmat(o,1,60);
    end
    source(ranks(j)) = o;
end
[in,opts,plan] = rap.flowScenario(source,s,"gate");
opts.heavyZone = row.heavy;
opts.priority = true;
for j = 1:numel(in)
    in(j).class = string(row.classes{j});
    in(j).dueS = row.dueS(j);
end
opts.stops = reshape(row.reference.stops,[],3);
for j = 1:numel(row.reference.labels)
    a = row.reference.labels(j);
    opts.labels(j) = struct('boxId',string(a.boxId),'problem',string(a.problem));
end
m = rap.warehouseMap("islands");
choices = zeros(0,8);
for k = 1:numel(plan.desired)
    earlier = rap.runWarehouse(m,in,opts);
    windows = rap.flowDwell(earlier,plan.knownS);
    selected = rap.flowSelect(windows,earlier.owner,plan.desired(k),choices,plan.seed+600+k);
    choices(k,:) = selected;
    opts.recalls(k) = struct('boxId',earlier.ids(selected(3)),'timeS',selected(6));
end
[d,W] = rap.flowRun(in,opts,plan,choices);
[match,key] = rap.flowCrosscheck(d,row.reference);
d.conditions = rap.flowCondition(d,match);
assert(match,'test:PriorityHistory','Case %d differs at %s.',row.index,key);
if isfield(d.report,'priority')
    a = d.report.priority;
    b = row.reference.report.priority;
    assert(isequal(a.admissions(:),reshape(string(b.admissions),[],1)) && ...
        isequal(a.promotions(:),reshape(string(b.promotions),[],1)) && ...
        isequal(a.levels(:),b.levels(:)),'test:Priority','Priority record mismatch in %d.',row.index);
else
    assert(~isfield(row.reference.report,'priority'));
end
end
