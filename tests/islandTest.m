classdef islandTest < matlab.unittest.TestCase
    % Synthetic input only. Compare complete traces before running damage checks.
    properties
        Map
        Cases
        Runs
        Inputs
        Options
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(here));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Map = rap.warehouseMap("islands");
            tc.Cases = [controls(here,"islands_expected") controls(here,"islands_more")];
            [tc.Runs,tc.Inputs,tc.Options] = simulate(tc.Map,tc.Cases);
        end
    end
    methods (Test)
        function traceControls(tc)
            counts = compare(tc.Map,tc.Cases,tc.Runs,tc.Inputs,tc.Options);
            tc.verifyEqual(counts,[20 2712 452]);
        end

        function geography(tc)
            m = tc.Map;
            tc.verifyEqual(nnz(m.walkable),176);
            tc.verifyEqual(size(m.cells),[176 2]);
            tc.verifyNumElements(m.slots,440);
            tc.verifyEqual(numel(unique([m.slots.slotId])),440);
            tc.verifyEqual([m.slots([1 2 8 9 41]).slotId], ...
                ["K1-01-1" "K2-01-1" "K8-01-1" "K1-01-2" "K1-02-1"]);
            tc.verifyEqual(m.positions(ismember(m.names,["K1-01-1" "K2-01-1" "K3-07-2" "K8-11-5"]),:), ...
                [1100 3400 200;9900 3400 200;11400 5600 700;19100 10600 2200]);
            tc.verifyEqual(m.positions(ismember(m.names,["IN-1" "IN-2" "B1" "B2"]),:), ...
                [3500 500 0;18500 500 0;5500 500 0;16500 500 0]);
            tc.verifyEqual(m.positions(m.names=="K2-OUT",:),[7560 5450 0]);
            tc.verifyEqual(m.positions(m.names=="K1-IN",:),[3440 4550 0]);
            tc.verifySize(m.robots,[7 2]);
            tc.verifySize(m.feeds,[3 6]);
            tc.verifyEqual(m.time.handleS,18);
            tc.verifyEqual(m.time.rackS,42);
            tc.verifyEqual(m.beltCount,2);
            tc.verifyEqual(m.rackBaseMm(8,:),[20000 9000 1100]);
            tc.verifySize(m.parking,[24 2]);
            tc.verifyEqual(m.parking,sortrows(m.parking,[2 1]));
        end

        function directedTravel(tc)
            m = tc.Map;
            tc.verifyEqual(m.travel([5 5],[5 6]),3);
            tc.verifyEqual(m.travel([5 6],[5 5]),1);
            tc.verifyEqual(directions(m),36);
            tc.verifyEqual(rap.assignRobots(ones(7,7)),1:7);
            tc.verifyEqual(rap.assignRobots(ones(7,4)),1:4);
            tc.verifyTrue(all(isfinite(m.distance),'all'));
        end

        function previousLayout(tc)
            a = rap.warehouseMap();
            b = rap.warehouseMap("rows");
            tc.verifyEqual(a.layout,"rows");
            tc.verifyEqual(a.parking,[repmat((1:17).',4,1) repelem([2;3;12;13],17)]);
            tc.verifyEqual(rmfield(a,'travel'),rmfield(b,'travel'));
            tc.verifyEqual(a.distance,a.distance.');
            tc.verifyEqual(a.time,b.time);
            tc.verifyEqual(a.robots,[(18:22).' ones(5,1)]);
            tc.verifyEqual(nnz(a.walkable),228);
            tc.verifyNumElements(a.slots,320);
            tc.verifyEqual(a.armCount,2);
            tc.verifyFalse(isfield(a,'beltCount'));
            bad = tc.Runs{1};
            bad.map.layout = "unknown";
            tc.verifyError(@() rap.warehouseScene(bad,0),'rap:SceneInput');
            first = rap.warehouseScene(tc.Runs{1},0);
            tc.verifySize(first.racks,[8 3]);
        end

        function liveStates(tc)
            tc.verifyTrue(snapshots(tc.Map,tc.Cases{1}));
            tc.verifyTrue(snapshots(tc.Map,tc.Cases{3}));
            tc.verifyTrue(snapshots(tc.Map,tc.Cases{14}));
            tc.verifyTrue(snapshots(tc.Map,tc.Cases{19}));
        end

        function corruptHistories(tc)
            tc.verifyEqual(mutations(tc.Map,tc.Runs{8},tc.Inputs{8},tc.Options{8}),8);
        end

        function sideGrip(tc)
            a = order("PAD",2);
            a.order.boxes(1).heightMm = 99;
            a.order.boxes(2).widthMm = 20;
            opts = settings();
            opts.slotCount = 15;
            tc.verifyError(@() rap.openWarehouse(tc.Map,a,opts),'rap:WarehouseInput');
            opts.slotCount = 16;
            W = rap.openWarehouse(tc.Map,a,opts);
            tc.verifyEqual(W.heavy,[true true]);
            tc.verifyEqual(W.lightLimit,0);
            jobs = tc.Runs{8}.jobs;
            tc.verifyEqual([jobs(ismember([jobs.boxId],["EDGE-012" "EDGE-013"]) & ...
                [jobs.kind]=="Store").toPlace],["K8-IN" "K8-IN"]);
        end

        function admissionBeforeClosure(tc)
            % The second order becomes ready at the instant a failed label
            % leaves the first lane. Its first assignment must use lane two.
            a = order("FIRST",2);
            opts = settings();
            base = rap.runWarehouse(tc.Map,a,opts);
            last = find([base.log.kind]=="Place",1,'last');
            opts.labels = struct('boxId',base.log(last).boxId,'problem',"mismatch");
            diverted = rap.runWarehouse(tc.Map,a,opts);
            at = diverted.log([diverted.log.kind]=="Sort").timeS;
            b = order("NEXT",1);
            b.arrivalS = at-tc.Map.time.handleS;
            W = rap.runWarehouse(tc.Map,[a b],opts);
            tc.verifyEqual(W.orders(2).releaseS,at);
            tc.verifyEqual(W.deckLog([W.deckLog.why]=="closed").timeS,at);
            tc.verifyEqual(W.log([W.log.kind]=="Place" & [W.log.boxId]=="NEXT-001").robotId,"A2");
            tc.verifyEmpty(audits(tc.Map,[a b],opts,W));
        end

        function extracted(tc)
            a = order("ONE",1);
            opts = settings();
            opts.arm = @rap.warehouseArm;
            opts.recalls = struct('boxId',"ONE-001",'timeS',600);
            W = rap.runWarehouse(tc.Map,a,opts);
            tc.verifyEqual(W.orders.state,"Empty");
            tc.verifyEqual(W.requests.state,"Completed");
            tc.verifyEqual(W.armCalls.wanted,"ONE-001");
            tc.verifyTrue(W.armCalls.reply.ok);
            tc.verifyEqual(nnz([W.log.kind]=="Return"),1);
            tc.verifyEqual(W.problems.reason,"recall");
            tc.verifyEmpty(audits(tc.Map,a,opts,W));
        end

        function quiet(tc)
            a = order("ONE",1);
            opts = settings();
            W = rap.runWarehouse(tc.Map,a,opts);
            r = rap.warehouseReport(W);
            tc.verifyEqual(W.orders.state,"Shipped");
            tc.verifyEqual(r.orders.shipped,1);
            tc.verifyEqual(r.directSupply,1);
            tc.verifyEmpty(W.requests);
            tc.verifyEmpty(W.problems);
            tc.verifyEmpty(audits(tc.Map,a,opts,W));
        end

        function onlyRejected(tc)
            a = order("HUMAN",1);
            a.order.boxes.heightMm = 431;
            opts = settings();
            opts.slotCount = 0;
            W = rap.runWarehouse(tc.Map,a,opts);
            tc.verifyEqual(W.boxes.place,"HOLD");
            tc.verifyEqual(W.boxes.handoff,"size");
            tc.verifyEmpty(W.jobs);
            tc.verifyEmpty(audits(tc.Map,a,opts,W));
        end

        function seeded(tc)
            tc.verifyEqual(schedules(tc.Map),20);
        end

        function invalid(tc)
            m = tc.Map;
            a = order("BAD",2);
            tc.verifyError(@() rap.warehouseMap("unknown"),'rap:WarehouseInput');
            tc.verifyError(@() rap.warehouseMap(["rows" "islands"]),'rap:WarehouseInput');
            tc.verifyError(@() rap.warehouseMap(1),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,struct('traffic',true)),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,struct('traffic',true,'twoArms',false)),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,struct('twoArms',true)),'rap:WarehouseInput');
            opts = settings();
            opts.robots = 8;
            tc.verifyError(@() rap.openWarehouse(m,a,opts),'rap:WarehouseInput');
            opts.robots = 1;
            opts.slotCount = 1;
            tc.verifyError(@() rap.openWarehouse(m,a,opts),'rap:WarehouseInput');
            opts.slotCount = 7;
            % Pass the vertical intake margin but fail the horizontal side-lift margin.
            a.order.boxes(1).weightKg = 14.5;
            tc.verifyEqual(rap.inspectBox(m,a.order.boxes(1)),"");
            tc.verifyError(@() rap.openWarehouse(m,a,opts),'rap:WarehouseInput');
            opts.slotCount = 8;
            W = rap.openWarehouse(m,a,opts);
            tc.verifyEqual(W.heavy,[true false]);
            tc.verifyEqual(W.lightLimit,0);
        end
    end
end

function list = controls(here,name)
d = jsondecode(fileread(fullfile(here,'fixtures',name+".json"),Encoding="UTF-8"));
list = reshape(d.cases,1,[]);
if ~iscell(list)
    list = num2cell(list);
end
end

function [runs,inputs,options] = simulate(map,cases)
timer = tic;
for k = 1:numel(cases)
    [inputs{k},options{k}] = twoArmTest.decodeCase(cases{k});
    runs{k} = rap.runWarehouse(map,inputs{k},options{k});
end
fprintf('V33_CONTROLS warehouses=%d seconds=%.6f\n',numel(cases),toc(timer));
end

function counts = compare(map,cases,runs,inputs,options)
counts = zeros(1,3);
for k = 1:numel(cases)
    a = cases{k};
    a.report.doorArms = reshape(a.report.doorArms,1,[]);
    a.report.rackArms = reshape(a.report.rackArms,1,[]);
    W = runs{k};
    twoArmTest.checkCase(map,a,W,inputs{k},options{k});
    issues = audits(map,inputs{k},options{k},W);
    assert(isempty(issues),'test:Island','%s: %s',a.name,join(issues,", "));
    counts = counts+[1 numel(W.log) numel(W.jobs)];
end
end

function issues = audits(map,in,opts,W)
map.slotCount = opts.slotCount;
slim = struct('log',W.log,'jobs',W.jobs,'deckLog',W.deckLog, ...
    'armCalls',W.armCalls,'problems',W.problems);
issues = [rap.auditIslands(map,in,opts.recalls,opts.labels,slim); ...
    rap.auditTraffic(map,W);rap.validateWarehouse(W)];
end

function n = directions(m)
n = 0;
for x = [5 7 16 18]
    for y = 3:11
        first = [x y];
        second = [x y+1];
        if x==7 || x==18
            first = [x y+1];
            second = [x y];
        end
        assert(m.travel(first,second)==3 && m.travel(second,first)==1);
        n = n+1;
    end
end
end

function ok = snapshots(map,a)
[in,opts] = twoArmTest.decodeCase(a);
W = rap.openWarehouse(map,in,opts);
while ~isempty(W.events)
    t = [W.events.timeS];
    chosen = t==min(t);
    batch = rap.sortEvents(W.events(chosen));
    W.events(chosen) = [];
    for e = batch
        W = rap.applyWarehouse(W,e);
    end
    W = rap.decideWarehouse(W);
    issues = rap.validateWarehouse(W);
    assert(isempty(issues),'test:Live','%s at %d: %s',a.name,W.timeS,join(issues,", "));
end
ok = numel(W.log)==numel(a.events);
end

function n = mutations(map,W,in,opts)
% At t=76 both EDGE-012 and EDGE-014 are on B2.
expected = ["belt FIFO" "handler interval" "slot identity or occupancy" ...
    "heavy island" "retrieval authorization" "rejected box handled" "wrong-way travel" "handler interval"];
for k = 1:numel(expected)
    copy = W;
    m = map;
    m.slotCount = opts.slotCount;
    switch k
        case 1
            copy.log(41).boxId = "EDGE-014";
            copy.jobs(4).boxId = "EDGE-014";
        case 2
            copy.log(9).timeS = 22;
        case 3
            m.slotCount = 8;
            copy.log(43).place = "K1-01-2";
        case 4
            copy.jobs(4).toCell = map.intake(2,:);
            copy.jobs(4).toPlace = "K2-IN";
            copy.log(46).place = "K2-IN";
        case 5
            copy.log(43).kind = "Retrieve";
            copy.log(43).place = "K1-OUT";
            copy.log(43).outcome = "passed";
        case 6
            copy.log(9).boxId = "EDGE-002";
        case 7
            copy.paths = {[8 1;8 2;7 2;6 2;5 2;5 3;5 4]};
            copy.timeS = 6;
            copy.jobs = copy.jobs([]);
            copy.stops = zeros(0,3);
        case 8
            % K8 completes at 135, then again at 153 instead of 177.
            copy.log(69).timeS = copy.log(58).timeS+18;
            copy.log = copy.log([1:61 69 62:68 70:end]);
    end
    if k==7
        issues = rap.auditTraffic(m,copy);
        prefix = "Invalid traffic evidence: ";
    else
        issues = rap.auditIslands(m,in,opts.recalls,opts.labels,copy);
        prefix = "Invalid recall evidence: ";
    end
    fprintf('V33_DAMAGE %d %s\n',k,join(issues,", "));
    assert(isequal(issues,prefix+expected(k)+"."),'test:Mutation','Mutation %d: %s',k,join(issues,", "));
end
n = numel(expected);
end

function a = order(id,n)
o = struct('orderId',id,'destination',"Test",'boxCount',n,'firstBox',1,'articles',"Test", ...
    'articleIndex',ones(n,1),'dimensionsMm',repmat([400 300 200],n,1),'weightKg',5*ones(n,1));
a = struct('order',rap.makeOrder(o,id,1,0.03),'knownS',0,'dueS',3600,'arrivalS',1:n);
end

function opts = settings()
opts = struct('traffic',true,'twoArms',true,'slotCount',440,'robots',3);
opts.labels = struct('boxId',{},'problem',{});
opts.recalls = struct('boxId',{},'timeS',{});
end

function n = schedules(map)
n = 0;
for k = 1:20
    p = reshape(rap.seededOrder(12,20271201+k),1,[]);
    in = [order("A",4) order("B",4)];
    in(1).arrivalS = 6*p(1:4);
    in(2).arrivalS = 8*p(5:8);
    opts = settings();
    opts.robots = 1+mod(k,size(map.robots,1));
    opts.stops = [1 5*p(9) p(10);opts.robots 200+p(11) p(12)];
    opts.recalls = struct('boxId',"A-001",'timeS',90+5*p(11));
    opts.labels = struct('boxId',"B-003",'problem',"unreadable");
    W = rap.runWarehouse(map,in,opts);
    issues = audits(map,in,opts,W);
    assert(isempty(issues),'test:Seed','Seed %d: %s',k,join(issues,", "));
    assert(W.timeS<=map.time.limitS && isempty(W.events) && ...
        all(isfinite([W.requests.endedS])) && any([W.problems.reason]=="unreadable"));
    n = n+1;
end
end
