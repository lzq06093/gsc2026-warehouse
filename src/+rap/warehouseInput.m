function [W,code] = warehouseInput(job,folder)
%WAREHOUSEINPUT Four artificial warehouses and three archived log-only sources.
names = ["s01" "s02" "s03" "s04" "g02" "g05" "g17"];
code = find(names==job,1);
assert(~isempty(code),'rap:ExecutionInput','Unlisted job.');
if code>4
    % The launcher has authenticated the original S9 archive in a separate workspace.
    text = fileread(fullfile(folder,job+".json"),Encoding="UTF-8");
    values = warehouseSignatures();
    assert(rap.gate4Hash(text)==values(code-4),'rap:ExecutionInput','History changed.');
    W = jsondecode(text);
    return
end
m = rap.warehouseMap("islands");
sizes = {1,[2 3],[4 4 4],[6 6 6 6]};
group = sizes{code};
in = repmat(struct('order',struct(),'knownS',0,'dueS',0,'arrivalS',[]),1,numel(group));
clock = rap.seededOrder(sum(group),20274840+code);
base = 0;
for j = 1:numel(group)
    n = group(j);
    id = compose("O%02d",j);
    c = struct('orderId',id,'destination',"Test",'boxCount',n,'firstBox',1,'articles',"Test", ...
        'articleIndex',ones(n,1),'dimensionsMm',repmat([400 300 200],n,1),'weightKg',5*ones(n,1));
    in(j).order = rap.makeOrder(c,id,j,.03);
    in(j).knownS = (code==3)*4*m.time.loadS;
    in(j).dueS = m.time.firstDueS+(j-1)*m.time.truckS;
    in(j).arrivalS = m.time.arrivalGapS*reshape(clock(base+(1:n)),1,[]);
    base = base+n;
end
opts = struct('traffic',true,'twoArms',true,'slotCount',numel(m.slots),'robots',size(m.robots,1));
if code==4
    opts.labels = struct('boxId',"O03-003",'problem',"mismatch");
end
W = rap.runWarehouse(m,in,opts);
assert(isempty(W.events) && isempty(rap.validateWarehouse(W)) && ...
    isempty(rap.auditTraffic(m,W)),'rap:ExecutionInput','Invalid synthetic history.');
end

function signatures = warehouseSignatures()
signatures = ["0ae7f2e94cb9daae6a34385fb731163e60511d13efa4d821fdc5fb5db7f84e90" "c0cba9cbb2e249db33990d120220ac4d4a58adbf6fa79d107c73eddb07378198" "d0e6e76037f5dd0e3fc8401ab7c1a75cd12554f76dfd641397822bf5d24ed3bc"];
end
