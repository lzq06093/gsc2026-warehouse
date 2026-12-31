classdef fairBaselineTest < matlab.unittest.TestCase
    % Isolated E4 controls and two-condition E3 precision checks.
    properties
        Results
        Inputs
        Examples
    end
    methods (TestClassSetup)
        function prepare(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            raw = jsondecode(fileread(fullfile(here,'fixtures','ample_storage.json'),Encoding="UTF-8"));
            tc.Examples = raw.examples;
            [tc.Results,tc.Inputs] = observeAll(raw.examples);
        end
    end
    methods (Test)
        function upperTwo(tc)
            a = tc.Results(1).rebuildAmple;
            tc.verifyEqual(a.moves,5);
            tc.verifyEqual(a.manual,0);
            tc.verifyEqual(a.trace(1:5,1:2),[1 3;1 2;4 1;5 2;5 3]);
            tc.verifyEqual(a.trace(1,4:7),a.trace(2,4:7));
            tc.verifyEqual(a.seconds,64.07849838691175,'AbsTol',1e-7);
            tc.verifyEqual(a.minMarginMm,100);
            tc.verifyEqual(a.added,0);
        end

        function singleton(tc)
            a = tc.Results(3).rebuildAmple;
            tc.verifyEqual(a.moves,1);
            tc.verifyEqual(a.seconds,10.678479541959057,'AbsTol',1e-7);
            tc.verifyEqual(a.trace,tc.Results(3).rebuild.trace);
            tc.verifyEqual(tc.Results(2).rebuildAmple.moves,3);
        end

        function simultaneous(tc)
            a = tc.Results(5).rebuildAmple;
            tc.verifyEqual(a.moves,2);
            tc.verifyEqual(a.trace(1:2,1:2),[4 2;4 1]);
            b = tc.Results(6).rebuildAmple;
            tc.verifyEqual(b.moves,8);
            tc.verifyEqual(b.trace(1:5,2),(5:-1:1).');
            tc.verifyFalse(any(ismember(b.trace(:,1),[2 3])));
            tc.verifyEqual(numel(unique(b.trace(b.trace(:,1)==1,4))),1);
        end

        function heavyLimit(tc)
            a = tc.Results(4).rebuildAmple;
            tc.verifyEqual([a.manual a.moves a.seconds],[1 0 0]);
            tc.verifyEqual(a.trace(1),9);
            tc.verifyEqual(tc.Results(8).rebuildAmple.manual,1);
        end

        function optIn(tc)
            x = tc.Examples(1);
            a = rap.repairExample(x.rows,x.ids);
            tc.verifyFalse(isfield(a,'rebuildAmple'));
            tc.verifyEqual(a,rmfield(tc.Results(1),'rebuildAmple'));
            tc.verifyEqual(a,rap.repairExample(x.rows,x.ids,false));
            tc.verifyError(@() rap.repairPlans(tc.Inputs(1),1),'rap:RepairInput');
            tc.verifyError(@() rap.repairPlans(tc.Inputs(1),[true false]),'rap:RepairInput');
        end

        function independent(tc)
            tc.verifyEqual(matchesAll(tc.Results,tc.Examples),32);
            tc.verifyEqual(numel(tc.Results),8);
        end

        function alteredHistories(tc)
            tc.verifyEqual(rejectChanges(tc.Inputs(1),tc.Results(1).rebuildAmple),8);
            tc.verifyError(@() inspectTrace(tc.Inputs(1),tc.Results(1).rebuildAmple,"rebuild"), ...
                'rap:RepairTrace');
        end

        function primaryDesigns(tc)
            plan = rap.analysisPlan();
            a = plan.primary.E3;
            b = plan.primary.E3Feed3;
            tc.verifyEqual([a.design b.design a.feedLimit b.feedLimit],[5 10 6 3]);
            tc.verifyEqual([a.maxS b.maxS a.robots b.robots],[4 4 7 7]);
            tc.verifyEqual([a.confidence b.confidence],[.975 .975]);
            tc.verifyEqual([string(a.mode) string(b.mode)],["through" "through"]);
            tc.verifyEqual([string(a.second) string(b.second)],["fixed" "fixed"]);
            tc.verifyEqual(1-(1-a.confidence)-(1-b.confidence),.95,'AbsTol',1e-14);
            tc.verifyEqual(string(plan.amendment.timing),"after-pilot-before-final");
            tc.verifyEqual(plan.amendment.pilotWarehouses,10);
        end

        function population(tc)
            plan = rap.analysisPlan();
            a = plan.reference.E4Ample;
            tc.verifyEqual(string(plan.primary.E4.second),"rebuildFree");
            b = plan.reference.E4TwoTables;
            tc.verifyEqual([string(a.second) string(b.second)],["rebuildAmple" "rebuild"]);
            tc.verifyEqual(rmfield(a,'second'),rmfield(b,'second'));
            tc.verifyEqual([a.requested b.requested],[1 1]);
            tc.verifyEqual(string(a.tier),"lower");
            tc.verifyEqual([string(plan.secondary.E3Oneway.second) ...
                string(plan.secondary.E3Feed3Oneway.second)],["oneway" "oneway"]);
        end

        function confidence(tc)
            a = [7 1 8 23 4 10 19 0];
            b = [2 4 7 10 11 12 13 15];
            x = rap.pairedSummary(a,b,20276202,.975);
            y = rap.pairedSummary(a,b,20276202);
            tc.verifyEqual([x.mean x.n x.draws],[-.25 8 10000]);
            tc.verifyEqual(x.percentile,[-6.75 5.875],'AbsTol',1e-9);
            tc.verifyEqual(x.bca,[-6.875 5.75],'AbsTol',1e-9);
            tc.verifyEqual(x.studentized,[-9.215328344575214 7.79957902649603],'AbsTol',1e-9);
            tc.verifyEqual(y.percentile,[-5.875 5.25],'AbsTol',1e-9);
            tc.verifyEqual(y,rap.pairedSummary(a,b,20276202,.95));
            tc.verifyEqual([x.better x.worse x.tied],[4 4 0]);
        end

        function invalidLevel(tc)
            tc.verifyError(@() rap.pairedSummary([2 3],[4 5],73,.99),'rap:PairInput');
            tc.verifyError(@() rap.pairedSummary([2 3],[4 5],73,NaN),'rap:PairInput');
            tc.verifyError(@() rap.pairedSummary([2 3],[4 5],73,[.95 .975]),'rap:PairInput');
            tc.verifyError(@() rap.pairedSummary([2 3],[4 5],73,"0.975"),'rap:PairInput');
        end

        function tuningScope(tc)
            s = rap.stageS13();
            tc.verifyEqual(numel(s.jobs),50);
            tc.verifyEqual(s.jobs([1 end]),["o001" "o050"]);
            tc.verifyError(@() rap.stageS13("formal"),'rap:FinalLocked');
            cfg = rap.analysisPlan();
            tc.verifyEqual(string(cfg.interval),"bca");
            tc.verifyError(@() rap.analysisPlan("formal"),'rap:FinalLocked');
        end
    end
end

function [r,L] = observeAll(examples)
for i = 1:numel(examples)
    [r(i),L(i)] = rap.repairExample(examples(i).rows,examples(i).ids(:).',true);
end
end

function n = matchesAll(results,bank)
n = 0;
for k = 1:numel(bank)
    for key = ["rebuild" "restore" "local" "rebuildAmple"]
        a = results(k).(key);
        b = bank(k).expected.(key);
        for field = ["moves" "seconds" "added" "manual" "minMarginMm" "restoreFailed" "trace"]
            x = a.(field);
            y = b.(field);
            assert(isequal(size(x),size(y)) && all(abs(x-y)<=1e-7,'all'),'test:Ample','Trace mismatch.');
        end
        n = n+1;
    end
end
end

function inspectTrace(L,a,role)
rap.auditRepair(rap.recallStation(),L.boxes,1,a.trace,a.segments,role,0);
end

function n = rejectChanges(L,ref)
wanted = ["Access move" "Ample unload order" "Duration mismatch" "Unexpected extraction" ...
    "Outside buffer" "Unstable transfer" "Missing acquisition" "Incomplete disposition"];
for n = 1:numel(wanted)
    a = ref;
    switch n
        case 1
            a.trace(1,1) = 3;
        case 2
            a.trace(1,2) = 2;
        case 3
            a.trace(1,8) = a.trace(1,8)+1;
        case 4
            a.trace(3,4) = a.trace(3,4)+5;
        case 5
            a.trace(1,4:6) = [0 0 0];
        case 6
            a.trace(4,6) = 10;
        case 7
            a.segments(a.segments(:,1)==1 & a.segments(:,4)==1,4) = 0;
        case 8
            a.trace(end,:) = [];
    end
    try
        inspectTrace(L,a,"rebuildAmple");
        error('test:Ample','Corruption %d escaped.',n);
    catch ex
        assert(any(strcmp(ex.identifier,{'rap:RepairTrace','rap:RepairTiming'})) && ...
            contains(ex.message,wanted(n)),'test:Ample','Corruption %d raised %s.',n,ex.message);
        fprintf('V62_DAMAGE %d %s\n',n,ex.message);
    end
end
end
