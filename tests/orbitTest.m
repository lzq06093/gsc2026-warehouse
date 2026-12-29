classdef orbitTest < matlab.unittest.TestCase
    % Synthetic ledger, camera and kinematic probes without graphics or encoding.
    properties
        Plan
        Actual
        Expected
    end
    methods (TestClassSetup)
        function prepare(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(here));
            raw = jsondecode(fileread(fullfile(here,'fixtures','island_film.json')));
            [in,opts] = twoArmTest.decodeCase(raw.cases);
            W = rap.runWarehouse(rap.warehouseMap("islands"),in,opts);
            tc.Plan = rap.orbitPlan(W);
            ref = jsondecode(fileread(fullfile(here,'fixtures','orbit.json')));
            tc.Expected = ref.frames;
            tc.Actual = sample(tc.Plan,tc.Expected);
        end
    end
    methods (Test)
        function exactTime(tc)
            c = [tc.Actual.clock];
            tc.verifyEqual([[c.timeS].' [c.azimuth].' [c.elevation].'],[tc.Expected.clock].','AbsTol',1e-7);
            tc.verifyEqual([c.index],[tc.Expected.index]);
            tc.verifyEqual([c(1).timeS c(end).timeS],[390 605.8],'AbsTol',1e-9);
        end

        function cameraRamps(tc)
            c = [tc.Actual.clock];
            tc.verifyEqual([c([1 2 3]).azimuth],[-65 -65 -65]);
            tc.verifyEqual([c([12 13]).azimuth],[295 295]);
            tc.verifyGreaterThan(c(4).azimuth,c(3).azimuth);
            half = rap.orbitClock(570);
            tc.verifyEqual(half.azimuth,115,'AbsTol',1e-10);
            tc.verifyEqual(c(8).azimuth,115-360/26,'AbsTol',1e-10);
        end

        function rejectBadFrames(tc)
            tc.verifyError(@() rap.orbitClock(-1),'film:OrbitFrame');
            tc.verifyError(@() rap.orbitClock(1080),'film:OrbitFrame');
            tc.verifyError(@() rap.orbitClock(70.5),'film:OrbitFrame');
            tc.verifyError(@() rap.orbitClock(NaN),'film:OrbitFrame');
        end

        function vehiclePositions(tc)
            tc.verifyEqual(vertcat(tc.Actual.fleet),vertcat(tc.Expected.fleet));
            tc.verifyEqual(tc.Actual(6).fleet(3,:),[17500 8500 1 1]);
            tc.verifyEqual(tc.Actual(9).fleet(3,:),[17500 8500 1 1]);
            tc.verifyEqual(tc.Actual(10).fleet(3,:),[17500 8500 1 0]);
        end

        function rejectTeleport(tc)
            a = tc.Plan.scene(1);
            b = tc.Plan.scene(2);
            b.robots{1,1} = b.robots{1,1}-5;
            tc.verifyError(@() rap.orbitFleet(tc.Plan.map,a,b,0.2),'film:OrbitStep');
            tc.verifyError(@() rap.orbitFleet(tc.Plan.map,a,a,0),'film:OrbitStep');
            tc.verifyError(@() rap.orbitFleet(tc.Plan.map,a,tc.Plan.scene(2),1),'film:OrbitStep');
        end

        function ledgerCover(tc)
            tc.verifyEqual(vertcat(tc.Actual.counts),[tc.Expected.counts].');
            tc.verifyEqual(sum(vertcat(tc.Actual.counts),2),64*ones(13,1));
            tc.verifyEqual(numel(tc.Plan.visits),130);
            tc.verifyEqual(nnz(isfinite(tc.Actual(1).boxes(:,1))),62);
        end

        function rackDuties(tc)
            work = vertcat(tc.Actual.active);
            arms = reshape(1:size(work,1),13,[]);
            tc.verifyEqual(work(reshape(arms(1:8,:),[],1),:), ...
                [reshape([tc.Expected.active],[],1) reshape([tc.Expected.loaded],[],1)]);
            tc.verifyEqual(nnz(tc.Actual(11).active(1:8,1)),8);
        end

        function jointPaths(tc)
            actual = vertcat(tc.Actual.q);
            keep = mod((1:size(actual,1))-1,13)<8;
            tc.verifyEqual(actual(keep,:),vertcat(tc.Expected.q),'AbsTol',1e-6);
            tc.verifyLessThan(max(abs(actual(:,3))),180);
            tc.verifyLessThan(max(abs(actual),[],'all'),360);
        end

        function doorBerths(tc)
            f = rap.orbitFrame(tc.Plan,933);
            tc.verifyGreaterThan(norm(f.boxes(34,1:3)-f.boxes(60,1:3)),300);
            g = rap.orbitFrame(tc.Plan,35);
            tc.verifyGreaterThan(norm(g.boxes(42,1:3)-g.boxes(43,1:3)),300);
        end
    end
end

function frames = sample(p,rows)
for j = 1:numel(rows)
    frames(j) = rap.orbitFrame(p,rows(j).index);
end
end
