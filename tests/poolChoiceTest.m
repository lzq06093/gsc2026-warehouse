classdef poolChoiceTest < matlab.unittest.TestCase
    % Synthetic-only checks for the two nine-candidate portfolios.
    properties
        Cases
        Old
        New
    end
    methods (TestClassSetup)
        function loadInputs(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            f = jsondecode(fileread(fullfile(here,'fixtures','pool_choices.json')));
            tc.Cases = f.cases;
            data = [500 350 180 2 1;450 400 240 4 2;600 420 210 3 2];
            a = rap.pilotBoxes(data,1);
            tc.Old = rap.budgetExperiment(a,1);
            tc.New = rap.budgetExperiment(a,1,true);
            rap.auditPoolBudget(tc.New,1,3);
        end
    end
    methods (Test)
        function oracleCases(tc)
            tc.verifyEqual(matchAll(tc.Cases),8);
        end

        function handCartons(tc)
            a = hand([300 240 100 5 1],1);
            b = hand(repmat([900 700 800 5 1],2,1),2);
            c = hand(repmat([900 700 150 5 1],2,1),3);
            tc.verifyEqual(a.pools(2).choices.picks(3:4,3:5),[1 1 0;1 1 0]);
            tc.verifyEqual(b.pools(2).choices.picks(3:4,3:5),[1 2 0;1 2 0]);
            tc.verifyEqual(c.pools(2).choices.picks(3:4,3:4),[2 1;2 1]);
            tc.verifyEqual(c.pools(2).choices.picks(3:4,5),ones(2,1)*(1/350)*(33/35),'AbsTol',1e-14);
            tc.verifyEqual(c.raw(18,4),(2/35)*(349/350),'AbsTol',1e-14);
        end

        function ruleInclusion(tc)
            r = trial(tc.Cases(1));
            tc.verifyEqual(r.columns,[1:5 14:17;1:9]);
            tc.verifyEqual(r.picks(3:4,3:5),[2 2 1;6 2 .5]);
            tc.verifyEqual(r.basis(2,:),[2 14 0]);
        end

        function bindingLimit(tc)
            r = trial(tc.Cases(2));
            tc.verifyEqual(r.picks(3:4,[3 4 5 7 8]),[2 1 4 3 1;2 1 4 3 1]);
            tc.verifyEqual(r.picks(7:8,3:5),[14 2 .25;6 2 1]);
        end

        function exactAndNearTies(tc)
            a = trial(tc.Cases(3));
            b = trial(tc.Cases(4));
            tc.verifyEqual(a.picks(3,3),3);
            tc.verifyEqual(b.picks(3,[3 4 5]),[14 2 1e-9]);
            tc.verifyEqual(b.picks(4,[3 4 5]),[2 3 0]);
        end

        function overLimitFallback(tc)
            r = trial(tc.Cases(5));
            tc.verifyEqual(r.basis(2,:),[2 14 1]);
            tc.verifyEqual(r.picks(3,3:5),[2 1 5]);
            tc.verifyEqual(r.picks(7,3:5),[14 2 .1]);
        end

        function impossibleRequestedCount(tc)
            r = trial(tc.Cases(6));
            tc.verifyEqual(r.picks(5:6,6:10),[1 0 1 1 0;1 0 1 1 0]);
            tc.verifyEqual(r.picks(:,3),ones(8,1));
        end

        function earlierFrozenColumn(tc)
            r = trial(tc.Cases(7));
            tc.verifyEqual(r.picks(:,3),2*ones(8,1));
        end

        function optionAndHistory(tc)
            tc.verifyFalse(isfield(tc.Old,'pools'));
            tc.verifyEqual(rmfield(tc.New,'pools'),tc.Old);
            tc.verifyError(@()rap.budgetExperiment([],1,1),'rap:PoolOption');
        end

        function elapsedClocks(tc)
            a = tc.New.pools;
            tc.verifyEqual([a.rate],[1 3 5 10]);
            tc.verifyEqual(a(1).timing(:,1:3),[1 5 5;2 6 9]);
            tc.verifyEqual(a(2).timing(:,1:3),[1 6 9;2 5 5]);
            tc.verifyEqual(a(1).runs(:,2).',[1 14:17 1:5 14:17]);
            tc.verifyGreaterThan(min(a(1).timing(:,4)),0);
        end

        function missingRule(tc)
            x = tc.Cases(1);
            r = trial(x);
            r.columns(1,2:5) = 6:9;
            tc.verifyError(@()audit(x,r),'rap:PoolCandidates');
        end

        function nominalLimitLeak(tc)
            x = tc.Cases(2);
            r = trial(x);
            r.picks(3,8) = 3;
            tc.verifyError(@()audit(x,r),'rap:PoolLimit');
        end

        function wrongTie(tc)
            x = tc.Cases(4);
            r = trial(x);
            r.picks(3,3:5) = [2 3 0];
            tc.verifyError(@()audit(x,r),'rap:PoolTie');
        end

        function wrongOrder(tc)
            x = tc.Cases(7);
            r = trial(x);
            r.picks(3,3) = 14;
            tc.verifyError(@()audit(x,r),'rap:PoolTie');
        end

        function missingMeasurement(tc)
            b = tc.New;
            b.pools(1).timing(1,4) = 0;
            tc.verifyError(@()rap.auditPoolBudget(b,1,3),'rap:PoolTiming');
            b = tc.New;
            b.pools(1).runs(6,2) = 2;
            tc.verifyError(@()rap.auditPoolBudget(b,1,3),'rap:PoolTiming');
        end

        function invalidInputs(tc)
            tc.verifyError(@()rap.poolChoices(ones(1,16),ones(1,16),1),'rap:PoolInputs');
            tc.verifyError(@()rap.poolChoices(ones(1,17),[NaN ones(1,16)],1),'rap:PoolInputs');
            tc.verifyError(@()rap.poolChoices(ones(1,17),zeros(1,17),0),'rap:PoolInputs');
        end

        function analysisFamily(tc)
            p = rap.analysisPlan("pilot");
            x = p.primary.E2;
            y = p.primary.E2Pool;
            tc.verifyEqual([x.confidence y.confidence],[.975 .975]);
            tc.verifyEqual([string(y.first) string(y.second)],["M1RB" "B1B2"]);
            tc.verifyEqual([x.seed y.seed],[20275002 20275002]);
            tc.verifyEqual(string(p.descriptive.E2Bound.second),"B1");
            tc.verifyEqual(string(p.poolAmendment.otherConditions),"exploratory");
            cfg = rap.analysisPlan("pilot");
            tc.verifyEqual(string(cfg.interval),"bca");
            tc.verifyError(@()rap.analysisPlan("formal"),'rap:FinalLocked');
        end
    end
end

function result = hand(rows,rank)
order = rap.pilotBoxes(rows,rank);
result = rap.budgetExperiment(order,rank,true);
rap.auditPoolBudget(result,rank,size(rows,1));
end

function r = trial(x)
r = rap.poolChoices(x.counts(:).',x.costs(:).',x.free);
end

function audit(x,r)
rap.auditPools(x.counts(:).',x.costs(:).',x.free,r);
end

function n = matchAll(examples)
n = 0;
for i = 1:numel(examples)
    x = examples(i);
    r = trial(x);
    audit(x,r);
    n = n+double(isequal(r,x.choices));
end
end
