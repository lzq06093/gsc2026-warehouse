classdef recoveryTest < matlab.unittest.TestCase
    % Exercise S1 in disposable folders, without a solver or live Simulink.
    properties
        Store
        Config
        Start
    end

    methods (TestClassSetup)
        function addSource(tc)
            root = fileparts(fileparts(mfilename('fullpath')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(root,'src')));
        end
    end

    methods (TestMethodSetup)
        function newFolder(tc)
            fixture = tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture());
            tc.Config = rap.stageRegistry();
            tc.Store = rap.StageStore(fixture.Folder,tc.Config.codeVersion,version);
            tc.Start = datetime(2026,12,24,1,0,0,'TimeZone','Asia/Tokyo');
        end
    end

    methods (Test)
        function matchingPass(tc)
            saveSample(tc.Store,"integerSolver","passed");
            [saved,reuse] = tc.Store.read("integerSolver");
            tc.verifyTrue(reuse);
            tc.verifyEqual(saved.name,"integerSolver");
            tc.verifyFalse(isfile(tc.Store.Marker));
        end

        function ordinaryFailureRetries(tc)
            saveSample(tc.Store,"integerSolver","failed");
            [~,reuse] = tc.Store.read("integerSolver");
            tc.verifyFalse(reuse);
            r = rap.runStage(tc.Store.Root,@fakeSuccess);
            tc.verifyEqual(r.status,"COMPLETE");
            tc.verifyEqual(r.probes{3}.status,"passed");
        end

        function codeMismatch(tc)
            r = saveSample(tc.Store,"memory","passed");
            r.computeVersion = "v00";
            putRecord(tc.Store,"memory",r);
            [x,reuse] = tc.Store.read("memory");
            tc.verifyEmpty(x);
            tc.verifyFalse(reuse);
        end

        function releaseMismatch(tc)
            saveSample(tc.Store,"statistics","passed");
            other = rap.StageStore(tc.Store.Root,tc.Store.Code,"different release");
            [x,reuse] = other.read("statistics");
            tc.verifyEmpty(x);
            tc.verifyFalse(reuse);
        end

        function truncatedFile(tc)
            file = fullfile(tc.Store.Folder,'memory.mat');
            rap.StageStore.writeText(file,"invalid mat stream");
            [x,reuse] = tc.Store.read("memory");
            tc.verifyEmpty(x);
            tc.verifyFalse(reuse);
        end

        function missingFields(tc)
            r = saveSample(tc.Store,"memory","passed");
            putRecord(tc.Store,"memory",rmfield(r,'diagnostic'));
            [x,reuse] = tc.Store.read("memory");
            tc.verifyEmpty(x);
            tc.verifyFalse(reuse);
        end

        function unavailableRequired(tc)
            saveSample(tc.Store,"tests","unavailable");
            [x,reuse] = tc.Store.read("tests");
            tc.verifyEmpty(x);
            tc.verifyFalse(reuse);
        end

        function failurePrecedesPending(tc)
            results = {sample("statistics","failed"),[],sample("memory","unavailable")};
            [status,~,errors,notes] = rap.stageSummary(results);
            tc.verifyEqual(status,"ERROR");
            tc.verifyTrue(contains(errors,"statistics"));
            tc.verifyFalse(contains(errors,"memory"));
            tc.verifyTrue(contains(notes,"memory"));
        end

        function pendingContinues(tc)
            tc.verifyEqual(rap.stageSummary({[],sample("tests","passed")}),"CONTINUE");
        end

        function optionalItemsDoNotBlock(tc)
            records = {sample("memory","unavailable"),sample("tests","passed"), ...
                sample("simulink","unavailable")};
            tc.verifyEqual(rap.stageSummary(records),"COMPLETE");
        end

        function sessionBoundary(tc)
            tc.verifyTrue(rap.stageBudget(0,0));
            tc.verifyTrue(rap.stageBudget(0,1079));
            tc.verifyFalse(rap.stageBudget(0,1080));
        end

        function stageBoundary(tc)
            tc.verifyTrue(rap.stageBudget(3479,0));
            tc.verifyFalse(rap.stageBudget(3479,1));
            tc.verifyFalse(rap.stageBudget(3480,0));
            tc.verifyFalse(rap.stageBudget(3600,0));
        end

        function completedBeforeMarkerRemoval(tc)
            m = tc.Store.beginProbe("tests",tc.Start,0);
            r = tc.Store.finish(m,sample("tests","passed"));
            markerCopy(tc.Store,m);
            tc.Store.recover(tc.Start + seconds(5));
            [saved,reuse] = tc.Store.read("tests");
            tc.verifyTrue(reuse);
            tc.verifyEqual(saved.attemptId,r.attemptId);
            tc.verifyFalse(isfile(tc.Store.Marker));
            tc.verifyFalse(isfile(tc.Store.Log));
        end

        function interruptedSimulinkCompletes(tc)
            tc.Store.beginProbe("simulink",rap.StageStore.nowJST()-seconds(12),0);
            [r,archive] = rap.runStage(tc.Store.Root,@neverRunSimulink);
            tc.verifyEqual(r.status,"COMPLETE");
            tc.verifyEqual(r.attempted,numel(tc.Config.s1Jobs)-1);
            tc.verifyEqual(r.probes{end}.status,"unavailable");
            tc.verifyTrue(contains(r.probes{end}.diagnostic,"did not return"));
            tc.verifyGreaterThanOrEqual(r.priorSeconds,11);
            tc.verifyTrue(isfile(fullfile(tc.Store.Root,archive)));
            tc.verifyTrue(contains(fileread(tc.Store.Log),',,S1,'));
            tc.verifyTrue(contains(fileread(tc.Store.GlobalLog),'INTERRUPTED'));
            tc.verifyTrue(contains(fileread(fullfile(tc.Store.Folder,'notes.txt')),'simulink'));
            tc.verifyFalse(contains(fileread(fullfile(tc.Store.Folder,'errors.txt')),'simulink'));
        end

        function interruptedMemoryCapped(tc)
            tc.Store.beginProbe("memory",tc.Start,0);
            tc.Store.recover(tc.Start + seconds(1200));
            [saved,reuse] = tc.Store.read("memory");
            tc.verifyTrue(reuse);
            tc.verifyEqual(saved.status,"unavailable");
            tc.verifyEqual(tc.Store.previousSeconds(),900,'AbsTol',1e-8);
            tc.verifyEqual(fileread(tc.Store.Log),fileread(tc.Store.GlobalLog));
        end

        function interruptedRequiredRetriesOnce(tc)
            tc.Store.beginProbe("integerSolver",rap.StageStore.nowJST()-seconds(1),0);
            r = rap.runStage(tc.Store.Root,@fakeSuccess);
            tc.verifyEqual(r.status,"COMPLETE");
            tc.verifyEqual(r.probes{3}.interruptions,1);
            tc.verifyEqual(r.probes{3}.status,"passed");
        end

        function secondInterruptionStopsAndExports(tc)
            tc.Store.beginProbe("integerSolver",tc.Start,0);
            tc.Store.recover(tc.Start+seconds(5));
            [first,reuse] = tc.Store.read("integerSolver");
            tc.verifyFalse(reuse);
            tc.Store.beginProbe("integerSolver",tc.Start+seconds(6),first.interruptions);
            tc.Store.recover(tc.Start+seconds(16));
            [r,archive] = rap.runStage(tc.Store.Root,@mustNotRun);
            tc.verifyEqual(r.status,"ERROR");
            tc.verifyEqual(r.attempted,0);
            tc.verifyTrue(r.probes{3}.halted);
            tc.verifyEqual(r.probes{3}.status,"failed");
            tc.verifyEqual(r.priorSeconds,15,'AbsTol',1e-8);
            tc.verifyEqual(count(string(fileread(tc.Store.Log)),"INTERRUPTED"),2);
            tc.verifyEqual(count(string(fileread(tc.Store.GlobalLog)),"INTERRUPTED"),2);
            tc.verifyTrue(isfile(fullfile(tc.Store.Root,archive)));
            tc.verifyTrue(contains(fileread(fullfile(tc.Store.Folder,'errors.txt')), ...
                'Stopped due to interruption'));
            [locked,reuseAgain] = tc.Store.read("integerSolver");
            tc.verifyTrue(reuseAgain);
            tc.verifyTrue(locked.halted);
        end

        function replayDoesNotChargeTwice(tc)
            m = tc.Store.beginProbe("tests",tc.Start,0);
            m.charge = 17;
            markerCopy(tc.Store,m);
            tc.Store.logSession(tc.Start,[],1,0,1,"INTERRUPTED",17,tc.Store.Release);
            tc.Store.recover(tc.Start+seconds(30));
            tc.verifyEqual(tc.Store.previousSeconds(),17,'AbsTol',1e-8);
            tc.verifyEqual(count(string(fileread(tc.Store.GlobalLog)),"INTERRUPTED"),1);
        end

        function malformedLogKeepsEvidence(tc)
            saved = saveSample(tc.Store,"statistics","passed");
            tc.Store.logSession(tc.Start,tc.Start+seconds(3),1,0,1,"CONTINUE",3,tc.Store.Release);
            prior = fileread(tc.Store.Log);
            rap.StageStore.writeText(tc.Store.Log,[prior 'broken,row,5' newline]);
            [r,archive] = rap.runStage(tc.Store.Root,@fakeSuccess);
            tc.verifyEqual(r.status,"COMPLETE");
            tc.verifyEqual(r.probes{4}.attemptId,saved.attemptId);
            tc.verifyEqual(r.priorSeconds,3,'AbsTol',1e-8);
            tc.verifyTrue(contains(r.logWarnings,"row 3"));
            dest = fullfile(tc.Store.Root,'inspect');
            unzip(fullfile(tc.Store.Root,archive),dest);
            tc.verifyTrue(isfile(fullfile(dest,'statistics.mat')));
            tc.verifyTrue(contains(fileread(fullfile(dest,'notes.txt')),'row 3'));
        end

        function preservesErrorsOnBudgetStop(tc)
            saveSample(tc.Store,"tests","failed");
            tc.Store.logSession(tc.Start,tc.Start+seconds(3480),1,0,1,"ERROR",3480,tc.Store.Release);
            [r,archive] = rap.runStage(tc.Store.Root,@mustNotRun);
            tc.verifyEqual(r.status,"ERROR");
            tc.verifyEqual(r.attempted,0);
            tc.verifyTrue(isfile(fullfile(tc.Store.Root,archive)));
            e = fileread(fullfile(tc.Store.Folder,'errors.txt'));
            tc.verifyTrue(contains(e,'tests [failed]'));
            tc.verifyTrue(contains(e,'budget'));
        end

        function classifiedExceptions(tc)
            tc.verifyEqual(rap.stageFailure("simulink"),"unavailable");
            tc.verifyEqual(rap.stageFailure("integerSolver"),"failed");
            r = rap.runStage(tc.Store.Root,@failTwo);
            tc.verifyEqual(r.status,"ERROR");
            tc.verifyEqual(r.probes{3}.status,"failed");
            tc.verifyEqual(r.probes{end}.status,"unavailable");
        end

        function testReportRejectsIncomplete(tc)
            result = struct('Name','sample','Passed',true,'Failed',false,'Incomplete',false);
            good = rap.stageTestReport(result,1,'');
            none = rap.stageTestReport(result([]),0,'');
            short = rap.stageTestReport(result,2,'');
            result.Incomplete = true;
            partial = rap.stageTestReport(result,1,'');
            result.Incomplete = false;
            result.Failed = true;
            result.Passed = false;
            bad = rap.stageTestReport(result,1,'');
            tc.verifyTrue(good.allPassed);
            tc.verifyFalse(none.allPassed);
            tc.verifyFalse(short.allPassed);
            tc.verifyFalse(partial.allPassed);
            tc.verifyFalse(bad.allPassed);
        end

        function cleanupOnlyOwnedTemps(tc)
            tmp = rap.StageStore.temporary(tc.Store.Folder,'.mat');
            other = fullfile(tc.Store.Folder,'tp_sample.mat');
            unrelated = fullfile(tc.Store.Root,'rapS1tmp_keep.csv');
            rap.StageStore.writeText(tmp,"unfinished");
            rap.StageStore.writeText(other,"user content");
            rap.StageStore.writeText(unrelated,"also keep");
            tc.Store.beginProbe("memory",tc.Start,0);
            tc.Store.cleanup();
            tc.verifyFalse(isfile(tmp));
            tc.verifyTrue(isfile(other));
            tc.verifyTrue(isfile(unrelated));
            tc.verifyTrue(isfile(tc.Store.Marker));
        end

        function remainingMarkerIsArchived(tc)
            marker = struct('name',"unrecognized",'codeVersion',tc.Store.Code);
            markerCopy(tc.Store,marker);
            [report,archive] = rap.runStage(tc.Store.Root,@mustNotRun);
            tc.verifyEqual(report.status,"ERROR");
            tc.verifyEqual(report.attempted,0);
            dest = fullfile(tc.Store.Root,'inspect');
            unzip(fullfile(tc.Store.Root,archive),dest);
            tc.assertTrue(isfile(fullfile(dest,'active.mat')));
            saved = load(fullfile(dest,'active.mat'),'record');
            tc.verifyEqual(saved.record,marker);
            tc.verifyTrue(isfile(tc.Store.Marker));
        end

        function textWithFinalNewline(tc)
            file = fullfile(tc.Store.Folder,'terminated.txt');
            expected = "first" + newline + "second" + newline;
            rap.StageStore.writeText(file,expected);
            tc.verifyEqual(rap.readTextFile(file),expected);
        end

        function textWithoutFinalNewline(tc)
            file = fullfile(tc.Store.Folder,'unterminated.txt');
            expected = "first" + newline + "second";
            rap.StageStore.writeText(file,expected);
            tc.verifyEqual(rap.readTextFile(file),expected);
        end

        function emptyTextFile(tc)
            file = fullfile(tc.Store.Folder,'empty.txt');
            rap.StageStore.writeText(file,"");
            tc.verifyEqual(rap.readTextFile(file),"");
        end

        function missingTextFile(tc)
            file = fullfile(tc.Store.Folder,'absent.txt');
            tc.verifyError(@() rap.readTextFile(file),'rap:MemoryRead');
        end

        function meminfoFromRealFile(tc)
            file = fullfile(tc.Store.Folder,'meminfo');
            rap.StageStore.writeText(file,sprintf('MemTotal: 4096 kB\nMemAvailable: 1234 kB\nSwapTotal: 7 kB\n'));
            raw = rap.readTextFile(file);
            info = rap.parseMemory(raw,"","","","");
            tc.verifyTrue(info.hasHostFigures);
            tc.verifyEqual([info.memTotalBytes info.memAvailableBytes info.swapTotalBytes], ...
                [4194304 1263616 7168],'AbsTol',1e-8);
        end

        function memoryUnitsAndSources(tc)
            a = sprintf('MemTotal: 1024 kB\nMemAvailable: 300 kB\nSwapTotal: 0 kB\n');
            b = sprintf('VmRSS:%c11 kB\nVmHWM: 22 kB\n',9);
            s = rap.parseMemory(a,b,"4194304","56789","");
            tc.verifyTrue(s.hasHostFigures);
            tc.verifyEqual([s.memTotalBytes s.memAvailableBytes s.swapTotalBytes], ...
                [1048576 307200 0],'AbsTol',1e-8);
            tc.verifyEqual([s.vmRSSBytes s.vmHWMBytes],[11264 22528],'AbsTol',1e-8);
            tc.verifyTrue(s.sessionLimitKnown);
            tc.verifyEqual([s.sessionLimitBytes s.cgroupCurrentBytes],[4194304 56789],'AbsTol',1e-8);
            tc.verifyEqual(s.raw.meminfo,string(a));
        end

        function unknownAndUnlimited(tc)
            a = rap.parseMemory("","","","","");
            b = rap.parseMemory("MemTotal: 10 kB","","max","3","12345");
            c = rap.parseMemory("","","","","9223372036854771712");
            tc.verifyFalse(a.hasHostFigures);
            tc.verifyFalse(a.sessionLimitKnown);
            tc.verifyFalse(b.hasHostFigures);
            tc.verifyFalse(b.sessionLimitKnown);
            tc.verifyFalse(c.sessionLimitKnown);
        end

        function independentMemoryReads(tc)
            a = rap.readMemory(@legacyOnly);
            b = rap.readMemory(@denyAll);
            tc.verifyTrue(a.sessionLimitKnown);
            tc.verifyEqual(a.sessionLimitBytes,4096,'AbsTol',1e-8);
            tc.verifyFalse(a.hasHostFigures);
            tc.verifyTrue(isfield(a.readDiagnostics,'memoryMax'));
            tc.verifyFalse(b.hasHostFigures);
            tc.verifyFalse(b.sessionLimitKnown);
            tc.verifyNumElements(fieldnames(b.readDiagnostics),5);
        end

        function memoryRecordHasCommonFields(tc)
            info = rap.readMemory();
            names = {'units','scope','memTotalBytes','memAvailableBytes', ...
                'sessionLimitKnown','sessionLimitBytes','hasHostFigures'};
            tc.assertTrue(all(isfield(info,names)));
            tc.verifyClass(info.hasHostFigures,'logical');
            tc.verifySize(info.hasHostFigures,[1 1]);
        end

        function summaryNamesPlatform(tc)
            [summary,archive] = rap.runStage(tc.Store.Root,@fakeSuccess);
            saved = jsondecode(fileread(fullfile(tc.Store.Folder,'summary.json')));
            tc.verifyEqual(summary.platform,computer);
            tc.verifyEqual(summary.matlabVersion,version);
            tc.verifyEqual(saved.platform,computer);
            tc.verifyEqual(saved.matlabVersion,version);
            tc.verifyTrue(contains(archive,['_' computer '_']));
            tc.verifyTrue(isfile(fullfile(tc.Store.Root,archive)));
        end

        function codeOnlyChangeKeepsWorkAndTime(tc)
            first = saveSample(tc.Store,"memory","passed");
            tc.Store.logSession(tc.Start,tc.Start+seconds(7),1,0,1,"CONTINUE",7,tc.Store.Release);
            other = rap.StageStore(tc.Store.Root,"v99",version);
            [x,reuse] = other.read("memory");
            tc.verifyTrue(reuse);
            tc.verifyEqual(x.codeVersion,tc.Store.Code);
            tc.verifyEqual(x.computeVersion,tc.Store.ComputeVersion);
            tc.verifyEqual(x.attemptId,first.attemptId);
            tc.verifyEqual(other.previousSeconds(),7);
            tc.verifyTrue(contains(fileread(other.Log),'code_version,compute_version,'));
        end

        function computationChangeIsolatesWorkAndTime(tc)
            saveSample(tc.Store,"memory","passed");
            tc.Store.logSession(tc.Start,tc.Start+seconds(4),1,0,1,"CONTINUE",4,tc.Store.Release);
            stage = tc.Config.stages(1);
            stage.computeVersion = "changed";
            other = rap.StageStore(tc.Store.Root,tc.Store.Code,version,stage);
            [x,reuse] = other.read("memory");
            tc.verifyNotEqual(tc.Store.Folder,other.Folder);
            tc.verifyFalse(reuse);
            tc.verifyEmpty(x);
            tc.verifyEqual(other.previousSeconds(),0);
            tc.verifyEqual(tc.Store.previousSeconds(),4);
        end

        function priorCodeMarkerRecoversOnlyOnce(tc)
            tc.Store.beginProbe("memory",tc.Start,0);
            other = rap.StageStore(tc.Store.Root,"v99",version);
            other.recover(tc.Start+seconds(6));
            other.recover(tc.Start+seconds(11));
            [x,reuse] = other.read("memory");
            tc.verifyTrue(reuse);
            tc.verifyEqual(x.status,"unavailable");
            tc.verifyEqual(x.codeVersion,tc.Store.Code);
            tc.verifyEqual(other.previousSeconds(),6);
        end

        function solverRejectsRelaxedPoint(tc)
            tc.verifyError(@() rap.solverResult(0.5,1,1),'rap:SolverProbe');
            tc.verifyError(@() rap.solverResult(1,0.5,1),'rap:SolverProbe');
            tc.verifyError(@() rap.solverResult(1,1,0),'rap:SolverProbe');
            tc.verifyError(@() rap.solverResult(NaN,1,1),'rap:SolverProbe');
            good = rap.solverResult(1,1,1);
            tc.verifyEqual(good.x,1);
        end

        function solverProbeChecksReturnedSolution(tc)
            bad = rap.probeS1("integerSolver",tc.Store.Folder,@() deal(0.5,0.5,1));
            good = rap.probeS1("integerSolver",tc.Store.Folder,@() deal(1,1,1));
            tc.verifyEqual(bad.status,"failed");
            tc.verifyTrue(contains(bad.diagnostic,"integer optimum"));
            tc.verifyEqual(good.status,"passed");
        end

        function failedReportCannotPassProbe(tc)
            result = struct('Name','fixture','Passed',true,'Failed',true,'Incomplete',false);
            report = rap.stageTestReport(result,1,'diagnostic');
            r = rap.probeS1("tests",tc.Store.Folder,[],@() report);
            tc.verifyFalse(report.allPassed);
            tc.verifyEqual(r.status,"failed");
            tc.verifyTrue(contains(r.diagnostic,"diagnostic"));
        end

        function exceptionPolicyUsesSelectedStage(tc)
            stage = tc.Config.stages(1);
            stage.name = "Fixture";
            stage.jobs = ["memory" "integerSolver"];
            stage.optionalProbes = "integerSolver";
            r = rap.runStage(tc.Store.Root,@mustNotRun,stage);
            tc.verifyEqual(r.probes{1}.status,"failed");
            tc.verifyEqual(r.probes{2}.status,"unavailable");
            tc.verifyEqual(r.status,"ERROR");
            tc.verifyEqual(rap.stageFailure("statistics",tc.Config.stages(1)),"failed");
        end

        function elapsedLimitStopsAndReportsContinue(tc)
            stage = tc.Config.stages(1);
            timer = sequenceClock();
            output = evalc('r = rap.runStage(tc.Store.Root,@fakeSuccess,stage,"automatic",true,timer);');
            saved = jsondecode(fileread(fullfile(tc.Store.Folder,'summary.json')));
            tc.verifyEqual(r.attempted,1);
            tc.verifyEqual(r.remaining,numel(stage.jobs)-1);
            tc.verifyEqual(r.status,"CONTINUE");
            tc.verifyEqual(saved.status,'CONTINUE');
            tc.verifyTrue(contains(output,"S1 CONTINUE"));
            tc.verifyFalse(contains(output,"S1 COMPLETE"));
            tc.verifyFalse(isfile(tc.Store.Marker));
            tc.verifyFalse(tc.Store.isComplete());
        end

        function automaticCannotSkipFailure(tc)
            c = fixtureStages(tc.Config);
            c.stages(1).probe = @mustNotRun;
            first = rap.dispatchStage(tc.Store.Root,"",c);
            retry = rap.dispatchStage(tc.Store.Root,"",c);
            tc.verifyEqual(first.status,"ERROR");
            tc.verifyEqual(retry.stage,"First");
            tc.verifyEqual(retry.selectionMode,"automatic");
            tc.verifyFalse(isfolder(fullfile(tc.Store.Root,'out','Later')));
        end

        function automaticAdvancesOnlyOneAtATime(tc)
            c = fixtureStages(tc.Config);
            [first,archive] = rap.dispatchStage(tc.Store.Root,"",c);
            tc.verifyEqual(first.stage,"First");
            tc.verifyTrue(contains(archive,'_First_'));
            tc.verifyFalse(isfolder(fullfile(tc.Store.Root,'out','Later')));
            c.codeVersion = "v99";
            second = rap.dispatchStage(tc.Store.Root,"",c);
            tc.verifyEqual(second.stage,"Later");
            tc.verifyTrue(second.previousStagesComplete);
            tc.verifyEqual(second.selectionMode,"automatic");
            tc.verifyEmpty(rap.dispatchStage(tc.Store.Root,"",c));
            tc.verifyTrue(contains(fileread(tc.Store.GlobalLog),',Later,'));
        end

        function explicitRunRecordsUnfinishedPredecessor(tc)
            c = fixtureStages(tc.Config);
            [r,archive] = rap.dispatchStage(tc.Store.Root,"Later",c);
            store = rap.StageStore(tc.Store.Root,c.codeVersion,version,c.stages(2));
            saved = jsondecode(fileread(fullfile(store.Folder,'summary.json')));
            tc.verifyEqual(r.stage,"Later");
            tc.verifyEqual(r.status,"COMPLETE");
            tc.verifyEqual(saved.selectionMode,'explicit');
            tc.verifyFalse(saved.previousStagesComplete);
            tc.verifyTrue(isfile(fullfile(tc.Store.Root,archive)));
            first = rap.dispatchStage(tc.Store.Root,"",c);
            tc.verifyEqual(first.stage,"First");
        end

        function missingCheckpointPreventsAdvance(tc)
            c = fixtureStages(tc.Config);
            rap.dispatchStage(tc.Store.Root,"",c);
            store = rap.StageStore(tc.Store.Root,c.codeVersion,version,c.stages(1));
            delete(fullfile(store.Folder,'job.mat'));
            next = rap.dispatchStage(tc.Store.Root,"",c);
            tc.verifyEqual(next.stage,"First");
            tc.verifyEqual(next.attempted,1);
            tc.verifyError(@() rap.dispatchStage(tc.Store.Root,"Unknown",c),'rap:UnknownStage');
        end

        function platformMismatch(tc)
            original = saveSample(tc.Store,"memory","passed");
            other = rap.StageStore(tc.Store.Root,tc.Store.Code,version, ...
                tc.Config.stages(1),"other platform");
            [x,reuse] = other.read("memory");
            [saved,originalReuse] = tc.Store.read("memory");
            tc.verifyEmpty(x);
            tc.verifyFalse(reuse);
            tc.verifyTrue(originalReuse);
            tc.verifyEqual(saved.attemptId,original.attemptId);
        end

        function frameworkOnlyChangeKeepsWork(tc)
            original = saveSample(tc.Store,"memory","passed");
            other = rap.StageStore(tc.Store.Root,tc.Store.Code,version, ...
                tc.Config.stages(1),computer,"other framework");
            [x,reuse] = other.read("memory");
            tc.verifyTrue(reuse);
            tc.verifyEqual(x.frameworkVersion,original.frameworkVersion);
            tc.verifyEqual(x.attemptId,original.attemptId);
            tc.verifyNotEqual(x.frameworkVersion,other.FrameworkVersion);
        end

        function summaryPlatformPreventsAdvance(tc)
            c = fixtureStages(tc.Config);
            rap.dispatchStage(tc.Store.Root,"",c);
            store = rap.StageStore(tc.Store.Root,c.codeVersion,version,c.stages(1));
            file = fullfile(store.Folder,'summary.json');
            saved = jsondecode(fileread(file));
            rap.StageStore.writeText(file,jsonencode(saved));
            tc.verifyTrue(store.isComplete());
            saved.platform = 'other platform';
            rap.StageStore.writeText(file,jsonencode(saved));
            tc.verifyFalse(store.isComplete());
            next = rap.dispatchStage(tc.Store.Root,"",c);
            tc.verifyEqual(next.stage,"First");
            tc.verifyEqual(next.attempted,0);
            tc.verifyEqual(next.reused,1);
        end

        function platformMarkerChargesWithoutReuse(tc)
            other = rap.StageStore(tc.Store.Root,tc.Store.Code,version, ...
                tc.Config.stages(1),"other platform");
            other.beginProbe("memory",tc.Start,0);
            tc.Store.recover(tc.Start+seconds(9));
            [x,reuse] = tc.Store.read("memory");
            tc.verifyEqual(tc.Store.previousSeconds(),9);
            tc.verifyFalse(isfile(tc.Store.Marker));
            tc.verifyEmpty(x);
            tc.verifyFalse(reuse);
        end
    end
