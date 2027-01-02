classdef packSearchTest < matlab.unittest.TestCase
    % Fast witnesses for local search. Larger paired controls stay outside S1.
    properties
        Fixture
        Runs
        Keys
    end
    methods (TestClassSetup)
        function loadControls(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Fixture = jsondecode(fileread(fullfile(here,'fixtures','pack_search.json')));
            tc.Keys = compose("%08d",(1:2467).');
            tc.Runs = execute(tc.Fixture.cases);
        end
    end
    methods (Test)
        function registrationAndLock(tc)
            s = rap.stageS19();
            tc.verifyEqual(s.name,"S19");
            tc.verifyEqual(s.jobs,compose("o%03d",1:50));
            tc.verifyEqual(s.probe,@rap.probeS19);
            tc.verifyError(@() rap.stageS19("final"),'rap:FinalLocked');
            tc.verifyError(@() rap.stageS19("tuning2"),'rap:FinalLocked');
            tc.verifyError(@() rap.stageS19("check2"),'rap:FinalLocked');
        end

        function hashOnly(tc)
            ranges = rap.searchGroups(tc.Keys);
            tc.verifyEqual([ranges.tuning2.first ranges.tuning2.last ranges.tuning2.count],[751 850 100]);
            tc.verifyEqual([ranges.check2.first ranges.check2.last ranges.check2.count],[851 1050 200]);
            tc.verifyEqual(ranges.tuning2.orderIdsSha256,"54a0df1ce26c2e0cee3c266de77ff94f4991cc172747d301c7b611117de14611");
            tc.verifyEqual(ranges.check2.orderIdsSha256,"78d286f33605fbbd5912c1bd7a4c85761d63b174cfb8855236aeadaa562fa27d");
            tc.verifyEqual(fieldnames(ranges.check2),{'first';'last';'count';'orderIdsSha256'});
            tc.verifyEqual(fieldnames(ranges.tuning2),fieldnames(ranges.check2));
        end

        function rejectOtherRequests(tc)
            tc.verifyError(@() rap.searchGroups(tc.Keys,"tuning2"),'rap:FinalLocked');
            tc.verifyError(@() rap.searchGroups(tc.Keys,"check2"),'rap:FinalLocked');
            tc.verifyError(@() rap.searchGroups(tc.Keys,"contents"),'rap:FinalLocked');
            tc.verifyError(@() rap.searchGroups(flip(tc.Keys)),'rap:SearchIds');
            tc.verifyError(@() rap.searchGroups([tc.Keys(1);tc.Keys(1:end-1)]),'rap:SearchIds');
            tc.verifyError(@() rap.searchGroups(tc.Keys(1:end-1)),'rap:SearchIds');
        end

        function handMoves(tc)
            tc.verifyEqual(replayMoves(),tc.Fixture.vectors);
        end

        function currentHighRiskOrder(tc)
            s = [7 8 3 1 2 4 5 6 9 10];
            high = ismember(1:10,[3 7]);
            x = rap.searchMove(s,high,0,"M1RS",[.1 .1 .99 0 .4]);
            tc.verifyEqual(x,[8 3 1 2 4 5 6 9 10 7]);
            y = rap.searchMove(s,high,0,"M1RS",[.1 .5 .3 0 .4]);
            tc.verifyEqual(y,[8 3 1 7 2 4 5 6 9 10]);
        end

        function cutAndInsertGaps(tc)
            h = [true false(1,6)];
            tc.verifyEqual(rap.searchMove(1:7,h,0,"B1B2S",[.8 0 .6 .6 0]),[5 6 1 2 3 4 7]);
            tc.verifyEqual(rap.searchMove(1:7,h,0,"B1B2S",[.9 .99 0 .99 0]),[7 1:6]);
            tc.verifyEqual(rap.searchMove(1:3,h(1:3),0,"B1B2S",[.9 0 .8 .99 0]),1:3);
            tc.verifyEqual(rap.searchMove(1:7,h,0,"B1B2S",[.5 0 .99 0 0]),[7 2:6 1]);
        end

        function lambdaBoundaries(tc)
            tc.verifyEqual(weights("M1RS",500),[0 100 200 500 1500 2000 2000 500 500]);
            tc.verifyEqual(weights("B1B2S",0),zeros(1,9));
        end

        function oneCarton(tc)
            x = rap.packSearch(rap.pilotBoxes([600 450 240 12 1],1),1,1,"M1RS",5);
            a = x.answers.selected;
            tc.verifyEqual([x.requested x.bound a.erc a.pallets a.found x.answers.accepted],[2 1 0 1 0 5]);
            tc.verifyEqual(a.plan.placements.xyzMm,[0 0 0]);
        end

        function twoStacked(tc)
            o = rap.pilotBoxes(repmat([1000 610 180 4 1],2,1),3);
            run = rap.packSearch(o,3,0,"B1B2S",5);
            a = run.answers.selected;
            tc.verifyEqual(a.erc,(1/350)*(33/35),'AbsTol',1e-12);
            tc.verifyEqual(a.pallets,1);
            tc.verifyEqual(a.plan.placements(2).xyzMm(3),180);
            tc.verifyEmpty(rap.checkPlan(o,a.plan));
        end

        function twoTooTall(tc)
            run = rap.packSearch(rap.pilotBoxes(repmat([850 650 780 4 1],2,1),2),2,1,"B1B2S",5);
            tc.verifyEqual([run.requested run.bound run.answers.selected.pallets run.answers.selected.erc],[3 2 2 0]);
        end

        function acceptanceWindow(tc)
            near = gapControl(5e-10);
            far = gapControl(2e-9);
            tc.verifyEqual(near.trace(5:6),[2 1]);
            tc.verifyEqual(far.trace(5:6),[2 1]);
            tc.verifyEqual(near.trace(3)-near.startErc,5e-10,'AbsTol',1e-14);
            tc.verifyEqual(far.trace(3)-far.startErc,2e-9,'AbsTol',1e-14);
            tc.verifyEqual([near.answers.accepted far.answers.accepted],[1 0]);
        end

        function strictImprovementWindow(tc)
            near = gapControl(-5e-10);
            far = gapControl(-2e-9);
            tc.verifyEqual([near.answers.accepted far.answers.accepted],[1 1]);
            tc.verifyEqual([near.answers.searchFound far.answers.searchFound],[0 1]);
            tc.verifyEqual([near.answers.selected.found far.answers.selected.found],[0 1]);
            tc.verifyEqual(near.answers.selected,near.fallback);
        end

        function allTrialColumns(tc)
            tc.verifyTrue(compareTraces(tc.Fixture.cases,tc.Runs));
        end

        function allReadouts(tc)
            tc.verifyTrue(compareResults(tc.Fixture.cases,tc.Runs));
        end

        function effectivePalletBound(tc)
            x = tc.Runs{1};
            tc.verifyEqual([x.requested x.bound x.answers.overLimit],[2 1 1]);
            tc.verifyEqual(sum(x.trace(x.trace(:,2)>x.bound,1)),0);
        end

        function rejectedSteps(tc)
            x = tc.Runs{2};
            tc.verifyEqual([x.answers.accepted x.answers.overLimit x.answers.selected.found],[9 9 13]);
            tc.verifyLessThan(x.answers.selected.erc,x.fallback.erc);
        end

        function distinctStarts(tc)
            x = tc.Runs{3};
            y = tc.Runs{4};
            tc.verifyEqual([x.startColumn y.startColumn],[14 2]);
            tc.verifyEqual(x.answers.selected.lambdaMm,100);
            tc.verifyEqual(y.trace(:,4),zeros(20,1));
        end

        function b2SavesBoth(tc)
            x = tc.Runs{5};
            y = tc.Runs{6};
            tc.verifyNumElements(x.answers,1);
            tc.verifyNumElements(y.answers,1);
            tc.verifyEqual([x.fallback.column y.fallback.column],[8 8]);
            tc.verifyEqual(x.answers(end).selected,x.fallback);
            tc.verifyEqual(y.answers(end).selected,y.fallback);
            tc.verifyGreaterThan(x.answers(end).searchBest-x.fallback.erc,0.09);
            tc.verifyGreaterThan(y.answers(end).searchBest-y.fallback.erc,0.09);
        end

        function preferFallbackOnTie(tc)
            x = tc.Runs{8};
            tc.verifyEqual(x.startColumn,2);
            tc.verifyEqual(x.answers.searchFound,2);
            tc.verifyEqual(x.answers.searchBest,x.fallback.erc,'AbsTol',1e-12);
            tc.verifyEqual(x.answers(end).selected,x.fallback);
            tc.verifyEqual([x.answers.selected.column x.answers.selected.found],[6 0]);
        end

        function tiesAndReadoutTimes(tc)
            x = tc.Runs{7};
            tc.verifyEqual([x.answers.trials],[30 100]);
            tc.verifyEqual([x.answers.accepted],[30 100]);
            tc.verifyEqual([x.answers.searchFound],[0 0]);
            tc.verifyEqual(x.answers(2).selected,x.fallback);
            tc.verifyGreaterThan(x.answers(1).seconds,0);
            tc.verifyGreaterThan(x.answers(2).seconds,x.answers(1).seconds);
        end

        function alternateByRank(tc)
            order = rap.pilotBoxes([200 300 100 9 1],1);
            a = rap.searchExperiment(order,1,1);
            b = rap.searchExperiment(order,2,1);
            tc.verifyEqual([a.method],["M1RS" "B1B2S" "M1RS" "B1B2S"]);
            tc.verifyEqual([b.method],["B1B2S" "M1RS" "B1B2S" "M1RS"]);
            tc.verifyEqual([a.extra],[0 0 1 1]);
            tc.verifyEqual([b.extra],[0 0 1 1]);
        end

        function rejectInvalidControls(tc)
            order = rap.pilotBoxes([420 210 280 9 1],1);
            tc.verifyError(@() rap.packSearch(order,1,2,"B1B2S",3),'rap:SearchInput');
            tc.verifyError(@() rap.packSearch(order,1,0,"other",2),'rap:SearchInput');
            tc.verifyError(@() rap.packSearch(order,1,0,"M1RS",0),'rap:SearchInput');
            tc.verifyError(@() rap.searchMove(1,true,0,"M1RS",ones(1,5)),'rap:SearchMove');
            tc.verifyError(@() rap.searchMove(1,true,100,"B1B2S",zeros(1,5)),'rap:SearchMove');
        end
    end
end

function r = gapControl(gap)
% Keep the rank-5 flags and vary only two synthetic probabilities to isolate the comparison.
order = rap.pilotBoxes(repmat([1000 610 180 4 1],2,1),5);
order.boxes(1).recallProbability = .03-gap/2;
order.boxes(2).recallProbability = .03+gap/2;
r = rap.packSearch(order,5,0,"B1B2S",1);
end

function values = execute(cases)
values = cell(1,numel(cases));
for k = 1:numel(cases)
    q = cases(k);
    order = rap.pilotBoxes(q.boxes,q.rank);
    values{k} = rap.packSearch(order,q.rank,q.expected.extra,string(q.expected.method),q.steps);
end
end

function rows = replayMoves()
u = reshape(rap.seededUniform(100,2027690001),5,[]).';
rows = zeros(0,12);
for j = [1:5 9 20]
    [s,w] = rap.searchMove(1:10,ismember(1:10,[3 7]),500,"M1RS",u(j,:));
    rows(end+1,:) = [j w s];
end
end

function row = weights(name,initial)
row = zeros(1,0);
for x = [0 .05 .1 .15 .2 .25 .29999 .3 .99]
    [~,row(end+1)] = rap.searchMove(1,true,initial,name,[0 0 0 0 x]);
end
end

function ok = compareTraces(cases,actual)
ok = true;
for j = 1:numel(cases)
    a = actual{j};
    b = cases(j).expected;
    columns = [1 2 4:size(a.trace,2)];
    ok = ok && a.startColumn==b.startColumn && a.bound==b.bound && a.requested==b.requested && ...
        a.simpleColumn==b.simpleColumn && abs(a.startErc-b.startErc)<=1e-9 && ...
        isequal(a.trace(:,columns),b.trace(:,columns)) && all(abs(a.trace(:,3)-b.trace(:,3))<=1e-9);
end
end

function ok = compareResults(cases,actual)
ok = true;
for j = 1:numel(cases)
    a = actual{j};
    b = cases(j).expected;
    o = rap.pilotBoxes(cases(j).boxes,cases(j).rank);
    ok = ok && samePlan(o,a.fallback,b.fallback) && numel(a.answers)==numel(b.answers);
    for k = 1:min(numel(a.answers),numel(b.answers))
        x = a.answers(k);
        y = b.answers(k);
        ok = ok && x.trials==y.trials && x.accepted==y.accepted && x.overLimit==y.overLimit && ...
            x.searchFound==y.searchFound && abs(x.searchBest-y.searchBest)<=1e-9 && samePlan(o,x.selected,y.selected);
    end
end
end

function ok = samePlan(order,x,y)
p = x.plan;
rows = p.placements;
[~,ids] = ismember([rows.boxId],[order.boxes.boxId]);
[~,decks] = ismember([rows.palletId],[p.pallets.palletId]);
layout = [ids.' decks.' [rows.sequence].' vertcat(rows.xyzMm) [rows.rotationDeg].'];
ok = isequal(layout,y.layout) && isequal(x.sequence,y.sequence(:).') && x.found==y.found && ...
    x.column==y.column && x.lambdaMm==y.lambdaMm && x.muMm==y.muMm && x.pallets==y.pallets && ...
    abs(x.erc-y.erc)<=1e-9 && abs(rap.planErc(order,p)-x.erc)<=1e-9;
end
