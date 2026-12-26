classdef twoArmTest < matlab.unittest.TestCase
    % Synthetic controls for parallel scanning, exceptions and late loads.
    properties
        Map
        Cases
        Splits
        Results
        Inputs
        Options
    end
    methods (Static)
        function [in,opts] = decodeCase(a)
            % Use the same original plans and ordered replies in both offline tools.
            [in,opts] = prepare(a);
        end

        function checkCase(map,a,W,in,opts)
            compareAll(map,{a},{W},{in},{opts});
        end
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Map = rap.warehouseMap();
            a = fixture('two_arm_expected');
            b = fixture('two_arm_more');
            tc.Cases = [casesOf(a) casesOf(b) casesOf(fixture('two_arm_gaps')) casesOf(fixture('scene_film'))];
            tc.Splits = a.splits;
            [tc.Results,tc.Inputs,tc.Options] = examples(tc.Map,tc.Cases,true);
        end
    end
    methods (Test)
        function controls(tc)
            counts = compareAll(tc.Map,tc.Cases,tc.Results,tc.Inputs,tc.Options);
            tc.verifyEqual(counts,[34 3504 695]);
        end

        function splits(tc)
            tc.verifyEqual(checkSplits(tc.Splits),7);
        end

        function extraControls(tc)
            cases = casesOf(fixture('recall_flow_more'));
            [W,in,opts] = examples(tc.Map,cases,false);
            tc.verifyEqual(compareAll(tc.Map,cases,W,in,opts),[5 1140 303]);
        end

        function disabled(tc)
            tc.verifyEqual(legacy(tc.Map),21);
        end

        function singletonOrders(tc)
            tc.verifyEqual([tc.Results{5}.orders.state],["Empty" "Shipped"]);
            tc.verifyEqual([tc.Results{6}.orders.state],["Empty" "Shipped"]);
            tc.verifyEqual([tc.Results{9}.orders.state],["Empty" "Shipped"]);
            tc.verifyEqual(tc.Results{5}.problems.reason,"recall");
            tc.verifyEqual(tc.Results{6}.problems.reason,"unreadable");
            tc.verifyEqual(tc.Results{9}.armCalls.wanted,"Y01-001");
            tc.verifyEqual(tc.Results{7}.requests.stage,"problem");
            tc.verifyEqual(tc.Results{7}.problems.reason,"mismatch");
        end

        function noRequests(tc)
            opts = rmfield(tc.Options{4},{'recalls','labels'});
            W = rap.runWarehouse(tc.Map,tc.Inputs{4},opts);
            tc.verifyEqual(W,tc.Results{4});
            tc.verifySize(W.problems,[1 0]);
            tc.verifyTrue(all([W.armStats.placed]>0));
            tc.verifyEmpty(W.requests);
            tc.verifyEmpty(W.armCalls);
        end

        function timestamps(tc)
            tc.verifyTrue(snapshot(tc.Map,tc.Cases{6}));
            tc.verifyTrue(snapshot(tc.Map,tc.Cases{10}));
            tc.verifyTrue(snapshot(tc.Map,tc.Cases{21}));
            tc.verifyTrue(snapshot(tc.Map,tc.Cases{23}));
        end

        function scanBoundary(tc)
            in = tc.Inputs{5};
            opts = tc.Options{5};
            opts.arm = @rap.warehouseArm;
            opts.recalls.timeS = firstScan(tc.Results{5});
            W = rap.runWarehouse(tc.Map,in,opts);
            tc.verifyEqual(W.armCalls.wanted,opts.recalls.boxId);
            tc.verifyEqual([W.log([W.log.kind]=="Place").boxId],["Y01-001" "Y02-001" "Y02-002"]);
            tc.verifyEmpty(rap.auditTwoArms(tc.Map,in,opts.recalls,opts.labels,W));
            opts.labels = tc.Options{6}.labels;
            opts.recalls.timeS = firstScan(tc.Results{6})+ ...
                (tc.Map.time.scanTries-1)*tc.Map.time.scanS;
            W = rap.runWarehouse(tc.Map,in,opts);
            tc.verifyEqual(W.problems.reason,"unreadable");
            tc.verifyEqual(W.requests.stage,"problem");
            tc.verifyEqual(W.requests.endedS,W.problems.timeS);
            tc.verifyEmpty(rap.auditTwoArms(tc.Map,in,opts.recalls,opts.labels,W));
            tc.verifyEmpty(rap.auditTraffic(tc.Map,W));
        end

        function realArm(tc)
            in = tc.Inputs{5};
            opts = tc.Options{5};
            opts.arm = @rap.warehouseArm;
            opts.recalls(2) = struct('boxId',"Y02-001",'timeS',500);
            opts.labels = struct('boxId',"Y02-002",'problem',"unreadable");
            timer = tic;
            W = rap.runWarehouse(tc.Map,in,opts);
            fprintf('V30_REAL_ARM seconds=%.6f events=%d\n',toc(timer),numel(W.log));
            tc.verifyEqual([W.problems.reason],["recall" "unreadable" "recall"]);
            tc.verifyEqual(W.armCalls.wanted,"Y02-001");
            tc.verifyTrue(W.armCalls.reply.ok);
            tc.verifyEqual([W.log([W.log.kind]=="Scan" & [W.log.boxId]=="Y01-001").outcome],"recall");
            tc.verifyEqual([W.requests.state],["Completed" "Completed"]);
            tc.verifyEmpty(rap.auditTwoArms(tc.Map,in,opts.recalls,opts.labels,W));
            tc.verifyEmpty(rap.auditTraffic(tc.Map,W));
            tc.verifyEmpty(rap.validateWarehouse(W));
        end

        function replay(tc)
            tc.verifyEqual(replays(tc.Map,tc.Inputs,tc.Options,tc.Results),34);
        end

        function corruptedEvidence(tc)
            tc.verifyTrue(all(damage(tc.Map,tc.Inputs,tc.Options,tc.Results)));
        end

        function seeded(tc)
            tc.verifyEqual(seeds(tc.Map),20);
        end

        function invalidInputs(tc)
            in = oneOrder("BAD",2);
            a = struct('boxId',"BAD-001",'problem',"unreadable");
            opts = struct('twoArms',false);
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.traffic = true;
            opts.labels = a;
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.twoArms = 1;
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.twoArms = [true true];
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.twoArms = true;
            opts.labels = [a a];
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.labels = [a;a];
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.labels = rmfield(a,'problem');
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.labels = struct('boxId',"BAD-001",'problem',"other");
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
            opts.labels = struct('boxId',"MISSING",'problem',"mismatch");
            tc.verifyError(@() rap.openWarehouse(tc.Map,in,opts),'rap:WarehouseInput');
        end
    end
