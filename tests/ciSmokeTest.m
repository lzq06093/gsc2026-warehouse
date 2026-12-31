classdef ciSmokeTest < matlab.unittest.TestCase
    % Real scheduler and storage, scripted probe costs and controlled time.
    properties
        CaseRoot
        Clock
    end
    methods (TestMethodSetup)
        function setupClock(tc)
            repo = fileparts(fileparts(mfilename('fullpath')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(repo,'src')));
            d = tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture);
            tc.CaseRoot = d.Folder;
            tc.Clock = jsondecode(fileread(fullfile(repo,'tests','fixtures','ci_smoke.json')));
        end
    end
    methods (Test)
        function localIntact(tc)
            s = rap.stageS1();
            tc.verifyEqual([s.sessionSeconds s.reserveSeconds s.stageSeconds],[1200 120 3600]);
            hosted = rap.ciSmokeStage();
            tc.verifyEqual(hosted.jobs,s.jobs);
            tc.verifyEqual(hosted.probe,s.probe);
            tc.verifyEqual([hosted.sessionSeconds hosted.reserveSeconds hosted.stageSeconds],[7200 120 7200]);
        end
        function ordinaryTime(tc)
            z = runClock(tc.CaseRoot,tc.Clock.seconds,"",0);
            tc.verifyEqual(z.secondsBeforeExport,tc.Clock.expected(1));
            tc.verifyEqual(z.status,"COMPLETE");
            tc.verifyEqual([z.attempted z.reused z.remaining],[7 0 0]);
        end
        function doubleTime(tc)
            z = runClock(tc.CaseRoot,2*tc.Clock.seconds,"",0);
            tc.verifyEqual(z.secondsBeforeExport,tc.Clock.expected(2));
            tc.verifyEqual(z.probes{7}.name,"simulink");
            tc.verifyEqual(z.probes{7}.status,"passed");
        end
        function sixTimes(tc)
            z = runClock(tc.CaseRoot,6*tc.Clock.seconds,"",0);
            tc.verifyEqual(z.secondsBeforeExport,tc.Clock.expected(3));
            tc.verifyEqual(z.probes{6}.seconds,4602);
            tc.verifyEqual(z.probes{7}.name,"simulink");
            tc.verifyEqual([z.attempted z.reused z.remaining],[7 0 0]);
            tc.verifyEqual(numel(dir(fullfile(tc.CaseRoot,'results*_S1_*.zip'))),1);
        end
        function lastSafeStart(tc)
            z = runClock(tc.CaseRoot,[1 1 1 1 1 7074 120],"",0);
            tc.verifyEqual(z.secondsBeforeExport,7199);
            tc.verifyEqual(z.probes{7}.status,"passed");
        end
        function tooLateToStart(tc)
            tc.verifyError(@()runClock(tc.CaseRoot,[1 1 1 1 1 7075 1],"",0),'rap:CiSmokeBudget');
        end
        function lastProbeOverrun(tc)
            tc.verifyError(@()runClock(tc.CaseRoot,[1 1 1 1 1 7074 122],"",0),'rap:CiSmokeBudget');
        end
        function exportAtDeadline(tc)
            tc.verifyError(@()runClock(tc.CaseRoot,[1 1 1 1 1 7074 120],"",1),'rap:CiSmokeBudget');
        end
        function testsFailed(tc)
            tc.verifyError(@()runClock(tc.CaseRoot,tc.Clock.seconds,"tests",0),'rap:CiSmokeIncomplete');
        end
        function simulinkMissing(tc)
            tc.verifyError(@()runClock(tc.CaseRoot,tc.Clock.seconds,"simulink",0),'rap:CiSmokeIncomplete');
        end
        function memoryMissing(tc)
            tc.verifyError(@()runClock(tc.CaseRoot,tc.Clock.seconds,"memory",0),'rap:CiSmokeIncomplete');
        end
        function reuseRejected(tc)
            runClock(tc.CaseRoot,tc.Clock.seconds,"",0);
            tc.verifyError(@()runClock(tc.CaseRoot,tc.Clock.seconds,"",0),'rap:CiSmokeIncomplete');
        end
    end
end

function z = runClock(root,seconds,bad,exportDelay)
total = 0;
n = 0;
calls = 0;
[~,z] = evalc('rap.ciSmoke(root,@probe,@elapsed)');
    function t = elapsed()
        calls = calls+1;
        t = total+exportDelay*double(calls>8);
    end
    function row = probe(name,folder)
        n = n+1;
        total = total+seconds(n);
        if name=="image"
            imwrite(uint8([255 0;0 255]),fullfile(folder,'probe.png'));
        end
        row = struct('name',name,'status',"passed",'diagnostic',"",'details',struct(),'seconds',seconds(n));
        if name==bad
            row.status = rap.stageFailure(name,rap.stageS1());
            row.diagnostic = "Injected";
        end
    end
end
