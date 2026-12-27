classdef faultTest < matlab.unittest.TestCase
    % Synthetic observations, threshold ties and corrupt independent receipts.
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
            a = jsondecode(fileread(fullfile(here,'fixtures','faults.json'),Encoding="UTF-8"));
            [tc.D,tc.W,tc.I,tc.O] = controls(a.cases);
        end
    end
    methods (Test)
        function validation(tc)
            tc.verifyEqual(invalid(tc),20);
        end

        function handoff(tc)
            d = tc.D{26};
            tc.verifyEqual(d.report.faults.restart,"29|R1|O01-001|0");
            tc.verifyEqual(d.report.faults.reassignments,"29|R1|O01-001|Supply|F1-1");
            tc.verifyEqual(d.jobs,"Supply|2|O01-001|6|1|3|14|29|42|66|B1|F1-1");
            tc.verifyEqual(tc.D{1}.report.faults.reassignments,"29|R1|O01-001|Store|K1-IN");
            tc.verifyEqual(tc.W{1}.jobs(1).toPlace,"K1-IN");
            tc.verifyEqual(tc.W{1}.jobs(1).assignedS,29);
            tc.verifyEqual(tc.W{1}.jobs(1).robot,2);
        end

        function interruption(tc)
            tc.verifyEqual(tc.D{2}.report.faults.handling,"641|R1|O01-001|HOLD");
            tc.verifyEqual(tc.D{2}.report.orders.shipped,2);
            tc.verifyEqual(tc.D{14}.report.faults.retired,"R1");
            tc.verifyEmpty(tc.D{14}.report.faults.reassignments);
            tc.verifyEqual(tc.D{14}.report.orders.withHuman,1);
            tc.verifyEqual(tc.D{21}.report.faults.restart,"41|R1|O01-001|405");
            tc.verifyEqual(tc.D{21}.report.orders.shipped,3);
            tc.verifyEqual(tc.W{22}.requests.state,"HandedToHuman");
            tc.verifyEqual(tc.W{22}.requests.endedS,641);
        end

        function intake(tc)
            tc.verifyEqual(tc.D{10}.report.faults.calls.intake,0);
            tc.verifyEqual(tc.D{3}.report.faults.calls.intake,0);
            tc.verifyEqual(tc.D{4}.report.faults.calls.intake,1);
            tc.verifyEqual(tc.D{4}.report.faults.handling,"615|U1|O01-001|IN-2");
            tc.verifyEqual(tc.D{17}.report.faults.manualMoves,3);
            tc.verifyEqual(tc.D{17}.report.orders.shipped,2);
            tc.verifyEqual(tc.D{13}.report.faults.restart,"15|U2|O01-001|75");
        end

        function rack(tc)
            q = tc.D{5}.report.faults;
            tc.verifyEqual(q.calls.rack,1);
            tc.verifyEqual(q.handling,"725|K1|O01-001|K1-OUT");
            tc.verifyEqual(q.restart,"65|K1|O01-001|600");
            tc.verifyEqual(tc.D{28}.report.faults.calls.rack,1);
            tc.verifyEqual(tc.D{28}.report.faults.manualMoves,0);
            tc.verifyTrue(tc.D{28}.report.heavyZone.heavyOrders);
            tc.verifyTrue(any(tc.D{28}.report.faults.downtime=="K8|603"));
        end

        function split(tc)
            tc.verifyEqual(tc.D{7}.report.faults.calls.outbound,0);
            tc.verifyEqual(tc.D{7}.where,repmat("O01-P01",1,3));
            tc.verifyEqual(tc.D{6}.report.faults.calls.outbound,1);
            tc.verifyEqual(tc.D{6}.where,["O01-P01" "O01-P02" "O01-P02"]);
            tc.verifyEqual(tc.D{27}.report.faults.restart,"145|A1|O01-002|600");
            tc.verifyEqual(tc.D{27}.report.heavyZone.admissions,["38|1|O01-P01" "745|2|O01-P02"]);
            tc.verifyEqual(tc.D{27}.jobs(end),"Supply|1|O01-002|4|14|9|14|745|770|783|F1-2|F2-1");
            tc.verifyEqual(tc.D{27}.where,["O01-P01" "O01-P02"]);
        end

        function retrieval(tc)
            tc.verifyEqual(tc.W{12}.requests.state,"Completed");
            tc.verifyEqual(tc.W{18}.requests.state,"HandedToHuman");
            tc.verifyEqual(tc.D{18}.report.faults.manualMoves,3);
            tc.verifyEqual(tc.W{19}.requests.state,"Completed");
            tc.verifyEqual(tc.D{19}.report.faults.restart,"315|A1|O01-P01|35");
            tc.verifyEqual(tc.D{20}.report.faults.restart,"154|A1|O01-002|70");
            tc.verifyEqual(tc.D{23}.report.faults.held,"O02-003");
            tc.verifyEqual(tc.D{24}.report.faults.held,"O01-003");
            tc.verifyEqual(tc.D{25}.report.faults.held,"O02-002");
            tc.verifyEqual(tc.D{25}.report.changes.records,"17|O02|drop|O02-002|kept");
            tc.verifyEmpty(tc.D{25}.report.changes.kept);
            tc.verifyEqual(tc.D{25}.report.orders(2).withHuman,1);
        end

        function carrier(tc)
            tc.verifyEqual(tc.D{8}.report.faults.restart,"81|E1|O01-P01|75");
            tc.verifyEqual(tc.D{9}.report.faults.calls.cart,1);
            tc.verifyEqual(tc.D{9}.report.faults.retired,"E1");
            tc.verifyEqual(tc.D{9}.report.faults.manualMoves,3);
            tc.verifyEqual(tc.D{16}.report.faults.held,"O01-001");
            tc.verifyEqual(tc.D{16}.report.orders.shipped,2);
            tc.verifyFalse(all(tc.D{9}.conditions));
            tc.verifyEqual(tc.D{29}.report.faults.retired,"E1");
            tc.verifyEqual(tc.D{29}.report.orders(2).shipped,1);
        end

        function overlay(tc)
            s = rap.warehouseScene(tc.W{10},[31 50 110]);
            tc.verifyEmpty(s(1).faults.cells);
            tc.verifyEqual(s(2).faults.cells,[6 5]);
            tc.verifyEqual(nnz(s(2).faults.down),2);
            tc.verifyEmpty(s(3).faults.cells);
            a = rap.warehouseScene(tc.W{9},[680 681]);
            tc.verifyEqual([a(1).faults.calls a(2).faults.calls],[0 1]);
            tc.verifyTrue(a(2).faults.gone(end));
        end

        function noFaults(tc)
            o = rmfield(tc.O{15},{'outages','closures'});
            w = tc.W{15};
            m = rap.warehouseMap("islands");
            b = rap.runWarehouse(m,tc.I{15},o);
            tc.verifyEqual(b.log,w.log);
            tc.verifyEqual(b.jobs,w.jobs);
            tc.verifyEqual(b.paths,w.paths);
            tc.verifyEqual(b.deckLog,w.deckLog);
            tc.verifyEqual(rap.warehouseReport(b),rap.warehouseReport(w));
            tc.verifyFalse(isfield(b,'fault'));
            tc.verifyFalse(isfield(b.map,'blocked'));
        end

        function standalone(tc)
            m = rap.warehouseMap("islands");
            o = tc.O{27};
            o.priority = false;
            o.heavyZone = false;
            a = rap.runWarehouse(m,tc.I{27},o);
            tc.verifyEmpty(rap.auditIslands(a.map,tc.I{27},o.recalls,o.labels,a));
            tc.verifyEqual(a.orders.state,"Shipped");
            o.outages = [down("U1",20,90) down("U1",110,600)];
            b = rap.runWarehouse(m,tc.I{27},o);
            tc.verifyEmpty(rap.auditIslands(b.map,tc.I{27},o.recalls,o.labels,b));
            r = rap.faultReport(b);
            tc.verifyEqual(r.calls.intake,0);
            tc.verifyTrue(any(r.downtime=="U1|690"));
        end

        function recoveryAudit(tc)
            tc.verifyEqual(damage(tc),12);
        end
    end
