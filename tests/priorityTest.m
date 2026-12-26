classdef priorityTest < matlab.unittest.TestCase
    % Queue decisions, priority evidence and independent island replay.
    properties
        Rows
        Runs
        In
        Options
    end
    methods (TestClassSetup)
        function controls(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            raw = jsondecode(fileread(fullfile(here,'fixtures','priority.json'),Encoding="UTF-8"));
            [tc.Rows,tc.Runs,tc.In,tc.Options] = loadControls(raw.cases);
        end
    end
    methods (Test)
        function inputs(tc)
            m = rap.warehouseMap("islands");
            in = tc.In{1};
            o = tc.Options{1};
            tc.verifyError(@() rap.openWarehouse(rap.warehouseMap(),in,o),'rap:WarehouseInput');
            o.priority = 1;
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.priority = [false true];
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.priority = true;
            in(3).class = "express";
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            in(3).class = ["urgent" "normal"];
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            in(3).class = string(missing);
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.priority = false;
            tc.verifyFalse(isfield(rap.openWarehouse(m,in,o),'levels'));
        end

        function allNormal(tc)
            o = tc.Options{6};
            in = tc.In{6};
            m = rap.warehouseMap("islands");
            a = tc.Runs{6};
            b = rap.runWarehouse(m,rmfield(in,'class'),o);
            o.priority = false;
            c = rap.runWarehouse(m,in,o);
            tc.verifyTrue(same(a,b) && same(a,c));
            tc.verifyFalse(isfield(a,'promotions'));
            in(1).class = "urgent";
            tc.verifyTrue(same(a,rap.runWarehouse(m,in,o)));
        end

        function waitingOrder(tc)
            w.orders = struct('orderId',{"A","B","C"},'dueS',{1800,3600,5400});
            w.pallets = struct('orderId',{"A","B","C"});
            w.waiting = [1 2 3];
            w.levels = [4 3 1];
            w.lexical = [1 2 3];
            tc.verifyEqual(rap.priorityOrder(w).waiting,[3 2 1]);
            w.waiting = [1 3 2 1];
            w.levels = [1 1 1];
            w.orders(3).dueS = 3600;
            tc.verifyEqual(rap.priorityOrder(w).waiting,[1 1 2 3]);
        end

        function deadline(tc)
            m = rap.warehouseMap("islands");
            [at,last] = rap.priorityForecast(m,1103,1800,1,1);
            tc.verifyEqual([at last],[1200 1200]);
            a = timed(m,1103);
            b = timed(m,1104);
            tc.verifyEqual([a.levels b.levels],[2 1]);
            tc.verifyEmpty(a.promotions);
            tc.verifyEqual([b.promotions.estimatedS b.promotions.latestS],[1201 1200]);
            tc.verifyEqual(rap.priorityStep(b,[]).promotions,b.promotions);
            b.timeS = 1200;
            tc.verifyEqual(rap.priorityStep(b,[]).levels,1);
            tc.verifyEqual(rap.priorityForecast(m,1060,1800,4,4),1207);
        end

        function stocks(tc)
            d = tc.Rows{1};
            tc.verifyEqual(d.report.priority.promotions,"3600|O04|3730|3000");
            tc.verifyEqual(d.report.priority.admissions(1:3), ...
                ["3600|1|O04-P01" "3600|2|O03-P01" "3600|3|O05-P01"]);
            tc.verifyEqual(d.report.priority.levels,[4 4 1 1 3]);
            w = tc.Runs{1};
            tc.verifyEqual([w.log([w.log.kind]=="Load").palletId], ...
                ["O04-P01" "O03-P01" "O05-P01" "O01-P01" "O02-P01"]);
            tc.verifyEqual(tc.Rows{2}.report.priority.admissions(3),"3600|3|O03-P01");
            tc.verifyEmpty(tc.Runs{2}.promotions);
        end

        function exceptions(tc)
            tc.verifyEqual(tc.Rows{3}.conditions,[true true true true false true]);
            tc.verifyNotEmpty(tc.Rows{3}.stops);
            tc.verifyNotEmpty(tc.Rows{4}.requests);
            tc.verifyNotEmpty(tc.Rows{5}.requests);
            tc.verifyEqual(tc.Rows{5}.report.priority.promotions,"138|O04|308|-600");
            tc.verifyTrue(all(tc.Rows{5}.conditions));
        end

        function replay(tc)
            tc.verifyEqual(damage(tc.Runs{1},tc.In{1},tc.Options{1}),12);
        end

        function overhead(tc)
            tc.verifyEqual(picture(tc.Runs{1}),[3 3 3]);
        end
    end
end

function [d,w,in,o] = loadControls(rows)
for k = 1:numel(rows)
    [d{k},w{k},in{k},o{k}] = rap.prioritySynthetic(rows(k));
    assert(isequal(d{k}.conditions,[true true true true k~=3 true]));
end
end

function yes = same(a,b)
yes = isequaln(a.log,b.log) && isequaln(a.jobs,b.jobs) && isequaln(a.deckLog,b.deckLog) && ...
    isequaln(a.paths,b.paths) && isequaln(rap.warehouseReport(a),rap.warehouseReport(b));
end

function w = timed(m,t)
w.orders = struct('orderId',"T",'dueS',1800,'state',"Released");
w.map = m;
w.waiting = 1;
w.known = true;
w.timeS = t;
w.lanes = zeros(1,m.armCount);
w.feed = zeros(1,numel(m.feeds));
w.pallets = struct('orderId',"T");
w.sequence = {1};
w = rap.prioritySetup(w,struct('class',"timed"),struct('priority',true));
w = rap.priorityStep(w,[]);
end

function k = damage(run,in,o)
messages = ["priority admission" "missing promotion" "level reversal" "priority truck order" ...
    "interrupted deck" "urgent rack precedence" "priority queue" "promotion calculation" "unearned promotion" ...
    "active priority" "supply priority" "missing offers"];
for k = 1:numel(messages)
    W = run;
    i = find(W.priorityTrace.history(:,1)==3600,1);
    switch k
        case 1
            W.priorityTrace.admissions(1,3) = 4;
        case 2
            W.promotions(1) = [];
        case 3
            W.priorityTrace.history(i+1,5) = 2;
        case 4
            loads = find([W.log.kind]=="Load",2);
            W.log(loads(1)).palletId = W.log(loads(2)).palletId;
        case 5
            W.priorityTrace.history(i+1,2+numel(in)) = 4;
        case 6
            j = find([W.log.kind]=="Retrieve",1);
            W.log(j).boxId = "O01-002";
        case 7
            W.priorityTrace.history(i,end-4) = 0;
        case 8
            W.promotions(1).estimatedS = 3731;
        case 9
            W.promotions(2) = W.promotions(1);
        case 10
            W.priorityTrace.active{i} = fliplr(W.priorityTrace.active{i});
        case 11
            j = find(W.priorityTrace.history(:,1)==3642,1);
            W.priorityTrace.transfers{j} = flipud(W.priorityTrace.transfers{j});
        case 12
            j = find(W.priorityTrace.history(:,1)==3642,1);
            W.priorityTrace.transfers{j} = zeros(0,2);
    end
    problems = rap.auditIslands(W.map,in,o.recalls,o.labels,W);
    assert(any(contains(problems,messages(k))),'test:Priority','Mutation %d got %s',k,join(problems));
    fprintf('V38_DAMAGE %d %s\n',k,problems(1));
end
end

function counts = picture(W)
s = rap.warehouseScene(W,[0 3600 3700 W.timeS]);
assert(isempty(s(1).priority.waiting));
assert(isequal(s(2).priority.waiting,["O01-P01" "O02-P01"]));
h = rap.drawWarehouse(W.map,[W.orders.orderId],s(2));
cleanup = onCleanup(@() close(h.figure));
assert(isequal(string({h.service.mark.Marker}),["^" "diamond" "square"]));
assert(h.service.next(1).String=="O01-P01" && h.service.promoted.String=="1");
counts = arrayfun(@(x) numel(x.UserData),h.service.mark);
h = rap.drawWarehouse(W.map,[W.orders.orderId],s(3),h);
h = rap.drawWarehouse(W.map,[W.orders.orderId],s(4),h);
assert(all(arrayfun(@(x) isempty(x.XData),h.service.mark)) && h.service.next(1).String=="-");
end