end

function time = firstScan(W)
time = W.log(find([W.log.kind]=="Scan",1)).timeS;
end

function data = fixture(name)
here = fileparts(mfilename('fullpath'));
data = jsondecode(fileread(fullfile(here,'fixtures',[name '.json']),Encoding="UTF-8"));
end

function cases = casesOf(data)
cases = reshape(data.cases,1,[]);
if ~iscell(cases)
    cases = num2cell(cases);
end
end

function n = legacy(map)
cases = casesOf(fixture('recall_flow_expected'));
elapsed = 0;
for k = 1:numel(cases)
    [in,opts,rewind] = prepare(cases{k});
    timer = tic;
    before = rap.runWarehouse(map,in,opts);
    rewind();
    opts.twoArms = false;
    after = rap.runWarehouse(map,in,opts);
    elapsed = elapsed+toc(timer);
    assert(isequaln(before,after),'test:Legacy','%s',cases{k}.name);
    compareAll(map,cases(k),{after},{in},{opts});
end
fprintf('V30_LEGACY paired_seconds=%.6f\n',elapsed);
n = numel(cases);
end

function n = checkSplits(samples)
timer = tic;
for a = reshape(samples,1,[])
    [rows,more] = rap.splitPallet(a.boxes,a.placed,a.rest);
    assert(isequal(rows,a.result) && numel(more)==size(a.more,1));
    for k = 1:numel(more)
        assert(isequal(more{k},reshape(a.more(k,:,:),[],5)));
    end