end

function clock = sequenceClock()
% The first check fits. The next reaches the reserve boundary.
ticks = 0;
clock = @readClock;
    function t = readClock()
        t = min(ticks,1)*1080;
        ticks = ticks+1;
    end
end

function c = fixtureStages(c)
stage = c.stages(1);
stage.name = "First";
stage.jobs = "job";
stage.optionalProbes = strings(1,0);
stage.probe = @fakeSuccess;
c.stages = [stage stage];
c.stages(2).name = "Later";
end

function r = sample(name,status)
r = struct('name',name,'status',status,'diagnostic',"",'seconds',0.1,'details',struct());
if status ~= "passed"
    r.diagnostic = "Fixture diagnostic.";
end
end

function r = saveSample(store,name,status)
m = store.beginProbe(name,rap.StageStore.nowJST(),0);
r = store.finish(m,sample(name,status));
end

function putRecord(store,name,record)
save(fullfile(store.Folder,char(name+".mat")),'record','-v7');
end

function markerCopy(store,record)
save(store.Marker,'record','-v7');
end

function r = fakeSuccess(name,folder)
if name == "image"
    imwrite(uint8([0 255; 255 0]),fullfile(folder,'probe.png'));
end
r = sample(name,"passed");
end

function r = neverRunSimulink(name,folder)
if name == "simulink"
    error('rap:UnexpectedRetry','Optional check should not be retried.');
end
r = fakeSuccess(name,folder);
end

function r = failTwo(name,folder)
if name == "integerSolver" || name == "simulink"
    error('rap:FixtureFailure','Injected probe error.');
end
r = fakeSuccess(name,folder);
end

function r = mustNotRun(~,~)
error('rap:UnexpectedRetry','No task should start.');
end

function t = legacyOnly(file)
if file == "/sys/fs/cgroup/memory/memory.limit_in_bytes"
    t = "4096";
else
    t = denyAll(file);
end
end

function t = denyAll(file)
error('rap:FixtureDenied','Cannot read %s.',file);
end
