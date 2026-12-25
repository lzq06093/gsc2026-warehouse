classdef recallFlowTest < matlab.unittest.TestCase
    % Synthetic controls for pre-load recall and isolated arm planning.
    properties
        Map
        Fixture
        Results
        Inputs
        Options
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Map = rap.warehouseMap();
            tc.Fixture = jsondecode(fileread(fullfile(here,'fixtures','recall_flow_expected.json'),Encoding="UTF-8"));
            [tc.Results,tc.Inputs,tc.Options] = examples(tc.Map,tc.Fixture.cases);
        end
    end
    methods (Test)
        function controls(tc)
            counts = compareAll(tc.Map,tc.Fixture.cases,tc.Results,tc.Inputs,tc.Options);
            tc.verifyEqual(counts,[21 1433 327]);
        end

        function refits(tc)
            tc.verifyEqual(checkRefits(tc.Fixture.refits),10);
        end

        function armControls(tc)
            tc.verifyEqual(checkArms(tc.Fixture.arms),3);
        end

        function singletonLifecycle(tc)
            [fresh,requested] = singletonLedger();
            tc.verifyEmpty(rap.validateLedger(fresh));
            tc.verifyEmpty(rap.validateLedger(requested));
            station = rap.recallStation();
            [cellState,first] = rap.stepRecall(station,rap.openCell(station,requested));
            tc.verifyEqual(first.kind,"Extract");
            tc.verifyEqual(cellState.ledger.boxes.state,"Returned");
            tc.verifyEmpty(rap.validateLedger(cellState.ledger));
            [final,steps] = rap.runRecall(station,requested);
            tc.verifyEqual(steps(end).kind,"Close");
            tc.verifyEqual(final.ledger.pallets.state,"Closed");
            tc.verifyEmpty(rap.validateLedger(final.ledger));
        end

        function singletonCorruption(tc)
            [fresh,requested] = singletonLedger();
            copy = fresh;
            copy.pallets.boxIds = strings(1,0);
            tc.verifyNotEmpty(rap.validateLedger(copy));
            copy = fresh;
            copy.bufferIds = fresh.boxes.boxId;
            tc.verifyNotEmpty(rap.validateLedger(copy));
            copy = requested;
            copy.requestIds = strings(1,0);
            tc.verifyNotEmpty(rap.validateLedger(copy));
        end

        function singletonArm(tc)
            fresh = singletonLedger();
            reply = rap.warehouseArm(fresh.boxes,fresh.boxes.boxId);
            tc.verifyTrue(reply.ok);
            tc.verifyEqual(reply.takesS,18);
            tc.verifyEqual(reply.back,struct('boxId',fresh.boxes.boxId,'afterS',18));
            tc.verifyNumElements(reply.decks,1);
            tc.verifyEqual(reply.decks{1},decodeRows(zeros(0,5),"SINGLE"));
            tc.verifySize(reply.decks{1},[1 0]);
        end

        function stackedPairArm(tc)
            input = oneOrder("PAIR",2);
            deck = input.order.boxes;
            deck(1).positionMm = [0 0 0];
            deck(2).positionMm = [0 0 200];
            [deck.rotationDeg] = deal(0);
            reply = rap.warehouseArm(deck,[deck.boxId]);
            tc.verifyTrue(reply.ok);
            tc.verifyEqual(reply.takesS,36);
            tc.verifyEqual([reply.back.afterS],[18 36]);
            tc.verifyEqual([reply.back.boxId],[deck(2).boxId deck(1).boxId]);
            tc.verifyNumElements(reply.decks,1);
            tc.verifyEqual(reply.decks{1},decodeRows(zeros(0,5),"PAIR"));
            tc.verifySize(reply.decks{1},[1 0]);
        end

        function singletonOutbound(tc)
            in = [oneOrder("SINGLE",1) oneOrder("OTHER",2)];
            opts = struct('traffic',true,'recalls',struct('boxId',"SINGLE-001",'timeS',500));
            timer = tic;
            W = rap.runWarehouse(tc.Map,in,opts);
            fprintf('V29_SINGLE_OUT seconds=%.6f\n',toc(timer));
            track = W.log([W.log.palletId]=="SINGLE-P01");
            tc.verifyEqual([track.kind],["Place" "Convey" "Fetch" "Return" "Recall"]);
            tc.verifyTrue(track(2).timeS<opts.recalls.timeS);
            tc.verifyEqual(track(end).outcome,"empty");
            tc.verifyEqual([W.orders.state],["Empty" "Shipped"]);
            tc.verifyEqual([W.boxes.state],["Returned" "Shipped" "Shipped"]);
            tc.verifyEmpty(rap.auditRecallFlow(tc.Map,in,opts.recalls,W));
            tc.verifyEmpty(rap.auditTraffic(tc.Map,W));
            tc.verifyEmpty(rap.validateWarehouse(W));
        end

        function legacy(tc)
            tc.verifyEqual(checkLegacy(tc.Map),5);
        end

        function fullArm(tc)
            in = oneOrder("REAL",3);
            opts = struct('traffic',true,'planner',@baseline,'robots',3);
            opts.recalls = struct('boxId',{"REAL-001","REAL-002"},'timeS',{60,350});
            timer = tic;
            W = rap.runWarehouse(tc.Map,in,opts);
            seconds = toc(timer);
            r = rap.warehouseReport(W);
            fprintf('V29_FULL_ARM seconds=%.6f early=%d final=%d completed=%d failed=%d\n', ...
                seconds,r.recalls.earlyRuns,r.recalls.finalRuns,r.recalls.completed,r.recalls.failedRuns);
            tc.verifyEqual([r.recalls.earlyRuns r.recalls.finalRuns r.recalls.completed r.recalls.failedRuns],[1 1 2 0]);
            tc.verifyEqual(r.orders.shipped,1);
            tc.verifyEmpty(rap.auditTraffic(tc.Map,W));
            tc.verifyEmpty(rap.auditRecallFlow(tc.Map,in,opts.recalls,W));
            tc.verifyEmpty(rap.validateWarehouse(W));
        end

        function allReturned(tc)
            in = oneOrder("EMPTY",1);
            in.arrivalS = 80;
            opts = struct('traffic',true,'recalls',struct('boxId',"EMPTY-001",'timeS',0));
            W = rap.runWarehouse(tc.Map,in,opts);
            r = rap.warehouseReport(W);
            tc.verifyEqual([r.orders.releaseS r.orders.returned r.orders.pallets],[0 1 0]);
            tc.verifyEqual(W.boxes.place,"RET");
            tc.verifyEqual(W.boxes.positionMm,[1500 14500 0]);
            tc.verifyEqual(W.orders.state,"Empty");
            tc.verifyEmpty(rap.auditRecallFlow(tc.Map,in,opts.recalls,W));
            tc.verifyEmpty(rap.auditTraffic(tc.Map,W));
        end

        function timestamps(tc)
            tc.verifyTrue(snapshot(tc.Map,tc.Fixture.cases{1}));
            tc.verifyTrue(snapshot(tc.Map,tc.Fixture.cases{7}));
            tc.verifyTrue(snapshot(tc.Map,tc.Fixture.cases{8}));
            tc.verifyTrue(snapshot(tc.Map,tc.Fixture.cases{9}));
            tc.verifyTrue(snapshot(tc.Map,tc.Fixture.cases{20}));
        end

        function damage(tc)
            tc.verifyTrue(all(mutants(tc.Map,tc.Inputs,tc.Options,tc.Results)));
        end

        function preventRecallLoad(tc)
            W = tc.Results{16};
            pos = find([W.log.type]=="RecallRequest",1);
            fake = W.log(pos+1);
            fake.kind = "Load";
            fake.eventId = "ev-000040";
            fake.timeS = 1260;
            fake.place = "TRUCK";
            W.log = [W.log(1:pos) fake W.log(pos+1:end)];
            problems = rap.auditRecallFlow(tc.Map,tc.Inputs{16},tc.Options{16}.recalls,W);
            tc.verifyNotEmpty(problems);
            tc.verifyTrue(any(contains(problems,"recalled box loaded")));
        end

        function seeded(tc)
            tc.verifyEqual(seeds(tc.Map),20);
        end

        function invalidOptions(tc)
            in = oneOrder("BAD",1);
            in.knownS = 8;
            good = struct('boxId',"BAD-001",'timeS',12);
            bad = struct('boxId',"BAD-001",'timeS',10);
            opts = struct('traffic',true,'recalls',[good bad]);
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.recalls = good;
            opts.recalls.boxId = "MISSING";
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.recalls = good;
            opts.recalls.timeS = 7;
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.recalls.timeS = 9.5;
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.recalls.timeS = -1;
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.recalls = [good;good];
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.recalls = good;
            opts.arm = 42;
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,struct('recalls',good)),'rap:WarehouseInput');
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,struct('arm',@simpleArm)),'rap:WarehouseInput');
        end
    end
