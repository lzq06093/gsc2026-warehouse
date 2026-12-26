classdef heavyTest < matlab.unittest.TestCase
    % Controls for bottom support, sorted station priority and physical replay.
    properties
        Rows
        Run
        Inputs
        Options
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            a = jsondecode(fileread(fullfile(here,'fixtures','heavy.json'),Encoding="UTF-8"));
            [tc.Rows,tc.Run,tc.Inputs,tc.Options] = controls(a);
        end
    end
    methods (Test)
        function specification(tc)
            a = rap.bigArm();
            tc.verifyEqual([a.payloadKg a.reachMm a.axes a.bodyKg],[50 2050 6 560]);
            tc.verifyEqual(a.wristNm,[206 206 127]);
            tc.verifyEqual(a.speedDegS,[175 175 175 250 250 355]);
            tc.verifyEqual(a.unknown,["link dimensions" "wrist load diagram"]);
            m = tc.Run{1}.map;
            tc.verifyEqual(m.armModels.door,["UR20" a.model]);
            tc.verifyEqual(m.armModels.rack,[repmat("UR20",1,7) a.model]);
            tc.verifyEqual(m.armModels.outbound,["UR20" "UR20" a.model]);
        end

        function loadBoundaries(tc)
            b = tc.Inputs{1}(1).order.boxes(1);
            b.weightKg = 22;
            margin = rap.bigArmLoad(b);
            tc.verifyEqual([margin.overheadKg margin.forkNm],[17.5 53.455],'AbsTol',1e-10);
            tc.verifyEqual(rap.inspectBox(rap.warehouseMap("islands"),b),"armLoad");
            tc.verifyEqual(rap.inspectBox(tc.Run{1}.map,b),"");
            b.weightKg = (195.7/9.81-2.4)/0.55;
            tc.verifyTrue(rap.bigArmLoad(b).fork);
            b.weightKg = b.weightKg+1e-4;
            tc.verifyEqual(rap.inspectBox(tc.Run{1}.map,b),"bigArm");
            b.weightKg = 39.5;
            tc.verifyTrue(rap.bigArmLoad(b).overhead);
            b.weightKg = 39.501;
            tc.verifyFalse(rap.bigArmLoad(b).overhead);
            b.weightKg = 251;
            tc.verifyEqual(rap.inspectBox(tc.Run{1}.map,b),"weight");
            b.lengthMm = 671;
            tc.verifyEqual(rap.inspectBox(tc.Run{1}.map,b),"size");
            b.weightKg = NaN;
            tc.verifyEqual(rap.inspectBox(tc.Run{1}.map,b),"invalid");
            tc.verifyError(@() rap.bigArmLoad(b),'rap:HeavyInput');
        end

        function switches(tc)
            m = rap.warehouseMap("islands");
            in = tc.Inputs{1};
            o = tc.Options{1};
            tc.verifyError(@() rap.openWarehouse(rap.warehouseMap(),in,o),'rap:WarehouseInput');
            o.heavyZone = 1;
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.heavyZone = [true false];
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.heavyZone = false;
            a = rap.runWarehouse(m,in,o);
            b = rap.runWarehouse(m,in,rmfield(o,'heavyZone'));
            tc.verifyEqual(a.log,b.log);
            tc.verifyEqual(a.jobs,b.jobs);
            tc.verifyEqual(a.deckLog,b.deckLog);
            tc.verifyEqual(a.paths,b.paths);
            tc.verifyEqual(rap.warehouseReport(a),rap.warehouseReport(b));
            tc.verifyFalse(isfield(b,'big'));
            tc.verifyEqual(rap.warehouseReport(a).handoffs.armLoad,1);
        end

        function admissions(tc)
            d = tc.Rows{1}.report.heavyZone;
            tc.verifyEqual(d.admissions(1:3),["3600|1|O02-P01" "3600|2|O03-P01" "3600|3|O01-P01"]);
            tc.verifyEqual(d.boxes,"O01-001");
            tc.verifyEqual(d.heavyOrders,[true false false false false]);
            tc.verifyEqual(tc.Rows{2}.report.heavyZone.ordinaryS,70);
            tc.verifyEqual(tc.Rows{3}.calls{1}.station,3);
            tc.verifyTrue(tc.Rows{3}.calls{1}.topDown);
            tc.verifyEqual(tc.Run{3}.armCalls(1).palletId,"O05-P01");
            tc.verifyEqual(tc.Run{4}.armCalls(1).arm,3);
            tc.verifyEqual(tc.Rows{1}.report.handoffs.bigArm,0);
            tc.verifyEqual(flags(tc.Rows),[true true true true false false true]);
        end

        function topDown(tc)
            [b,m] = column();
            [a,steps] = rap.topDownArm(b,b(1).boxId);
            tc.verifyTrue(a.ok);
            tc.verifyEqual(a.takesS,9*m.time.placeS);
            tc.verifyEqual(a.back.afterS,5*m.time.placeS);
            tc.verifyEqual([steps.item],[5 4 3 2 1 2 3 4 5]);
            tc.verifyEqual([a.decks{1}.boxId],[b(2:5).boxId]);
            tc.verifyEqual(vertcat(a.decks{1}.xyzMm),[0 0 0;0 200 0;300 0 0;0 400 0]);
            rap.auditTopDown(b,b(1).boxId,a,steps,m);
            tc.verifyError(@() rap.topDownArm(b,"missing"),'rap:HeavyInput');
            tc.verifyError(@() rap.topDownArm(b,[b(1).boxId b(1).boxId]),'rap:HeavyInput');
        end

        function extraPallet(tc)
            d = overflow();
            map = rap.heavyMap(rap.warehouseMap("islands"));
            [a,moves] = rap.topDownArm(d,d(1).boxId);
            tc.verifyEqual(a.takesS,3*map.time.placeS+map.time.swapS);
            tc.verifyEqual(a.back.afterS,2*map.time.placeS);
            tc.verifyEqual([moves.item],[3 1 3]);
            tc.verifyEqual([moves.pallet],[1 1 2]);
            tc.verifyEqual(numel(a.decks{1}),10);
            tc.verifyEqual(a.decks{2}.boxId,d(3).boxId);
            tc.verifyEqual(a.decks{2}.xyzMm,[0 0 0]);
            rap.auditTopDown(d,d(1).boxId,a,moves,map);
            [one,steps] = rap.topDownArm(d(1),d(1).boxId);
            tc.verifyEmpty(one.decks{1});
            rap.auditTopDown(d(1),d(1).boxId,one,steps,map);
        end

        function tiesAndMultiple(tc)
            [b,m] = column();
            b = b([2 1 3 4]);
            b(1).positionMm = [300 0 0];
            b(2).positionMm = [0 200 0];
            b(3).positionMm = [0 0 0];
            b(4).positionMm = [0 0 150];
            [r,steps] = rap.topDownArm(b,[b.boxId]);
            tc.verifyEqual([steps.item],[4 3 2 1]);
            tc.verifyEmpty(r.decks{1});
            rap.auditTopDown(b,[b.boxId],r,steps,m);
        end

        function corruptions(tc)
            tc.verifyEqual(damage(tc.Run,tc.Inputs,tc.Options),6);
            tc.verifyEqual(damageTake(),4);
        end

        function capacity(tc)
            m = rap.warehouseMap("islands");
            o = tc.Options{1};
            o.slotCount = 10;
            in = tc.Inputs{1};
            in(2).order.boxes(1).weightKg = 20;
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            in(2).order.boxes(1).weightKg = 42;
            a = rap.runWarehouse(m,in,o);
            tc.verifyEqual(rap.warehouseReport(a).handoffs.bigArm,1);
            tc.verifyEmpty(rap.auditIslands(a.map,in,o.recalls,o.labels,a));
        end

        function rendering(tc)
            tc.verifyEqual(renderCheck(tc.Run{1}),3);
        end
    end
