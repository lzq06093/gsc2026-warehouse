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
            tc.Config = rap.config();
            tc.Store = rap.S1Store(fixture.Folder,tc.Config.codeVersion,version);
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
            r = rap.runS1(tc.Store.Root,@fakeSuccess);
            tc.verifyEqual(r.status,"COMPLETE");
            tc.verifyEqual(r.probes{3}.status,"passed");
        end

        function codeMismatch(tc)
            r = saveSample(tc.Store,"memory","passed");
            r.codeVersion = "v00";
            putRecord(tc.Store,"memory",r);
            [x,reuse] = tc.Store.read("memory");
            tc.verifyEmpty(x);
            tc.verifyFalse(reuse);
        end

        function releaseMismatch(tc)
            saveSample(tc.Store,"statistics","passed");
            other = rap.S1Store(tc.Store.Root,tc.Store.Code,"different release");
            [x,reuse] = other.read("statistics");
            tc.verifyEmpty(x);
            tc.verifyFalse(reuse);
        end

        function truncatedFile(tc)
            file = fullfile(tc.Store.Folder,'memory.mat');
            rap.S1Store.writeText(file,"invalid mat stream");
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
            [status,~,errors,notes] = rap.s1Summary(results);
            tc.verifyEqual(status,"ERROR");
            tc.verifyTrue(contains(errors,"statistics"));
            tc.verifyFalse(contains(errors,"memory"));
            tc.verifyTrue(contains(notes,"memory"));
        end

        function pendingContinues(tc)
            tc.verifyEqual(rap.s1Summary({[],sample("tests","passed")}),"CONTINUE");
        end

        function optionalItemsDoNotBlock(tc)
            records = {sample("memory","unavailable"),sample("tests","passed"), ...
                sample("simulink","unavailable")};
            tc.verifyEqual(rap.s1Summary(records),"COMPLETE");
        end

        function sessionBoundary(tc)
            tc.verifyTrue(rap.s1Budget(0,0));
            tc.verifyTrue(rap.s1Budget(0,479));
            tc.verifyFalse(rap.s1Budget(0,480));
        end

        function stageBoundary(tc)
            tc.verifyTrue(rap.s1Budget(1679,0));
            tc.verifyFalse(rap.s1Budget(1679,1));
            tc.verifyFalse(rap.s1Budget(1680,0));
            tc.verifyFalse(rap.s1Budget(1800,0));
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
            tc.Store.beginProbe("simulink",rap.S1Store.nowJST()-seconds(12),0);
            [r,archive] = rap.runS1(tc.Store.Root,@neverRunSimulink);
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
            tc.Store.beginProbe("integerSolver",rap.S1Store.nowJST()-seconds(1),0);
            r = rap.runS1(tc.Store.Root,@fakeSuccess);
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
            [r,archive] = rap.runS1(tc.Store.Root,@mustNotRun);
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
            rap.S1Store.writeText(tc.Store.Log,[prior 'broken,row,5' newline]);
            [r,archive] = rap.runS1(tc.Store.Root,@fakeSuccess);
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
            tc.Store.logSession(tc.Start,tc.Start+seconds(1680),1,0,1,"ERROR",1680,tc.Store.Release);
            [r,archive] = rap.runS1(tc.Store.Root,@mustNotRun);
            tc.verifyEqual(r.status,"ERROR");
            tc.verifyEqual(r.attempted,0);
            tc.verifyTrue(isfile(fullfile(tc.Store.Root,archive)));
            e = fileread(fullfile(tc.Store.Folder,'errors.txt'));
            tc.verifyTrue(contains(e,'tests [failed]'));
            tc.verifyTrue(contains(e,'budget'));
        end

        function classifiedExceptions(tc)
            tc.verifyEqual(rap.s1Failure("simulink"),"unavailable");
            tc.verifyEqual(rap.s1Failure("integerSolver"),"failed");
            r = rap.runS1(tc.Store.Root,@failTwo);
            tc.verifyEqual(r.status,"ERROR");
            tc.verifyEqual(r.probes{3}.status,"failed");
            tc.verifyEqual(r.probes{end}.status,"unavailable");
        end

        function testReportRejectsIncomplete(tc)
            result = struct('Name','sample','Passed',true,'Failed',false,'Incomplete',false);
            good = rap.s1TestReport(result,1,'');
            none = rap.s1TestReport(result([]),0,'');
            short = rap.s1TestReport(result,2,'');
            result.Incomplete = true;
            partial = rap.s1TestReport(result,1,'');
            result.Incomplete = false;
            result.Failed = true;
            result.Passed = false;
            bad = rap.s1TestReport(result,1,'');
            tc.verifyTrue(good.allPassed);
            tc.verifyFalse(none.allPassed);
            tc.verifyFalse(short.allPassed);
            tc.verifyFalse(partial.allPassed);
            tc.verifyFalse(bad.allPassed);
        end

        function cleanupOnlyOwnedTemps(tc)
            tmp = rap.S1Store.temporary(tc.Store.Folder,'.mat');
            other = fullfile(tc.Store.Folder,'tp_sample.mat');
            unrelated = fullfile(tc.Store.Root,'rapS1tmp_keep.csv');
            rap.S1Store.writeText(tmp,"unfinished");
            rap.S1Store.writeText(other,"user content");
            rap.S1Store.writeText(unrelated,"also keep");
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
            [report,archive] = rap.runS1(tc.Store.Root,@mustNotRun);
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
            rap.S1Store.writeText(file,expected);
            tc.verifyEqual(rap.readTextFile(file),expected);
        end

        function textWithoutFinalNewline(tc)
            file = fullfile(tc.Store.Folder,'unterminated.txt');
            expected = "first" + newline + "second";
            rap.S1Store.writeText(file,expected);
            tc.verifyEqual(rap.readTextFile(file),expected);
        end

        function emptyTextFile(tc)
            file = fullfile(tc.Store.Folder,'empty.txt');
            rap.S1Store.writeText(file,"");
            tc.verifyEqual(rap.readTextFile(file),"");
        end

        function missingTextFile(tc)
            file = fullfile(tc.Store.Folder,'absent.txt');
            tc.verifyError(@() rap.readTextFile(file),'rap:MemoryRead');
        end

        function meminfoFromRealFile(tc)
            file = fullfile(tc.Store.Folder,'meminfo');
            rap.S1Store.writeText(file,sprintf('MemTotal: 4096 kB\nMemAvailable: 1234 kB\nSwapTotal: 7 kB\n'));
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
            [summary,archive] = rap.runS1(tc.Store.Root,@fakeSuccess);
            saved = jsondecode(fileread(fullfile(tc.Store.Folder,'summary.json')));
            tc.verifyEqual(summary.platform,computer);
            tc.verifyEqual(summary.matlabVersion,version);
            tc.verifyEqual(saved.platform,computer);
            tc.verifyEqual(saved.matlabVersion,version);
            tc.verifyTrue(contains(archive,['_' computer '_']));
            tc.verifyTrue(isfile(fullfile(tc.Store.Root,archive)));
        end
    end
end

function r = sample(name,status)
r = struct('name',name,'status',status,'diagnostic',"",'seconds',0.1,'details',struct());
if status ~= "passed"
    r.diagnostic = "Fixture diagnostic.";
end
end

function r = saveSample(store,name,status)
m = store.beginProbe(name,rap.S1Store.nowJST(),0);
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
