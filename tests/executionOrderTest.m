classdef executionOrderTest < matlab.unittest.TestCase
    % Independent tables, hand examples and a single one-carton wiring check.
    properties
        Fixture
        G
        Input
        H
    end
    methods (TestClassSetup)
        function prepare(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Fixture = jsondecode(fileread(fullfile(here,'fixtures','warehouse_timing.json')));
            tc.G = rap.executionOrder(rap.warehouseInput("s02"));
            tc.Input = rap.executionProgram(tc.G,2,false);
            tc.H = rap.warehouseLoop(tc.Input);
        end
    end
    methods (Test)
        function stationRoster(tc)
            p = rap.vehicleTiming();
            tc.verifyEqual([p.stepS p.speed p.accel p.quarterS p.lagS p.lengthM p.widthM p.errorM], ...
                [.05 1.5 .8 2 .1 .8 .58 .01]);
            tc.verifyEqual([p.robots p.stations p.pickS p.dropS],[7 13 8 8]);
            tc.verifyEqual(tc.G.check,[true true]);
            tc.verifyError(@()rap.warehouseInput("g03"),'rap:ExecutionInput');
        end
        function correspondence(tc)
            tc.verifyTrue(sameCases(tc.Fixture.cases));
        end
        function cellRelease(tc)
            bad = missingRelation(tc.G,2);
            tc.verifyError(@()rap.auditExecutionOrder(bad),'rap:ExecutionOrder');
            tc.verifyEqual(rejectLinks(tc.G),true(1,7));
            tc.verifyEqual(blockedRun(tc.Input),[1 2]);
        end
        function cycle(tc)
            v = tc.G;
            v.edges(end+1,:) = [v.edges(1,2) v.edges(1,1) 2];
            tc.verifyEqual(rap.executionCycles(size(v.rows,1),v.edges),[false false]);
            tc.verifyError(@()rap.auditExecutionOrder(v),'rap:ExecutionCycle');
        end
        function profiles(tc)
            tc.verifyEqual(profiles(),tc.Fixture.profiles,'AbsTol',1e-13);
            tc.verifyEqual(rap.vehicleProfile(1,1500,40,750,0,20),45);
            tc.verifyEqual(rap.vehicleProfile(2,1500,40,750,0,20),64);
            tc.verifyLessThan(max(vecnorm(tc.Input.parameters(:,2:3),2,2)),.01000000001);
        end
        function timeAndMotion(tc)
            [v,close] = rap.auditWarehouseRun(tc.G,tc.Input,tc.H);
            tc.verifyEmpty(close);
            tc.verifyGreaterThan(v.coasting,0);
            tc.verifyEqual(v.cartons,5);
            tc.verifyEqual(v.decks,2);
            tc.verifyGreaterThan(v.closest(4),100);
            tc.verifyLessThanOrEqual(v.maxSettlingM,1e-5);
            tc.verifyEqual(v.grantSha,string(tc.Fixture.cases(2).grants{1}));
        end
        function perturb(tc)
            s = rap.executionProgram(tc.G,2,true);
            tc.verifyEqual(s.book,tc.Input.book);
            tc.verifyEqual(s.initial,tc.Input.initial);
            tc.verifyEqual(s.parameters(1,4),1200);
            tc.verifyEqual(s.parameters(8,5),1.3);
            v = rap.auditWarehouseRun(tc.G,s,rap.warehouseLoop(s));
            tc.verifyEqual(v.grantSha,string(tc.Fixture.cases(2).grants{2}));
            tc.verifyNotEqual(v.grantSha,string(tc.Fixture.cases(2).grants{1}));
        end
        function replayDamage(tc)
            a = tc.G;
            a.source.where(1) = "HOLD";
            tc.verifyError(@()rap.auditWarehouseRun(a,tc.Input,tc.H),'rap:ExecutionCustody');
            b = tc.H;
            b(2,1) = b(2,1)+1;
            tc.verifyError(@()rap.compareWarehouseTrace(tc.H,b,tc.G.timing),'rap:WarehouseDiscrete');
            b = tc.H;
            q = 5*tc.G.timing.agents+1;
            b(2,q) = b(2,q)+2e-9;
            tc.verifyError(@()rap.compareWarehouseTrace(tc.H,b,tc.G.timing),'rap:WarehousePosition');
        end
        function orientedDistance(tc)
            p = tc.Input.timing;
            p.robots = 2;
            pose = [0 0 0 1 0 0;0 0 0 .79 0 pi/2;0 0 0 .78 0 pi/2;0 0 0 0 0 pi/4];
            [v,gap] = rap.vehicleClearance(p,pose);
            tc.verifyEqual(v(4),0);
            tc.verifyEqual(gap(:,1),[2;3]);
            tc.verifyEqual(gap(:,4),[90;0],'AbsTol',1e-9);
            v = rap.vehicleClearance(p,pose(1,:));
            tc.verifyEqual(v(4),200,'AbsTol',1e-9);
        end
    end
end

function ok = sameCases(records)
ok = true;
for j = 1:numel(records)
    g = rap.executionOrder(rap.warehouseInput(compose("s%02d",j)));
    a = records(j);
    ok = ok && a.scenario==j && a.segments==size(g.rows,1) && a.precedences==size(g.edges,1) && ...
        a.nodeSha==rap.executionHash(g.rows) && a.edgeSha==rap.executionHash(g.edges) && ...
        a.eventSha==rap.gate4Hash(join(g.source.events,newline)+newline);
end
end

function G = missingRelation(G,rule)
j = find(G.edges(:,3)==rule,1);
assert(~isempty(j));
G.edges(j,:) = [];
end

function detected = rejectLinks(g)
detected = false(1,7);
for i = 1:numel(detected)
    try
        rap.auditExecutionOrder(missingRelation(g,i));
    catch ex
        detected(i) = strcmp(ex.identifier,'rap:ExecutionOrder');
        fprintf('REMOVED rule=%d %s %s\n',i,ex.identifier,ex.message);
    end
end
end

function out = blockedRun(z)
book = [1 1 0 20 7.5 1.5 1 0;1 1 20 20 7.5 2.5 1 3;2 3 0 400 7.5 2.5 0 0];
params = z.parameters(1:2,:);
params(:,1) = [2;3];
s = z.initial(1:2,:);
s(:,1) = [0;2];
split = rap.warehousePermit(book,s,params);
s(2,1) = 3;
joined = rap.warehousePermit(book,s,params);
out = [split(1,32) joined(1,32)];
end

function out = profiles()
cases = [1 0;2 0;3 1200;8 40];
out = zeros(4,4);
for j = 1:4
    slow = cases(j,2);
    [n,v] = rap.vehicleProfile(cases(j,1),1500,40,750,slow,20);
    knots = (0:20)*40;
    if slow
        knots = min(knots,750);
    end
    out(j,:) = [cases(j,:) n+20 (sum(knots)-knots(end)/2)/v];
end
end
