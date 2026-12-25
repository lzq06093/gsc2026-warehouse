classdef moveTest < matlab.unittest.TestCase
    properties
        Station
        Ref
    end
    methods (TestClassSetup)
        function prepare(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Station = rap.recallStation();
            tc.Ref = jsondecode(fileread(fullfile(here,'fixtures','move_expected.json'),Encoding="UTF-8"));
        end
    end
    methods (Test)
        function stationAndPosture(tc)
            s = tc.Station;
            tc.verifyEqual(fieldnames(s),{'arm';'baseMm';'toolMm';'toolMassKg';'linkMarginMm'; ...
                'heldMarginMm';'liftMm';'bufferOriginMm';'returnCenterMm';'fixedMm';'homeDeg'});
            tc.verifyEqual(s.arm,rap.armModel("UR20"));
            tc.verifySize(s.fixedMm,[6 6]);
            tc.verifyEqual(s.homeDeg,rap.armPosture(s,[1300 -450 1800],0));
            expected = [131.081246 -191.744512 -103.968754 25.713266 90 41.081246; ...
                -95.338879 -187.040539 -78.350189 -4.609273 90 -275.338879; ...
                12.904892 -187.742951 -93.027275 10.770226 90 12.904892; ...
                74.134839 -118.972282 -63.869240 -87.158478 90 -195.865161; ...
                16.686980 -80.861009 -126.336380 -62.802611 90 -73.313020];
            poses = [300 200 450 0;300 -1500 450 90;1500 -450 450 -90; ...
                1150 750 2000 180;1300 -450 1800 0];
            tc.verifyEqual(postures(s,poses),expected,'AbsTol',1e-6);
            tc.verifySize(rap.armPosture(s,[600 -300 1000],0),[0 6]);
            tc.verifySize(rap.armPosture(s,[2400 -450 400],0),[0 6]);
            tc.verifySize(rap.armPosture(s,[1300 -450 1800],720),[0 6]);
            tc.verifySize(rap.armPosture(s,s.baseMm+[s.arm.dMm(4) 0 300],0),[0 6]);
            tc.verifySize(rap.armPosture(s,s.baseMm+[220 0 300],0),[0 6]);
        end

        function unwrappedAngles(tc)
            s = tc.Station;
            point = [300 200 450];
            a = rap.armPosture(s,point,0);
            b = rap.armPosture(s,point,360);
            tc.verifyEqual(a-b,[0 0 0 0 0 360],'AbsTol',1e-9);
            tc.verifyEqual(rap.armForward(s.arm,a),rap.armForward(s.arm,b),'AbsTol',1e-9);
            tc.verifySize(rap.armPosture(s,point,-360),[0 6]);
        end

        function randomPostures(tc)
            tc.verifyGreaterThanOrEqual(size(tc.Ref.postures,1),200);
            errors = checkPostures(tc.Station,tc.Ref.postures);
            tc.verifyLessThan(errors(1),1e-6);
            tc.verifyLessThan(errors(2),1e-9);
            tc.verifyLessThan(errors(3),1e-6);
        end

        function payload(tc)
            s = tc.Station;
            tc.verifyEqual(rap.loadMargin(s,12,200),2.9805,'AbsTol',1e-4);
            tc.verifyEqual(rap.loadMargin(s,14.84,300),-0.8030,'AbsTol',1e-4);
            tc.verifyEqual(rap.loadMargin(s,20,100),-4.3395,'AbsTol',1e-4);
        end

        function fixedClearances(tc)
            s = tc.Station;
            o = [s.fixedMm;600 0 0 600 400 200];
            a = rap.poseGap(s,rap.armPosture(s,[300 200 450],0),[600 400 200],o);
            b = rap.poseGap(s,rap.armPosture(s,[300 200 700],90),[400 600 200],o);
            tc.verifyEqual(fieldnames(a),{'linkObstacleMm';'linkHeldMm';'linkLinkMm';'heldOverlapMm'});
            tc.verifyEqual(values(a),[111.3 152.48833 512.299992 0],'AbsTol',1e-6);
            tc.verifyEqual(values(b),[111.3 152.48833 423.767225 -50],'AbsTol',1e-6);
        end

        function broadPhase(tc)
            [count,maxError] = gapCases(tc.Station,tc.Ref.gaps);
            tc.verifyGreaterThanOrEqual(numel(tc.Ref.gaps),100);
            tc.verifyGreaterThanOrEqual(count,30);
            tc.verifyLessThan(maxError,1e-9);
        end

        function emptyScene(tc)
            s = tc.Station;
            empty = zeros(0,3);
            o = zeros(0,6);
            g = rap.poseGap(s,s.homeDeg,empty,o);
            tc.verifyEqual([g.linkObstacleMm g.heldOverlapMm],[Inf -Inf]);
            leg = rap.jointLeg(s,s.homeDeg,s.homeDeg,empty,o);
            tc.verifyEqual(fieldnames(leg),{'accepted';'linkMm';'heldMm';'poses'});
            tc.verifyTrue(leg.accepted);
            tc.verifyEqual(leg.poses,2);
            tc.verifyEqual(leg.heldMm,Inf);
            tc.verifyEqual(leg.linkMm,min(g.linkHeldMm,g.linkLinkMm));
        end

        function verticalSweep(tc)
            s = tc.Station;
            xy = [300 200];
            o = [600 0 0 600 400 200];
            sizeHeld = [600 400 200];
            clear = rap.lineLeg(s,xy,450,700,0,sizeHeld,o);
            tc.verifyTrue(clear.accepted && isnan(clear.heldMm));
            tc.verifyGreaterThan(clear.poses,1);
            tc.verifyGreaterThanOrEqual(clear.linkMm,s.linkMarginMm);
            tc.verifyTrue(acceptedLine(s,xy,450,700,0,sizeHeld,o-[5e-7 0 0 0 0 0]));
            tc.verifyFalse(acceptedLine(s,xy,450,700,0,sizeHeld,o-[2e-6 0 0 0 0 0]));
            tc.verifyFalse(acceptedLine(s,xy,450,1400,0,zeros(0,3),[275 175 650 50 50 50]));
            tc.verifyTrue(acceptedLine(s,xy,1400,900,90,zeros(0,3),zeros(0,6)));
            tc.verifyFalse(acceptedLine(s,s.baseMm(1:2),300,500,0,zeros(0,3),zeros(0,6)));
        end

        function fixedPlans(tc)
            [paths,codes] = checkMoves(tc.Station,tc.Ref.fixed,true);
            tc.verifyEqual(codes,["" "" "" "heavy" "covered" "pick" "reach" "place" "approach" "carry"]);
            tc.verifyEqual(vertcat(paths.route),[0 1;0 2;0 1]);
            tc.verifyEqual(vertcat(paths.flangeZMm),[700 500;500 500;1200 600],'AbsTol',1e-6);
            tc.verifyEqual(vertcat(paths.yawDeg),[90 -90;-90 180;90 -90],'AbsTol',1e-6);
            tc.verifyEqual([paths.linkMm],[111.3 111.3 89.716004],'AbsTol',1e-6);
            tc.verifyEqual([paths.heldMm],[49.956715 50 30.785252],'AbsTol',1e-6);
            angles = [-95.338879 -183.677647 -82.085678 -4.236675 90 -95.338879; ...
                131.750812 -185.257674 -100.001257 15.258931 90 -138.249188; ...
                12.904892 -177.842811 -103.508128 11.350940 90 12.904892];
            tc.verifyEqual(vertcat(paths.endDeg),angles,'AbsTol',1e-6);
        end

        function randomPlans(tc)
            [paths,codes] = checkMoves(tc.Station,tc.Ref.moves,false);
            tc.verifyGreaterThanOrEqual(numel(codes),40);
            tc.verifyGreaterThanOrEqual(numel(paths),25);
            tc.verifyEqual(numel(paths),nnz(codes == ""));
        end

        function rejectionOrder(tc)
            s = tc.Station;
            [m,b] = moveData(tc.Ref.fixed(5));
            m.weightKg = 20;
            a = rap.planMove(s,s.homeDeg,m,b);
            tc.verifyEqual(a.reason,"heavy");
            m.weightKg = 12;
            m.toMm(1) = 4000;
            a = rap.planMove(s,s.homeDeg,m,b);
            tc.verifyEqual(a.reason,"covered");
        end

        function invalidMoves(tc)
            caught = badInputs(tc.Station,tc.Ref.fixed(1));
            tc.verifyGreaterThanOrEqual(numel(caught),28);
            tc.verifyTrue(all(caught));
        end
    end
end

function rows = postures(s,data)
rows = zeros(size(data,1),6);
for i = 1:size(data,1)
    rows(i,:) = rap.armPosture(s,data(i,1:3),data(i,4));
end
end

function peak = checkPostures(s,data)
q = postures(s,data);
peak = zeros(1,3);
for i = 1:size(q,1)
    target = data(i,1:3)-s.baseMm;
    yaw = data(i,4);
    F = rap.armForward(s.arm,q(i,:));
    R = [cosd(yaw) sind(yaw) 0;sind(yaw) -cosd(yaw) 0;0 0 -1];
    candidates = rap.armInverse(s.arm,target,yaw);
    diff = abs(candidates-(180-mod(180-q(i,:),360)));
    error = max(min(diff,360-diff),[],2);
    assert(nnz(error <= 1e-6) == 1);
    peak = max(peak,[norm(F(1:3,4,7).'-target) max(abs(F(1:3,1:3,7)-R),[],'all') min(error)]);
    assert(q(i,5) == 90 && q(i,3) < 0 && q(i,2) >= -270 && q(i,2) < 90);
    assert(abs(sum(q(i,2:4))+270) < 1e-9 && abs(q(i,6)) <= 360);
end
fprintf('V22_POSTURE n=%d position=%.12g rotation=%.12g angle=%.12g\n',size(data,1),peak);
end

function vector = values(x)
vector = [x.linkObstacleMm x.linkHeldMm x.linkLinkMm x.heldOverlapMm];
end

function [count,peak] = gapCases(s,rows)
peak = 0;
count = 0;
slow = 0;
empty = false;
full = false;
for i = 1:numel(rows)
    item = rows(i);
    q = rap.armPosture(s,item.pose(1:3).',item.pose(4));
    loadMm = reshape(item.load,[],3);
    o = reshape(item.obstacles,[],6);
    c = struct('baseMm',s.baseMm,'toolMm',s.toolMm,'loadMm',loadMm, ...
        'loadOffsetMm',[0 0],'loadYawDeg',0,'obstacles',o);
    actual = values(rap.poseGap(s,q,loadMm,o));
    timer = tic;
    exact = rap.armClearance(s.arm,q,c);
    seconds = toc(timer);
    expected = [min(exact.linkHeld,[],'all') min(exact.linkLink)];
    peak = max([peak abs(actual(2:3)-expected)]);
    if isempty(o)
        assert(actual(1) == Inf && actual(4) == -Inf);
    else
        truth = [min(exact.linkObstacle,[],'all') max(exact.heldObstacle,[],'all')];
        peak = max([peak abs(actual([1 4])-truth)]);
    end
    if size(o,1) == 40
        count = count+1;
        run(count) = struct('q',q,'load',loadMm,'boxes',o);
        empty = empty || isempty(loadMm);
        full = full || ~isempty(loadMm);
        slow = slow+seconds;
    end
end
assert(empty && full);
clock = tic;
for repeat = 1:10
    for i = 1:count
        rap.poseGap(s,run(i).q,run(i).load,run(i).boxes);
    end
end
ms = 1000*toc(clock)/(10*count);
fprintf('V22_GAP n=%d forty=%d maxError=%.12g calls=%d meanMs=%.9f fullMs=%.9f\n', ...
    numel(rows),count,peak,10*count,ms,1000*slow/count);
end

function yes = acceptedLine(s,xy,a,b,yaw,loadMm,boxes)
leg = rap.lineLeg(s,xy,a,b,yaw,loadMm,boxes);
yes = leg.accepted;
end

function [move,boxes] = moveData(data)
move = struct('fromMm',data.source(:).','toMm',data.dest(:).','weightKg',data.weight);
boxes = reshape(data.boxes,[],6);
end

function [success,codes] = checkMoves(s,examples,fixed)
q = s.homeDeg;
codes = strings(1,numel(examples));
success = struct([]);
peak = [0 0];
for k = 1:numel(examples)
    item = examples(k);
    [m,boxes] = moveData(item);
    if fixed && k == 2
        q = success(1).endDeg;
    elseif fixed && k == 10
        q = success(2).endDeg;
    else
        q = s.homeDeg;
    end
    found = rap.planMove(s,q,m,boxes);
    expected = item.answer;
    assert(isequal(fieldnames(found),{'accepted';'reason';'legs';'endDeg';'linkMm'; ...
        'heldMm';'route';'flangeZMm';'yawDeg'}));
    assert(islogical(found.accepted) && isscalar(found.accepted));
    assert(isstring(found.reason) && isscalar(found.reason));
    codes(k) = found.reason;
    assert(found.reason == string(expected.reason) && found.accepted == (found.reason == ""), ...
        'test:Reason','Case %d: expected %s, got %s',k,string(expected.reason),found.reason);
    if ~found.accepted
        assert(isequal(size(found.legs),[1 0]) && isequal(size(found.endDeg),[0 6]));
        assert(all(isnan([found.linkMm found.heldMm found.route found.flangeZMm found.yawDeg])));
        continue
    end
    assert(isequal(size(found.legs),[1 6]));
    assert(isequal(fieldnames(found.legs),{'name';'kind';'qDeg';'loaded'}));
    assert(isequal([found.legs.name],["approach" "descend" "lift" "carry" "lower" "retreat"]));
    assert(isequal([found.legs.kind],["joint" "line" "line" "joint" "line" "line"]));
    assert(isequal([found.legs.loaded],[false false true true true false]));
    assert(isequal(found.route,expected.route(:).') && isequal(found.flangeZMm,expected.flangeZMm(:).'));
    assert(isequal(found.yawDeg,expected.yawDeg(:).'));
    assert(isequal(found.legs(1).qDeg(1,:),q) && isequal(found.legs(6).qDeg(end,:),found.endDeg));
    for j = 1:6
        assert(size(found.legs(j).qDeg,1) == expected.lengths(j));
        if j > 1
            assert(isequal(found.legs(j).qDeg(1,:),found.legs(j-1).qDeg(end,:)));
        end
    end
    allAngles = vertcat(found.legs.qDeg);
    assert(isequal(size(allAngles),size(expected.angles)));
    err = [max(abs(allAngles-expected.angles),[],'all') ...
        max(abs([found.linkMm found.heldMm]-[expected.linkMm expected.heldMm]))];
    assert(all(err <= [1e-6 1e-5]),'test:Plan','Case %d: angle %.12g gap %.12g',k,err);
    assert(found.linkMm >= s.linkMarginMm && found.heldMm >= s.heldMarginMm);
    peak = max(peak,err);
    success = [success found];
end
fprintf('V22_PLAN fixed=%d count=%d success=%d angle=%.12g gap=%.12g\n', ...
    fixed,numel(codes),numel(success),peak);
end

function x = change(x,name,value)
x.(name) = value;
end

function caught = badInputs(s,data)
[m,b] = moveData(data);
q = s.homeDeg;
p = s.baseMm;
empty = zeros(0,3);
xyz = [300 200];
loadMm = [200 200 200];
invalid = struct();
calls = {
    @() rap.armPosture(invalid,p,0)
    @() rap.armPosture(s,p.',0)
    @() rap.armPosture(s,p,Inf)
    @() rap.armPosture(s,[NaN 1 2],90)
    @() rap.loadMargin(s,0,200)
    @() rap.loadMargin(s,1,-1)
    @() rap.loadMargin(s,NaN,100)
    @() rap.loadMargin(s,1,[1 2])
    @() rap.loadMargin(invalid,1,1)
    @() rap.poseGap(s,q.',empty,b)
    @() rap.poseGap(s,zeros(1,6),empty,b)
    @() rap.poseGap(s,q,[0 1 1],b)
    @() rap.poseGap(s,q,empty,zeros(1,6))
    @() rap.poseGap(invalid,q,empty,b)
    @() rap.jointLeg(s,q,q+[0 0 0 0 1 0],empty,b)
    @() rap.jointLeg(s,q,q+[0 1 0 0 0 0],empty,b)
    @() rap.jointLeg(s,q,q.',empty,b)
    @() rap.jointLeg(s,q,q,empty,zeros(0,2))
    @() rap.jointLeg(s,q,q,[1 NaN 2],b)
    @() rap.lineLeg(s,xyz,400,500,45,empty,b)
    @() rap.lineLeg(s,xyz,400,500,90+2e-6,empty,b)
    @() rap.lineLeg(s,xyz,400,Inf,0,empty,b)
    @() rap.lineLeg(s,xyz.',400,500,0,loadMm,b)
    @() rap.lineLeg(s,xyz,400,500,0,loadMm,zeros(2,6))
    @() rap.lineLeg(s,xyz,400,500,0,[-2 1 1],b)
    @() rap.planMove(s,q,rmfield(m,'weightKg'),b)
    @() rap.planMove(s,q,change(m,'weightKg',-1),b)
    @() rap.planMove(s,q,change(m,'fromMm',zeros(1,6)),b)
    @() rap.planMove(s,q,change(m,'toMm',m.toMm+[0 0 0 1 0 0]),b)
    @() rap.planMove(s,q,change(m,'toMm',m.toMm+[0 0 0 0 0 1]),b)
    @() rap.planMove(s,q,change(m,'toMm',m.toMm.'),b)
    @() rap.planMove(s,q,m,zeros(0,4))
    @() rap.planMove(s,q,m,[b;NaN(1,6)])
    @() rap.planMove(s,q.',m,b)
    @() rap.planMove(s,zeros(1,6),m,b)
    @() rap.planMove(invalid,q,m,b)
    };
caught = false(size(calls));
for i = 1:numel(calls)
    try
        calls{i}();
    catch ex
        caught(i) = strcmp(ex.identifier,'rap:MoveInput');
    end
end
end