end

function [records,runs,inputs,options] = controls(raw)
for k = 1:numel(raw.cases)
    [d,W,in,o] = rap.heavySynthetic(raw.cases(k));
    assert(all(d.conditions(2:end)));
    records{k} = d;
    runs{k} = W;
    inputs{k} = in;
    options{k} = o;
end
end

function x = flags(rows)
x = cellfun(@(d) d.conditions(1),rows);
end

function [b,m] = column()
x = struct('orderId',"Test",'destination',"Test",'boxCount',5,'firstBox',1,'articles',"item", ...
    'articleIndex',ones(5,1),'dimensionsMm',repmat([300 200 150],5,1),'weightKg',22*ones(5,1));
a = rap.makeOrder(x,"Test",1,0.03);
b = a.boxes;
for j = 1:numel(b)
    b(j).positionMm = [0 0 (j-1)*150];
    b(j).rotationDeg = 0;
end
m = rap.heavyMap(rap.warehouseMap("islands"));
end

function d = overflow()
x = struct('orderId',"Test",'destination',"Test",'boxCount',12,'firstBox',1,'articles',"item", ...
    'articleIndex',ones(12,1),'dimensionsMm',[repmat([300 400 150],2,1);repmat([600 400 400],10,1)], ...
    'weightKg',3*ones(12,1));
