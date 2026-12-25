classdef trafficTest < matlab.unittest.TestCase
    % All cases use synthetic cargo. Timing excludes independent replay.
    properties
        Map
        Cases
        Jams
        Inputs
        Results
    end

    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            data = jsondecode(fileread(fullfile(here,'fixtures','traffic_expected.json'),Encoding="UTF-8"));
            source = jsondecode(fileread(fullfile(here,'fixtures','warehouse_expected.json'),Encoding="UTF-8"));
            tc.Cases = data.cases;
            tc.Jams = data.jams;
            tc.Map = rap.warehouseMap();
            [tc.Inputs,tc.Results] = examples(tc.Map,tc.Cases,source.cases);
        end
    end

    methods (Test)
        function unobstructed(tc)
            timer = tic;
            [path,done] = rap.planRoute(tc.Map,0,1,{[18 1]},[6 1;5 14]);
            fprintf('V28_PLAN_ROUTE seconds=%.6f\n',toc(timer));
            tc.verifyEqual(done,[20 42]);
            tc.verifyEqual(path,decode([18 1],'12W8.13N1W8.13S13E'));
            tc.verifyEqual(path(end,:),[18 1]);
            tc.verifyEqual(size(path,1)-1,68);
        end

        function routeTies(tc)
            % The drop is constrained by another robot. Pick as early as
            % possible and resolve the slack by reverse direction order.
            other = [repmat([6 1],16,1);5 1];
            [p,d] = rap.planRoute(tc.Map,0,1,{[6 3],other},[6 2;6 1]);
            tc.verifyEqual(d,[9 25]);
            tc.verifyEqual(p,decode([6 3],'1S9.1E1S2E3W8.12E'));
            p = rap.planRoute(tc.Map,0,1,{[6 3]},[5 2]);
            tc.verifyEqual(p,decode([6 3],'1S1W8.1S13E'));
            tc.verifyEqual(rap.planRoute(tc.Map,0,1,{[6 3]},[]),decode([6 3],'2S12E'));
        end

        function temporaryParking(tc)
            doors = {[6 3],[18 2],[17 1]};
            p = rap.planRoute(tc.Map,0,1,doors,[6 1]);
            tc.verifyEqual(p,decode([6 3],'2S8.1N'));
            p = rap.planRoute(tc.Map,0,1,[doors {[6 5;6 4;6 3]}],[]);
            tc.verifyEqual(p,[6 3;6 2]);
            p = rap.planRoute(tc.Map,0,1,{[6 1],[18 2],[17 1],[6 2]},[6 1]);
            tc.verifyEqual(p,decode([6 1],'8.1W1N'));
            locked = {[6 3],[5 3],[7 3],[6 2],[6 4]};
            tc.verifyEmpty(rap.planRoute(tc.Map,0,1,locked,[6 1]));
            tc.verifyEmpty(rap.planRoute(tc.Map,0,1,{[18 1]},[19 1]));
        end

        function horizon(tc)
            % At 591 the last action can finish and reach a temporary cell.
            late = [repmat([6 1],590,1);5 1];
            [p,d] = rap.planRoute(tc.Map,0,1,{[6 2],late},[6 1]);
            tc.verifyEqual(d,599);
            tc.verifyEqual(size(p,1),601);
            tc.verifyEqual(p(end,:),[6 2]);
            tc.verifyEmpty(rap.planRoute(tc.Map,0,1,{[6 2],[6 1;late]},[6 1]));
        end

        function jams(tc)
            tc.verifyEqual(compareJams(tc.Map,tc.Jams),20);
        end

        function warehouses(tc)
            observed = compareExamples(tc.Map,tc.Cases,tc.Inputs,tc.Results);
            tc.verifyEqual(observed,[34 8 0 0;66 16 25 0;204 56 180 0;729 232 882 0;237 66 701 10]);
        end

        function legacy(tc)
            tc.verifyEqual(legacyExamples(tc.Map,tc.Cases,tc.Inputs),4);
        end

        function assignment(tc)
            tc.verifyEqual(rap.assignRobots([1 2;2 10]),[2 1]);
            tc.verifyEqual(rap.assignRobots(ones(5,3)),[1 2 3]);
            tc.verifyEqual(rap.assignRobots([7;3;3]),2);
            tc.verifyEqual(rap.assignRobots([1 0;1 0;0 3]),[3 1]);
            tc.verifyEqual(compareAssignments(),100);
        end

        function interruptedPick(tc)
            a = oneOrder("PICK",1);
            W = rap.runWarehouse(tc.Map,a,options(1,[1 15 5]));
            tc.verifyEqual([W.jobs.pickedS W.jobs.droppedS],[28 50]);
            tc.verifyFalse(any([W.log.eventId]=="ev-000006"));
            tc.verifyEqual(W.reroutes,2);
            tc.verifyEmpty(rap.auditTraffic(tc.Map,W));
            tc.verifyEmpty(rap.auditWarehouse(tc.Map,a,W,true));
            tc.verifyNotEmpty(rap.auditWarehouse(tc.Map,a,W));
        end

        function interruptedDrop(tc)
            a = oneOrder("DROP",1);
            opts = options(1,[1 36 5]);
            W = rap.openWarehouse(tc.Map,a,opts);
            W = tick(tick(tick(W)));
            tc.verifyEqual(W.timeS,36);
            tc.verifyTrue(W.failed);
            tc.verifyEqual(W.boxes.robotId,"R1");
            tc.verifyEqual(W.boxes.state,"InTransit");
            tc.verifyTrue(isnan(W.dropDue));
            tc.verifyEmpty(rap.validateWarehouse(W));
            W = rap.runWarehouse(tc.Map,a,opts);
            tc.verifyEqual([W.jobs.pickedS W.jobs.droppedS],[20 49]);
            tc.verifyEmpty(rap.auditTraffic(tc.Map,W));
        end

        function protectedService(tc)
            a = oneOrder("HEALTHY",1);
            W = rap.runWarehouse(tc.Map,a,options(3,[3 15 5;2 15 5]));
            tc.verifyEqual([W.jobs.pickedS W.jobs.droppedS],[20 42]);
            tc.verifyEqual(W.log([W.log.kind]=="Pick").eventId,"ev-000008");
            tc.verifyEqual(W.reroutes,2);
            tc.verifyEmpty(rap.auditTraffic(tc.Map,W));
            tc.verifyEmpty(rap.auditWarehouse(tc.Map,a,W,true));
            W = rap.runWarehouse(tc.Map,a,options(2,[2 36 3]));
            tc.verifyEqual(W.log([W.log.kind]=="Drop").eventId,"ev-000007");
            tc.verifyEqual(W.jobs.droppedS,42);
        end

        function corruptTracks(tc)
            tc.verifyTrue(all(damagedTracks(tc.Map)));
        end

        function corruptLog(tc)
            W = tc.Results{5};
            slim = struct('plans',{W.plans},'log',W.log);
            tc.verifyEmpty(rap.auditWarehouse(tc.Map,tc.Inputs{5},slim,true));
            slim.log(1).eventId = slim.log(2).eventId;
            tc.verifyNotEmpty(rap.auditWarehouse(tc.Map,tc.Inputs{5},slim,true));
            slim.log = W.log;
            slim.log(find([W.log.type]=="RobotFailure",1)).outcome = "failed";
            tc.verifyNotEmpty(rap.auditWarehouse(tc.Map,tc.Inputs{5},slim,true));
            slim.log = W.log;
            slim.log(find([W.log.kind]=="Drop",1)).timeS = 51;
            tc.verifyNotEmpty(rap.auditWarehouse(tc.Map,tc.Inputs{5},slim,true));
        end

        function seeded(tc)
            tc.verifyEqual(checkSeeds(tc.Map),20);
        end

        function badStops(tc)
            m = tc.Map;
            a = tc.Inputs{1};
            tc.verifyError(@() rap.openWarehouse(m,a,struct('traffic',1)),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,struct('stops',[1 2 1])),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,options(1,[2 3 1])),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,options(1,[0 3 1])),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,options(1,[1 -1 3])),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,options(1,[1 3 0])),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,options(1,[1 3 2.5])),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,options(1,[1 3])),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,options(1,[1 5 2;1 3 2])),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,options(1,[1 0 5;1 4 1])),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(m,a,options(1,[1 2 Inf])),'rap:WarehouseInput');
            W = rap.openWarehouse(m,a,options(2,[2 0 2;1 0 2;1 3 2]));
            tc.verifyEqual(W.stops,[1 0 2;2 0 2;1 3 2]);
        end
    end
