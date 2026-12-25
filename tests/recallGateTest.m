classdef recallGateTest < matlab.unittest.TestCase
    % Synthetic fixtures only. The audit receives an independent final inventory.
    properties
        Station
        Cases
        Expected
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            data = jsondecode(fileread(fullfile(here,'fixtures','run_expected.json'),Encoding="UTF-8"));
            tc.Cases = data.fixed;
            tc.Expected = jsondecode(fileread(fullfile(here,'fixtures','audit_expected.json'),Encoding="UTF-8"));
            tc.Station = rap.recallStation();
        end
    end
    methods (Test)
        function exactMargin(tc)
            s = tc.Station;
            m = struct('fromMm',[0 0 200 600 400 200],'toMm',[1200 -450 0 600 400 200],'weightKg',8);
            plan = rap.planMove(s,s.homeDeg,m,[0 0 0 600 400 200;650 0 0 300 400 230]);
            tc.verifyTrue(plan.accepted);
            tc.verifyEqual(plan.route,[0 1]);
            tc.verifyEqual(plan.flangeZMm,[700 500]);
            tc.verifyEqual([plan.heldMm plan.linkMm],[20 111.3],'AbsTol',1e-6);
            tc.verifyEqual(plan.endDeg,[25.121285 -184.199038 -95.216369 9.415407 90 25.121285],'AbsTol',1e-5);
            tc.verifyEqual(plan.endDeg,tc.Expected.boundary.endDeg(:).','AbsTol',1e-6);
        end

        function replayCases(tc)
            values = replays(tc.Station,tc.Cases,tc.Expected);
            tc.verifyEqual(values(:,1),[636;4404;4800;3409;1654]);
            tc.verifyEqual(values(:,2:4),zeros(5,3));
            tc.verifyEqual(values(:,5:8), ...
                [111.3 137.758481 328.314963 -50
                 111.3 137.758385 233.412704 -24.124766
                 111.3 137.758434 270.489605 -30.439570
                 111.3 137.758384 295.036694 -38.168252
                 68.713272 137.758384 424.963497 -25.859944],'AbsTol',1e-5);
            tc.verifyLessThan(max(abs(values(:,9))),1e-6);
        end

        function externalObstacle(tc)
            [L,m,last] = episode(tc.Station,tc.Cases(1));
            [a,issues] = rap.auditRecall(tc.Station,L,m,last,[1000 -300 0 150 150 900]);
            tc.verifyEqual(a.poses,636);
            tc.verifyEqual([a.collisions a.unstable a.mismatches],[1 0 0]);
            tc.verifyEqual([a.linkMm a.carryMm],[-28.250073 150],'AbsTol',1e-5);
            tc.verifyTrue(any([issues.quantity] == "linkMm" & [issues.step] == 1));
        end

        function replayDamage(tc)
            counts = damage(tc.Station,tc.Cases(1));
            tc.verifyEqual(counts(1:3),[1 1 1]);
            tc.verifyTrue(all(counts(4:end) > 0));
        end

        function noMotion(tc)
            [L,m,last] = episode(tc.Station,tc.Cases(6));
            a = rap.auditRecall(tc.Station,L,m,last);
            tc.verifyEqual(vector(a),[0 0 0 0 Inf Inf Inf -Inf -Inf]);
            tc.verifyError(@() rap.auditRecall(tc.Station,L,m),'rap:AuditInput');
        end

        function tierSelection(tc)
            orders = tierOrders();
            [lo,L] = rap.recallScenario(orders,1);
            mid = rap.recallScenario(orders,2);
            hi = rap.recallScenario(orders,3);
            tc.verifyEqual([lo.tier mid.tier hi.tier],["lower" "middle" "upper"]);
            tc.verifyEqual([lo.orderIndex mid.orderIndex hi.orderIndex],[6 15 25]);
            tc.verifyEqual([lo.blockers mid.blockers hi.blockers],[2 1 0]);
            tc.verifyEqual(lo,rap.recallScenario(orders,1));
            tc.verifyEqual(L.requestIds,L.boxes(lo.boxNumber).boxId);
            tc.verifyEqual(L.timeS,0);
            tc.verifyEmpty(rap.validateLedger(L));
            tc.verifyError(@() rap.recallScenario(orders(1:5),1),'rap:EmptyTier');
        end

        function baselineRemainsEligible(tc)
            sample = synthetic(repmat([0 0 0 800 800 150 6],3,1),5);
            [a,L] = rap.recallScenario(repmat(sample,1,10),1);
            tc.verifyEqual(a.configId,"B0");
            tc.verifyEqual(a.boxNumber,1);
            tc.verifyEqual(a.pallets,1);
            tc.verifyEqual(L.pallets(1).boxIds,[L.boxes.boxId]);
        end

        function fourConditions(tc)
            rows = records();
            seven = rap.recallVerdict(rows);
            tc.verifyTrue(seven.qualified);
            tc.verifyEqual(seven.done,[7 7 6]);
            tc.verifyEqual(seven.conditions,true(1,4));
            tc.verifyEqual(failures(rows),~logical(eye(4)));
            tc.verifyError(@() rap.recallVerdict(rows(1:19)),'rap:RecallRows');
        end

        function allLowerRequestsMustClose(tc)
            rows = records();
            rows(2).outcome = "arrange";
            rows(2).steps.kind = "Handover";
            seven = rap.recallVerdict(rows);
            tc.verifyEqual(seven.done,[7 6 6]);
            tc.verifyTrue(seven.qualified);
            rows(4).outcome = "arrange";
            rows(4).steps.kind = "Handover";
            six = rap.recallVerdict(rows);
            tc.verifyEqual(six.done,[6 6 6]);
            tc.verifyEqual(six.conditions,[true true true false]);
            tc.verifyFalse(six.qualified);
            rows(1).outcome = "heavy";
            rows(1).steps.kind = "Handover";
            five = rap.recallVerdict(rows);
            tc.verifyEqual(five.done,[5 6 6]);
            tc.verifyFalse(five.qualified);
        end

        function stageAndProbes(tc)
            spec = rap.stageS7();
            tc.verifyEqual(spec.name,"S7");
            tc.verifyEqual(spec.jobs,[compose("x%02d",1:6) compose("r%02d",1:20) "gate"]);
            tc.verifyEqual([spec.sessionSeconds spec.reserveSeconds spec.stageSeconds],[1200 120 14400]);
            tc.verifyEqual(spec.probe,@rap.probeS7);
            tmp = tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture());
            source = @(count) tierOrders();
            ok = rap.probeS7("r03",tmp.Folder,source);
            tc.assertEqual(ok.status,"passed",ok.diagnostic);
            tc.verifyEqual(ok.details.outcome,"done");
            tc.verifyEqual(ok.details.audit.collisions,0);
            tc.verifyEqual(ok.details.audit.unstable,0);
            tc.verifyEqual(ok.details.audit.mismatches,0);
            hit = rap.probeS7("r03",tmp.Folder,source,[-2000 -2000 -300 5000 5000 4000]);
            tc.assertEqual(hit.status,"passed",hit.diagnostic);
            tc.verifyGreaterThan(hit.details.audit.collisions,0);
            bad = rap.probeS7("r01",tmp.Folder,@(count) struct([]));
            tc.verifyEqual(bad.status,"failed");
            tc.verifyNotEmpty(bad.diagnostic);
            missing = rap.probeS7("gate",tmp.Folder,source);
            tc.verifyEqual(missing.status,"failed");
            verdict = checkpointGate(tmp.Folder);
            tc.verifyEqual(verdict.status,"passed");
            tc.verifyTrue(verdict.details.qualified);
        end
    end