end

function [d,w,in,o] = controls(rows)
for k = 1:numel(rows)
    [d{k},w{k},in{k},o{k}] = rap.changeSynthetic(rows(k));
    assert(all(d{k}.faultChecks),'test:Disruption','Failure %d %s',k,mat2str(d{k}.faultChecks));
    assert(isempty(rap.validateWarehouse(w{k})));
end
end

function a = down(name,start,len)
a = struct('unit',name,'startS',start,'lengthS',len);
end

function n = invalid(tc)
m = rap.warehouseMap("islands");
o = tc.O{28};
bad = {down("R9",10,40),down("E1",10,40),down("A1",-1,1),down("K2",15,0), ...
    down("U1",1,1.5),[down("U1",10,50) down("U1",59,2)], ...
    down("U2",3,Inf),down("A3",4,Inf),down("K8",0,Inf), ...
    arrayfun(@(i) down("R"+i,5,Inf),1:size(m.robots,1)), ...
    [down("U1",1,Inf) down("U2",2,Inf)],arrayfun(@(i) down("A"+i,0,Inf),1:m.armCount)};
for k = 1:numel(bad)
    o.outages = bad{k};
    tc.verifyError(@() rap.openWarehouse(m,tc.I{28},o),'rap:WarehouseInput');
end
o = tc.O{1};
o.stops = [1 120 30];
tc.verifyError(@() rap.openWarehouse(m,tc.I{1},o),'rap:WarehouseInput');
o = tc.O{11};
items = {m.robots(1,:),m.returns,m.intake(1,:),m.lanes(1,:),[0 1]};
for j = 1:numel(items)
    o.closures(1).cells = items{j};
    tc.verifyError(@() rap.openWarehouse(m,tc.I{11},o),'rap:WarehouseInput');
