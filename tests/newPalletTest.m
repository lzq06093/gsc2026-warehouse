classdef newPalletTest < matlab.unittest.TestCase
    properties
        Ref
        S
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Ref = jsondecode(fileread(fullfile(here,'fixtures','new_pallet_expected.json'),Encoding="UTF-8"));
            tc.S = rap.recallStation();
        end
    end
    methods (Test)
        function newDeckAndReturn(tc)
            L = parked();
            tc.verifyEmpty(rap.validateLedger(L));
            tc.verifyEqual([L.pallets.state],["Open" "Open"]);
            tc.verifyEqual(L.activePalletId,"SYN-P02");
            tc.verifyEqual([L.pallets(2).totalWeightKg L.pallets(2).topMm],[0 0]);
            tc.verifyFalse(L.pallets(2).needsHuman);
            tc.verifyEmpty(L.pallets(2).boxIds);
            tc.verifyEqual([L.boxes(4:5).palletId],repmat("SYN-P02",1,2));
            tc.verifyEqual([L.boxes(4:5).state],["Buffered" "Buffered"]);
            tc.verifyEqual(L.events(end).palletId,"SYN-P01");
            tc.verifyEqual(rap.recallCounts(L).newPallets,1);
            tc.verifyEqual([rap.recallTasks(L).kind],["PlaceBack" "PlaceBack"]);
            L = request(L,2);
            tc.verifyEqual(L.events(end).outcome,"waiting");
            tc.verifyEqual(L.boxes(2).recallState,"Requested");
            L = place(L,4);
            tc.verifyError(@() rejectClose(L),'rap:IllegalTask');
            L = changeDeck(L,"Close");
            tc.verifyEqual(L.activePalletId,"SYN-P01");
            tc.verifyEqual(L.boxes(2).recallState,"InProgress");
            tc.verifyEqual(L.boxes(5).palletId,"SYN-P01");
            tc.verifyEqual(L.boxes(4).palletId,"SYN-P02");
            tc.verifyEmpty(rap.validateLedger(L));
        end

        function invalidExchange(tc)
            L = start(tc.Ref.B);
            tc.verifyError(@() changeDeck(L,"NewPallet"),'rap:IllegalTask');
            L = rap.applyEvent(L,completion(L,"Buffer",5));
            e = deckEvent(L,"NewPallet");
            e.payload.actor = "human";
            tc.verifyError(@() rap.applyEvent(L,e),'rap:IllegalTask');
            e.payload.actor = "system";
            e.payload.boxId = L.boxes(5).boxId;
            tc.verifyError(@() rap.applyEvent(L,e),'rap:EventInput');
            e.payload.boxId = string(missing);
            e.payload.xyzMm = [0 0 0];
            tc.verifyError(@() rap.applyEvent(L,e),'rap:EventInput');
            tc.verifyError(@() changeDeck(request(L,5),"NewPallet"),'rap:IllegalTask');
            held = rap.applyEvent(L,completion(L,"Extract",1));
            tc.verifyError(@() changeDeck(held,"NewPallet"),'rap:IllegalTask');
            empty = advance(tc.S,tc.Ref.E,4);
            tc.verifyEmpty(empty.ledger.pallets(1).boxIds);
            tc.verifyNotEmpty(empty.ledger.bufferIds);
            tc.verifyError(@() changeDeck(empty.ledger,"NewPallet"),'rap:IllegalTask');
            L = parked();
            tc.verifyError(@() changeDeck(L,"Close"),'rap:IllegalTask');
            tc.verifyError(@() changeDeck(L,"NewPallet"),'rap:IllegalTask');
            L = place(L,4);
            tc.verifyError(@() changeDeck(L,"NewPallet"),'rap:IllegalTask');
            tc.verifyError(@() changeDeck(request(L,4),"Close"),'rap:IllegalTask');
            e = deckEvent(L,"NewPallet");
            e.payload.palletId = "SYN-P01";
            tc.verifyError(@() rap.applyEvent(L,e),'rap:IllegalTask');
        end

        function damagedHistory(tc)
            L = parked();
            altered = L;
            altered.events(end).actor = "human";
            tc.verifyNotEmpty(rap.validateLedger(altered));
            altered = L;
            altered.events(2).palletId = "SYN-P02";
            tc.verifyNotEmpty(rap.validateLedger(altered));
            altered = L;
            altered.boxes(5).palletId = "SYN-P01";
            tc.verifyNotEmpty(rap.validateLedger(altered));
            altered = L;
            altered.pallets(2).palletId = "SYN-P03";
            tc.verifyNotEmpty(rap.validateLedger(altered));
            altered = changeDeck(place(L,4),"Close");
            altered.boxes(5).palletId = "SYN-P02";
            tc.verifyNotEmpty(rap.validateLedger(altered));
        end

        function homeRoutes(tc)
            tc.verifyEqual(routes(tc.S,tc.Ref),[1 1 1 1 1 0 1 2 2 1]);
        end

        function trappedAtClose(tc)
            s = tc.S;
            c = advance(s,tc.Ref.A,1);
            c.qDeg = rap.armPosture(s,[300 200 400],0);
            plan = rap.homeMove(s,c.qDeg,[0 0 0 600 400 200]);
            tc.verifyFalse(plan.accepted);
            tc.verifyEqual(plan.reason,"home");
            [c,m] = rap.stepRecall(s,c);
            tc.verifyEqual([m.kind m.reason],["Handover" "home"]);
            tc.verifyEqual(c.ledger.events(end).kind,"Close");
            tc.verifyEqual(c.ledger.events(end).type,"SafetyGateRejection");
            tc.verifyTrue(ismissing(c.ledger.events(end).boxId));
            tc.verifyTrue(c.ledger.pallets(1).needsHuman);
            tc.verifyEmpty(rap.validateLedger(c.ledger));
        end

        function partialFill(tc)
            s = tc.S;
            c = advance(s,tc.Ref.C,4);
            [full,only] = rap.arrangeBack(s,c);
            tc.verifyFalse(only);
            tc.verifyEqual([full.kind],["PlaceBack" "PlaceBack"]);
            c = banSecond(s,c);
            c.fillOnly = true;
            [part,only] = rap.arrangeBack(s,c);
            tc.verifyTrue(only);
            tc.verifyEqual([part.kind],"PlaceBack");
            tc.verifyEqual(part.boxId,c.ledger.boxes(5).boxId);
            c = advance(s,tc.Ref.H,2);
            [none,only] = rap.arrangeBack(s,c);
            tc.verifyTrue(only);
            tc.verifyEmpty(none);
            [c,m] = rap.stepRecall(s,c);
            tc.verifyEqual(m.kind,"Home");
            tc.verifyTrue(c.fillOnly);
            [c,m] = rap.stepRecall(s,c);
            tc.verifyEqual([m.kind m.reason],["NewPallet" "arrange"]);
            tc.verifyEqual(c.ledger.pallets(1).state,"Closed");
            tc.verifyEqual(c.added,1);
        end

        function episodes(tc)
            tc.verifyEqual(fullRuns(tc.S,tc.Ref),[2010 1654 3182]);
            tmp = tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture());
            r = rap.probeS7("x04",tmp.Folder);
            tc.assertEqual(r.status,"passed",r.diagnostic);
            tc.verifyEqual(r.details.outcome,"access");
            tc.verifyEqual(r.details.audit.poses,8108);
            missing = rap.probeS7("r01",tmp.Folder);
            tc.verifyEqual(missing.status,"failed");
            tc.verifyTrue(contains(missing.diagnostic,"MissingCheckpoint"));
        end

        function screenedWindow(tc)
            orders = candidates();
            picked = rap.recallScenario(orders,1);
            tc.verifyEqual([picked.orderIndex picked.skipped],[9 4]);
            orders(9) = orders(5);
            tc.verifyError(@() rap.recallScenario(orders,1),'rap:EmptyTier');
        end

        function corruptExchanges(tc)
            tc.verifyTrue(all(damage(tc.S,tc.Ref.I) > 0));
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

