classdef capacityTest < matlab.unittest.TestCase
    % Synthetic checks. No order file is needed for any test.
    properties
        Examples
        Observed
    end
    methods (TestClassSetup)
        function prepare(tc)
            root = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(root),'src')));
            tc.Examples = jsondecode(fileread(fullfile(root,'fixtures','capacity.json')));
            tc.Observed = samples(tc.Examples.cases);
        end
    end
    methods (Test)
        function matchesExamples(tc)
            tc.verifyEqual(metrics(tc.Observed),[tc.Examples.cases.metrics].');
            tc.verifyEqual([tc.Observed.status],repmat("ok",1,4));
            tc.verifyEqual([tc.Observed.caseSha],reshape(string({tc.Examples.cases.caseSha}),1,[]));
        end

        function caseBoundaries(tc)
            tc.verifyEqual(pilotRows(tc.Examples.boundaries),dataRows(tc.Examples.boundaries));
            tc.verifyEqual(size(unique(pilotRows(tc.Examples.boundaries),'rows'),1),7);
        end

        function inputGuards(tc)
            tc.verifyError(@() rap.capacityDesign("unknown",1),'rap:Capacity');
            tc.verifyError(@() rap.capacityDesign("tuning",0),'rap:Capacity');
            tc.verifyError(@() rap.capacityDesign("tuning",1501),'rap:Capacity');
            tc.verifyError(@() rap.capacityDesign("synthetic",1001),'rap:Capacity');
            tc.verifyError(@() rap.capacityDesign("synthetic",2.5),'rap:Capacity');
            tc.verifyError(@() rap.capacityDesign("synthetic",NaN),'rap:Capacity');
        end

        function commonControl(tc)
            a = rap.capacityDesign("tuning",147);
            b = rap.capacityDesign("tuning",1497);
            tc.verifyEqual(a.control,rap.flowPilotSpec("S16",1));
            tc.verifyEqual(b.control,rap.flowPilotSpec("S16",10));
            tc.verifyEqual([a.rackS b.rackS],[42 42]);
        end

        function firstStorage(tc)
            d = tc.Observed(2).trace;
            tc.verifyTrue(any(contains(d.events,"|51|Drop|R1|O01-001|||K1-IN|")));
            tc.verifyTrue(any(contains(d.events,"|81|Shelve|K1|O01-001|||K1-01-1|")));
            tc.verifyEqual(tc.Observed(2).metrics(8:10),[18 540 120]);
        end

        function independentClocks(tc)
            a = tc.Observed(1);
            b = tc.Observed(2);
            tc.verifyEqual(a.metrics(1:3),[1800 1800 309]);
            tc.verifyEqual(b.metrics(1:3),[5400 5400 3842]);
            tc.verifyEqual(b.metrics(2)-b.metrics(3),1558);
        end

        function resourceKeys(tc)
            d = tc.Observed(1);
            tc.verifyEqual(numel(d.trace.tracks),4);
            tc.verifyEqual(sum(d.trace.report.busyS),587);
            tc.verifyEqual(sum([d.trace.report.rackArms.busyS]),9*36);
            tc.verifyFalse(any(contains(d.trace.jobs,["F1-4" "F2-4" "F3-4"])));
        end

        function untouchedDefaults(tc)
            a = rap.warehouseMap("islands");
            tc.verifyEqual(a.time.rackS,42);
            tc.verifyEqual(a.feeds,[1:6;7:12;13:18]);
            tc.verifyEqual(a.window,6);
            tc.verifySize(a.robots,[7 2]);
            tc.verifyEqual(numel(a.slots),440);
        end
    end
end

function actual = samples(rows)
for j = 1:numel(rows)
    actual(j) = rap.capacityTrial("synthetic",rows(j).spec.index);
end
end

function a = metrics(samples)
a = vertcat(samples.metrics);
end

function x = pilotRows(list)
for j = 1:numel(list)
    rows(j) = rap.capacityDesign("tuning",list(j).index);
end
x = dataRows(rows);
end

function x = dataRows(rows)
x = zeros(numel(rows),11);
for j = 1:numel(rows)
    x(j,:) = [reshape(rows(j).control,1,[]) rows(j).rackS];
end
end
