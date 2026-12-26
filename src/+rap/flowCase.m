function [d,W] = flowCase(orders,index,series)
%FLOWCASE Replan after each request. Keep the last complete execution only.
timer = tic;
[in,opts,plan] = rap.flowScenario(orders,index,series);
m = rap.warehouseMap("islands");
choices = zeros(0,8);
for j = 1:numel(plan.desired)
    previous = rap.runWarehouse(m,in,opts);
    assert(isempty(previous.events),'rap:WarehouseStalled','Unprocessed events.');
    windows = rap.flowDwell(previous,plan.knownS);
    pick = rap.flowSelect(windows,previous.owner,plan.desired(j),choices,plan.seed+600+j);
    choices(j,:) = pick;
    opts.recalls(j) = struct('boxId',previous.ids(pick(3)),'timeS',pick(6));
end
[d,W] = rap.flowRun(in,opts,plan,choices,timer);
end