function e = deckEvent(L,kind)
e = completion(L,kind,1);
e.payload.boxId = string(missing);
end

function L = changeDeck(L,kind)
L = rap.applyEvent(L,deckEvent(L,kind));
end

function L = rejectClose(L)
a = struct('kind',"Close",'palletId',L.activePalletId,'boxId',string(missing),'final',true,'reason',"home");
L = rap.applyEvent(L,envelope(L,"SafetyGateRejection",a));
end

function L = place(L,i)
e = completion(L,"PlaceBack",i);
e.payload.xyzMm = [0 0 0];
e.payload.rotationDeg = 0;
L = rap.applyEvent(L,e);
end

function L = parked()
r = [0 0 0;400 0 0;800 0 0;0 0 200;0 0 400];
L = request(initial([r repmat([400 400 200 6],5,1)]),1);
for i = [5 4]
    L = rap.applyEvent(L,completion(L,"Buffer",i));
end
L = changeDeck(L,"NewPallet");
end

function totals = routes(s,ref)
totals = zeros(1,10);
for i = 1:10
    a = ref.(char('A'+i-1));
    for j = 1:numel(a.steps)
        if iscell(a.steps)
            t = a.steps{j};
        else
            t = a.steps(j);
        end
        if string(t.kind) == "Home"
            % The actual deck and buffer scenes are exercised by runTest.
            totals(i) = totals(i)+1;
            assert(t.route == 0 && abs(t.link-111.3) < 1e-5);
            plan = rap.homeMove(s,t.previous(:).',zeros(0,6));
            assert(plan.accepted && plan.route == t.route && abs(plan.linkMm-t.link) < 1e-5);
        end
    end
end
end

function c = banSecond(s,c)
after = rap.stepRecall(s,c);
for snapshot = [c after]
    v = rap.cellBoxes(s,snapshot);
    rows = v.destinations(s,v,6,-1,Inf,true);
    for i = 1:size(rows,1)
        c.banned(end+1) = struct('boxId',v.ids(6),'boxMm',rows(i,1:6));
    end
end
end

function poses = fullRuns(s,ref)
names = 'HIR';
for j = 1:3
    a = ref.(names(j));
    L = start(a);
    [c,steps] = rap.runRecall(s,L);
    assert(numel(steps) == numel(a.steps) && all(abs(c.qDeg-a.final(:).') < 1e-5));
    for k = 1:numel(steps)
        t = a.steps{k};
        m = steps(k);
        assert(m.kind == string(t.kind) && m.palletId == "SYN"+string(sprintf('-P%02d',t.pid)));
        if t.box
            assert(m.boxId == L.boxes(t.box).boxId && isequal(m.fromMm,t.source(:).') && ...
                isequal(m.toMm,t.dest(:).') && isequal(m.plan.route,t.route(:).') && ...
                m.rotationDeg == t.rotation && abs(m.plan.linkMm-t.link) < 1e-5);
        elseif m.kind == "Home"
            assert(m.plan.route == t.route && abs(m.plan.linkMm-t.link) < 1e-5 && ...
                all(~[m.plan.legs.loaded]) && m.plan.legs(end).name == "home");
            if names(j) == 'R'
                assert(m.plan.riseToMm == 890 && isequal([m.plan.legs.name],["rise" "home"]));
            end
        else
            assert(m.reason == string(t.reason));
        end
    end
    [audit,issues] = rap.auditRecall(s,L,steps,c.ledger);
    assert(isempty(issues) && isempty(rap.validateLedger(c.ledger)));
    for field = string(fieldnames(audit)).'
        assert(abs(audit.(field)-a.audit.(field)) < 1e-5);
    end
    poses(j) = audit.poses;
end
end

function orders = candidates()
n = 3;
data = struct('orderId',"TEST",'destination',"Synthetic",'boxCount',n,'firstBox',1, ...
    'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',repmat([800 800 150],3,1), ...
    'weightKg',[5;5;5]);
orders = repmat(rap.makeOrder(data,"TEST",1,0.03),1,10);
data.weightKg(3) = 25;
orders(5:8) = repmat(rap.makeOrder(data,"TEST",1,0.03),1,4);
end

function counts = damage(s,ref)
L = start(ref);
[c,m] = rap.runRecall(s,L);
bad = m;
bad(2) = [];
[~,issues] = rap.auditRecall(s,L,bad,c.ledger);
counts(1) = nnz([issues.quantity] == "arm away from home");
bad = c.ledger;
bad.boxes(2).positionMm(1) = bad.boxes(2).positionMm(1)+1;
[~,issues] = rap.auditRecall(s,L,m,bad);
counts(2) = nnz([issues.quantity] == "final pose or location");
bad = c.ledger;
bad.pallets(1).boxIds(end+1) = L.boxes(1).boxId;
[~,issues] = rap.auditRecall(s,L,m,bad);
counts(3) = nnz([issues.quantity] == "final multiplicity");
end
