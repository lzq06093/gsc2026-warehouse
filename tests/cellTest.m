classdef cellTest < matlab.unittest.TestCase
    % Time-domain tests use only the synchronous MATLAB implementation.
    properties
        Station
        Tables
        Fixture
        A
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Fixture = jsondecode(fileread(fullfile(here,'fixtures','cell_expected.json'),Encoding="UTF-8"));
            tc.Station = rap.recallStation();
            tc.Tables = {rap.cellTable(tc.Station,"A"),rap.cellTable(tc.Station,"H"),rap.cellTable(tc.Station,"R")};
            tc.A = rap.cellLoop(tc.Tables{1});
        end
    end
    methods (Test)
        function profiles(tc)
            p = rap.cellTiming();
            limit = p.jointSpeed^2/p.jointAccel;
            lengths = [limit/4 limit 2*limit];
            T = paths(tc.Station,[0 1e-10 lengths]);
            tc.verifyEqual(T.data(:,14),lengths.','AbsTol',1e-9);
            tc.verifyEqual(T.data(:,15),[0.75;1.5;2.25],'AbsTol',1e-9);
            tc.verifyEqual(T.data(:,17),[0;0;1]);
            tc.verifyLessThan(endpointError(T),1e-9);
            tc.verifyError(@() paths(tc.Station,zeros(1,4)),'rap:EmptyMotion');
            tc.verifyError(@() paths(tc.Station,ones(1,1001)),'rap:CellCapacity');
        end

        function motionRows(tc)
            tc.verifyTrue(checkRows(tc.Tables,tc.Fixture));
            tc.verifyEqual(tc.Tables{2}.added,1);
            tc.verifyFalse(any(ismember(tc.Tables{2}.step,[4 7])));
            tc.verifyEqual(unique(tc.Tables{2}.step),[1;2;3;5;6]);
            tc.verifyEqual(nnz(tc.Tables{3}.leg == "rise"),1);
            tc.verifyEqual(tc.Tables{3}.data(tc.Tables{3}.leg == "rise",16),0);
        end

        function verticalReferences(tc)
            [xyz,yaw,posture] = verticalErrors(tc.Station,tc.Tables);
            tc.verifyLessThan(xyz,1e-9);
            tc.verifyLessThan(yaw,1e-9);
            tc.verifyLessThan(posture,1e-9);
        end

        function moveAndSettle(tc)
            d = tc.Tables{1}.data;
            a = d(1,15);
            [state,refs] = rap.cellControl(d,[1 0 1 0 1 0],d(1,1:6),zeros(1,6),[0;0],0);
            tc.verifyEqual(state,[1;0.002;1;0;1;0]);
            tc.verifyEqual(refs(1:6).',d(1,1:6));
            tc.verifyEqual(refs(7:12).',rap.cellReference(d(1,:),state(2)));
            tc.verifyEqual(update(d,[1 a-0.001 1 0 1 0],0,0),[1 a 2 0 1 0]);
            wait = [1 a 2 0 1 0];
            tc.verifyEqual(update(d,wait,0,0,1,0),wait);
            tc.verifyEqual(update(d,wait,0,0,0,1),wait);
            tc.verifyEqual(update(d,wait,0,0),[2 0 1 0 1 0]);
            tc.verifyEqual(update(d,[9 d(9,15) 2 0 1 0],0,0),[9 d(9,15) 5 0 1 0]);
        end

        function pickupPhases(tc)
            d = tc.Tables{1}.data;
            a = d(2,15);
            tc.verifyEqual(update(d,[2 a 2 4 1 0],0,0),[2 a 3 0 1 1]);
            tc.verifyEqual(update(d,[2 a 3 498 1 1],0,0),[2 a 3 499 1 1]);
            tc.verifyEqual(update(d,[2 a 3 499 1 1],0,0),[2 a 6 500 1 1]);
            tc.verifyEqual(update(d,[2 a 3 499 1 1],1,0),[3 0 1 500 1 1]);
            tc.verifyEqual(update(d,[2 a 3 499 0 1],1,1),[2 a 3 500 0 1]);
            tc.verifyTrue(terminal(d,5));
            tc.verifyTrue(terminal(d,6));
        end

        function releasePhases(tc)
            d = tc.Tables{1}.data;
            a = d(7,15);
            tc.verifyEqual(update(d,[7 a 2 5 1 1],1,0),[7 a 4 0 1 0]);
            tc.verifyEqual(update(d,[7 a 4 8 1 0],1,0),[7 a 4 9 1 0]);
            tc.verifyEqual(update(d,[7 a 4 8 1 0],0,0),[8 0 1 9 1 0]);
            tc.verifyEqual(update(d,[7 a 4 9 0 0],0,1),[7 a 4 10 0 0]);
        end

        function vacuumTransitions(tc)
            tc.verifyEqual(vacuum([0;0],1,124,0),[0;124]);
            tc.verifyEqual(vacuum([0;0],1,125,0),[1;0]);
            tc.verifyEqual(vacuum([1;0],0,199,0),[1;199]);
            tc.verifyEqual(vacuum([1;0],0,200,0),[0;0]);
            tc.verifyEqual(vacuum([0;122],0,1,0),[0;0]);
            tc.verifyEqual(vacuum([0;0],1,501,2),[0;0]);
            tc.verifyEqual(vacuum([0;0],1,125,1),[1;0]);
        end

        function rateLimit(tc)
            p = rap.cellTiming();
            d = tc.Tables{1}.data;
            h = p.stepS/p.brakeS;
            tc.verifyEqual(update(d,[1 0 1 0 1 0],0,1),[1 (1-h)*p.stepS 1 0 1-h 0]);
            tc.verifyEqual(update(d,[1 0 1 0 0 0],0,1),[1 0 1 0 0 0]);
            tc.verifyEqual(update(d,[1 0 1 0 0 0],0,0),[1 h*p.stepS 1 0 h 0]);
            tc.verifyEqual(update(d,[1 d(1,15) 2 0 0 0],0,1),[1 d(1,15) 2 0 0 0]);
            tc.verifyEqual(update(d,[1 d(1,15) 2 0 1 0],0,1),[1 d(1,15) 2 0 1-h 0]);
        end

        function allExamples(tc)
            [observed,outcomes] = episodes(tc.Tables,tc.Fixture);
            tc.verifyEqual(observed,[7044 20027 41439 8044 2516]);
            tc.verifyEqual(outcomes,["done" "done" "done" "done" "grip"]);
        end

        function stoppedMidSegment(tc)
            [rates,gaps,angles] = interruptions(tc.Tables{1},tc.A);
            tc.verifyLessThan(max(rates),1e-12);
            tc.verifyLessThanOrEqual(max(gaps),1e-9);
            tc.verifyLessThan(max(angles),1e-9);
        end

        function detectDamage(tc)
            a = tc.Tables{1};
            log = tc.A;
            intact = rap.cellReport(a,log);
            log(:,22) = 0;
            lost = rap.cellReport(a,log);
            tc.verifyEqual(lost.grips,intact.grips-1);
            log = tc.A;
            log(end,10) = log(end,10)+1;
            bad = rap.cellReport(a,log);
            tc.verifyGreaterThan(norm(bad.finalDeg-a.data(end,7:12)),0.02);
            tc.verifyEqual(bad.toolMm,intact.toolMm);
            log(log(:,1) == 2,10) = log(log(:,1) == 2,10)+2;
            offset = rap.cellReport(a,log);
            tc.verifyGreaterThan(offset.toolMm,1);
            tc.verifyGreaterThan(offset.lateralMm,0.5);
            tc.verifyError(@() rap.cellReport(a,log(1:end-1,:)),'rap:CellTimeout');
        end
    end
end

function T = paths(s,lengths)
poses = repmat(s.homeDeg,numel(lengths)+1,1);
poses(2:end,1) = poses(2:end,1)+cumsum(lengths(:));
leg = struct('kind',"joint",'name',"home",'qDeg',poses);
T = rap.cellTable(s,struct('plan',struct('legs',leg)));
end

function value = endpointError(T)
value = 0;
for i = 1:size(T.data,1)
    r = T.data(i,:);
    for t = [0 0.5 1]
        q = rap.cellReference(r,t*r(15));
        value = max(value,max(abs(q-((1-t)*r(1:6)+t*r(7:12)))));
    end
end
end

function ok = checkRows(tables,fixtures)
ok = true;
for i = 1:3
    T = tables{i};
    expected = fixtures(i);
    assert(size(T.data,1) == expected.rows);
    for j = 1:expected.rows
        row = expected.table{j};
        assert(T.leg(j) == string(row{2}) && T.step(j) == row{1});
        actual = T.data(j,13:16);
        assert(all(abs(actual-[row{3:6}]) <= [0 1e-5 1e-9 0]));
    end
    assert(isequal(T.leg(T.data(:,16)==1),repmat("descend",expected.grips,1)));
    assert(isequal(T.leg(T.data(:,16)==2),repmat("lower",expected.releases,1)));
    ok = ok && nnz(T.data(:,16)) == expected.grips+expected.releases;
end
end

function [xyz,yaw,err] = verticalErrors(s,tables)
xyz = 0;
yaw = 0;
err = 0;
for group = tables
    T = group{1};
    for j = find(T.data(:,13)).'
        r = T.data(j,:);
        for fraction = [0 0.2 0.5 0.8 1]
            q = rap.cellReference(r,r(15)*fraction);
            frame = rap.armForward(s.arm,q);
            pos = frame(1:3,4,7).'+s.baseMm;
            xyz = max(xyz,max(abs(r(20:21)-pos(1:2))));
            yaw = max(yaw,abs(r(24)-(q(1)-90-q(6))));
            expected = rap.armPosture(s,[r(20:21) pos(3)],r(24));
            err = max(err,max(abs(expected-q)));
        end
    end
end
end

function x = update(d,state,ok,stop,offset,speed)
if nargin < 5
    offset = 0;
    speed = 0;
end
q = d(state(1),7:12)+offset;
x = rap.cellControl(d,state,q,speed*ones(1,6),[ok;0],stop).';
end

function done = terminal(d,phase)
[~,~,~,~,done] = rap.cellControl(d,[1 0 phase 0 1 0],zeros(1,6),zeros(1,6),[0;0],0);
end

function state = vacuum(state,command,n,fail)
for i = 1:n
    state = rap.cellVacuum([command;2],state,fail);
end
end

function [observed,outcomes] = episodes(tables,cases)
which = [1 2 3 1 1];
for i = 1:5
    T = tables{which(i)};
    e = cases(i);
    log = rap.cellLoop(T,e);
    r = rap.cellReport(T,log,e);
    assert(~any(log(:,2) == 6) || (max(log(:,1)) == 2 && ~any(log(:,22))));
    observed(i) = r.samples;
    outcomes(i) = r.outcome;
end
end

function [rates,gaps,angles] = interruptions(T,base)
p = rap.cellTiming();
original = rap.cellReport(T,base);
for i = 1:3
    row = 2*i-1;
    start = find(base(:,1)==row,1)-1+floor(T.data(row,15)/(2*p.stepS));
    log = rap.cellLoop(T,struct('stopSamples',[start start+1000]));
    piece = log(start+1:start+1000,:);
    assert(all(piece(:,1)==row) && min(piece(:,3))==0 && all(piece(end-200:end,3)==0));
    actual = rap.cellReport(T,log);
    expected = 1-min((1:1000).'*p.stepS/p.brakeS,1);
    rates(i) = max(abs(piece(:,3)-expected));
    gaps(i) = actual.toolMm-original.toolMm;
    angles(i) = max(abs(actual.finalDeg-original.finalDeg));
end
end
