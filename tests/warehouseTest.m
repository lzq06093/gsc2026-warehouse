classdef warehouseTest < matlab.unittest.TestCase
    % End-to-end synthetic material flow, with separate snapshot and replay checks.
    properties
        Map
        Cases
        Inbound
        Results
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            src = jsondecode(fileread(fullfile(here,'fixtures','warehouse_expected.json'),Encoding="UTF-8"));
            tc.Cases = src.cases;
            tc.Map = rap.warehouseMap();
            [tc.Inbound,tc.Results] = examples(tc.Map,tc.Cases);
        end
    end
    methods (Test)
        function geometry(tc)
            m = tc.Map;
            tc.verifyEqual([m.width m.height m.cellMm],[22 20 1000]);
            tc.verifyEqual(nnz(m.walkable),228);
            tc.verifyEqual(numel(m.slots),320);
            tc.verifyEqual(m.blockOrder,[3 2 4 1 5]);
            tc.verifyEqual([m.slots(m.slotOrder(1:8)).slotId],["S11-11-2" "S11-11-3" "S11-11-4" ...
                "S11-11-1" "S08-11-2" "S11-10-2" "S12-11-2" "S08-11-3"]);
            tc.verifyEqual(m.slots(1).access,[2 4]);
            tc.verifyEqual(m.slots(end).access,[21 11]);
            tc.verifyFalse(any(m.walkable(4:11,[3 4 7 8 11 12 15 16 19 20]),'all'));
            tc.verifyFalse(any(m.walkable(15:end,:),'all'));
            tc.verifyEqual(m.travel([18 1],[6 1]),12);
            tc.verifyEqual(m.travel([6 1],[10 11]),14);
            tc.verifyEqual(m.travel([2 8],[5 8]),11);
            tc.verifyEqual(m.distance,m.distance.');
            tc.verifyTrue(all(isfinite(m.distance),'all'));
            tc.verifyEqual(m.positions([1 3 4 323 end],:), ...
                [5500 0 0;2500 3500 0;2500 3500 1400;4500 14500 0;20500 14500 0]);
        end

        function intake(tc)
            m = tc.Map;
            b = tc.Inbound{1}.order.boxes(1);
            tc.verifyEqual(rap.inspectBox(m,resizeBox(b,[800 580 1300 1])),"");
            tc.verifyEqual(rap.inspectBox(m,resizeBox(b,[580 800 1300 1])),"");
            tc.verifyEqual(rap.inspectBox(m,resizeBox(b,[801 400 300 251])),"size");
            tc.verifyEqual(rap.inspectBox(m,resizeBox(b,[700 581 300 1])),"size");
            tc.verifyEqual(rap.inspectBox(m,resizeBox(b,[800 580 1301 1])),"size");
            tc.verifyEqual(rap.inspectBox(m,resizeBox(b,[800 580 300 251])),"weight");
            tc.verifyEqual(rap.inspectBox(m,resizeBox(b,[800 580 300 250])),"armLoad");
            tc.verifyEqual(rap.inspectBox(m,resizeBox(b,[801 580 -1 251])),"invalid");
            tc.verifyEqual(rap.inspectBox(m,struct()),"invalid");
        end

        function storageChoices(tc)
            W = rap.openWarehouse(tc.Map,tc.Inbound{2});
            tc.verifyEqual(chosen(W,1),"S11-11-2");
            tc.verifyEqual(chosen(W,3),"S11-11-1");
            W.known(:) = true;
            tc.verifyEqual(chosen(W,1),"S15-11-2");
            tc.verifyEqual(chosen(W,8),"S08-11-2");
            tc.verifyEqual(chosen(W,13),"S11-11-2");
            W.shelf(tc.Map.slotOrder(1)) = 1;
            tc.verifyEqual(chosen(W,1),"S11-11-3");
            tc.verifyEqual(chosen(W,13),"S08-11-2");
            W.shelf(1:32:end) = 8;
            W.shelf(tc.Map.slotOrder(1)) = 8;
            tc.verifyEqual(chosen(W,13),"S11-11-3");
            W.shelf(:) = 8;
            tc.verifyEqual(rap.chooseSlot(W,1),0);
            W.shelf(:) = 0;
            W.slotCount = 8;
            tc.verifyEqual(chosen(W,1),"S03-05-2");
            W.slotCount = 0;
            tc.verifyEqual(rap.chooseSlot(W,1),0);
        end

        function schedules(tc)
            a = tc.Inbound{3};
            b = tc.Inbound{4};
            tc.verifyTrue(isequaln(rap.inboundSchedule([a.order],20270127),a));
            tc.verifyTrue(isequaln(rap.inboundSchedule([b.order],20270128),b));
            tc.verifyTrue(isequaln(rap.inboundSchedule([a.order],31),rap.inboundSchedule([a.order],31)));
        end

        function exactEvidence(tc)
            counts = compareExamples(tc.Map,tc.Cases,tc.Inbound,tc.Results);
            tc.verifyEqual(counts,[34 8 1800;68 17 1800;204 56 3600;733 234 3600]);
            r = rap.warehouseReport(tc.Results{3});
            tc.verifyEqual([r.peakStored r.directSupply],[8 24]);
            r = rap.warehouseReport(tc.Results{2});
            tc.verifyEqual([r.handoffs.size r.handoffs.armLoad],[3 2]);
            tc.verifyTrue(isnan(r.orders(3).shippedS) && isnan(r.orders(3).lateS));
            tc.verifyEqual(tc.Results{2}.orders(3).state,"Empty");
        end

        function snapshotBatches(tc)
            tc.verifyTrue(snapshotCheck(tc.Map,tc.Inbound{1},tc.Cases(1),tc.Results{1}));
            tc.verifyTrue(snapshotCheck(tc.Map,tc.Inbound{2},tc.Cases(2),tc.Results{2}));
        end

        function truckBoundary(tc)
            opts = struct('robots',5,'planner',@singletons);
            a = oneOrder("TEN",10);
            W = rap.runWarehouse(tc.Map,a,opts);
            tc.verifyEqual(nnz([W.log.kind]=="Load"),10);
            tc.verifyEqual([W.log(end-1:end).kind],["Load" "Depart"]);
            tc.verifyEqual([W.log(end-1:end).timeS],[1800 1800]);
            tc.verifyTrue(all([W.pallets.state]=="Shipped"));
            tc.verifyEqual(W.orders.shippedS,1800);
            tc.verifyEmpty(rap.auditWarehouse(tc.Map,a,W));
            tc.verifyEmpty(rap.validateWarehouse(W));
            tc.verifyError(@() rap.runWarehouse(tc.Map,oneOrder("ELEVEN",11),opts),'rap:TruckCapacity');
        end

        function noSkippingAtTruck(tc)
            a = [oneOrder("A",6) oneOrder("B",5) oneOrder("C",1)];
            opts = struct('robots',5,'planner',@singletons);
            W = rap.runWarehouse(tc.Map,a,opts);
            tc.verifyEqual([W.orders.shippedS],[1800 3600 3600]);
            r = rap.warehouseReport(W);
            tc.verifyEqual([r.orders.lateS],[800 2600 2600]);
            tc.verifyEmpty(rap.auditWarehouse(tc.Map,a,W));
        end

        function replayCorruption(tc)
            tc.verifyTrue(all(damagedLog(tc.Map,tc.Inbound{1},tc.Results{1})));
            tc.verifyTrue(all(damagedStock(tc.Map,tc.Inbound{2},tc.Results{2})));
            reduced = struct('plans',{tc.Results{1}.plans},'log',tc.Results{1}.log);
            tc.verifyEmpty(rap.auditWarehouse(tc.Map,tc.Inbound{1},reduced));
        end

        function snapshotCorruption(tc)
            tc.verifyTrue(all(damagedSnapshot(tc.Results{1})));
            W = rap.openWarehouse(tc.Map,tc.Inbound{1});
            W = rap.applyWarehouse(W,W.events(2));
            W.boxes(1).positionMm(2) = 500;
            tc.verifyNotEmpty(rap.validateWarehouse(W));
        end

        function seededInputs(tc)
            tc.verifyEqual(checkSeeds(tc.Map),20);
        end

        function frozenPlanner(tc)
            entry = oneOrder("COMPARE",3);
            o = entry.order;
            tc.verifyEqual(rap.warehousePlan(o),frozenReference(o));
            W = rap.runWarehouse(tc.Map,entry);
            tc.verifyEqual(numel(W.robotJobs),3);
            tc.verifyEqual(W.slotCount,320);
            tc.verifyEmpty(rap.auditWarehouse(tc.Map,entry,W));
        end

        function badInput(tc)
            a = tc.Inbound{1};
            tc.verifyError(@() rap.openWarehouse(tc.Map,[a a]),'rap:WarehouseInput');
            copy = a;
            copy.order.boxes(2).boxId = copy.order.boxes(1).boxId;
            tc.verifyError(@() rap.openWarehouse(tc.Map,copy),'rap:WarehouseInput');
            b = a;
            b.knownS = -1;
            tc.verifyError(@() rap.openWarehouse(tc.Map,b),'rap:WarehouseInput');
            b = a;
            b.arrivalS(1) = 0.5;
            tc.verifyError(@() rap.openWarehouse(tc.Map,b),'rap:WarehouseInput');
            b = a;
            b.dueS = Inf;
            tc.verifyError(@() rap.openWarehouse(tc.Map,b),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(tc.Map,a,struct('robots',6)),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(tc.Map,a,struct('slotCount',-1)),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(tc.Map,a,struct('planner',1)),'rap:WarehouseInput');
        end

        function rejectedLoadAndTimeout(tc)
            W = readyToLoad(tc.Map);
            W.boxes(1).positionMm(3) = 100;
            tc.verifyError(@() rap.applyWarehouse(W,W.events(1)),'rap:LoadRefused');
            a = oneOrder("LATE",1);
            a.knownS = tc.Map.time.limitS+1;
            tc.verifyError(@() rap.runWarehouse(tc.Map,a),'rap:WarehouseStalled');
        end
    end
end

function [inputs,results] = examples(map,cases)
for k = 1:numel(cases)
    a = cases(k);
    inputs{k} = build(a.orders);
    opts = struct('robots',a.robots,'slotCount',a.slotCount,'planner',@baseline);
    timer = tic;
    results{k} = rap.runWarehouse(map,inputs{k},opts);
    seconds = toc(timer);
    fprintf('V27_WAREHOUSE %s seconds=%.6f events=%d jobs=%d\n', ...
        a.name,seconds,numel(results{k}.log),numel(results{k}.jobs));
end
end

function input = build(items)
for i = 1:numel(items)
    a = items(i);
    id = string(a.orderId);
    rows = a.boxes;
    n = size(rows,1);
    data = struct('orderId',id,'destination',"Test",'boxCount',n,'firstBox',1, ...
        'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',rows(:,1:3),'weightKg',rows(:,4));
    input(i) = struct('order',rap.makeOrder(data,id,i,0.03),'knownS',a.knownS, ...
        'dueS',a.dueS,'arrivalS',rows(:,5).');
end
end

function a = oneOrder(id,n)
a = build(struct('orderId',id,'knownS',0,'dueS',1000,'boxes',repmat([600 400 200 6 0],n,1)));
end

function plan = baseline(order)
configs = rap.methodConfigs();
plan = rap.runConfig(order,configs(1));
end

function plan = singletons(order)
for j = 1:numel(order.boxes)
    b = order.boxes(j);
    pid = order.orderId+string(sprintf('-P%02d',j));
    positions(j) = struct('boxId',b.boxId,'palletId',pid,'sequence',1,'xyzMm',[0 0 0],'rotationDeg',0);
    pallets(j) = struct('palletId',pid,'orderId',order.orderId,'state',"Closed", ...
        'boxIds',b.boxId,'totalWeightKg',b.weightKg,'topMm',b.heightMm);
end
plan = struct('placements',positions,'pallets',pallets);
end

function b = resizeBox(b,values)
b.lengthMm = values(1);
b.widthMm = values(2);
b.heightMm = values(3);
b.weightKg = values(4);
end

function name = chosen(W,i)
name = W.map.slots(rap.chooseSlot(W,i)).slotId;
end

function counts = compareExamples(map,cases,inbound,results)
for k = 1:numel(cases)
    W = results{k};
    a = cases(k);
    r = rap.warehouseReport(W);
    counts(k,:) = [r.events r.jobs r.endS];
    assert(isempty(rap.validateWarehouse(W)) && isempty(rap.auditWarehouse(map,inbound{k},W)));
    assert(numel(W.pallets)==numel(a.pallets) && r.jobs==numel(a.jobs) && r.events==numel(a.events));
    for p = 1:numel(W.pallets)
        planned = a.pallets(p);
        actual = W.pallets(p);
        ref = actual.orderId+"-"+compose("%03d",planned.boxes(:).');
        assert(actual.palletId==string(planned.palletId) && isequal(actual.boxIds,ref));
    end
    for i = 1:r.events
        x = W.log(i);
        e = a.events{i};
        type = "TaskCompletion";
        kind = string(e{3});
        if ismember(kind,["BoxArrival" "OrderArrival"])
            type = kind;
            kind = "";
        end
        expected = [string(sprintf('ev-%06d',e{1})) type kind string(e(4:9)).'];
        fields = [x.eventId x.type x.kind x.robotId x.boxId x.palletId x.orderId x.place x.outcome];
        assert(x.timeS==e{2} && isequal(fields,expected),'test:Event','Event %d differs in %s.',i,a.name);
    end
    for i = 1:r.jobs
        x = W.jobs(i);
        j = a.jobs{i};
        assert(isequal([x.kind x.boxId x.fromPlace x.toPlace],string(j([1 3 9 10])).') && ...
            isequal([x.robot x.assignedS x.pickedS x.droppedS],[j{2} j{6:8}]) && ...
            isequal(x.fromCell,j{4}(:).') && isequal(x.toCell,j{5}(:).'), ...
            'test:Job','Job %d differs in %s.',i,a.name);
    end
    target = a.report;
    target.orders = reshape(target.orders,1,[]);
    target.busyS = target.busyS(:).';
    for m = 1:numel(target.orders)
        target.orders(m).orderId = string(target.orders(m).orderId);
        for f = ["closedS" "shippedS" "lateS"]
            if isempty(target.orders(m).(f))
                target.orders(m).(f) = NaN;
            end
        end
    end
    assert(isequaln(r,target),'test:WarehouseReport','Report differs in %s.',a.name);
end
end

function W = tick(W)
times = [W.events.timeS];
mask = times==min(times);
batch = rap.sortEvents(W.events(mask));
W.events(mask) = [];
for event = batch
    W = rap.applyWarehouse(W,event);
end
W = rap.decideWarehouse(W);
end

function ok = snapshotCheck(map,inbound,a,target)
opts = struct('robots',a.robots,'slotCount',a.slotCount,'planner',@baseline);
W = rap.openWarehouse(map,inbound,opts);
while ~isempty(W.events)
    W = tick(W);
    issues = rap.validateWarehouse(W);
    assert(isempty(issues),'test:Snapshot','At t=%d: %s',W.timeS,join(issues,", "));
end
ok = isequaln(W.log,target.log) && isequaln(W.jobs,target.jobs);
end

function ok = damagedLog(map,input,W)
% Numeric event IDs in insertion order, independent of log positions.
fields = {
    1,'eventId',"ev-000002"
    2,'timeS',11
    9,'timeS',29
    9,'robotId',"R2"
    9,'boxId',"K1A-002"
    10,'timeS',53
    12,'place',"S11-11-2"
    10,'outcome',"size"
    15,'boxId',"K1A-002"
    15,'outcome',"closed"
    15,'timeS',139
    30,'outcome',"done"
    31,'timeS',390
    32,'timeS',418
    8,'timeS',1201
    33,'timeS',1261
    34,'timeS',1801};
for i = 1:size(fields,1)
    changed = W;
    j = find([W.log.eventId]==string(sprintf('ev-%06d',fields{i,1})),1);
    changed.log(j).(fields{i,2}) = fields{i,3};
    ok(i) = ~isempty(rap.auditWarehouse(map,input,changed));
end
changed = W;
changed.log(end-1) = [];
ok(end+1) = ~isempty(rap.auditWarehouse(map,input,changed));
changed = W;
changed.log(end) = [];
ok(end+1) = ~isempty(rap.auditWarehouse(map,input,changed));
end

function ok = damagedStock(map,input,W)
a = W;
a.log(find([a.log.place]=="HOLD",1)).outcome = "done";
ok(1) = ~isempty(rap.auditWarehouse(map,input,a));
a = W;
a.log(find([a.log.type]=="BoxArrival",1)).place = "IN-2";
ok(2) = ~isempty(rap.auditWarehouse(map,input,a));
a = W;
a.log(find([a.log.outcome]=="armLoad",1)).outcome = "accepted";
ok(3) = ~isempty(rap.auditWarehouse(map,input,a));
a = W;
a.log(find([a.log.place]=="F1-1",1)).place = "F1-2";
ok(4) = ~isempty(rap.auditWarehouse(map,input,a));
a = oneOrder("HIGH",2);
a.arrivalS = [0 200];
a.order.boxes(1).heightMm = 451;
W = rap.runWarehouse(map,a,struct('planner',@baseline));
at = find([W.log.kind]=="Drop",1);
assert(W.log(at).place=="S11-11-1" && isempty(rap.auditWarehouse(map,a,W)));
W.log(at).place = "S11-11-2";
ok(5) = ~isempty(rap.auditWarehouse(map,a,W));
end

function ok = damagedSnapshot(W)
for k = 1:8
    a = W;
    switch k
        case 1
            a.boxes(2).boxId = a.boxes(1).boxId;
        case 2
            a.pallets(1).boxIds(1) = [];
        case 3
            a.pallets(1).totalWeightKg = 0;
        case 4
            a.pallets(1).topMm = 0;
        case 5
            a.boxes(1).place = "HOLD";
        case 6
            a.boxes(1).positionMm(3) = 0.5;
        case 7
            a.boxes(2) = [];
        case 8
            a.shelf(5) = 1;
    end
    ok(k) = ~isempty(rap.validateWarehouse(a));
end
end

function passed = checkSeeds(m)
passed = 0;
for k = 1:20
    p = rap.seededOrder(12,20270129+k);
    a = [oneOrder("A",p(1)) oneOrder("B",p(2))];
    in = rap.inboundSchedule([a.order],20270301+k);
    in(2).arrivalS = in(2).arrivalS-m.time.openS;
    in(1).knownS = 5*p(4);
    in(2).knownS = 10*p(5);
    in(1).order.boxes(end).widthMm = 650;
    in(2).order.boxes(1).weightKg = 0;
    in(2).order.boxes(end).heightMm = 451;
    opts = struct('planner',@baseline,'slotCount',mod(k,8),'robots',mod(k,5)+1);
    W = rap.runWarehouse(m,in,opts);
    state = rap.validateWarehouse(W);
    issues = rap.auditWarehouse(m,in,W);
    assert(isempty(state) && isempty(issues),'test:Seed','Seed %d: %s',k,join([state;issues],", "));
    passed = passed+1;
end
end

function plan = frozenReference(order)
[~,c] = rap.frozenSettings();
index = [1 find([c.method]=="B1") find([c.method]=="M1R")];
for k = index
    [plans{k},r(k)] = rap.runConfig(order,c(k));
end
first = index(1:5);
second = index([1 6:9]);
i = rap.pickPlan([r(first).palletCount],[r(first).erc],r(1).palletCount+1);
j = rap.pickPlan([r(second).palletCount],[r(second).erc],r(first(i)).palletCount);
plan = plans{second(j)};
end

function W = readyToLoad(map)
W = rap.openWarehouse(map,oneOrder("UNSAFE",1),struct('planner',@baseline));
while ~any([W.orders.state]=="Loading")
    W = tick(W);
end
assert(W.events(1).payload.kind=="Load");
end
