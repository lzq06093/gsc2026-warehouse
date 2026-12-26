classdef flowGateTest < matlab.unittest.TestCase
    % Fixed synthetic sources only. No materialization of a gate partition.
    properties
        Rows
        Controls
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Controls = jsondecode(fileread(fullfile(here,'fixtures','flow_gate.json'),Encoding="UTF-8"));
            tc.Rows = examples(tc.Controls);
        end
    end
    methods (Test)
        function selection(tc)
            source = synthetic();
            [a,o,p] = rap.flowScenario(source,20,"gate");
            tc.verifyEqual(p.ranks,[58 59 60 1 2]);
            tc.verifyEqual([a.knownS],3600*ones(1,5));
            tc.verifyEqual([a.dueS],9000:1800:16200);
            tc.verifyEqual(sort([a.arrivalS]),10:10:100);
            tc.verifyEqual(numel(o.labels),4);
            tc.verifyEqual(string({o.labels.problem}),["unreadable" "mismatch" "unreadable" "mismatch"]);
            [~,labels,~] = rap.flowScenario(rejected(source),20,"gate");
            tc.verifyEqual(string({labels.labels.boxId}),["O03-001" "O05-002" "O05-001" "O04-001"]);
            [~,o,p] = rap.flowScenario(source(1:50),17,"rehearsal");
            tc.verifyEqual(p.ranks,31:35);
            tc.verifyEqual(o.stops(:,2:3),[600 120;1200 180;1800 240]);
            [~,~,p] = rap.flowScenario([source source],20,"repeat");
            tc.verifyEqual(p.ranks,[118 119 120 61 62]);
            tc.verifyEqual(p.seed,20271200);
            tc.verifyEqual(p.seed+201,20271401);
            tc.verifyEqual(capped(source),[1 2 3 4 5]);
        end

        function dwell(tc)
            W = tiny();
            tc.verifyEqual(rap.flowDwell(W,0),[1 1 0 10;1 2 10 38;1 4 38 50; ...
                1 3 92 141;1 4 150 162;1 5 162 170;1 6 190 210;1 7 210 300]);
            tc.verifyEqual(rap.flowDwell(W,206),[1 6 206 210;1 7 210 300]);
            tc.verifyEqual(rap.flowDwell(W,207),[1 7 210 300]);
            tc.verifyEmpty(rap.flowDwell(W,297));
        end

        function choiceAndFallback(tc)
            w = [1 3 0 4;2 3 5 12;3 3 8 21;4 3 0 3];
            prior = [3 3 1 0 4 2 1 1];
            x = rap.flowSelect(w,[1 1 2 3],"sealed",prior,123);
            tc.verifyEqual(x,[7 3 3 8 21 14 1 1]);
            x = rap.flowSelect([2 5 20 28;3 5 25 31],[1 2 3],"robot",[1 1 1 0 48 24 1 1],123);
            tc.verifyEqual(x,[4 5 3 25 31 28 1 1]);
            z = rap.flowSelect([1 5 9 50;2 5 1 9],[1 1],"feed",[5 5 1 0 6 3 1 1],123);
            tc.verifyEqual(z,[5 5 2 1 9 5 1 1]);
            tc.verifyError(@() rap.flowSelect(w,[1 2 3 4],"feed",[1 1 3 0 60 30 1 1],123),'rap:FlowGateInput');
        end

        function controls(tc)
            tc.verifyEqual([tc.Rows.index],[1 3 8 17 19]);
            tc.verifyTrue(all([tc.Rows.matched]));
            tc.verifyEqual(checkRuns(tc.Rows),5);
            tc.verifyEqual(tc.Rows(5).data.report.orders(3).state,"Empty");
            tc.verifyEqual(tc.Rows(5).data.report.orders(3).problems,2);
            tc.verifyFalse(tc.Rows(5).data.conditions(1));
            tc.verifyGreaterThan(tc.Rows(3).data.checks.poses,0);
            tc.verifyEqual(tc.Rows(2).data.choices,[1 1 9 0 90 45 10 9]);
            tc.verifyEqual(tc.Rows(3).data.choices,[6 6 9 3817 3837 3827 5 5]);
        end

        function mutations(tc)
            tc.verifyEqual(damage(tc.Rows),6);
            tc.verifyFalse(rap.flowCrosscheck(tc.Rows(2).data,tc.Controls.cases(1)));
        end

        function checkpointVerdict(tc)
            rows = repeatScenario(tc.Rows(1));
            verdict = rap.flowVerdict(rows);
            tc.verifyTrue(verdict.qualified);
            rows(10).matched = false;
            rows(10).data.conditions(6) = false;
            verdict = rap.flowVerdict(rows);
            tc.verifyFalse(verdict.qualified);
            tc.verifyEqual(verdict.failed,10);
            tc.verifyError(@() rap.flowVerdict(rows(2:end)),'rap:FlowGateInput');
        end

        function probeFailures(tc)
            a = rap.probeS9("f01","",@broken,struct());
            b = rap.probeS9("f21","",@synthetic,struct());
            tc.verifyEqual([a.status b.status],["failed" "failed"]);
            tc.verifyTrue(contains(a.diagnostic,"test:Broken"));
            tc.verifyError(@() rap.flowScenario(synthetic(),1,"other"),'rap:FlowGateInput');
        end
    end