a = rap.makeOrder(x,"Test",1,0.03);
d = a.boxes;
positions = [0 0 0;300 0 0;0 0 150;repelem([600 0;0 400;600 400],3,1) repmat([0;400;800],3,1)];
for j = 1:numel(d)
    d(j).positionMm = positions(j,:);
    d(j).rotationDeg = 0;
end
end

function n = damage(runs,inputs,opts)
messages = ["heavy order on UR20 lane" "heavy island" "heavy priority" "UR20 unloaded heavy box" ...
    "heavy door" "UR20 fetched heavy deck"];
for n = 1:numel(messages)
    k = 1+3*(n==6);
    W = runs{k};
    touched = [W.log.boxId]=="O01-001";
    switch n
        case 1
            W.admitLog(1,3) = 1;
        case 2
            j = find(touched & [W.log.kind]=="Shelve",1);
            W.log(j).robotId = "K1";
        case 3
            W.admitLog(3,3) = 2;
        case 4
            j = find(touched & [W.log.kind]=="Unload",1);
            W.log(j).robotId = "U1";
        case 5
            j = find(touched & [W.log.type]=="BoxArrival",1);
            W.log(j).place = "IN-1";
        case 6
            j = find([W.log.kind]=="Fetch",1);
            W.log(j).robotId = "A1";
    end
    o = opts{k};
    issues = rap.auditIslands(W.map,inputs{k},o.recalls,o.labels,W);
    assert(~isempty(issues) && any(contains(issues,messages(n))),'test:Heavy','Mutation %d got %s',n,join(issues));
    fprintf('V36_DAMAGE %d %s\n',n,issues(1));
end
end

function n = damageTake()
[b,m] = column();
[r,steps] = rap.topDownArm(b,b(1).boxId);
reasons = ["reverse return order" "unload sequence" "step time" "bounds or mass"];
for n = 1:numel(reasons)
    x = steps;
    switch n
        case 1
            x([6 7]) = x([7 6]);
        case 2
            x([1 2]) = x([2 1]);
        case 3
            x(1).elapsedS = 0;
        case 4
            x(6).xyzMm(1) = 1201;
    end
    caught = false;
    try
        rap.auditTopDown(b,b(1).boxId,r,x,m);
    catch ex
        caught = strcmp(ex.identifier,'rap:FlowAudit') && contains(ex.message,reasons(n));
        fprintf('V36_LIFT %d %s\n',n,ex.message);
    end
    assert(caught);
end
end

function n = renderCheck(W)
s = rap.warehouseScene(W,3600);
h = rap.drawWarehouse(W.map,[W.orders.orderId],s);
cleanup = onCleanup(@() close(h.figure));
n = nnz(arrayfun(@(p) numel(p.XData)==8,h.arm));
assert(isequal(h.heavyStock.UserData,"O01-001") && h.heavyStock.LineWidth>2);
end
