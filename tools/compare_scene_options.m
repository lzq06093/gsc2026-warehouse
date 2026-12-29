function totals = compare_scene_options(baseline)
%COMPARE_SCENE_OPTIONS Compare time-sensitive fields under the existing synthetic switches.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
[ok,where] = fileattrib(baseline);
assert(ok && where.directory,'scene:BenchmarkSource','Missing comparison folder.');
addpath(fullfile(root,'src'),where.Name);
scene_baseline(where.Name);
cases = ["battery" "express_cart" "faults" "priority" "supply" "heavy" "order_change"];
counts = [21 14 29 6 20 7 30];
totals = [0 0 0];
for k = 1:numel(cases)
    bank = jsondecode(fileread(fullfile(root,'tests','fixtures',cases(k)+".json")));
    assert(numel(bank.cases)==counts(k));
    group = [0 0 0];
    for j = 1:numel(bank.cases)
        row = bank.cases(j);
        switch cases(k)
            case "express_cart"
                [~,W] = rap.cartSynthetic(row);
            case "priority"
                [~,W] = rap.prioritySynthetic(row);
            case "heavy"
                [~,W] = rap.heavySynthetic(row);
            otherwise
                [~,W] = rap.changeSynthetic(row);
        end
        times = unique([0 W.timeS [W.log.timeS]]);
        times = unique([times times(1:end-1)+1 floor((times(1:end-1)+times(2:end))/2)]);
        group = group+compare(W,times);
    end
    totals = totals+group;
    fprintf('%s histories %d samples %d bytes %d\n',cases(k),group);
end
W = integration();
totals = totals+compare(W,0:W.oversize.combinedEndS);
fprintf('Including oversize histories %d samples %d bytes %d\n',totals);
end

function n = compare(W,times)
a = before59.warehouseScene(W,times);
b = rap.warehouseScene(W,times);
left = unicode2native(jsonencode(a),'UTF-8');
assert(isequaln(a,b) && isequal(left,unicode2native(jsonencode(b),'UTF-8')),'scene:BenchmarkMismatch', ...
    'Optional scene fields changed.');
n = [1 numel(times) numel(left)];
end

function W = integration()
% Same mixed four-carton example as oversizeTest, including the side-stream recall.
x = struct('orderId',"Mix",'destination',"Test",'boxCount',4,'firstBox',1,'articles',"Test", ...
    'articleIndex',ones(4,1),'dimensionsMm',[300 200 150;900 400 200;300 200 150;300 200 150], ...
    'weightKg',[3;5;251;32]);
in = struct('order',rap.makeOrder(x,"Mix",1,0.03),'knownS',0,'dueS',5400,'arrivalS',10:10:40);
m = rap.warehouseMap("islands");
opts = struct('traffic',true,'twoArms',true,'heavyZone',true, ...
    'recalls',struct('boxId',"Mix-002",'timeS',50));
extra = rap.oversizeMap();
opts.oversize = repmat(cell2struct(cell(1,numel(extra.fields)),cellstr(extra.fields),2),1,0);
W = rap.runWarehouse(m,in,opts);
end