end
fprintf('V30_SPLITS seconds=%.6f\n',toc(timer));
n = numel(samples);
end

function [results,inputs,options] = examples(map,cases,dual)
elapsed = 0;
for k = 1:numel(cases)
    a = cases{k};
    [inputs{k},options{k}] = prepare(a);
    options{k}.twoArms = dual;
    timer = tic;
    results{k} = rap.runWarehouse(map,inputs{k},options{k});
    seconds = toc(timer);
    elapsed = elapsed+seconds;
    fprintf('V30_CASE %s seconds=%.6f events=%d jobs=%d\n',a.name,seconds,numel(results{k}.log),numel(results{k}.jobs));
end
fprintf('V30_CASES dual=%d seconds=%.6f\n',dual,elapsed);
end

function [in,opts,rewind] = prepare(a)
in = build(a.orders);
opts = struct('traffic',true,'robots',a.robots,'slotCount',a.slotCount,'stops',a.stops);
opts.recalls = repmat(struct('boxId',"",'timeS',0),1,numel(a.recalls));
for k = 1:numel(a.recalls)
    pair = a.recalls{k};
    opts.recalls(k) = struct('boxId',string(pair{1}),'timeS',pair{2});
end
if isfield(a,'labels')
    opts.twoArms = true;
    opts.labels = repmat(struct('boxId',"",'problem',""),1,size(a.labels,1));
    for k = 1:size(a.labels,1)
        opts.labels(k) = struct('boxId',string(a.labels{k}{1}),'problem',string(a.labels{k}{2}));
    end
