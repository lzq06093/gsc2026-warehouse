classdef runTest < matlab.unittest.TestCase
    % Full synthetic station episodes with independent expected movements.
    properties
        Ref
        Station
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(here));
            tc.Ref = jsondecode(fileread(fullfile(here,'fixtures','run_expected.json'),Encoding="UTF-8"));
            tc.Station = rap.recallStation();
        end
    end
    methods (Test)
        function stationAccess(tc)
            s = tc.Station;
            tc.verifyEqual(s.bufferOriginMm,[0 -1700 0;-1300 -850 0]);
            tc.verifyEqual(s.fixedMm(3,:),[-1300 -850 -150 1200 800 150]);
            [ok,hits] = rap.graspCheck(s,[0 0 5000 600 400 200],s.fixedMm);
            tc.verifyFalse(ok);
            tc.verifyEqual(hits,false(6,1));
            [accepted,strikes] = rap.graspCheck(s,[0 0 0 600 400 200],[s.fixedMm;250 150 200 100 100 30]);
            tc.verifyTrue(accepted);
            tc.verifyEqual(strikes,false(7,1));
            tc.verifyTrue(rap.graspCheck(s,[0 0 0 600 400 200],zeros(0,6)));
        end

        function stablePositions(tc)
            base = [0 0 0 600 400 200];
            rows = rap.openSpots(base,[600 400 200],[0 90],10,10);
            tc.verifyEqual(rows(1,:),[0 400 0 600 400 200 0]);
            tc.verifyTrue(ismember([0 0 200 600 400 200 0],rows,'rows'));
            tc.verifySize(rap.openSpots(base,[600 400 200],0,10000,10),[0 7]);
        end

        function extraEligibility(tc)
            L = start(tc.Ref.fixed(2));
            ids = [L.boxes.boxId];
            [tasks,clear,extra] = rap.recallTasks(L);
            tc.verifyEqual([tasks.boxId],ids(5));
            tc.verifyEqual(clear,ids([2 3 5 6]));
            tc.verifyEqual([extra.boxId],ids([6 3 2]));
            tc.verifyEqual([extra.kind],repmat("MakeRoom",1,3));
            e = completion(L,"MakeRoom",6);
            decision = rap.safetyGate(L,e.payload);
            tc.verifyTrue(decision.accepted);
            changed = rap.applyEvent(L,e);
            tc.verifyEmpty(rap.validateLedger(changed));
            tc.verifyEqual(changed.bufferIds,ids(6));
            counts = rap.recallCounts(changed);
            tc.verifyEqual(counts.bufferMoves,0);
            tc.verifyError(@() rap.applyEvent(L,completion(L,"MakeRoom",5)),'rap:IllegalTask');
            tc.verifyError(@() rap.applyEvent(L,completion(L,"MakeRoom",4)),'rap:IllegalTask');
            tc.verifyError(@() rap.applyEvent(L,completion(L,"MakeRoom",1)),'rap:IllegalTask');
            e.payload.actor = "human";
            tc.verifyError(@() rap.applyEvent(L,e),'rap:IllegalTask');
            e.type = "SafetyGateRejection";
            e.payload = extra(1);
            e.payload.reason = "denied";
            e.payload.final = true;
            tc.verifyError(@() rap.applyEvent(L,e),'rap:IllegalTask');
            changed.events(end).actor = "human";
            tc.verifyNotEmpty(rap.validateLedger(changed));
        end

        function heldAndFinished(tc)
            L = start(tc.Ref.fixed(1));
            held = rap.applyEvent(L,completion(L,"Extract",5));
            [~,~,extra] = rap.recallTasks(held);
            tc.verifySize(extra,[1 0]);
            tc.verifyError(@() rap.openCell(tc.Station,held),'rap:CellInput');
            done = rap.applyEvent(held,completion(held,"Return",5));
            [~,~,other] = rap.recallTasks(done);
            tc.verifySize(other,[1 0]);
            tc.verifyError(@() rap.applyEvent(done,completion(done,"MakeRoom",6)),'rap:IllegalTask');
        end

        function allAccessStates(tc)
            stats = recallTest.accessGraph();
            tc.verifyEqual(stats,[125 442 3352 125]);
            tc.verifyEqual(stats,tc.Ref.graph(:).');
            tc.verifyEqual(stats(1),stats(4));
        end

        function fixedEpisodes(tc)
            [q,link,results] = fixed(tc.Station,tc.Ref.fixed);
            tc.verifyEqual(results,["done" "done" "done" "done" "done" "heavy" "done" "done" "access" "done"]);
            tc.verifyEqual(q([2 4 5 7],[1:4 6]), ...
                [131.081246 -160.415735 -132.551172 22.966907 -48.918754
                 73.661962 -158.896110 -129.271837 18.167946 -106.338038
                 121.972660 -167.878584 -126.637063 24.515647 -238.027340
                 119.939242 -166.345613 -123.485031 19.830644 -60.060758],'AbsTol',1e-5);
            tc.verifyEqual(link(9),68.713272,'AbsTol',1e-6);
            tc.verifyEqual(link([1:5 7 8 10]),111.3*ones(1,8),'AbsTol',1e-6);
            tc.verifyEqual(link(6),Inf);
        end

        function randomEpisodes(tc)
            [done,access] = samples(tc.Station,tc.Ref.samples);
            tc.verifyGreaterThanOrEqual(numel(tc.Ref.samples),12);
            tc.verifyGreaterThanOrEqual(done,8);
            tc.verifyGreaterThanOrEqual(access,2);
        end

        function batchEqualsSteps(tc)
            tc.verifyTrue(sameBatch(tc.Station,tc.Ref.fixed([2 6 7])));
            L = initial(tc.Ref.fixed(1).rows);
            [c,steps] = rap.runRecall(tc.Station,L);
            tc.verifySize(steps,[1 0]);
            tc.verifyEqual(c,rap.openCell(tc.Station,L));
        end

        function storageDeadEnd(tc)
            s = tc.Station;
            c = advance(s,tc.Ref.fixed(5),3);
            c.ledger = request(c.ledger,4);
            v = rap.cellBoxes(s,c);
            options = v.destinations(s,v,2,4,Inf,false);
            tc.assertNotEmpty(options);
            c.banned = ban(v.ids(2),options);
            [retry,home] = rap.stepRecall(s,c);
            tc.verifyEqual(home.kind,"Home");
            tc.verifyEqual(retry.banned,c.banned);
            [out,item] = rap.stepRecall(s,retry);
            tc.verifyEqual(item.reason,"buffer");
            tc.verifyEqual(out.stored,c.stored);
            tc.verifyEqual(out.status,"handedToHuman");
            tc.verifyEmpty(rap.validateLedger(out.ledger));
        end

        function agendaRetryLimitAndGate(tc)
            s = tc.Station;
            c = advance(s,tc.Ref.fixed(2),2);
            c.agenda = rap.arrangeBack(s,c);
            tc.assertEqual(c.agenda(1).kind,"PlaceBack");
            c.agenda(1).boxMm(1) = 600;
            [replanned,move] = rap.stepRecall(s,c);
            tc.verifyEqual(replanned.failures,1);
            tc.verifyEqual(replanned.banned.boxMm,c.agenda(1).boxMm);
            tc.verifyEqual(move.toMm,[0 0 0 600 400 200]);
            c.failures = 39;
            [retry,home] = rap.stepRecall(s,c);
            tc.verifyEqual(home.kind,"Home");
            tc.verifyEqual(retry.failures,40);
            [out,item] = rap.stepRecall(s,retry);
            tc.verifyEqual([item.kind item.reason],["NewPallet" "attempts"]);
            tc.verifyEqual(out.failures,0);
            tc.verifyEmpty(rap.validateLedger(out.ledger));
            c.failures = 0;
            c.agenda(1).boxMm(1:3) = [0 0 100];
            [refused,result] = rap.stepRecall(s,c);
            tc.verifyEqual(result.reason,"gate");
            tc.verifyEqual(refused.stored,c.stored);
            tc.verifyEqual(refused.qDeg,c.qDeg);
            tc.verifyEmpty(rap.validateLedger(refused.ledger));
        end

        function interruptedAgenda(tc)
            s = tc.Station;
            c = advance(s,tc.Ref.fixed(2),2);
            c.agenda = rap.arrangeBack(s,c);
            tc.verifyEqual(c.agenda(1).kind,"PlaceBack");
            c.ledger = request(c.ledger,5);
            [out,item] = rap.stepRecall(s,c);
            tc.verifyEqual(item.kind,"Extract");
            tc.verifyEqual(item.boxId,c.ledger.boxes(5).boxId);
            tc.verifyEmpty(out.agenda);
            tc.verifyEmpty(out.stored);
            tc.verifyEmpty(rap.validateLedger(out.ledger));
            tc.verifyEmpty(rap.palletIssues(out.ledger,"SYN-P01"));
            tc.verifyEqual(out.home(1).boxMm,[0 0 200 600 400 200]);
            [retry,home] = rap.stepRecall(s,out);
            tc.verifyEqual(home.kind,"Home");
            [closed,last] = rap.stepRecall(s,retry);
            tc.verifyEqual(last.kind,"Close");
            tc.verifyEmpty(closed.home);
        end

        function eventSequence(tc)
            s = tc.Station;
            L = initial(tc.Ref.fixed(1).rows);
            e = envelope(L,"RecallRequest",struct('boxId',L.boxes(5).boxId));
            e.timeS = 17;
            e.eventId = "ev-000009";
            L = rap.applyEvent(L,e);
            L = request(L,5);
            [c,steps] = rap.runRecall(s,L);
            tc.verifyEqual([steps.kind],["Extract" "Home" "Close"]);
            tc.verifyEqual([c.ledger.events.eventId],compose("ev-%06d",[9 2 10 11 12]));
            tc.verifyEqual([c.ledger.events.timeS],17*ones(1,5));
            tc.verifyEmpty(rap.validateLedger(c.ledger));
        end

        function offGridHome(tc)
            s = tc.Station;
            a = tc.Ref.fixed(2);
            a.rows(6,1) = 100;
            c = rap.openCell(s,start(a));
            e = completion(c.ledger,"MakeRoom",6);
            c.ledger = rap.applyEvent(c.ledger,e);
            id = e.payload.boxId;
            c.stored(1) = struct('boxId',id,'boxMm',[0 -1700 0 600 400 200]);
            c.home(1) = struct('boxId',id,'boxMm',a.rows(6,1:6),'rotationDeg',0);
            v = rap.cellBoxes(s,c);
            pref = v.destinations(s,v,6,-1,1,true);
            ordinary = v.destinations(s,v,6,-1,1,false);
            tc.verifyEqual(pref,[100 400 200 600 400 200 0]);
            tc.verifyNotEqual(ordinary,pref);
            c.banned = ban(id,pref);
            v = rap.cellBoxes(s,c);
            tc.verifyEqual(v.destinations(s,v,6,-1,1,true),ordinary);
        end

        function invalidInputs(tc)
            s = tc.Station;
            L = start(tc.Ref.fixed(2));
            c = rap.openCell(s,L);
            tc.verifyEqual(fieldnames(c),{'ledger';'qDeg';'stored';'home';'banned';'agenda';'failures';'fillOnly';'added';'status'});
            tc.verifyEqual(c.qDeg,s.homeDeg);
            tc.verifyError(@() rap.graspCheck(s,zeros(1,6),s.fixedMm),'rap:CellInput');
            tc.verifyError(@() rap.graspCheck(s,s.fixedMm(1,:),NaN(1,6)),'rap:CellInput');
            tc.verifyError(@() rap.openSpots(zeros(0,6),[1 2 3],180,0,10),'rap:CellInput');
            tc.verifyError(@() rap.openCell(s,struct()),'rap:CellInput');
            tc.verifyError(@() rap.runRecall([],L),'rap:CellInput');
            tc.verifyError(@() rap.arrangeBack(s,rmfield(c,'home')),'rap:CellInput');
            c.ledger = rap.applyEvent(L,completion(L,"Buffer",5));
            tc.verifyError(@() rap.openCell(s,c.ledger),'rap:CellInput');
            tc.verifyError(@() rap.stepRecall(s,c),'rap:CellInput');
            c.ledger = L;
            c.qDeg(5) = NaN;
            tc.verifyError(@() rap.stepRecall(s,c),'rap:CellInput');
        end
    end
end

function L = initial(r)
n = size(r,1);
data = struct('orderId',"SYN",'destination',"Test",'boxCount',n,'firstBox',1, ...
    'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',r(:,4:6),'weightKg',r(:,7));
order = rap.makeOrder(data,"SYN",1,0.03);
ids = [order.boxes.boxId];
for i = 1:n
    placements(i) = struct('boxId',ids(i),'palletId',"SYN-P01",'sequence',i, ...
        'xyzMm',r(i,1:3),'rotationDeg',0);
end
p = struct('palletId',"SYN-P01",'orderId',"SYN",'state',"Closed",'boxIds',ids, ...
    'totalWeightKg',sum(r(:,7)),'topMm',max(r(:,3)+r(:,6)));
L = rap.makeLedger(order,struct('placements',placements,'pallets',p));
end

function e = envelope(L,type,payload)
e = struct('eventId',string(sprintf('ev-%06d',numel(L.events)+1)), ...
    'timeS',L.timeS,'type',type,'payload',payload);
end

function e = completion(L,kind,i)
a = struct('kind',kind,'actor',"system",'palletId',L.activePalletId,'boxId',L.boxes(i).boxId, ...
    'xyzMm',NaN(1,3),'rotationDeg',NaN);
e = envelope(L,"TaskCompletion",a);
end

function L = request(L,i)
L = rap.applyEvent(L,envelope(L,"RecallRequest",struct('boxId',L.boxes(i).boxId)));
end

function L = start(ref)
L = initial(ref.rows);
for i = ref.requests(:).'
    L = request(L,i);
end
end

function c = advance(s,ref,n)
c = rap.openCell(s,start(ref));
for k = 1:n
    c = rap.stepRecall(s,c);
end
end

function entries = ban(id,options)
for i = 1:size(options,1)
    entries(i) = struct('boxId',id,'boxMm',options(i,1:6));
end
end

function [c,steps,link] = play(s,ref)
c = rap.openCell(s,start(ref));
link = Inf;
for k = 1:numel(ref.steps)
    if ref.late && k == ref.after+1
        c.ledger = request(c.ledger,ref.late);
    end
    before = c;
    [c,m] = rap.stepRecall(s,c);
    steps(k) = m;
    assert(isempty(rap.validateLedger(c.ledger)) && isempty(rap.palletIssues(c.ledger,"SYN-P01")));
    assert(isequal(fieldnames(m),{'kind';'boxId';'fromMm';'toMm';'rotationDeg';'plan';'reason';'palletId'}));
    if iscell(ref.steps)
        a = ref.steps{k};
    else
        a = ref.steps(k);
    end
    assert(m.kind == string(a.kind),'test:Kind','Step %d got %s expected %s',k,m.kind,a.kind);
    assert(m.palletId == "SYN"+string(sprintf('-P%02d',a.pid)));
    if a.box
        assert(c.ledger.boxes(a.box).boxId == m.boxId && m.reason == "");
        assert(isequal(m.fromMm,a.source(:).') && isequal(m.toMm,a.dest(:).') && m.rotationDeg == a.rotation);
        assert(m.plan.accepted && isequal(m.plan.endDeg,c.qDeg) && isequal(m.plan.route,a.route(:).'));
        assert(abs(m.plan.linkMm-a.link) < 1e-6);
        link = min(link,m.plan.linkMm);
        if m.kind == "Shift"
            assert(isequaln(before.ledger,c.ledger) && c.stored(end).boxId == m.boxId);
        elseif m.kind == "Extract"
            assert(isequal([c.ledger.events(end-1:end).kind],["Extract" "Return"]));
        end
    elseif m.kind == "Home"
        assert(ismissing(m.boxId) && isempty(m.fromMm) && isempty(m.toMm) && isnan(m.rotationDeg));
        assert(m.plan.accepted && isequal(c.qDeg,s.homeDeg) && isequaln(before.ledger,c.ledger));
        assert(m.plan.route == a.route && abs(m.plan.linkMm-a.link) < 1e-6);
        assert(all(abs(before.qDeg-a.previous(:).') <= 1e-6));
    else
        assert(ismissing(m.boxId) && isempty(m.fromMm) && isempty(m.toMm) && isnan(m.rotationDeg));
        assert(isempty(m.plan) && m.reason == string(a.reason) && isequal(before.qDeg,c.qDeg));
        if m.kind == "Handover"
            normal = rap.recallTasks(before.ledger);
            e = c.ledger.events(end);
            assert(e.type == "SafetyGateRejection" && e.outcome == "handedToHuman");
            assert(e.kind == normal(1).kind && e.boxId == normal(1).boxId);
            assert(c.status == "handedToHuman" && isequal(before.stored,c.stored));
        elseif m.kind == "NewPallet"
            assert(c.fillOnly && c.added >= 1 && isequal(c.stored,before.stored) && ...
                isempty(c.banned) && isempty(c.agenda) && isempty(c.home) && c.failures == 0);
        else
            assert(c.status == "ready" && isempty(c.stored) && isempty(c.home) && ...
                isempty(c.banned) && isempty(c.agenda) && c.failures == 0);
        end
    end
end
[out,idle] = rap.stepRecall(s,c);
assert(idle.kind == "Idle" && isequaln(out,c));
assert(all(abs(c.qDeg-ref.final(:).') <= 1e-6) && all([c.ledger.events.timeS] == 0));
end

function [q,link,status] = fixed(s,cases)
for k = 1:numel(cases)
    [c,steps,link(k)] = play(s,cases(k));
    q(k,:) = c.qDeg;
    lastHome = find([steps.kind] == "Home",1,'last');
    if ~isempty(lastHome)
        q(k,:) = steps(lastHome).plan.legs(1).qDeg(1,:);
    end
    status(k) = steps(end).reason;
    if steps(end).kind == "Close"
        status(k) = "done";
    end
    fprintf('V23_FIXED %c steps=%d outcome=%s minLink=%.9f\n',64+k,numel(steps),status(k),link(k));
end
end

function [done,access] = samples(s,cases)
done = 0;
access = 0;
for k = 1:numel(cases)
    a = cases(k);
    assert(ismember(size(a.rows,1),8:16) && ismember(numel(a.requests),1:2));
    profile on -nohistory
    cleanup = onCleanup(@() profile('off'));
    started = tic;
    [~,steps] = play(s,a);
    seconds = toc(started);
    clear cleanup
    data = profile('info');
    f = data.FunctionTable;
    sampled = endsWith(string({f.FileName}),["poseGap.m" "armClearance.m"]);
    main = endsWith(string({f.FunctionName}),["poseGap" "armClearance"]);
    poses = sum([f(sampled & main).NumCalls]);
    assert(poses > 0);
    n = nnz([steps.kind] == "MakeRoom");
    access = access+(n > 0);
    done = done+(steps(end).kind == "Close");
    fprintf('V23_RUN id=%d boxes=%d requests=%d steps=%d makeRoom=%d outcome=%s seconds=%.6f poses=%d\n', ...
        k,size(a.rows,1),numel(a.requests),numel(steps),n,a.status,seconds,poses);
end
end

function same = sameBatch(s,cases)
same = true;
for k = 1:numel(cases)
    [a,steps] = play(s,cases(k));
    [b,actual] = rap.runRecall(s,start(cases(k)));
    same = same && isequaln(steps,actual) && isequaln(a,b);
end
end