end
o.closures(1).cells = [5 4];
o.closures(2).cells = [6 5];
tc.verifyError(@() rap.openWarehouse(m,tc.I{11},o),'rap:WarehouseInput');
o = tc.O{8};
o.closures = struct('cells',[16 7],'startS',10,'lengthS',60);
tc.verifyError(@() rap.openWarehouse(m,tc.I{8},o),'rap:WarehouseInput');
n = numel(items)+numel(bad)+3;
end

function j = damage(tc)
cases = [1 1 4 6 5 8 2 2 6 4 5 1];
tags = ["unpicked task retained" "entry into closure" "rescue clock" "split prefix" ...
    "manual transfer duration" "restart delay" "retirement time" "terminal locations" ...
    "failed lane admission" "rescue clock" "completion during outage" "lost reserved destination"];
for j = 1:numel(cases)
    k = cases(j);
    w = tc.W{k};
    o = tc.O{k};
    switch j
        case 1
            w.faultLog.reassignments(1) = [];
        case 2
            route = w.paths{2};
            z = find(sum(abs(diff(route)),2)>0,1);
            w.map.closures = struct('cells',route(z+1,:),'startS',z-1,'lengthS',10);
        case 3
            item = find([w.log.kind]=="Rescue",1);
            w.log(item).timeS = w.log(item).timeS-1;
        case 4
            item = find([w.deckLog.why]=="faultSeal",1);
            w.deckLog(item).boxes = w.deckLog(1).boxes;
        case 5
            h = find([w.faultLog.history.kind]=="ManualRack",1);
            w.faultLog.history(h).finishS = w.faultLog.history(h).finishS+1;
        case 6
            w.faultLog.interrupted(1).delayS = 0;
        case 7
            w.faultLog.retiredAt(1) = Inf;
        case 8
            w.faultLog.finalPlaces(1) = "B1";
        case 9
            w.admitLog(end,2) = 1;
        case 10
            w.log(find([w.log.kind]=="Rescue",1)).outcome = "robot";
        case 11
            w.log(find([w.log.kind]=="ManualRack",1)).robotId = "K1";
        case 12
            w.faultLog.started(2).target = "K8-IN";
    end
    if j==2
        found = rap.auditTraffic(w.map,w);
    else
        found = rap.auditIslands(w.map,tc.I{k},o.recalls,o.labels,w);
    end
    assert(any(contains(found,tags(j))),'test:FaultAudit','Damage %d got %s',j,join(found));
    fprintf('V41_DAMAGE %d %s\n',j,found(1));
end
end