end

function o = synthetic()
x = struct('orderId',"example",'destination',"Test",'boxCount',2,'firstBox',1,'articles',"Test", ...
    'articleIndex',[1;1],'dimensionsMm',[300 200 150;300 200 150],'weightKg',[3;3]);
o = repmat(rap.makeOrder(x,"example",51,0.03),1,60);
for k = 1:60
    o(k) = rap.makeOrder(x,"example",50+k,0.03);
end
end

function o = rejected(o)
o(58).boxes(1).weightKg = 100;
o(58).boxes(2).weightKg = 100;
end

function y = capped(o)
for j = 1:5
    o(j).boxes = repmat(o(j).boxes(1),1,90);
end
[in,~,p] = rap.flowScenario(o,1,"gate");
assert(numel(in)==4 && isequal(p.removed,5));
y = [p.ranks p.removed];
end

function x = broken()
error('test:Broken','Injected source failure.');
end

function rows = examples(data)
source = synthetic();
for j = 1:numel(data.cases)
    ref = data.cases(j);
    rec = rap.probeS9(compose("f%02d",ref.plan.index),"",@() source,ref);
    assert(rec.status=="passed",'test:FlowProbe','Case %d %s',ref.plan.index,rec.diagnostic);
    rows(j) = rec.details;
    assert(rows(j).matched,'test:Crosscheck','Different %s in %d.',rows(j).difference,j);
end
end

function rows = repeatScenario(row)
rows = repmat(row,1,20);
for k = 1:20
    rows(k).index = k;
    rows(k).data.plan.index = k;
end
end

function n = checkRuns(rows)
for row = rows
    d = row.data;
    % In tiny scene 19 both O03 labels fail. Empty is excused only for recalls.
    expected = [row.index~=19 true true true true true];
    assert(isequal(d.conditions,expected) && isempty(d.checks.issues),'test:Gate','Scenario %d: %s', ...
        row.index,mat2str(double(d.conditions)));
    assert(d.checks.replayed==numel(d.calls) && d.checks.events==numel(d.events));
end
n = numel(rows);
end

function n = damage(rows)
labels = ["unfinished" "duplicate" "unstable" "handoff" "ordinary exception" "changed log"];
for k = 1:6
    d = rows(1).data;
    matched = true;
    switch k
        case 1
            d.checks.queueEmpty = false;
        case 2
            d.checks.duplicate = 1;
        case 3
            d.checks.unstable = 1;
        case 4
            d = rows(2).data;
            d.requests(1).state = "HandedToHuman";
        case 5
            d.states(1) = "Returned";
            d.where(1) = "RET";
        case 6
            original = jsondecode(jsonencode(d));
            d.events(1) = d.events(1)+"-corrupt";
            matched = rap.flowCrosscheck(d,original);
    end
    outcome = rap.flowCondition(d,matched);
    fprintf('V35_DAMAGE %d %s %s\n',k,labels(k),mat2str(double(outcome)));
    assert(isequal(find(~outcome),k));
end
n = numel(labels);
end

function W = tiny()
W.map = rap.warehouseMap("islands");
W.ids = "O01-001";
W.timeS = 300;
W.deckLog = struct('timeS',210,'why',"closed",'palletId',"O01-P01",'boxes',struct('boxId',"O01-001"));
times = [0 10 28 38 50 92 141 150 162 172 190 210 300];
types = ["BoxArrival" "BoxArrival" repmat("TaskCompletion",1,11)];
kinds = ["" "" "Unload" "Pick" "Drop" "Shelve" "Retrieve" "Pick" "Drop" "Scan" "Place" "Place" "Load"];
places = ["HOLD" "IN-1" "B1" "R1" "K1-IN" "K1-01-1" "K1-OUT" "R1" "F1-1" "F1-1" "O01-P01" "O01-P01" "TRUCK"];
for k = 1:numel(times)
    W.log(k) = struct('timeS',times(k),'type',types(k),'kind',kinds(k),'place',places(k), ...
        'palletId',"O01-P01",'boxId',"O01-001",'outcome',"done");
end
W.log(1).boxId = "";
W.log(1).type = "OrderArrival";
W.log(2).outcome = "accepted";
W.log(12).boxId = "";
W.log(12).kind = "NewPallet";
W.log(13).boxId = "";
end
