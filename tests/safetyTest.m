classdef safetyTest < matlab.unittest.TestCase
    properties
        Ref
        Six
    end
    methods (TestClassSetup)
        function prepare(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Ref = readCases('safety_expected.json');
            tc.Six = exampleLedger();
        end
    end

    methods (Test)
        function knownDecks(tc)
            [gate,force] = checkExamples(tc.Ref.examples);
            tc.verifyEqual(find(gate),11);
            tc.verifyEqual(find(force),[7 9 10 11]);
            tc.verifyFalse(any(gate(~force)));
        end

        function inheritedBoundary(tc)
            rows = [0 0 0 500 400 200 1;100 0 200 500 400 200 1; ...
                200 0 400 500 400 200 1;250 0 600 500 400 200 1];
            L = deckLedger(rows);
            loadTask = task(L,"Load",0,1);
            d = failure("before","balance: SYN-004 insufficient center clearance");
            tc.verifyEqual(rap.safetyGate(L,loadTask),d);
            L.boxes(4).positionMm(1) = 250-5e-7;
            tc.verifyEqual(rap.safetyGate(L,loadTask),d);
            L.boxes(4).positionMm(1) = 250-2e-6;
            tc.verifyEqual(rap.safetyGate(L,loadTask),pass());
        end

        function projectionAndTotals(tc)
            L = tc.Six;
            pid = L.pallets(2).palletId;
            tc.verifySize(rap.palletIssues(L,pid),[0 1]);
            L.pallets(2).totalWeightKg = 1;
            tc.verifyEqual(rap.palletIssues(L,pid),"totals: "+pid+" inconsistent mass or top height");
            L.pallets(2).totalWeightKg = 16;
            L.pallets(2).topMm = 0;
            tc.verifyEqual(rap.palletIssues(L,pid),"totals: "+pid+" inconsistent mass or top height");
            L.pallets(2).boxIds = strings(1,0);
            tc.verifySize(rap.palletIssues(L,pid),[0 1]);
            tc.verifyError(@() rap.safetyGate(L,task(L,"Load",0,2)),'rap:IllegalTask');
            tc.verifyError(@() rap.palletIssues(L,"missing"),'rap:UnknownPallet');
        end

        function ruleBeforeLift(tc)
            L = request(tc.Six,1);
            b = task(L,"Buffer",4,1);
            saved = L;
            tc.verifyEqual(rap.safetyGate(L,b),pass());
            tc.verifyEqual(L,saved);
            ids = [L.boxes.boxId];
            tc.verifyEqual(rap.safetyGate(L,task(L,"Buffer",3,1)), ...
                failure("lift","lift: "+ids(4)+" rests above "+ids(3)));
            tc.verifyEqual(rap.safetyGate(L,task(L,"Extract",1,1)), ...
                failure("lift","lift: "+ids([3 4]).'+" rests above "+ids(1)));
            tc.verifyEqual(rap.safetyGate(L,task(L,"Extract",2,1)), ...
                failure("lift","lift: "+ids([3 4]).'+" rests above "+ids(2)));
            L.pallets(1).topMm = 1;
            issues = rap.palletIssues(L,L.pallets(1).palletId);
            tc.verifyNotEmpty(issues);
            tc.verifyEqual(rap.safetyGate(L,task(L,"Buffer",3,1)),failure("before",issues));
            tc.verifyEqual(rap.safetyGate(L,task(L,"Extract",1,1)),failure("before",issues));
        end

        function bufferedAndRotated(tc)
            L = cleared(tc.Six);
            tc.verifyEqual(rap.safetyGate(L,task(L,"Extract",4,1)),pass());
            q = pose(L,3,[0 0 0],90);
            tc.verifyEqual(rap.safetyGate(L,q),pass());
            bad = L;
            bad.pallets(1).totalWeightKg = 0;
            issues = rap.palletIssues(bad,q.palletId);
            tc.verifyEqual(rap.safetyGate(bad,q),failure("before",issues));
            tc.verifyEqual(rap.safetyGate(bad,task(bad,"Extract",4,1)),failure("before",issues));
            L = finish(L,q);
            tc.verifyEqual(rap.safetyGate(L,pose(L,4,[0 400 200],0)),pass());
            L = finish(L,pose(L,4,[0 400 200],0));
            d = rap.safetyGate(L,task(L,"Buffer",3,1));
            tc.verifyEqual(d.phase,"lift");
            tc.verifyEqual(d.issues,"lift: "+L.boxes(4).boxId+" rests above "+L.boxes(3).boxId);
        end

        function allReplacementQueries(tc)
            L = cleared(tc.Six);
            saved = L;
            tc.verifyTrue(replacementQueries(L));
            tc.verifyEqual(L,saved);
            L.boxes(3).allowedRotationsDeg = 0;
            d = rap.safetyGate(L,pose(L,3,[0 0 0],90));
            tc.verifyEqual(d,failure("after","rotation: "+L.boxes(3).boxId+" forbidden rotation"));
            L.boxes(4).weightKg = 999;
            d = rap.safetyGate(L,pose(L,4,[0 0 0],0));
            tc.verifyEqual(d,failure("after","weight: "+L.pallets(1).palletId+" above weight limit"));
        end

        function loadRecovery(tc)
            L = cleared(tc.Six);
            t = pose(L,3,[0 400 0],0);
            tc.verifyEqual(rap.safetyGate(L,t),pass());
            L = finish(L,t);
            t = pose(L,4,[800 400 300],0);
            support = "support: "+t.boxId+" insufficient contact";
            tc.verifyEqual(rap.safetyGate(L,t),failure("after",support));
            % Deliberately inject a physical fault into the discrete state model.
            L = finish(L,t);
            L = finish(L,task(L,"Close",0,1));
            loadTask = task(L,"Load",0,1);
            verdict = rap.safetyGate(L,loadTask);
            tc.verifyEqual(verdict,failure("before",support));
            rejection = struct('kind',"Load",'palletId',loadTask.palletId, ...
                'boxId',string(missing),'final',true,'reason',verdict.reason);
            L = send(L,"SafetyGateRejection",rejection);
            tc.verifyEqual(L.pallets(1).state,"Open");
            tc.verifyTrue(L.pallets(1).needsHuman);
            tc.verifyEqual(L.events(end).outcome,"handedToHuman");
            L = manual(L,task(L,"Buffer",4,1));
            L = manual(L,pose(L,4,[600 0 200],0));
            L = manual(L,task(L,"Release",0,1));
            tc.verifyEqual(L.activePalletId,loadTask.palletId);
            L = finish(L,task(L,"Close",0,1));
            tc.verifyEqual(rap.safetyGate(L,loadTask),pass());
            L = finish(L,loadTask);
            p = L.pallets(1);
            c = rap.recallCounts(L);
            tc.verifyEqual(p.state,"Loaded");
            tc.verifyEqual(p.boxIds,[L.boxes(2:4).boxId]);
            tc.verifyEqual([p.totalWeightKg p.topMm c.bufferMoves c.gateRejections],[24 400 3 1]);
        end

        function insertionUnderBridge(tc)
            rows = [0 0 0 500 400 300 5;700 0 0 500 400 300 5; ...
                0 0 300 1200 400 200 10;500 0 0 200 400 300 5];
            L = deckLedger(rows);
            L = subset(L,1,[true true true false]);
            tc.verifyEqual(rap.safetyGate(L,task(L,"Load",0,1)),pass());
            t = pose(L,4,[500 0 0],0);
            tc.verifyEqual(rap.safetyGate(L,t), ...
                failure("after","order: "+t.boxId+" inserted below an earlier box"));
        end

        function taskErrors(tc)
            results = errorCases(tc.Six);
            tc.verifyTrue(all(results));
            tc.verifyGreaterThanOrEqual(numel(results),22);
        end

        function forceInputs(tc)
            [ok,residual] = rap.forceBalance(zeros(0,6),zeros(0,1));
            tc.verifyTrue(ok);
            tc.verifyEqual(residual,0);
            tc.verifyTrue(all(badForces()));
            [ok,residual] = rap.forceBalance([0 0 100 100 100 100],5);
            tc.verifyFalse(ok);
            tc.verifyEqual(residual,1);
            tc.verifyTrue(rap.forceBalance([0 0 0 500 400 100;0 0 100+5e-7 500 400 100],[5;5]));
            tc.verifyFalse(rap.forceBalance([0 0 0 500 400 100;0 0 100+2e-6 500 400 100],[5;5]));
        end

        function exactOracle(tc)
            [counts,losses,moves] = checkTrials(tc.Ref.trials);
            tc.verifyEqual(counts,tc.Ref.counts(:).');
            tc.verifyEqual(counts(3),0);
            tc.verifyEqual(losses,tc.Ref.losses);
            tc.verifyEqual(moves,tc.Ref.lostMoves);
            tc.verifyGreaterThanOrEqual(losses,5);
        end

        function plannedSubsets(tc)
            report = plannedTrials();
            tc.verifyGreaterThanOrEqual(report(1),1);
            tc.verifyEqual(report(2),20*report(1));
        end
    end
end

function f = readCases(name)
path = fullfile(fileparts(mfilename('fullpath')),'fixtures',name);
f = jsondecode(fileread(path,Encoding="UTF-8"));
end

function order = synthetic(data)
n = size(data,1);
compact = struct('orderId',"SYN",'destination',"Test",'boxCount',n,'firstBox',1, ...
    'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',data(:,1:3), ...
    'weightKg',data(:,4));
order = rap.makeOrder(compact,"SYN",1,0.03);
end

function L = exampleLedger()
rows = [0 0 0 600 400 200 10;600 0 0 600 400 200 10; ...
    200 0 200 800 400 200 8;200 0 400 400 400 200 6; ...
    0 0 0 600 400 300 9;0 0 300 600 400 200 7];
order = synthetic(rows(:,4:7));
for i = 1:6
    p = 1+double(i > 4);
    a(i) = struct('boxId',order.boxes(i).boxId,'palletId',"SYN-P0"+p, ...
        'sequence',i-4*(p-1),'xyzMm',rows(i,1:3),'rotationDeg',0);
end
for p = 1:2
    group = [a.palletId] == "SYN-P0"+p;
    deck(p) = struct('orderId',"SYN",'palletId',"SYN-P0"+p,'state',"Closed", ...
        'boxIds',[a(group).boxId], ...
        'totalWeightKg',sum(rows(group,7)),'topMm',max(rows(group,3)+rows(group,6)));
end
L = rap.makeLedger(order,struct('pallets',deck,'placements',a));
end

function L = deckLedger(rows)
% Synthetic geometry can be invalid, so construct a projected deck directly.
order = synthetic(rows(:,4:7));
b = order.boxes;
for i = 1:numel(b)
    b(i).state = "OnPallet";
    b(i).palletId = "SYN-P01";
    b(i).positionFrame = "Pallet";
    b(i).positionMm = rows(i,1:3);
    b(i).rotationDeg = 0;
end
p = struct('orderId',"SYN",'palletId',"SYN-P01",'state',"Closed",'boxIds',[b.boxId], ...
    'totalWeightKg',sum(rows(:,7)),'topMm',max(rows(:,3)+rows(:,6)),'needsHuman',false);
L = struct('boxes',b,'pallets',p,'bufferIds',strings(1,0));
end

function L = subset(L,p,keep)
ids = L.pallets(p).boxIds;
[~,order] = ismember(ids,[L.boxes.boxId]);
for i = reshape(order(~keep),1,[])
    L.boxes(i).state = "Buffered";
    L.boxes(i).positionFrame = "Unknown";
    L.boxes(i).positionMm = NaN(1,3);
    L.boxes(i).rotationDeg = NaN;
end
L.bufferIds = ids(~keep);
L.pallets(p).boxIds = ids(keep);
b = L.boxes(order(keep));
L.pallets(p).totalWeightKg = sum([b.weightKg]);
L.pallets(p).topMm = 0;
if ~isempty(b)
    xyz = vertcat(b.positionMm);
    L.pallets(p).topMm = max(xyz(:,3)+[b.heightMm].');
end
end

function t = task(L,kind,j,p)
id = string(missing);
if j > 0
    id = L.boxes(j).boxId;
end
t = struct('kind',kind,'actor',"system",'palletId',L.pallets(p).palletId, ...
    'boxId',id,'xyzMm',NaN(1,3),'rotationDeg',NaN);
end

function t = pose(L,j,xyz,angle)
t = task(L,"PlaceBack",j,1);
t.xyzMm = xyz;
t.rotationDeg = angle;
end

function result = pass()
result = struct('accepted',true,'phase',"",'issues',strings(0,1),'reason',"");
end

function result = failure(phase,issues)
result = struct('accepted',false,'phase',phase,'issues',issues(:), ...
    'reason',phase+": "+strjoin(issues,"; "));
end

function L = send(L,type,payload)
k = numel(L.events)+1;
e = struct('eventId',string(sprintf('ev-%06d',k)),'timeS',k,'type',type,'payload',payload);
L = rap.applyEvent(L,e);
assert(isempty(rap.validateLedger(L)));
end

function L = request(L,i)
L = send(L,"RecallRequest",struct('boxId',L.boxes(i).boxId));
end

function L = finish(L,t)
L = send(L,"TaskCompletion",t);
end

function L = manual(L,t)
t.actor = "human";
L = finish(L,t);
end

function L = cleared(L)
L = request(L,1);
actions = ["Buffer" "Buffer" "Extract"];
boxes = [4 3 1];
for i = 1:3
    t = task(L,actions(i),boxes(i),1);
    assert(isequal(rap.safetyGate(L,t),pass()));
    L = finish(L,t);
end
L = finish(L,task(L,"Return",1,1));
end

function ok = replacementQueries(L)
poses = [3 200 0 200 0;3 600 0 200 90;3 0 0 0 90;3 0 400 0 0; ...
    4 400 0 0 0;4 900 450 0 0;4 600 0 1400 0;4 520 0 200 0;4 519 0 200 0];
expected = {"support","support","","","overlap","outside",["height";"support"],"","support"};
for i = 1:size(poses,1)
    a = poses(i,:);
    d = rap.safetyGate(L,pose(L,a(1),a(2:4),a(5)));
    if isequal(expected{i},"")
        assert(isequal(d,pass()));
    else
        assert(isequal(d,failure("after",d.issues)));
        assert(isequal(extractBefore(d.issues,": "),expected{i}));
    end
end
ok = true;
end

function [gate,force] = checkExamples(fixed)
cases = 'ABCDEFGHIJKL';
which = {2,2,2,3,2,4:6,4,4,3,4:5,[],4};
gate = false(1,12);
force = false(1,12);
res = zeros(1,12);
for i = 1:numel(cases)
    rows = fixed.(cases(i));
    L = deckLedger(rows);
    if cases(i) == 'H'
        L.boxes(3).boxId = "SYN-004";
        L.pallets.boxIds = [L.boxes.boxId];
    end
    d = rap.safetyGate(L,task(L,"Load",0,1));
    gate(i) = d.accepted;
    if i == 11
        assert(isequal(d,pass()));
    else
        ids = compose("SYN-%03d",which{i}(:));
        if ismember(cases(i),'ABCDEI')
            issues = "support: "+ids+" insufficient contact";
        else
            issues = "balance: "+ids+" insufficient center clearance";
        end
        assert(isequal(d,failure("before",issues)));
    end
    [force(i),res(i)] = measure(rows);
end
fprintf('V20_FIXED maxBalanced=%.16g minUnbalanced=%.16g\n',max(res(force)),min(res(~force)));
end

function [ok,r] = measure(rows)
[ok,r] = rap.forceBalance(rows(:,1:6),rows(:,7));
assert(isfinite(r) && r >= 0 && ok == (r <= 1e-7));
assert(r <= 1e-9 || r >= 1e-5,'test:ResidualGap','Ambiguous residual %.17g',r);
end

function [counts,losses,lostMoves] = checkTrials(trials)
counts = zeros(1,4);
losses = 0;
lostMoves = 0;
peak = 0;
low = Inf;
probes = 0;
for i = 1:numel(trials)
    t = trials(i);
    rows = t.rows;
    L = deckLedger(rows);
    D = rap.blockers(rows(:,1:6));
    n = size(rows,1);
    values = zeros(1,n+1);
    for j = 0:n
        keep = true(1,n);
        snapshot = L;
        if j > 0
            keep([j find(D(j,:))]) = false;
            snapshot = subset(L,1,keep);
        end
        if any(keep)
            d = rap.safetyGate(snapshot,task(snapshot,"Load",0,1));
            gate = d.accepted;
        else
            gate = isempty(rap.palletIssues(snapshot,snapshot.pallets.palletId));
        end
        [ok,r] = measure(rows(keep,:));
        if ok
            peak = max(peak,r);
        else
            low = min(low,r);
        end
        values(j+1) = 2*gate+ok;
        assert(values(j+1) == t.flags(j+1),'test:Oracle', ...
            'Trial %d removal %d got %d expected %d',i,j,values(j+1),t.flags(j+1));
        counts(1+values(j+1)) = counts(1+values(j+1))+1;
    end
    for j = reshape(find(~any(D,2)),1,[])
        for kind = ["Buffer" "Extract"]
            d = rap.safetyGate(L,task(L,kind,j,1));
            assert(d.accepted == (values(1) == 3) && (d.accepted || d.phase == "before"));
            probes = probes+1;
        end
    end
    assert(values(1) ~= 3 || all(values == 3));
    if string(t.group) == "force"
        losses = losses+any(values == 0);
        lostMoves = lostMoves+nnz(values == 0);
    end
end
fprintf('V20_RANDOM cases=%d counts=%d,%d,%d,%d losses=%d moves=%d clearChecks=%d\n', ...
    numel(trials),counts,losses,lostMoves,probes);
fprintf('V20_RESIDUAL maxBalanced=%.16g minUnbalanced=%.16g\n',peak,low);
end

function result = plannedTrials()
f = readCases('plans_expected.json');
config = rap.sampling();
pallets = 0;
tested = 0;
peak = 0;
for i = 1:numel(f.good)
    if iscell(f.good)
        item = f.good{i};
    else
        item = f.good(i);
    end
    data = item.boxes;
    if isvector(data)
        data = reshape(data,1,4);
    end
    order = synthetic(data);
    plan = rap.packOrder(order,item.sequence);
    L = rap.makeLedger(order,plan);
    for p = 1:numel(L.pallets)
        pallets = pallets+1;
        pid = L.pallets(p).palletId;
        [~,indices] = ismember(L.pallets(p).boxIds,[L.boxes.boxId]);
        boxes = L.boxes(indices);
        sides = [[boxes.lengthMm].' [boxes.widthMm].'];
        swap = [boxes.rotationDeg] == 90;
        sides(swap,:) = sides(swap,[2 1]);
        rows = [vertcat(boxes.positionMm) sides [boxes.heightMm].' [boxes.weightKg].'];
        D = rap.blockers(rows(:,1:6));
        n = numel(boxes);
        for k = 1:20
            % Use the project's local MRG32k3a permutation with a random cut.
            perm = rap.seededOrder(n+1,config.shuffleSeed+tested);
            cut = max(1,find(perm == n+1)-1);
            perm(perm == n+1) = [];
            remove = perm(1:cut);
            keep = ~any(D(remove,:),1);
            keep(remove) = false;
            after = subset(L,p,keep);
            if any(keep)
                d = rap.safetyGate(after,task(after,"Load",0,p));
                assert(isequal(d,pass()));
            else
                assert(isempty(rap.palletIssues(after,pid)));
            end
            [ok,r] = measure(rows(keep,:));
            assert(ok);
            peak = max(peak,r);
            tested = tested+1;
        end
    end
end
fprintf('V20_PACK orders=%d pallets=%d draws=%d maxBalanced=%.16g\n',numel(f.good),pallets,tested,peak);
result = [pallets tested];
end

function t = change(t,key,value)
t.(key) = value;
end

function result = errorCases(L)
b = task(L,"Buffer",4,1);
both = change(change(b,'palletId',"absent"),'boxId',"absent");
p = pose(L,3,[0 0 0],0);
loadTask = task(L,"Load",0,1);
cases = {
    1,'GateInput'
    [b b],'GateInput'
    rmfield(b,'actor'),'GateInput'
    change(b,'actor',"human"),'GateInput'
    change(b,'field',0),'GateInput'
    change(b,'kind',"Return"),'GateInput'
    change(b,'kind',"Close"),'GateInput'
    change(b,'palletId',""),'GateInput'
    change(b,'kind',string(missing)),'GateInput'
    change(b,'boxId',string(missing)),'GateInput'
    change(loadTask,'boxId',b.boxId),'GateInput'
    change(b,'xyzMm',[0 0 0]),'GateInput'
    change(b,'rotationDeg',0),'GateInput'
    change(p,'xyzMm',[0 NaN 0]),'GateInput'
    change(p,'xyzMm',zeros(3,1)),'GateInput'
    change(p,'xyzMm',[1 2 Inf]),'GateInput'
    change(p,'rotationDeg',NaN),'GateInput'
    change(p,'rotationDeg',single(0)),'GateInput'
    change(p,'rotationDeg',1i),'GateInput'
    change(both,'actor',"human"),'GateInput'
    both,'UnknownPallet'
    change(b,'palletId',"absent"),'UnknownPallet'
    change(b,'boxId',"absent"),'UnknownBox'
    change(p,'boxId',"absent"),'UnknownBox'
    p,'IllegalTask'
    task(L,"Buffer",4,2),'IllegalTask'
    task(L,"Extract",4,2),'IllegalTask'
    };
result = false(1,size(cases,1)+5);
for i = 1:size(cases,1)
    result(i) = fault(@() rap.safetyGate(L,cases{i,1}),['rap:' cases{i,2}]);
end
L = cleared(L);
result(end-4) = fault(@() rap.safetyGate(L,b),'rap:IllegalTask');
result(end-3) = fault(@() rap.safetyGate(L,loadTask),'rap:IllegalTask');
result(end-2) = fault(@() rap.safetyGate(L,task(L,"Extract",1,1)),'rap:IllegalTask');
result(end-1) = fault(@() rap.safetyGate(L,task(L,"Extract",3,2)),'rap:IllegalTask');
result(end) = fault(@() rap.safetyGate(L,change(p,'palletId',L.pallets(2).palletId)),'rap:IllegalTask');
end

function result = badForces()
row = [0 0 0 1 1 1];
cases = {row,0;row,-1;row,NaN;row,Inf;row,1i;row,single(1);single(row),1; ...
    [row;row],[1 2];row,ones(2,1);row(:,1:5),1;[NaN row(2:6)],1; ...
    [row(1:5) 0],1;[row(1:5) -1],1;[row(1:5) 1i],1};
result = false(size(cases,1),1);
for k = 1:numel(result)
    result(k) = fault(@() rap.forceBalance(cases{k,1},cases{k,2}),'rap:PlacementInput');
end
end

function ok = fault(call,code)
ok = false;
try
    call();
catch ex
    ok = strcmp(ex.identifier,code);
end
end
