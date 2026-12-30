classdef freeRebuildTest < matlab.unittest.TestCase
    % Independent movements, exclusion-free costs and schedule guards.
    properties
        Evidence
        Actual
        Ledgers
        Existing
        Panel
        Input
    end
    methods (TestClassSetup)
        function setup(tc)
            root = fileparts(fileparts(mfilename('fullpath')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(root,'src')));
            d = jsondecode(fileread(fullfile(root,'tests','fixtures','rebuild_free.json'),Encoding="UTF-8"));
            tc.Evidence = d.examples;
            [tc.Actual,tc.Ledgers,tc.Existing] = trials(tc.Evidence);
            tc.Input = mixed();
            tc.Panel = rap.repairPanel(tc.Input,rap.analysisPlan());
        end
    end
    methods (Test)
        function threeHigh(tc)
            tc.verifyEqual(tc.Existing{1}.local.moves,5);
            tc.verifyEqual(tc.Actual(1).moves,5);
            tc.verifyEqual(tc.Actual(1).trace(1:5,1:2),[1 3;1 2;4 1;5 2;5 3]);
            tc.verifyEqual(tc.Actual(1).seconds,64.07849838691175,'AbsTol',1e-7);
            tc.verifyEqual(rap.repairBound(3,1,5,0),struct('n',3,'r',1,'bound',5,'charged',5,'difference',0));
        end

        function obstructedShortCarton(tc)
            a = tc.Actual(2);
            tc.verifyEqual(tc.Existing{2}.rebuildAmple.manual,1);
            tc.verifyEqual([a.manual a.moves],[0 3]);
            tc.verifyEqual(a.trials(1:2,[1 4 7]),[1 2 2;1 1 0]);
            tc.verifyEqual(a.trace(1:3,1:2),[1 1;4 2;5 1]);
            tc.verifyEqual(a.seconds,40.88917031087911,'AbsTol',1e-7);
        end

        function directReturn(tc)
            a = tc.Actual(3);
            tc.verifyEqual(a.trace(1:3,1:2),[4 1;1 2;5 2]);
            tc.verifyEqual(a.trials(1,5:7),[1 6 2]);
            tc.verifyEqual(a.trials(2,4),1);
            tc.verifyEqual(a.stage,"none");
        end

        function noSurvivors(tc)
            a = tc.Actual(5);
            tc.verifyEmpty(a.targets);
            tc.verifyEqual(a.moves,2);
            tc.verifyEqual(a.trace(1:2,[1 2 7]),[4 2 0;4 1 90]);
            tc.verifyEqual(a.manual,0);
        end

        function exposedOrder(tc)
            tc.verifyEqual(tc.Actual(6).moves,7);
            tc.verifyEqual(tc.Actual(6).targets(:,5),[0;150;300]);
            tc.verifyEqual(tc.Actual(6).trace(1:4,2),[4;3;2;1]);
            tc.verifyFalse(any(ismember(tc.Actual(6).trace(:,1),[2 3])));
        end

        function firstFeasibleRefill(tc)
            a = tc.Actual(7);
            tc.verifyEqual(a.trials(end-2:end,[1 4 7]),[4 1 3;4 2 0;5 1 0]);
            tc.verifyEqual(a.targets(:,2),[1;2]);
            tc.verifyEqual(a.trace(4:5,2),[2;1]);
            tc.verifyEqual(a.moves,5);
        end

        function lastRefusal(tc)
            tc.verifyEqual([tc.Actual(4).stage tc.Actual(4).reason],["unload" "heavy"]);
            tc.verifyEqual([tc.Actual(4).moves tc.Actual(4).manual],[0 1]);
            tc.verifyEqual([tc.Actual(8).moves tc.Actual(8).manual],[1 1]);
            tc.verifyEqual(tc.Actual(8).trials(end,5:7),[1 1 1]);
            tc.verifyEqual(tc.Actual(9).trials(end,5:7),[1 8 1]);
        end

        function sunkMotion(tc)
            local = tc.Existing{9}.local;
            tc.verifyEqual([local.moves local.manual],[1 1]);
            x = rap.repairBound(3,2,local.moves,local.manual);
            tc.verifyEqual([x.bound x.charged x.difference],[4 5 1]);
        end

        function noFloatingRefill(tc)
            a = tc.Actual(10);
            tc.verifyEqual([a.stage a.reason],["refill" "place"]);
            tc.verifyEqual(a.targets(:,2),[1;2;3;4]);
            tc.verifyEqual(a.trials(end,:),[8 2 1 3 1 1 6]);
            tc.verifyFalse(any(a.trials(:,2)==2 & a.trials(:,4)==4));
        end

        function controlReceipts(tc)
            tc.verifyEqual(checkAll(tc.Actual,tc.Existing,tc.Evidence),10);
        end

        function rejectBuried(tc)
            tc.verifyError(@() changed(tc,1,1),'rap:FreeCovered');
        end

        function rejectMissingLower(tc)
            tc.verifyError(@() changed(tc,10,2),'rap:FreeSupport');
            tc.verifyError(@() changed(tc,10,9),'rap:FreeSupport');
            tc.verifyError(@() changed(tc,6,10),'rap:FreeSupport');
        end

        function rejectIncompleteSearch(tc)
            tc.verifyError(@() changed(tc,2,3),'rap:FreeTrials');
            tc.verifyError(@() changed(tc,1,4),'rap:FreeTrials');
            tc.verifyError(@() changed(tc,2,5),'rap:FreeTrials');
            tc.verifyError(@() changed(tc,3,11),'rap:FreeTrials');
        end

        function rejectStopAndTarget(tc)
            tc.verifyError(@() changed(tc,10,6),'rap:FreeStop');
            tc.verifyError(@() changed(tc,1,7),'rap:FreeLayout');
            tc.verifyError(@() changed(tc,1,8),'rap:RepairTiming');
        end

        function invalidCounts(tc)
            tc.verifyError(@() rap.repairBound(3,4,1,0),'rap:RepairBound');
            tc.verifyError(@() rap.repairBound(3,0,0,0),'rap:RepairBound');
            tc.verifyError(@() rap.repairBound(3,1,2.5,1),'rap:RepairBound');
            tc.verifyError(@() rap.repairBound(3,1,0,2),'rap:RepairBound');
            tc.verifyError(@() rap.repairBound([2 3],1,0,1),'rap:RepairBound');
        end

        function rejectIncorrectBound(tc)
            q = tc.Input;
            q.lower_bound(1) = "10";
            tc.verifyError(@() rap.repairPanel(q,rap.analysisPlan()),'rap:FigureInput');
        end

        function keepEveryLocalHandoff(tc)
            a = tc.Panel;
            tc.verifyEqual([a.pairs.E4.n a.pairs.E4Moves.n],[4 6]);
            tc.verifyEqual(a.summary(2,5:8),[6 6 1 0]);
            tc.verifyEqual(a.summary(2,13:15),[5 0 1]);
            tc.verifyEqual(a.summary(26,5:8),[36 36 6 0]);
            tc.verifyEqual(a.pairs.E4Moves.mean,-4,'AbsTol',1e-12);
        end

        function rejectExcludedLocal(tc)
            q = tc.Input;
            q.lower_charged(1) = "unavailable";
            tc.verifyError(@() rap.repairPanel(q,rap.analysisPlan()),'rap:FigureInput');
            q = tc.Input;
            q.lower_difference(1) = "-7";
            tc.verifyError(@() rap.repairPanel(q,rap.analysisPlan()),'rap:FigureInput');
        end

        function amendedPlan(tc)
            q = rap.analysisPlan();
            tc.verifyEqual(q.rebuildAmendment.number,3);
            tc.verifyEqual([q.primary.E4.confidence q.primary.E4Moves.confidence],[.975 .975]);
            tc.verifyEqual([string(q.primary.E4.second) string(q.primary.E4Moves.second)], ...
                ["rebuildFree" "fullRebuildBound"]);
            tc.verifyEqual([q.primary.E4.seed q.primary.E4Moves.seed],[20275004 20275004]);
            tc.verifyEqual([q.primary.E4.requested q.primary.E4Moves.requested],[1 1]);
            tc.verifyTrue(q.rebuildAmendment.transportCountOnly);
        end

        function originalOption(tc)
            order = rap.pilotBoxes([300 200 150 5 1;300 200 150 5 1;300 200 150 5 1],1);
            a = rap.repairExperiment(order,1);
            b = rap.repairExperiment(order,1,false,true);
            tc.verifyEqual(a,stripFree(b));
            tc.verifyFalse(isfield(b.cases(1).plans,'rebuildAmple'));
            tc.verifyError(@() rap.repairExperiment(order,1,true,true),'rap:RepairInput');
            tc.verifyError(@() rap.repairExperiment(order,1,false,1),'rap:RepairInput');
        end
    end
