classdef statisticsTest < matlab.unittest.TestCase
    % Hand examples and deliberately adverse resamples. No archived orders are required.
    properties
        Examples
    end
    methods (TestClassSetup)
        function prepare(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            input = jsondecode(fileread(fullfile(here,'fixtures','statistics.json'),Encoding="UTF-8"));
            tc.Examples = input.cases;
        end
    end
    methods (Test)
        function primaryRules(tc)
            cfg = rap.analysisPlan("pilot");
            tc.verifyEqual(string(cfg.interval),"bca");
            tc.verifyEqual([cfg.confidence cfg.draws],[.95 10000]);
            tc.verifyEqual([cfg.primary.E2.rate cfg.primary.E3.design cfg.primary.E4.requested],[.03 5 1]);
            tc.verifyEqual(string(cfg.primary.E2.pairedLimit),"B1_actual");
            tc.verifyEqual(string(cfg.primary.E4.tier),"lower");
            tc.verifyEqual(string(cfg.primary.E3.metric),"sealS");
        end
        function formalBlock(tc)
            tc.verifyError(@()rap.analysisPlan("unreviewed"),'rap:AnalysisMode');
            tc.verifyError(@()rap.analysisPlan("formal"),'rap:FinalLocked');
            tc.verifyError(@()rap.figureSources("absent","formal"),'rap:FinalLocked');
            approved = rap.analysisPlan("pilot");
            [file,raw] = privatePlan(tc);
            tc.verifyError(@()rap.analysisPlan("formal"),'rap:UndecidedInterval');
            tc.verifyError(@()rap.figureSources("absent","formal"),'rap:UndecidedInterval');
            writePlan(file,strrep(raw,'"undecided"','"percentile"'));
            tc.verifyError(@()rap.analysisPlan("pilot"),'rap:PrimaryInterval');
            tc.verifyError(@()rap.figureSources("absent","pilot"),'rap:PrimaryInterval');
            writePlan(file,strrep(raw,'"undecided"','"studentized"'));
            tc.verifyError(@()rap.analysisPlan("pilot"),'rap:PrimaryInterval');
            writePlan(file,strrep(raw,'"undecided"','"best"'));
            tc.verifyError(@()rap.analysisPlan("pilot"),'rap:AnalysisPlan');
            selected = strrep(raw,'"undecided"','"bca"');
            writePlan(file,strrep(selected,'"draws": 10000','"draws": 9999'));
            tc.verifyError(@()rap.analysisPlan("pilot"),'rap:AnalysisPlan');
            writePlan(file,selected);
            tc.verifyEqual(rap.analysisPlan("pilot"),approved);
            tc.verifyError(@()rap.figureSources("absent","formal"),'rap:FinalLocked');
        end
        function exclusiveDirectory(tc)
            tmp = tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture());
            folder = fullfile(tmp.Folder,'analysis','results');
            rap.claimAnalysisOutput(folder);
            tc.verifyTrue(isfolder(folder));
            marker = fullfile(folder,'sentinel.txt');
            writelines("owned",marker);
            tc.verifyError(@()rap.claimAnalysisOutput(folder),'rap:AnalysisOutput');
            tc.verifyError(@()rap.claimAnalysisOutput(marker),'rap:AnalysisOutput');
            tc.verifyEqual(strtrim(string(fileread(marker))),"owned");
            tc.verifyError(@()rap.claimAnalysisOutput(""),'rap:AnalysisOutput');
        end
        function pairedSigns(tc)
            r = rap.pairedSummary([0 0 1 11 8 42],[1;.5;1;10;12;8],20275045);
            tc.verifyEqual([r.better r.tied r.worse r.worst],[3 1 2 34]);
            tc.verifyEqual(r.mean,29.5/6,'AbsTol',1e-13);
            tc.verifyEqual(r.median,-.25);
            tc.verifyEqual(r.draws,10000);
            tc.verifyEqual(r.usable,9999);
        end
        function twoLevels(tc)
            r = rap.pairedSummary([4 1],[2 3],20275043);
            tc.verifyEqual([r.mean r.median r.acceleration],[0 0 0]);
            tc.verifyEqual(r.percentile,[-2 2]);
            tc.verifyEqual(r.bca,[-2 2]);
            tc.verifyEqual(r.studentized,[0 0]);
            tc.verifyEqual(r.usable,5021);
            tc.verifyFalse(r.constant);
        end
        function constantPairs(tc)
            a = rap.pairedSummary(4*ones(3,1),7*ones(3,1),20275042);
            b = rap.pairedSummary(zeros(500,1),zeros(500,1),1);
            tc.verifyTrue(a.constant && b.constant);
            tc.verifyEqual([a.percentile a.bca a.studentized],-3*ones(1,6));
            tc.verifyEqual([b.percentile b.bca b.studentized],zeros(1,6));
            tc.verifyEqual([a.worst a.usable b.usable b.tied],[0 0 0 500]);
        end
        function allReferences(tc)
            tc.verifyEqual(numel(tc.Examples),5);
            tc.verifyLessThan(allErrors(tc.Examples),1e-9);
            % Distinct neighboring order statistics expose a one-rank interpolation error.
            x = [0 1.03 3.41 4 8.7 19.2 21.4 32.1 41.7 54 102.52];
            y = [12 23 0 40 17 11 5 70 40 21 44];
            r = rap.pairedSummary(x,y,20275046);
            tc.verifyEqual(r.percentile,[-14.971522727272726 17.412772727272724],'AbsTol',1e-9);
            tc.verifyEqual(r.bca,[-14.230372248304317 18.39117570770365],'AbsTol',1e-9);
            tc.verifyEqual(r.studentized,[-17.028157384472884 22.782028849194788],'AbsTol',1e-9);
        end
        function sharedSigns(tc)
            a = [2 4 7 12 19 36];
            b = [7 0 1 8 4 11];
            left = rap.pairedSummary(a,b,918);
            right = rap.pairedSummary(b,a,918);
            tc.verifyEqual(left.mean,-right.mean,'AbsTol',1e-12);
            tc.verifyEqual(left.better,right.worse);
            tc.verifyEqual(left.percentile,-fliplr(right.percentile),'AbsTol',1e-9);
            tc.verifyEqual(left.bca,-fliplr(right.bca),'AbsTol',1e-9);
            tc.verifyEqual(left.studentized,-fliplr(right.studentized),'AbsTol',1e-9);
            tc.verifyNotEqual(left,rap.pairedSummary(a,b,919));
        end
        function invalidInputs(tc)
            tc.verifyError(@()rap.pairedSummary(1,2,7),'rap:PairInput');
            tc.verifyError(@()rap.pairedSummary([1 3],[3 2 1],7),'rap:PairInput');
            tc.verifyError(@()rap.pairedSummary([1 3],[Inf 2],7),'rap:PairInput');
            tc.verifyError(@()rap.pairedSummary([1 3],[NaN 2],7),'rap:PairInput');
            tc.verifyError(@()rap.pairedSummary(eye(3),eye(3),7),'rap:PairInput');
            tc.verifyError(@()rap.pairedSummary([1 2],[1 2],0),'rap:PairSeed');
            tc.verifyError(@()rap.pairedSummary([1 2],[1 2],2.5),'rap:PairSeed');
            tc.verifyError(@()rap.pairedSummary([1 2],[1 2],4294944443),'rap:PairSeed');
        end
        function skewExperiment(tc)
            q = rap.intervalCase(2,1,1);
            tc.verifyEqual(q(1:5),[50 1 2027710001 2077710001 5]);
            tc.verifyEqual(q(6:12),[-.1675 -.285 -.52 45 5 0 1.83],'AbsTol',1e-12);
            tc.verifyEqual(q(15:16),[9952 0]);
            tc.verifyEqual(q(17:22),[-.473 -.05 -.426 -.003 -.46125 .117857142857143],'AbsTol',1e-10);
            tc.verifyError(@()rap.intervalCase(1,3,2001),'rap:IntervalIndex');
        end
        function zeroPopulation(tc)
            x = rap.intervalCase(4,3,2000);
            tc.verifyEqual(x(1:2),[500 2000]);
            tc.verifyEqual(x(11),500);
            tc.verifyEqual(x(15:16),[0 1]);
            tc.verifyEqual(x(17:end),zeros(1,6));
        end
        function floorEvidence(tc)
            [v,names,roles,m] = rap.figureControls();
            tc.verifyEqual(nnz(v(:,2)<=3),13);
            tc.verifyEqual(v(v(:,2)==4,3:4),m.robots);
            tc.verifyEqual(v(v(:,2)==5,[3 6]),[5 -1;7 1;16 -1;18 1]);
            tc.verifyEqual(names(logical(v(:,5))),["U2" "K8" "A3"]);
            tc.verifyEqual(roles(end),"oversize");
            tc.verifyEqual(v(names=="O-OUT",3:4),[25 16.5]);
        end
        function weightedScatter(tc)
            list = (161:-1:1).';
            v = [ones(161,1) list ones(161,1) list list*2 list*3 list*4];
            a = rap.figureSamples(v);
            b = rap.figureSamples(v(1:160,:));
            tc.verifyEqual(a(1,:),[1 0 1 1.5 3 4.5 6 2 161]);
            tc.verifyEqual(a(end,:),[1 0 81 161 322 483 644 1 161]);
            tc.verifyEqual(sum(a(:,4:7).*a(:,8)),sum(v(:,4:7)));
            tc.verifyEqual(b(:,1:7),v(1:160,:));
            tc.verifyEqual(b(:,8:9),repmat([1 160],160,1));
        end
        function sharedBlocker(tc)
            [~,~,~,~,e] = rap.figureControls();
            tc.verifyEqual(e(:,3),[2;1;0]);
            tc.verifyEqual(e(:,4),[0;.08;.266],'AbsTol',1e-12);
            tc.verifyEqual(sum(e(:,4)),.346,'AbsTol',1e-12);
            tc.verifyEqual(sum(e(:,5)),.4,'AbsTol',1e-12);
        end
    end