end

function opts = options(n,stops)
opts = struct('traffic',true,'robots',n,'planner',@baseline,'stops',stops);
end

function [inputs,results] = examples(map,cases,prior)
for k = 1:numel(cases)
    a = cases{k};
    if isfield(a,'source')
        b = prior(strcmp({prior.name},a.source));
        assert(a.robots==b.robots && a.slotCount==b.slotCount);
    else
        b = a;
    end
    a.pallets = b.pallets;
    inputs{k} = build(b.orders);
    opts = options(a.robots,a.stops);
    opts.slotCount = a.slotCount;
    timer = tic;
    results{k} = rap.runWarehouse(map,inputs{k},opts);
    seconds = toc(timer);
    r = rap.warehouseReport(results{k});
    fprintf('V28_TRAFFIC %s seconds=%.6f events=%d jobs=%d extraS=%d reroutes=%d\n', ...
        a.name,seconds,r.events,r.jobs,r.extraS,r.reroutes);
    comparePallets(results{k},a.pallets);
end
end

function count = legacyExamples(map,cases,inputs)
count = 0;
for j = 1:4
    a = cases{j};
    opts = struct('robots',a.robots,'planner',@baseline,'slotCount',a.slotCount);
    default = rap.runWarehouse(map,inputs{j},opts);
    opts.traffic = false;
    explicit = rap.runWarehouse(map,inputs{j},opts);
    assert(~isfield(default,'traffic') && isequaln(default,explicit));
    count = count+1;