end

function order = synthetic(r,rank)
if nargin < 2
    rank = 1;
end
n = size(r,1);
data = struct('orderId',"TEST",'destination',"Synthetic",'boxCount',n,'firstBox',1, ...
    'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',r(:,4:6),'weightKg',r(:,7));
order = rap.makeOrder(data,"TEST",rank,0.03);
end

function orders = tierOrders()
r = [0 0 0 800 800 150 6];
orders = repmat(synthetic(repmat(r,3,1)),1,30);
orders(5) = synthetic(r);
end

function L = ask(L,i)
e = struct('eventId',string(sprintf('ev-%06d',numel(L.events)+1)),'timeS',0, ...
    'type',"RecallRequest",'payload',struct('boxId',L.boxes(i).boxId));
L = rap.applyEvent(L,e);
end

function [L,steps,last] = episode(s,ref)
r = ref.rows;
order = synthetic(r);
ids = [order.boxes.boxId];
pid = "TEST-P01";
for i = 1:numel(ids)
    placements(i) = struct('boxId',ids(i),'palletId',pid,'sequence',i, ...
        'xyzMm',r(i,1:3),'rotationDeg',0);
end
p = struct('palletId',pid,'orderId',"TEST",'state',"Closed",'boxIds',ids, ...
    'totalWeightKg',sum(r(:,7)),'topMm',max(r(:,3)+r(:,6)));
