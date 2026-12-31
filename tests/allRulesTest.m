classdef allRulesTest < matlab.unittest.TestCase
    % Synthetic portfolios, clock replay and the conditional B1 limit.
    properties
        Bank
        Old
        Trial
    end
    methods (TestClassSetup)
        function controls(tc)
            local = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(local),'src')));
            f = jsondecode(fileread(fullfile(local,'fixtures','all_rules.json')));
            tc.Bank = f.cases;
            order = rap.pilotBoxes([500 420 220 4 1;420 310 200 3 2;620 500 420 4 2],1);
            tc.Old = rap.budgetExperiment(order,1,true);
            tc.Trial = rap.budgetExperiment(order,1,true,true);
            rap.auditPoolBudget(tc.Old,1,3);
            rap.auditPoolBudget(tc.Trial,1,3,true);
        end
    end
    methods (Test)
        function independentTables(tc)
            tc.verifyEqual(matches(tc.Bank),10);
        end

        function handOrders(tc)
            a = hand([275 225 175 3 1],1);
            b = hand(repmat([850 650 780 4 1],2,1),2);
            c = hand(repmat([1000 610 180 4 1],2,1),3);
            tc.verifyEqual(a.pools(2).additional.picks(3:4,3:5),[1 1 0;1 1 0],'AbsTol',1e-14);
            tc.verifyEqual(b.pools(2).additional.picks(3:4,3:5),[1 2 0;1 2 0],'AbsTol',1e-14);
            tc.verifyEqual(c.raw(18,4),(2/35)*(349/350),'AbsTol',1e-14);
            tc.verifyEqual(c.pools(2).additional.picks(3:4,3:4),[2 1;2 1]);
            tc.verifyEqual(c.pools(2).additional.picks(3:4,5),ones(2,1)*(1/350)*(33/35),'AbsTol',1e-14);
        end

        function ruleWins(tc)
            a = choose(tc.Bank(1));
            tc.verifyEqual(a.columns,[1:9 14:17;1:13]);
            tc.verifyEqual(a.picks(3:4,3:5),[6 2 .25;6 2 .25],'AbsTol',1e-14);
        end

        function tiedFamilies(tc)
            a = choose(tc.Bank(2));
            tc.verifyEqual(a.picks(:,3),2*ones(8,1));
            b = choose(tc.Bank(10));
            tc.verifyEqual(b.picks(:,3),ones(8,1));
            tc.verifyEqual(b.picks(:,6),ones(8,1));
        end

        function actualB1(tc)
            a = choose(tc.Bank(3));
            tc.verifyEqual(a.picks(3:4,[3 4 7 8]),[2 1 3 1;2 1 3 1]);
            tc.verifyEqual(a.picks(7:8,[3 4 7 8]),[14 2 5 5;10 2 5 5]);
        end

        function tolerance(tc)
            a = choose(tc.Bank(4));
            b = choose(tc.Bank(7));
            c = choose(tc.Bank(9));
            tc.verifyEqual([a.picks(3,3) b.picks(3,3) c.picks(3,3)],[6 2 2]);
            tc.verifyEqual(b.picks(3,5),1e-9,'AbsTol',1e-16);
        end

        function distinctModels(tc)
            a = choose(tc.Bank(6));
            tc.verifyEqual(a.picks(3:4,3:5),[14 2 .25;10 2 .125],'AbsTol',1e-14);
        end

        function infeasibleRequest(tc)
            a = choose(tc.Bank(8));
            tc.verifyEqual(a.picks(5:6,6:10),[1 0 1 1 0;1 0 1 1 0]);
            tc.verifyEqual(a.picks(7:8,3),[14;6]);
        end

        function sevenPreserved(tc)
            tc.verifyEqual(rmfield(tc.Trial,'pools'),rmfield(tc.Old,'pools'));
            tc.verifyFalse(isfield(tc.Old.pools,'additional'));
            tc.verifyEqual([tc.Old.pools.choices],[tc.Trial.pools.choices]);
            tc.verifyEqual(clockInputs(tc.Old),clockInputs(tc.Trial));
        end

        function timingOrder(tc)
            p = tc.Trial.pools;
            tc.verifyEqual(p(1).timing(:,1:3),[1 5 5;2 6 9;3 8 13]);
            tc.verifyEqual(p(2).timing(:,2),[6;8;5]);
            tc.verifyEqual(p(3).timing(:,2),[8;5;6]);
            tc.verifyEqual(p(4).timing(:,2),[5;6;8]);
            tc.verifyEqual(p(1).runs(:,2).',[1 14:17 1:5 14:17 1:9 14:17]);
            tc.verifyGreaterThan(min(p(1).timing(:,4)),0);
        end

        function missingB2(tc)
            x = tc.Bank(1);
            a = choose(x);
            a.columns(1,6:9) = 10:13;
            tc.verifyError(@() check(x,a),'rap:AllCandidates');
        end

        function switchedGroups(tc)
            x = tc.Bank(2);
            a = choose(x);
            a.columns(1,2:9) = [6:9 2:5];
            tc.verifyError(@() check(x,a),'rap:AllOrder');
        end

        function swappedWinner(tc)
            x = tc.Bank(2);
            a = choose(x);
            a.picks(3,3) = 6;
            tc.verifyError(@() check(x,a),'rap:AllTie');
        end

        function incorrectCap(tc)
            x = tc.Bank(3);
            a = choose(x);
            a.picks(3,8) = a.picks(3,7);
            tc.verifyError(@() check(x,a),'rap:AllLimit');
        end

        function wrongMinimum(tc)
            x = tc.Bank(1);
            a = choose(x);
            a.picks(3,5) = 1;
            tc.verifyError(@() check(x,a),'rap:AllMinimum');
        end

        function missingRequestFlag(tc)
            x = tc.Bank(8);
            a = choose(x);
            a.picks(5,9) = 0;
            tc.verifyError(@() check(x,a),'rap:AllChoice');
        end

        function invalidTiming(tc)
            t = tc.Trial;
            t.pools(3).timing(1,4) = 0;
            tc.verifyError(@() rap.auditPoolBudget(t,1,3,true),'rap:PoolTiming');
            t = tc.Trial;
            t.pools(1).runs(27,4) = NaN;
            tc.verifyError(@() rap.auditPoolBudget(t,1,3,true),'rap:PoolTiming');
            tc.verifyError(@() rap.auditPoolBudget(tc.Trial,2,3,true),'rap:PoolTiming');
        end

        function invalidOptions(tc)
            tc.verifyError(@() rap.budgetExperiment([],1,false,true),'rap:PoolOption');
            tc.verifyError(@() rap.budgetExperiment([],1,true,1),'rap:PoolOption');
            tc.verifyError(@() rap.auditPoolBudget(tc.Old,1,3,true),'rap:PoolEvidence');
            tc.verifyError(@() rap.auditPoolBudget(tc.Trial,1,3),'rap:PoolEvidence');
        end

        function inputBounds(tc)
            tc.verifyError(@() rap.allRules(ones(1,17),zeros(1,16),1),'rap:AllInputs');
            tc.verifyError(@() rap.allRules(ones(1,17),zeros(1,17),0),'rap:AllInputs');
            tc.verifyError(@() rap.allRules(ones(1,17),nan(1,17),2),'rap:AllInputs');
            tc.verifyError(@() rap.allRules(ones(17,1),zeros(17,1),1),'rap:AllInputs');
        end

        function primaryFamily(tc)
            p = rap.analysisPlan();
            more = p.allRulesAmendment;
            tc.verifyEqual(more.number,4);
            tc.verifyEqual([p.primary.E2.confidence p.primary.E2Pool.confidence],[.975 .975],'AbsTol',1e-14);
            tc.verifyEqual(string(more.unchangedPrimaries(:)),["E2";"E2Pool"]);
            tc.verifyEqual(string(more.contrasts.E2Equal13.scope),"exploratory");
            tc.verifyEqual(string(more.contrasts.E2AddB2.scope),"descriptive");
            tc.verifyEqual(more.columns.M1RB2(:).',[1:9 14:17]);
            tc.verifyEqual(more.columns.B1B2M1(:).',1:13);
            tc.verifyEqual(more.finalOrdersExamined,0);
        end
    end
end

function a = choose(x)
a = rap.allRules(x.counts(:).',x.costs(:).',x.free);
end

function check(x,a)
rap.auditAllRules(x.counts(:).',x.costs(:).',x.free,x.choices,a);
end

function count = matches(bank)
for count = 1:numel(bank)
    x = bank(count);
    a = choose(x);
    check(x,a);
    assert(isequal(a.columns,x.additional.columns) && all(abs(a.picks-x.additional.picks)<=1e-14,'all'));
end
end

function a = hand(boxes,rank)
a = rap.budgetExperiment(rap.pilotBoxes(boxes,rank),rank,true,true);
rap.auditPoolBudget(a,rank,size(boxes,1),true);
end

function out = clockInputs(record)
out = zeros(0,4);
for p = record.pools
    out = [out;sortrows(p.runs(p.runs(:,1)~=8,:),[1 2])];
end
end