end

function [results,inputs,options] = examples(map,cases)
elapsed = 0;
for k = 1:numel(cases)
    a = cases{k};
    [inputs{k},options{k}] = prepare(a);
    timer = tic;
    results{k} = rap.runWarehouse(map,inputs{k},options{k});
    elapsed = elapsed+toc(timer);
    fprintf('V29_CASE %s events=%d jobs=%d\n',a.name,numel(results{k}.log),numel(results{k}.jobs));
end
fprintf('V29_CASES seconds=%.6f\n',elapsed);
end

function [in,opts] = prepare(a)
in = build(a.orders);
opts = struct('traffic',true,'robots',a.robots,'slotCount',a.slotCount,'stops',a.stops);
opts.recalls = repmat(struct('boxId',"",'timeS',0),1,numel(a.recalls));
for k = 1:numel(a.recalls)
    pair = a.recalls{k};
    opts.recalls(k) = struct('boxId',string(pair{1}),'timeS',pair{2});
end
opts.planner = @(o) prescribed(o,a.pallets);
call = 0;
opts.arm = @stub;

    function reply = stub(deck,wanted)
        call = call+1;
        source = a.arm(call);
        assert(deck(1).palletId==string(source.palletId) && isequal(wanted,string(source.want(:).')));
        reply = decodeReply(source,deck(1).orderId);
    end
end

function plan = prescribed(order,supplied)
id = order.orderId;
source = supplied(startsWith(string({supplied.palletId}),id+"-P"));
at = 0;
for d = 1:numel(source)
    pid = string(source(d).palletId);
    rows = source(d).boxes;
    ids = id+"-"+compose("%03d",rows(:,1).');
    [ok,idx] = ismember(ids,[order.boxes.boxId]);
    assert(all(ok));
    boxes = order.boxes(idx);
    decks(d) = struct('palletId',pid,'orderId',id,'state',"Closed",'boxIds',ids, ...
        'totalWeightKg',sum([boxes.weightKg]),'topMm',max(rows(:,4)+[boxes.heightMm].'));
    for j = 1:numel(ids)
        at = at+1;
        positions(at) = struct('boxId',ids(j),'palletId',pid,'sequence',j, ...
            'xyzMm',rows(j,2:4),'rotationDeg',rows(j,5));
    end
end
plan = struct('placements',positions,'pallets',decks);
end

function poses = decodeRows(rows,id)
poses = repmat(struct('boxId',"",'xyzMm',zeros(1,3),'rotationDeg',0),1,size(rows,1));
for k = 1:size(rows,1)
    poses(k).boxId = id+"-"+compose("%03d",rows(k,1));
    poses(k).xyzMm = rows(k,2:4);
    poses(k).rotationDeg = rows(k,5);
end
end

function reply = decodeReply(a,id)
reply.ok = a.ok;
reply.takesS = a.takesS;
reply.back = repmat(struct('boxId',"",'afterS',0),1,0);
if iscell(a.back)
    for k = 1:numel(a.back)
        pair = a.back{k};
        reply.back(k) = struct('boxId',string(pair{1}),'afterS',pair{2});
    end
else
    for k = 1:size(a.back,1)
        reply.back(k) = struct('boxId',id+"-"+compose("%03d",a.back(k,1)),'afterS',a.back(k,2));
    end
end
reply.decks = cell(1,0);
if a.ok
    if isempty(a.decks)
        reply.decks{1} = decodeRows(zeros(0,5),id);
    elseif iscell(a.decks)
        for k = 1:numel(a.decks)
            reply.decks{k} = decodeRows(a.decks{k},id);
        end
    else
        for k = 1:size(a.decks,1)
            reply.decks{k} = decodeRows(reshape(a.decks(k,:,:),[],5),id);
        end
    end
end
end

function counts = compareAll(map,cases,results,inputs,options)
counts = [0 0 0];
for k = 1:numel(cases)
    a = cases{k};
    W = results{k};
    counts = counts+[1 numel(W.log) numel(W.jobs)];
    assert(numel(W.log)==numel(a.events) && numel(W.jobs)==numel(a.jobs),'test:Counts','%s',a.name);
    for j = 1:numel(W.log)
        x = W.log(j);
        kind = x.kind;
        if kind==""
            kind = x.type;
        end
        outcome = x.outcome;
        if outcome=="done"
            outcome = "";
        end
        row = join([string(str2double(extractAfter(x.eventId,3))) string(x.timeS) kind x.robotId ...
            x.boxId x.palletId x.orderId x.place outcome],"|");
        assert(row==string(a.events{j}),'test:Event','%s: %s, expected %s',a.name,row,a.events{j});
    end
    for j = 1:numel(W.jobs)
        x = W.jobs(j);
        r = a.jobs{j};
        assert(isequal([x.kind x.boxId x.fromPlace x.toPlace],string(r([1 3 9 10])).') && ...
            isequal([x.robot x.assignedS x.pickedS x.droppedS],[r{2} r{6:8}]) && ...
            isequal(x.fromCell,r{4}(:).') && isequal(x.toCell,r{5}(:).'),'test:Job','%s %d',a.name,j);
    end
    paths = rap.robotTracks(W);
    for j = 1:a.robots
        assert(isequal(paths{j},decode(map.robots(j,:),a.tracks{j})));
    end
    target = a.report;
    target.moves = target.moves(:).';
    target.busyS = target.busyS(:).';
    target.orders = reshape(target.orders,1,[]);
    for j = 1:numel(target.orders)
        target.orders(j).orderId = string(target.orders(j).orderId);
        if isfield(target.orders,'state')
            target.orders(j).state = string(target.orders(j).state);
        end
        for key = ["shippedS" "closedS" "lateS"]
            if isempty(target.orders(j).(key))
                target.orders(j).(key) = NaN;
            end
        end
    end
    assert(isequaln(rap.warehouseReport(W),target),'test:Report','%s',a.name);
    if isempty(a.recalls)
        assert(~isfield(W,'requests') && isempty(rap.auditWarehouse(map,inputs{k},W,true)));
    else
        compareHistory(W,a);
        slim = struct('log',W.log,'jobs',W.jobs,'deckLog',W.deckLog,'armCalls',W.armCalls);
        issues = rap.auditRecallFlow(map,inputs{k},options{k}.recalls,slim);
        assert(isempty(issues),'test:Replay','%s: %s',a.name,join(issues,", "));
    end
    issues = [rap.auditTraffic(map,W);rap.validateWarehouse(W)];
    assert(isempty(issues),'test:Snapshot','%s: %s',a.name,join(issues,", "));
end
end

function compareHistory(W,a)
assert(numel(W.requests)==numel(a.requests) && numel(W.armCalls)==numel(a.arm));
for j = 1:numel(a.requests)
    q = W.requests(j);
    data = a.requests{j};
    assert(isequal([q.boxId q.stage q.state],string(data([1 3 4])).') && ...
        isequal([q.timeS q.endedS],[data{2} data{5}]) && q.deferred==data{6},'test:Request','%s %d',a.name,j);
end
for j = 1:numel(a.arm)
    ask = W.armCalls(j);
    expected = a.arm(j);
    assert(ask.timeS==expected.timeS && ask.palletId==string(expected.palletId) && ...
        isequal(ask.wanted,string(expected.want(:).')) && ...
        isequal(ask.reply,decodeReply(expected,extractBefore(ask.palletId,"-P"))));
end
given = W.deckLog([W.deckLog.why]=="plan");
assert(numel(given)==numel(a.pallets));
for item = given
    deck = a.pallets(string({a.pallets.palletId})==item.palletId);
    oid = extractBefore(item.palletId,"-P");
    assert(item.stacked==0 && item.timeS==W.orders([W.orders.orderId]==oid).releaseS && ...
        isequal(item.boxes,decodeRows(deck.boxes,oid)));
end
changes = W.deckLog([W.deckLog.why]~="plan");
assert(numel(changes)==numel(a.decks));
for j = 1:numel(changes)
    item = changes(j);
    e = a.decks{j};
    assert(item.timeS==e{1} && item.palletId==string(e{2}) && item.why==string(e{3}) && ...
        item.stacked==e{4} && isequal(item.boxes,decodeRows(e{5},extractBefore(item.palletId,"-P"))), ...
        'test:Deck','%s %d',a.name,j);
end
end

function n = checkRefits(samples)
n = 0;
for a = reshape(samples,1,[])
    [rows,ok] = rap.refitPallet(a.boxes,a.placed,a.rest);
    assert(ok==~isempty(a.result) && (isequal(a.result,rows) || (~ok && isempty(rows))));
    n = n+1;
end
end

function n = checkArms(samples)
n = 0;
for a = reshape(samples,1,[])
    data = struct('orderId',"A",'knownS',0,'dueS',1000,'boxes',[a.boxes zeros(size(a.boxes,1),1)]);
    in = build(data);
    ids = [in.order.boxes.boxId];
    deck = in.order.boxes(a.placed(:,1));
    for j = 1:numel(deck)
        deck(j).positionMm = a.placed(j,2:4);
        deck(j).rotationDeg = a.placed(j,5);
    end
    reply = rap.warehouseArm(deck,ids(a.want));
    assert(isequal(reply,decodeReply(a,"A")));
    n = n+1;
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


function n = checkLegacy(map)
here = fileparts(mfilename('fullpath'));
prior = jsondecode(fileread(fullfile(here,'fixtures','warehouse_expected.json'),Encoding="UTF-8"));
data = jsondecode(fileread(fullfile(here,'fixtures','traffic_expected.json'),Encoding="UTF-8"));
n = 0;
for j = 1:numel(data.cases)
    a = data.cases{j};
    if isfield(a,'source')
        in = build(prior.cases(strcmp({prior.cases.name},a.source)).orders);
    else
        in = build(a.orders);
    end
    opts = struct('traffic',true,'planner',@baseline,'robots',a.robots,'slotCount',a.slotCount,'stops',a.stops);
    before = rap.runWarehouse(map,in,opts);
    opts.recalls = struct('boxId',{},'timeS',{});
    opts.arm = @simpleArm;
    after = rap.runWarehouse(map,in,opts);
    assert(isequaln(before,after) && ~isfield(after,'requests') && numel(before.log)==a.report.events);
    n = n+1;
end
end

function ok = snapshot(map,a)
[in,opts] = prepare(a);
W = rap.openWarehouse(map,in,opts);
while ~isempty(W.events)
    W = tick(W);
    issues = rap.validateWarehouse(W);
    assert(isempty(issues),'test:Snapshot','%s t=%d: %s',a.name,W.timeS,join(issues,", "));
end
ok = numel(W.log)==numel(a.events);
end

function detected = mutants(map,inputs,options,results)
cases = [1 1 1 1 1 1 1 1 1 8 7 8 7];
for k = 1:numel(cases)
    j = cases(k);
    copy = results{j};
    switch k
        case 1
            copy.log(find([copy.log.type]=="RecallRequest",1)).outcome = "handedToHuman";
        case 2
            copy.log(find([copy.log.type]=="RecallRequest",1)) = [];
        case 3
            copy.log(find([copy.log.kind]=="Return",1)) = [];
        case 4
            copy.jobs(1).toPlace = "IN-2";
        case 5
            copy.jobs(2).boxId = "X01-001";
        case 6
            copy.deckLog(1).boxes(2).xyzMm = [0 0 0];
        case 7
            copy.deckLog(1).boxes(1).xyzMm(3) = 15;
        case 8
            copy.log(find([copy.log.kind]=="Place",1)).boxId = "X01-002";
        case 9
            copy.log(find([copy.log.kind]=="Convey",1)).timeS = 664;
        case 10
            copy.log(find([copy.log.kind]=="Load",1)).timeS = 1259;
        case 11
            copy.armCalls(1).reply.takesS = 157;
        case 12
            copy.log(find([copy.log.kind]=="Depart",1)) = [];
        case 13
            copy.deckLog(2).boxes(1).xyzMm(1) = 1300;
    end
    detected(k) = ~isempty(rap.auditRecallFlow(map,inputs{j},options{j}.recalls,copy));
end
end

function n = seeds(map)
n = 0;
for k = 1:20
    p = rap.seededOrder(12,20270601+k);
    pair = [oneOrder("A",p(1)+1) oneOrder("B",p(2)+1)];
    in = rap.inboundSchedule([pair.order],20270630+k);
    in(2).arrivalS = in(2).arrivalS-map.time.openS;
    opts = struct('traffic',true,'planner',@baseline,'robots',3+mod(k,3),'slotCount',mod(k,9), ...
        'arm',@simpleArm,'stops',[1 4*p(3) p(4);2 10*p(5) p(6);3 180+p(7) p(8)]);
    opts.recalls = struct('boxId',{"A-001","B-001","A-002","B-002"}, ...
        'timeS',{p(9),70+5*p(10),180+10*p(11),500+10*p(12)});
    W = rap.runWarehouse(map,in,opts);
    issues = [rap.auditTraffic(map,W);rap.auditRecallFlow(map,in,opts.recalls,W);rap.validateWarehouse(W)];
    assert(isempty(issues),'test:Seed','Case %d: %s',k,join(issues,", "));
    assert(all(isfinite([W.requests.endedS])) && W.timeS<=map.time.limitS);
    n = n+1;
end
end

function reply = simpleArm(deck,wanted)
% Remove the suffix top first and put survivors back at stable candidates.
t = rap.warehouseMap().time;
first = find(ismember([deck.boxId],wanted),1);
reply.ok = true;
reply.takesS = 0;
reply.back = repmat(struct('boxId',"",'afterS',0),1,0);
reply.decks = cell(1,0);
for i = numel(deck):-1:first
    reply.takesS = reply.takesS+t.placeS;
    if any(deck(i).boxId==wanted)
        reply.back(end+1) = struct('boxId',deck(i).boxId,'afterS',reply.takesS);
    end
end
stock = zeros(0,6);
loadKg = 0;
poses = repmat(struct('boxId',"",'xyzMm',zeros(1,3),'rotationDeg',0),1,0);
for i = 1:numel(deck)
    b = deck(i);
    if any(b.boxId==wanted)
        continue
    end
    dims = [b.lengthMm b.widthMm b.heightMm];
    if i<first
        if b.rotationDeg==90
            dims = dims([2 1 3]);
        end
        row = [b.positionMm dims b.rotationDeg];
    else
        candidates = rap.openSpots(stock,dims,b.allowedRotationsDeg,loadKg,b.weightKg);
        if isempty(candidates)
            reply.ok = false;
            return
        end
        row = candidates(1,:);
        reply.takesS = reply.takesS+t.placeS;
    end
    stock(end+1,:) = row(1:6);
    loadKg = loadKg+b.weightKg;
    poses(end+1) = struct('boxId',b.boxId,'xyzMm',row(1:3),'rotationDeg',row(7));
end
reply.decks = {poses};
end

function [fresh,requested] = singletonLedger()
in = oneOrder("SINGLE",1);
fresh = rap.makeLedger(in.order,baseline(in.order));
event = struct('eventId',"ev-000001",'timeS',0,'type',"RecallRequest", ...
    'payload',struct('boxId',fresh.boxes.boxId));
requested = rap.applyEvent(fresh,event);
end