end
opts.planner = @(o) prescribed(o,a.pallets);
call = 0;
opts.arm = @stub;
rewind = @reset;

    function reset()
        call = 0;
    end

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
    if isfield(a,'labels')
        target.arms = reshape(target.arms,1,[]);
    end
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
    if isfield(a,'labels')
        compareHistory(W,a);
        assert(numel(W.problems)==numel(a.problems));
        for j = 1:numel(a.problems)
            row = a.problems{j};
            x = W.problems(j);
            assert(isequal([x.boxId x.reason x.palletId],string(row([1 2 4])).') && ...
                isequal([x.timeS x.xyzMm x.rotationDeg],[row{3} row{5:8}]),'test:Problem','%s %d',a.name,j);
        end
    elseif isempty(a.recalls)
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
    if isfield(a,'labels')
        assert(ask.arm==expected.station);
    end
    assert(ask.timeS==expected.timeS && ask.palletId==string(expected.palletId) && ...
        isequal(ask.wanted,string(expected.want(:).')) && ...
        isequal(ask.reply,decodeReply(expected,extractBefore(ask.palletId,"-P"))));
end
given = W.deckLog(string({W.deckLog.why})=="plan");
assert(numel(given)==numel(a.pallets));
for item = given
    deck = a.pallets(string({a.pallets.palletId})==item.palletId);
    oid = extractBefore(item.palletId,"-P");
    assert(item.stacked==0 && item.timeS==W.orders([W.orders.orderId]==oid).releaseS && ...
        isequal(item.boxes,decodeRows(deck.boxes,oid)));
end
changes = W.deckLog(string({W.deckLog.why})~="plan");
assert(numel(changes)==numel(a.decks));
for j = 1:numel(changes)
    item = changes(j);
    e = a.decks{j};
    assert(item.timeS==e{1} && item.palletId==string(e{2}) && item.why==string(e{3}) && ...
        item.stacked==e{4} && isequal(item.boxes,decodeRows(e{5},extractBefore(item.palletId,"-P"))), ...
        'test:Deck','%s %d',a.name,j);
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

function n = replays(map,inputs,options,results)
n = 0;
for j = 1:numel(inputs)
    W = results{j};
    opts = options{j};
    evidence = struct('log',W.log,'jobs',W.jobs,'deckLog',W.deckLog, ...
        'armCalls',W.armCalls,'problems',W.problems);
    issues = rap.auditTwoArms(map,inputs{j},opts.recalls,opts.labels,evidence);
    if ~isempty(issues)
        fprintf('Replay %d: %s\n',j,join(issues,", "));
    else
        n = n+1;
    end
end
end

function detected = damage(map,inputs,options,results)
index = [4 5 6 8 10 21 23 10 4];
for k = 1:numel(index)
    j = index(k);
    W = results{j};
    opts = options{j};
    switch k
        case 1
            W.log(find([W.log.kind]=="Scan",1)) = [];
        case 2
            W.log(find([W.log.kind]=="Scan",1)).outcome = "stack";
        case 3
            W.log(find([W.log.kind]=="Sort",1)).kind = "Place";
        case 4
            W.log(find([W.log.kind]=="Fetch",1,'last')).timeS = 258;
        case 5
            W.problems(end).palletId = W.problems(1).palletId;
        case 6
            pos = find(startsWith([W.jobs.fromPlace],"F"),1);
            W.jobs(pos).assignedS = opts.recalls(end).timeS;
        case 7
            % A valid late slot, but a new recall arrived before boarding.
            opts.recalls(end+1) = struct('boxId',"Y01-007",'timeS',1250);
            fake = W.log(find([W.log.type]=="RecallRequest",1));
            fake.eventId = "ev-000094";
            fake.timeS = opts.recalls(end).timeS;
            fake.boxId = opts.recalls(end).boxId;
            fake.place = "Y01-P04";
            pos = find([W.log.timeS]>fake.timeS,1);
            W.log = [W.log(1:pos-1) fake W.log(pos:end)];
        case 8
            W.problems(end).xyzMm(3) = 1;
        case 9
            W.log(find([W.log.kind]=="Place",1)).robotId = "A"+string(map.armCount);
    end
    issues = rap.auditTwoArms(map,inputs{j},opts.recalls,opts.labels,W);
    detected(k) = ~isempty(issues);
    expected = ["missing scan" "place or outcome" "scan chain" "fetch eligibility" ...
        "problem pose or reason" "pickup source" "recalled box loaded" "problem pose or reason" "scan chain"];
    assert(isequal(issues,"Invalid recall evidence: "+expected(k)+"."), ...
        'test:Damage','Case %d expected %s, observed %s',k,expected(k),join(issues,", "));
    fprintf('V31_DAMAGE %d %s\n',k,join(issues,", "));
    if k==7
        assert(any(contains(issues,"recalled box loaded")),'test:Damage','%s',join(issues,", "));
    end
end
end

function n = seeds(map)
n = 0;
for k = 1:20
    p = rap.seededOrder(12,20270701+k);
    pair = [oneOrder("A",p(1)+1) oneOrder("B",p(2)+1)];
    in = rap.inboundSchedule([pair.order],20270731+k);
    in(2).arrivalS = in(2).arrivalS-map.time.openS;
    opts = struct('traffic',true,'planner',@baseline,'twoArms',true,'robots',size(map.robots,1),'slotCount',mod(k,9), ...
        'arm',@simpleArm,'stops',[1 4*p(3) p(4);size(map.robots,1) 10*p(5) p(6)]);
    opts.recalls = struct('boxId',{"A-001","B-001","A-002","B-002"}, ...
        'timeS',{p(9),70+5*p(10),180+10*p(11),500+10*p(12)});
    opts.labels = struct('boxId',"B-"+compose("%03d",p(2)+1),'problem',"unreadable");
    W = rap.runWarehouse(map,in,opts);
    issues = [rap.auditTraffic(map,W);rap.auditTwoArms(map,in,opts.recalls,opts.labels,W);rap.validateWarehouse(W)];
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