end
end

function count = compareAssignments()
count = 0;
for i = 1:100
    n = 1+mod(i,5);
    m = 1+mod(floor(i/5),n);
    p = rap.seededOrder(2*n*m,20270218+i);
    d = reshape(mod(p(1:n*m),8),n,m);
    selected = rap.assignRobots(d);
    best = matchpairs(d,100);
    assert(numel(unique(selected))==m && size(best,1)==m && ...
        sum(d(sub2ind(size(d),selected,1:m)))==sum(d(sub2ind(size(d),best(:,1),best(:,2)))));
    count = count+1;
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

function comparePallets(W,pallets)
assert(numel(W.pallets)==numel(pallets));
for p = 1:numel(W.pallets)
    planned = pallets(p);
    actual = W.pallets(p);
    ref = actual.orderId+"-"+compose("%03d",planned.boxes(:).');
    assert(actual.palletId==string(planned.palletId) && isequal(actual.boxIds,ref));
end
end

function counts = compareExamples(map,cases,inbound,results)
for k = 1:numel(cases)
    W = results{k};
    a = cases{k};
    r = rap.warehouseReport(W);
    counts(k,:) = [r.events r.jobs r.extraS r.reroutes];
    assert(isempty(rap.validateWarehouse(W)) && isempty(rap.auditWarehouse(map,inbound{k},W,true)));
    assert(isempty(rap.auditTraffic(map,W)));
    tracks = rap.robotTracks(W);
    assert(r.jobs==numel(a.jobs) && r.events==numel(a.events) && numel(tracks)==numel(a.tracks));
    for j = 1:numel(tracks)
        assert(isequal(tracks{j},decode(map.robots(j,:),a.tracks{j})));
    end
    for i = 1:r.events
        x = W.log(i);
        e = a.events{i};
        type = "TaskCompletion";
        kind = string(e{3});
        if ismember(kind,["BoxArrival" "OrderArrival" "RobotFailure" "RobotRecovery"])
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
    target.moves = target.moves(:).';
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

function path = decode(start,s)
segments = regexp(s,'(\d+)([EWNS.])','tokens');
steps = [1 0;-1 0;0 1;0 -1;0 0];
path = start;
for k = 1:numel(segments)
    n = str2double(segments{k}{1});
    step = steps('EWNS.'==segments{k}{2},:);
    path = [path;path(end,:)+(1:n).'*step];
end
end

function count = compareJams(map,jams)
count = 0;
for a = reshape(jams,1,[])
    start = num2cell(a.start,2).';
    goals = num2cell(a.goal,2).';
    [paths,done] = rap.settleRoutes(map,0,start,goals);
    assert(isequal([done{:}],a.doneS(:).'));
    for j = 1:numel(paths)
        assert(isequal(paths{j},decode(a.start(j,:),a.tracks{j})));
    end
    count = count+1;
end
end

function ok = damagedTracks(map)
sample = struct('paths',{{[18 1;18 2;18 3],[19 1;19 2;19 3]}}, ...
    'jobs',struct([]),'timeS',2,'stops',zeros(0,3));
assert(isempty(rap.auditTraffic(map,sample)));
bad = sample;
bad.paths{1}(3,:) = [18 4];
ok(1) = ~isempty(rap.auditTraffic(map,bad));
bad = sample;
bad.paths{1} = [18 1;18 2;18 3;19 3;19 4];
bad.paths{2} = repmat([19 1],5,1);
bad.timeS = 4;
ok(2) = ~isempty(rap.auditTraffic(map,bad));
bad = sample;
bad.paths{1}(3,:) = [19 2];
bad.paths{2}(3,:) = [19 2];
ok(3) = ~isempty(rap.auditTraffic(map,bad));
bad.paths{2}(3,:) = [18 2];
ok(4) = ~isempty(rap.auditTraffic(map,bad));
bad = sample;
bad.stops = [1 0 1];
ok(5) = ~isempty(rap.auditTraffic(map,bad));
bad = sample;
bad.paths{1}(end,:) = [];
ok(6) = ~isempty(rap.auditTraffic(map,bad));
bad = sample;
bad.paths = {[18 1;19 1;19 2]};
ok(7) = ~isempty(rap.auditTraffic(map,bad));
W = rap.runWarehouse(map,oneOrder("AUDIT",1),options(1,[]));
assert(isempty(rap.auditTraffic(map,W)));
bad = W;
bad.jobs.pickedS = W.jobs.pickedS-1;
ok(8) = ~isempty(rap.auditTraffic(map,bad));
bad = W;
bad.jobs.droppedS = W.jobs.droppedS-1;
ok(9) = ~isempty(rap.auditTraffic(map,bad));
bad = W;
bad.stops = [1 W.jobs.pickedS-1 1];
ok(10) = ~isempty(rap.auditTraffic(map,bad));
bad = sample;
bad.paths{1}(3,:) = [19 2];
ok(11) = ~isempty(rap.auditTraffic(map,bad));
end

function count = checkSeeds(map)
count = 0;
for k = 1:20
    p = rap.seededOrder(12,20270320+k);
    a = [oneOrder("A",p(1)) oneOrder("B",p(2))];
    input = rap.inboundSchedule([a.order],20270340+k);
    input(2).arrivalS = input(2).arrivalS-map.time.openS;
    input(1).knownS = p(3)*5;
    input(2).knownS = p(4)*5;
    input(1).order.boxes(end).weightKg = 0;
    n = 3+mod(k,3);
    opts = options(n,[1 p(5)*5 p(6);n p(7)*10 p(8)*2;1 90+p(9) p(10)]);
    opts.slotCount = mod(k,9);
    W = rap.runWarehouse(map,input,opts);
    issues = [rap.auditWarehouse(map,input,W,true);rap.auditTraffic(map,W);rap.validateWarehouse(W)];
    assert(isempty(issues),'test:TrafficSeed','Case %d: %s',k,join(issues,", "));
    count = count+1;
end
end