end

function gap = allErrors(cases)
gap = 0;
for i = 1:numel(cases)
    wanted = cases(i).expected;
    got = rap.pairedSummary(cases(i).a,cases(i).b,wanted.seed);
    assert(isequal(sort(fieldnames(got)),sort(fieldnames(wanted))));
    for field = reshape(string(fieldnames(wanted)),1,[])
        a = got.(field);
        b = wanted.(field);
        assert(numel(a)==numel(b));
        gap = max(gap,max(abs(double(a(:))-double(b(:)))));
    end
end
end

function [file,raw] = privatePlan(tc)
% Exercise the real reader against a temporary project. Never rewrite the checkout.
here = fileparts(mfilename('fullpath'));
tmp = tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture());
src = fullfile(tmp.Folder,'src');
mkdir(fullfile(src,'+rap'));
mkdir(fullfile(tmp.Folder,'config'));
reader = fullfile(src,'+rap','analysisPlan.m');
copyfile(fullfile(fileparts(here),'src','+rap','analysisPlan.m'),reader);
file = fullfile(tmp.Folder,'config','analysis_plan.json');
raw = fileread(fullfile(here,'fixtures','analysis_undecided.json'),Encoding="UTF-8");
writePlan(file,raw);
tc.applyFixture(matlab.unittest.fixtures.PathFixture(src));
tc.assertEqual(which('rap.analysisPlan'),reader);
end

function writePlan(file,raw)
id = fopen(file,'wb');
assert(id>0);
cleanup = onCleanup(@()fclose(id));
assert(fwrite(id,raw,'char')==numel(raw));
end
