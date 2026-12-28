classdef repairTest < matlab.unittest.TestCase
    properties
        Data
        Results
        Input
    end
    methods (TestClassSetup)
        function setup(tc)
            root = fileparts(fileparts(mfilename('fullpath')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(root,'src')));
            w = jsondecode(fileread(fullfile(root,'tests','fixtures','repair_pilots.json')));
            tc.Data = w.examples;
            [tc.Results,tc.Input] = observed(w.examples);
        end
    end
    methods (Test)
        function exposure(tc)
            tc.verifyEqual(tc.Results(1).local.moves,1);
            tc.verifyEqual(tc.Results(1).local.seconds,10.678479541959057,'AbsTol',1e-7);
            tc.verifyEqual(tc.Results(2).restore.restoreFailed,1);
            tc.verifyEqual(tc.Results(2).restore.trace,tc.Results(2).local.trace);
            tc.verifyEqual(tc.Results(2).local.moves,3);
            tc.verifyEqual(tc.Results(3).local.manual,1);
            tc.verifyEqual(tc.Results(3).rebuild.moves,0);
        end

        function independent(tc)
            tc.verifyEqual(verifyRows(tc.Results,tc.Data),6);
        end

        function removal(tc)
            order = rap.pilotBoxes([300 200 150 5 1;300 200 150 5 1],1);
            decks = {[1 0 0 0 300 200 150 0;2 0 0 150 300 200 150 0]};
            raw = rap.removalSurvey(order,decks);
            tc.verifyEqual(raw(:,4:6),[1 0 0;0 1 1]);
            single = rap.pilotBoxes([300 200 150 5 1],1);
            tc.verifyEqual(rap.removalSurvey(single,{decks{1}(1,:)}),[1 1 1 0 1 1 0]);
            [q,n] = rap.repairRequests(order,decks,1);
            tc.verifyEqual(n,0);
            tc.verifyEqual([q.code],[1 3 4 6]);
            tc.verifyEqual(q(4).ids,[1 2]);
        end

        function damage(tc)
            d = tc.Results(2).rebuild;
            tc.verifyError(@() corrupt(tc.Input(2),d,1),'rap:RepairTiming');
            tc.verifyError(@() corrupt(tc.Input(2),d,2),'rap:RepairTrace');
            tc.verifyError(@() corrupt(tc.Input(2),d,3),'rap:RepairTrace');
            tc.verifyError(@() corrupt(tc.Input(2),d,4),'rap:RepairTrace');
            tc.verifyError(@() corrupt(tc.Input(2),d,5),'rap:RepairTrace');
        end
    end
end

function [r,L] = observed(source)
for j = 1:numel(source)
    [r(j),L(j)] = rap.repairExample(source(j).rows,source(j).ids);
end
end

function j = verifyRows(result,cases)
for j = 1:numel(cases)
    for name = ["rebuild" "restore" "local"]
        d = result(j).(name);
        e = cases(j).expected.(name);
        for key = ["moves" "seconds" "added" "manual" "minMarginMm" "restoreFailed" "trace"]
            assert(isequal(size(d.(key)),size(e.(key))) && all(abs(d.(key)-e.(key))<=1e-7,'all'), ...
                'test:Receipt','Example %d differs at %s.%s.',j,name,key);
        end
    end
end
end

function corrupt(L,d,kind)
a = d.trace;
switch kind
    case 1
        a(1,8) = a(1,8)+1;
    case 2
        a(1,2) = 1;
    case 3
        a(2,4) = a(2,4)+1;
    case 4
        a(3,4) = -1;
    case 5
        a(1,3) = 2;
end
rap.auditRepair(rap.recallStation(),L.boxes,1,a,d.segments,"rebuild",0);
end