end

function [free,inputs,existing] = trials(bank)
for i = 1:numel(bank)
    ids = reshape(bank(i).ids,1,[]);
    [existing{i},inputs(i)] = rap.repairExample(bank(i).rows,ids,i==2);
    free(i) = rap.rebuildFree(inputs(i));
end
end

function b = stripFree(b)
for i = 1:numel(b.cases)
    b.cases(i).plans = rmfield(b.cases(i).plans,'rebuildFree');
end
b.cases = rmfield(b.cases,{'comparison','localReason'});
end

function count = checkAll(plans,base,examples)
for count = 1:numel(examples)
    x = plans(count);
    y = examples(count).free;
    assert(x.stage==string(y.stage) && x.reason==string(y.reason));
    for key = ["trace" "moves" "seconds" "minMarginMm" "manual" "restoreFailed" "added" "targets" "trials"]
        a = x.(key);
        b = y.(key);
        if isvector(b) && isrow(a)
            b = b(:).';
        end
        assert((isempty(a) && isempty(b)) || (isequal(size(a),size(b)) && all(abs(a-b)<=1e-7,'all')));
    end
    local = base{count}.local;
    assert(isequal(rap.repairBound(numel(examples(count).rows)/8,numel(examples(count).ids), ...
        local.moves,local.manual),examples(count).comparison));