L = ask(rap.makeLedger(order,struct('placements',placements,'pallets',p)),ref.requests(1));
c = rap.openCell(s,L);
for j = 1:numel(ref.steps)
    if ref.late && j == ref.after+1
        c.ledger = ask(c.ledger,ref.late);
    end
    [c,steps(j)] = rap.stepRecall(s,c);
end
last = c.ledger;
end

function x = vector(a)
x = [a.poses a.collisions a.unstable a.mismatches a.linkMm a.linkHeldMm a.linkLinkMm a.carryMm a.verticalMm];
end

function values = replays(s,cases,expected)
labels = 'ADEGI';
for i = 1:numel(labels)
    letter = labels(i);
    [L,m,last] = episode(s,cases(letter-'A'+1));
    timer = tic;
    [a,issues] = rap.auditRecall(s,L,m,last);
    values(i,:) = vector(a);
    fprintf('V24_AUDIT %c poses=%d collision=%d unstable=%d mismatch=%d gaps=%.9f,%.9f,%.9f,%.9f,%.9f seconds=%.3f\n', ...
        letter,values(i,:),toc(timer));
    target = expected.(letter);
    assert(isempty(issues) && isequal(fieldnames(a),fieldnames(target)) && ...
        all(abs(vector(a)-vector(target)) < 1e-5));
end
end

function counts = damage(s,ref)
[L,m,last] = episode(s,ref);
% Degenerate single-pose segments keep the individual fault injections cheap.
m = m(1);
for k = 1:6
    m.plan.legs(k).qDeg = repmat(s.homeDeg,2,1);
end
bad = m;
bad.kind = "PlaceBack";
positions = [0 0 300;0 0 0;1250 0 0];
for k = 1:3
    bad.toMm(1:3) = positions(k,:);
    a = rap.auditRecall(s,L,bad,last);
    counts(k) = a.unstable;
end
bad = m;
bad.fromMm(1) = 1;
[~,issues] = rap.auditRecall(s,L,bad,last);
counts(4) = nnz([issues.quantity] == "fromMm");
bad = m;
bad.plan.legs(1).qDeg(1,1) = bad.plan.legs(1).qDeg(1,1)+0.01;
[~,issues] = rap.auditRecall(s,L,bad,last);
counts(5) = nnz([issues.quantity] == "leg 1 start");
last.boxes(1).positionMm(1) = 1;
[~,issues] = rap.auditRecall(s,L,m,last);
counts(6) = nnz([issues.quantity] == "final pose or location");
counts(7) = nnz(startsWith([issues.quantity],"tool center"));
bad = m;
bad.plan.yawDeg(2) = bad.plan.yawDeg(2)+90;
[~,issues] = rap.auditRecall(s,L,bad,last);
counts(8) = nnz([issues.quantity] == "orientation");
end

function rows = records()
tiers = ["lower" "middle" "upper"];
for k = 1:20
    rows(k) = struct('scenario',struct('tier',tiers(mod(k-1,3)+1),'index',k), ...
        'audit',struct('collisions',0,'unstable',0,'mismatches',0),'outcome',"done",'steps',struct('kind',"Close"));
end
end

function result = failures(rows)
names = ["collisions" "unstable" "mismatches"];
for i = 1:4
    data = rows;
    if i < 4
        data(3).audit.(names(i)) = 1;
    else
        data(4).outcome = "arrange";
        data(4).steps.kind = "Handover";
    end
    v = rap.recallVerdict(data);
    assert(~v.qualified);
    result(i,:) = v.conditions;
end
end

function verdict = checkpointGate(folder)
rows = records();
[~,versions] = rap.codeVersion();
for k = 1:20
    name = string(sprintf('r%02d',k));
    record = struct('name',name,'status',"passed",'details',rows(k),'stage',"S7", ...
        'computeVersion',versions.S7,'matlabVersion',string(version),'platform',string(computer));
    save(fullfile(folder,name+".mat"),'record');
end
verdict = rap.probeS7("gate",folder,@(n) error('test:NoReading','Unexpected source read.'));
end
