classdef finalLockTest < matlab.unittest.TestCase
    % Tests never create a permission file or open the held-out source.
    methods (TestClassSetup)
        function useSource(tc)
            root = fileparts(fileparts(mfilename('fullpath')));
            assert(~isfile(fullfile(root,'config','final_run.json')),'test:FinalLocked','Run tests in a pilot copy.');
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(root,'src')));
        end
    end
    methods (Test)
        function absent(tc)
            tc.verifyError(@() rap.finalOrders(500,"E1"),'rap:FinalLocked');
            tc.verifyError(@() rap.finalOrders(500,"E2"),'rap:FinalLocked');
            tc.verifyError(@() rap.finalOrders(500,"E4"),'rap:FinalLocked');
            tc.verifyError(@() rap.finalOrders(500),'rap:FinalLocked');
        end

        function mismatch(tc)
            [p,h] = example();
            tc.verifyError(@() rap.assertFinalPermit(p,500,"E2",h,"2027-02-03"),'rap:FinalLocked');
            tc.verifyError(@() rap.assertFinalPermit(p,500,"E1",replace(h,"a","b"),"2027-02-03"),'rap:FinalLocked');
            tc.verifyError(@() rap.assertFinalPermit(p,499,"E1",h,"2027-02-03"),'rap:FinalLocked');
            tc.verifyError(@() rap.assertFinalPermit(p,500,"E1",h,"2027-02-01"),'rap:FinalLocked');
            tc.verifyError(@() rap.assertFinalPermit(p,500,"E1",h,"2027-03-01"),'rap:FinalLocked');
            tc.verifyError(@() rap.assertFinalPermit([],500,"E1",h,"2027-02-03"),'rap:FinalLocked');
            rap.assertFinalPermit(p,500,"E1",h,"2027-02-03");
        end

        function lockedStage(tc)
            tc.verifyError(@() rap.stageS11("final"),'rap:FinalLocked');
            tc.verifyError(@() rap.stageS12("gate"),'rap:FinalLocked');
            tc.verifyError(@() rap.stageS13("final"),'rap:FinalLocked');
            tc.verifyNotEmpty(rap.stageS13("tuning"));
            tc.verifyError(@() rap.pilotOrder("o051"),'rap:FinalLocked');
        end
    end
end

function [p,h] = example()
h = string(repmat('a',1,40));
p = struct('approvedJst','2027-02-02','commit',char(h),'experiment','E1','orderCount',500);
end
