classdef orderChangeTest < matlab.unittest.TestCase
    % Hand-checked ownership boundaries and independent replay failures.
    properties
        D
        W
        I
        O
    end
    methods (TestClassSetup)
        function load(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            raw = jsondecode(fileread(fullfile(here,'fixtures','order_change.json'),Encoding="UTF-8"));
            [tc.D,tc.W,tc.I,tc.O] = examples(raw.cases);
        end
    end
    methods (Test)
        function input(tc)
            m = rap.warehouseMap("islands");
            o = tc.O{6};
            in = tc.I{6};
            o.changes.timeS = 349;
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.changes.timeS = 350;
            o.changes.kind = "class";
            o.changes.value = "urgent";
            o.priority = false;
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.priority = true;
            o.changes.value = "unknown";
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.changes.kind = "cancel";
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.changes.kind = "drop";
            o.changes.value = "missing";
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.changes.kind = "due";
            o.changes.value = -1;
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.changes.value = 5.4;
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
        end

        function inbound(tc)
            tc.verifyEqual(first(tc.W(1:6)),repmat("kept",1,6));
            tc.verifyEqual(tc.W{6}.boxes(1).state,"Stored");
            tc.verifyEqual(tc.D{5}.report.changes.kept,"O01-001");
            tc.verifyEqual(tc.D{5}.report.orders.shipped,2);
            tc.verifyTrue(any(endsWith(tc.D{5}.events,"|redirected")));
            tc.verifyEqual(tc.D{25}.report.changes.keptCount,1);
            tc.verifyEqual(tc.D{25}.report.reroutes,1);
            tc.verifyEqual(tc.W{25}.jobs.kind,"Store");
            tc.verifyEqual(tc.W{27}.jobs.kind,"Return");
            tc.verifyEqual(tc.W{27}.changeLog.outcome,"returned");
        end

        function outbound(tc)
            tc.verifyEqual(first(tc.W(7:13)),repmat("returned",1,7));
            tc.verifyEqual(tc.D{7}.where(1),"RET");
            tc.verifyEqual(tc.D{9}.where(1),"RET");
            tc.verifyTrue(startsWith(tc.D{10}.where(1),"Q"));
            tc.verifyEqual(tc.W{10}.problems.reason,"dropped");
            tc.verifyEqual(tc.W{11}.problems.reason,"dropped");
            tc.verifyEqual(tc.W{12}.problems.reason,"dropped");
            tc.verifyEqual(tc.D{12}.report.problems.dropped,1);
            tc.verifyEqual(tc.D{12}.report.recalls.accepted,0);
            tc.verifyEqual(tc.D{12}.report.orders.returned,0);
            tc.verifyEmpty(tc.W{12}.requests);
        end

        function loading(tc)
            tc.verifyEqual(tc.W{13}.changeLog.timeS,1259);
            tc.verifyEqual(tc.W{13}.changeLog.outcome,"returned");
            tc.verifyEqual(tc.D{13}.report.orders.shipped,2);
            tc.verifyEqual(tc.W{14}.changeLog.timeS,1260);
            tc.verifyEqual(tc.W{14}.changeLog.outcome,"tooLate");
            tc.verifyEqual(tc.D{14}.report.orders.shipped,3);
            tc.verifyEqual([tc.W{20}.changeLog.outcome],repmat("tooLate",1,3));
            tc.verifyEqual(tc.W{20}.orders.state,"Shipped");
        end

        function precedence(tc)
            tc.verifyEqual(tc.W{15}.changeLog.outcome,"already");
            tc.verifyEqual(tc.W{15}.requests.state,"Completed");
            tc.verifyEqual([tc.W{18}.changeLog.outcome],["kept" "already"]);
            tc.verifyEqual(tc.W{23}.changeLog.outcome,"already");
            tc.verifyEqual(tc.W{24}.changeLog.outcome,"already");
            tc.verifyEqual(tc.D{24}.report.problems.mismatch,1);
            tc.verifyEqual(tc.D{24}.report.changes.droppedCount,0);
            tc.verifyEqual(tc.D{21}.report.changes.kept,["O01-002" "O01-003"]);
            tc.verifyEqual(tc.D{21}.report.expressCart.collected,1);
            tc.verifyTrue(any(contains(tc.D{21}.events,"|CartStay|")));
        end

        function retention(tc)
            tc.verifyEqual(tc.W{16}.requests.stage,"stored");
            tc.verifyEqual(tc.D{16}.report.recalls.completed,1);
            tc.verifyEqual(tc.D{16}.report.changes.keptCount,0);
            tc.verifyEqual(tc.W{16}.requests.endedS,479);
            tc.verifyEqual(tc.W{29}.requests.endedS,361);
            tc.verifyEqual(tc.W{29}.requests.state,"Completed");
            tc.verifyEqual(tc.W{29}.boxes(2).place,"RET");
        end

        function cancellation(tc)
            tc.verifyEqual(tc.W{17}.orders.state,"Cancelled");
            tc.verifyTrue(isnan(tc.W{17}.orders.shippedS));
            tc.verifyEqual(tc.D{17}.report.orders.departures,0);
            tc.verifyEqual(tc.D{17}.report.changes.keptCount,3);
            tc.verifyEqual([tc.W{17}.changeLog.outcome],["kept" "kept" "kept" "already" "already"]);
            tc.verifyEqual(tc.W{26}.changeLog(end).outcome,"already");
            tc.verifyEqual(tc.W{26}.orders.dueS,5400);
            tc.verifyEqual(tc.W{30}.changeLog(end).outcome,"already");
            tc.verifyEqual(tc.W{30}.orders(2).state,"Cancelled");
            tc.verifyFalse(any([tc.W{17}.log.kind]=="Load"));
        end

        function metadata(tc)
            d = tc.D{19};
            tc.verifyEqual(d.report.priority.promotions,"50|O01|160|-600");
            tc.verifyEqual([tc.W{19}.changeLog.outcome],["applied" "applied" "tooLate" "tooLate"]);
            tc.verifyEqual(d.report.orders.dueS,60);
            tc.verifyEqual(tc.D{21}.report.orders.dueS,4000);
            tc.verifyEqual(tc.D{28}.report.priority.levels,2);
            tc.verifyEqual(tc.D{28}.report.orders.dueS,7800);
            tc.verifyEqual(tc.D{28}.report.changes.classes,"timed");
            states = rap.warehouseScene(tc.W{28},[0 50 77]);
            tc.verifyEqual([states(1).priority.classes states(2).priority.classes],["normal" "timed"]);
            tc.verifyEqual([states(2).priority.levels states(3).priority.levels],[1 2]);
        end

        function defaultOff(tc)
            o = tc.O{22};
            m = rap.warehouseMap("islands");
            in = tc.I{22};
            a = tc.W{22};
            b = rap.runWarehouse(m,in,rmfield(o,'changes'));
            tc.verifyEqual(a.log,b.log);
            tc.verifyEqual(a.jobs,b.jobs);
            tc.verifyEqual(a.paths,b.paths);
            tc.verifyEqual(a.deckLog,b.deckLog);
            tc.verifyEqual(rap.warehouseReport(a),rap.warehouseReport(b));
            tc.verifyFalse(isfield(a,'edit'));
            o.priority = false;
            o.heavyZone = false;
            o.changes = tc.O{17}.changes(1);
            c = rap.runWarehouse(m,in,o);
            tc.verifyEmpty(rap.auditIslands(c.map,in,o.recalls,o.labels,c));
            tc.verifyEqual(c.orders.state,"Cancelled");
        end

        function audit(tc)
            tc.verifyEqual(corrupt(tc.W,tc.I,tc.O),10);
        end
    end
end

function [d,w,in,o] = examples(rows)
for k = 1:numel(rows)
    [d{k},w{k},in{k},o{k}] = rap.changeSynthetic(rows(k));
    assert(all(d{k}.conditions),'test:ChangeFlow','Case %d conditions %s',k,mat2str(d{k}.conditions));
    assert(isempty(rap.validateWarehouse(w{k})));
end
end

function result = first(rows)
result = strings(size(rows));
for j = 1:numel(rows)
    result(j) = rows{j}.changeLog(1).outcome;
end
end

function j = corrupt(runs,inputs,opts)
control = [7 17 14 17 16 5 19 19 18 17];
messages = ["removed shipment" "slot identity or occupancy" "change outcome" "order still waiting" ...
    "change outcome" "change outcome" "final order metadata" "level reversal" "change outcome" "cancelled state"];
for j = 1:numel(control)
    k = control(j);
    w = runs{k};
    o = opts{k};
    switch j
        case 1
            w.boxes(1).state = "Shipped";
        case 2
            ix = find([w.log.kind]=="Shelve",2);
            w.log(ix(2)).place = w.log(ix(1)).place;
        case 3
            w.changeLog(1).outcome = "returned";
        case 4
            w.changeTrace.states(1) = "Released";
        case 5
            w.changeLog(1).outcome = "already";
        case 6
            w.changeLog(1).outcome = "returned";
        case 7
            w.changeTrace.dueS(1) = 9000;
        case 8
            z = find(w.priorityTrace.history(:,1)==50,1);
            w.priorityTrace.history(z,2) = 2;
        case 9
            w.changeLog(2).outcome = "kept";
        case 10
            w.orders(1).state = "Expected";
    end
    if j==1 || j==10
        problems = rap.validateWarehouse(w);
    else
        problems = rap.auditIslands(w.map,inputs{k},o.recalls,o.labels,w);
    end
    assert(any(contains(problems,messages(j))),'test:ChangeAudit','Mutation %d got %s',j,join(problems));
    fprintf('V40_DAMAGE %d %s\n',j,problems(1));
end
end