end
end

function changed(tc,i,fault)
q = tc.Actual(i);
switch fault
    case 1
        q.trials(1,4) = 1;
    case 2
        q.trials(end,4) = 4;
    case 3
        q.trials(1,:) = [];
    case 4
        q.trials(1,6) = 9;
    case 5
        q.trials(1,7) = 0;
    case 6
        q.reason = "pick";
    case 7
        q.targets(1,3) = q.targets(1,3)+20;
    case 8
        q.trace(1,8) = q.trace(1,8)+1;
    case 9
        q.trials(end+1,:) = [8 2 1 4 1 1 6];
    case 10
        q.trials(5,4) = 4;
    case 11
        q.trials = [q.trials(1,:);1 1 1 2 2 6 2;q.trials(2:end,:)];
end
rap.auditFree(rap.recallStation(),tc.Ledgers(i).boxes,tc.Evidence(i).ids(:).',q);
end

function t = mixed()
t = table(repmat("1",6,1),'VariableNames',{'pallets'});
names = ["rebuild" "rebuildFree" "restore" "local" "rebuildAmple"];
for key = ["lower_" "middle_" "upper_" "pair_" "triple_" "batch_"]
    n = 5;
    r = 1+double(key=="pair_" || key=="batch_")+2*double(key=="triple_");
    bound = 2*n-r;
    t.(key+"request") = repmat(join(string([1 1:r]),"/"),6,1);
    t.(key+"n") = repmat(string(n),6,1);
    t.(key+"r") = repmat(string(r),6,1);
    t.(key+"bound") = repmat(string(bound),6,1);
    t.(key+"charged") = string([bound+1;repmat(4,5,1)]);
    t.(key+"difference") = string([1;repmat(4-bound,5,1)]);
    for k = 1:5
        col = key+names(k);
        t.(col+"_stage") = repmat("none",6,1);
        t.(col+"_reason") = repmat("none",6,1);
        t.(col) = strings(6,1);
        for i = 1:6
            stop = (i==1 && ismember(k,[3 4])) || (i==2 && ismember(k,[1 2 5]));
            m = bound;
            if k==3 || k==4
                m = 4;
            end
            if stop
                m = 1;
                t.(col+"_stage")(i) = "refill";
                t.(col+"_reason")(i) = "place";
            end
            t.(col)(i,1) = join(string([m 10*k+i 0 double(stop) 80 0]),"/");
        end
        t.(names(k)+"Handoffs") = string(6*double(t.(col+"_stage")~="none"));
    end
end
t.available = repmat("6",6,1);
t.localFreePairs = ["0";"0";"6";"6";"6";"6"];
end
