classdef cartScanTest < matlab.unittest.TestCase
    % U2 selection, read boundaries, physical custody and label evidence.
    properties
        D
        W
        I
        O
    end
    methods (TestClassSetup)
        function controls(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            x = jsondecode(fileread(fullfile(here,'fixtures','cart_scan.json'),Encoding="UTF-8"));
            [tc.D,tc.W,tc.I,tc.O] = histories(x.cases);
        end
    end
    methods (Test)
        function first(tc)
            w = tc.W{1};
            q = reads(w);
            tc.verifyEqual([q.timeS],[12 14 16]);
            tc.verifyEqual([q.outcome],["again" "again" "unreadable"]);
            tc.verifyEqual([q.place],repmat("IN-2",1,3));
            tc.verifyEqual(w.problems.timeS,16);
            tc.verifyEqual(w.problems.palletId,"");
            tc.verifyEqual([w.log.timeS],[0 10 12 14 16 20 30 36 47 56 76 83 106 136 170 196 1200 1260 1800]);
            tc.verifyEqual(tc.D{1}.jobs,"Return|7|O01-001|17|1|2|14|36|47|83|B2|RET");
            tc.verifyEqual(tc.D{1}.where,["RET" "O01-P01" "O01-P01"]);
            r = tc.D{1}.report;
            tc.verifyEqual([r.orders.problems r.orders.returned r.orders.shipped r.orders.withHuman],[1 0 2 0]);
            tc.verifyEqual([r.problems.unreadable r.problems.pallets r.recalls.accepted],[1 0 0]);
            tc.verifyEqual([r.expressCart.scanS r.doorArms(2).busyS],[12 66]);
        end

        function noEmptyTrip(tc)
            d = tc.D{2};
            tc.verifyEqual(d.orderStates,"Empty");
            tc.verifyEqual(d.report.orders.releaseS,16);
            tc.verifyEmpty(d.report.expressCart.cycles);
            tc.verifyEmpty(d.decks);
            tc.verifyEmpty(d.requests);
            tc.verifyEqual(tc.D{6}.report.expressCart.claims,["0|O01" "48|O02"]);
            tc.verifyEqual(tc.D{6}.report.expressCart.cycles,"68|O02-P01|0");
            tc.verifyEqual(tc.D{6}.where,["RET" "RET" "RET" "O02-P01"]);
        end

        function externalAfterRejection(tc)
            a = tc.D{7};
            b = tc.D{8};
            tc.verifyEqual([a.requests.stage b.requests.stage],["problem" "problem"]);
            tc.verifyEqual([a.requests.endedS b.requests.endedS],[83 100]);
            tc.verifyEqual([a.report.orders.returned b.report.orders.returned],[0 0]);
            tc.verifyEqual([numel(a.jobs) numel(b.jobs)],[1 1]);
            tc.verifyEqual(a.jobs,tc.D{1}.jobs);
            tc.verifyEqual(b.jobs,a.jobs);
        end

        function interruptBeforeTerminal(tc)
            a = reads(tc.W{3});
            tc.verifyEqual([a.timeS],[12 14]);
            tc.verifyEqual([a.outcome],["again" "recall"]);
            tc.verifyEqual(tc.D{3}.requests.endedS,81);
            tc.verifyEmpty(tc.W{3}.problems);
            q = reads(tc.W{15});
            tc.verifyEqual([q.outcome],["again" "again" "recall"]);
            tc.verifyEqual(tc.D{15}.report.orders.returned,1);
            tc.verifyEmpty(tc.W{15}.problems);
            tc.verifyEqual(reads(tc.W{18}).outcome,"again");
            tc.verifyEqual(tc.D{18}.requests.endedS,79);
        end

        function repair(tc)
            a = reads(tc.W{4});
            b = reads(tc.W{16});
            c = reads(tc.W{17});
            tc.verifyEqual([a.timeS],[12 32 34]);
            tc.verifyEqual([b.timeS],[43 66 68]);
            tc.verifyEqual([c.timeS],[12 25 27]);
            tc.verifyEqual([a.outcome],["again" "again" "unreadable"]);
            tc.verifyEqual(tc.W{4}.jobs.droppedS,101);
            tc.verifyEqual(tc.D{4}.report.expressCart.scanS,8);
        end

        function edits(tc)
            tc.verifyEqual(reads(tc.W{9}).outcome,"kept");
            tc.verifyEqual(tc.D{9}.states(1),"Stored");
            tc.verifyEmpty(tc.W{9}.problems);
            tc.verifyEqual(tc.D{10}.report.changes.records,"17|O01|drop|O01-001|already");
            tc.verifyEqual(tc.D{10}.where(1),"RET");
            tc.verifyEqual(tc.D{19}.orderStates,"Cancelled");
            tc.verifyEqual(tc.D{19}.states,repmat("Stored",1,3));
        end

        function lastAndFull(tc)
            tc.verifyEqual(tc.D{5}.where,["O01-P01" "O01-P01" "RET"]);
            tc.verifyEqual(tc.W{5}.problems.reason,"mismatch");
            d = tc.D{11};
            tc.verifyEqual(d.report.expressCart.cycles,["130|O01-P01|1" "250|O01-P02|0"]);
            q = reads(tc.W{11});
            tc.verifyEqual([q.timeS],[246 248 250]);
            tc.verifyEqual(d.report.orders.shipped,7);
            tc.verifyEqual(d.where(end),"RET");
        end

        function ordinary(tc)
            w = tc.W{13};
            tc.verifyEmpty(reads(w));
            tc.verifyEqual(nnz([w.log.kind]=="Scan" & [w.log.boxId]=="O01-001"),3);
            tc.verifyTrue(startsWith(tc.D{13}.where(1),"Q"));
            tc.verifyEqual(w.problems.reason,"unreadable");
            tc.verifyEqual(tc.D{13}.report.problems.pallets,1);
        end

        function mixed(tc)
            q = reads(tc.W{12});
            tc.verifyEqual([q.timeS],[12 39 41]);
            tc.verifyEqual(tc.W{12}.problems.timeS,41);
            tc.verifyEqual(tc.D{12}.report.changes.records,"35|O01|due|4000|applied");
            tc.verifyEqual(tc.D{12}.where,["RET" "RET" "O01-P01"]);
            tc.verifyEqual(tc.D{12}.report.recalls.accepted,1);
        end

        function beltOrder(tc)
            w = tc.W{20};
            tc.verifyEqual([w.jobs.boxId],["O02-001" "O01-001" "O02-002"]);
            tc.verifyEqual([w.jobs.droppedS],[58 83 93]);
            tc.verifyEqual(w.requests(2).stage,"problem");
            tc.verifyEqual(tc.D{20}.report.orders(1).returned,0);
            tc.verifyEqual(tc.D{20}.report.orders(2).returned,2);
        end

        function guard(tc)
            w = tc.W{1};
            w.labels(2) = "mismatch";
            p = struct('kind',"Convey",'robotId',w.map.express.id,'boxId',"",'palletId',w.pallets(1).palletId);
            task = struct('eventId',"guard",'timeS',w.timeS,'type',"TaskCompletion",'payload',p);
            tc.verifyError(@() rap.applyWarehouse(w,task),'rap:WarehouseInput');
        end

        function adjustClock(tc)
            m = rap.warehouseMap("islands");
            m.time.scanS = 3;
            m.time.scanTries = 2;
            w = rap.runWarehouse(m,tc.I{1},tc.O{1});
            q = reads(w);
            tc.verifyEqual([q.timeS],[13 16]);
            tc.verifyEqual([q.outcome],["again" "unreadable"]);
            tc.verifyEqual(w.jobs.assignedS,37);
            tc.verifyEmpty(rap.auditIslands(w.map,tc.I{1},tc.O{1}.recalls,tc.O{1}.labels,w));
        end

        function scene(tc)
            s = rap.warehouseScene(tc.W{1},[10 15 16 36]);
            tc.verifyEqual(s(1).doors(2,:),["scan" "O01-001"]);
            tc.verifyEqual(s(2).doors(2,:),["scan" "O01-001"]);
            tc.verifyEqual(s(3).doors(2,:),["unload" "O01-001"]);
            tc.verifyEqual(s(4).doors(2,:),["collect" "O01-002"]);
        end

        function alarmBoundaries(tc)
            q = reads(tc.W{21});
            tc.verifyEqual([q.timeS],[12 14 617]);
            tc.verifyEqual(tc.D{21}.report.faults.calls.intake,0);
            tc.verifyEqual(tc.D{22}.report.faults.calls.intake,1);
            tc.verifyTrue(startsWith(tc.D{22}.where(1),"Q"));
            tc.verifyEqual(tc.D{23}.where(1),"RET");
            tc.verifyEqual([tc.W{23}.jobs(1).fromPlace tc.W{23}.jobs(1).toPlace],["B1" "RET"]);
            tc.verifyEqual(tc.W{24}.jobs.assignedS,76);
            tc.verifyEqual(tc.W{25}.jobs.droppedS,103);
        end

        function corruptions(tc)
            tc.verifyEqual(corrupt(tc.W,tc.I,tc.O),9);
        end
    end
end

function [d,w,in,o] = histories(rows)
assert(numel(rows)==25);
for k = 1:numel(rows)
    [d{k},w{k},in{k},o{k}] = rap.changeSynthetic(rows(k));
    assert(all(d{k}.conditions) && all(d{k}.faultChecks),'test:CartScan','Unclean history %d.',k);
    replay(w{k},in{k},o{k});
end
end

function q = reads(w)
q = w.log([w.log.kind]=="Scan" & [w.log.robotId]=="U"+string(w.map.bigDoor));
end

function replay(w,in,o)
rap.auditCart(w.map,in,w.log,w.deckLog,w.cartTrace,o.labels,w.problems,w.requests);
end

function n = corrupt(runs,inputs,options)
types = ["bad label collected" "express scan count" "express problem recorded as recall" ...
    "express problem return" "express scan reason" "express problem record" ...
    "express problem recorded as recall" "express scan count" "express recall timing"];
cases = [1 1 1 1 1 1 7 4 3];
for n = 1:numel(cases)
    k = cases(n);
    w = runs{k};
    at = find([w.log.kind]=="Scan" & [w.log.robotId]=="U"+string(w.map.bigDoor));
    switch n
        case 1
            w.log(find([w.log.kind]=="Collect",1)).boxId = w.ids(1);
        case 2
            w.log(at(1)).outcome = "unreadable";
            w.log(at(2:3)) = [];
            w.problems.timeS = w.log(at(1)).timeS;
        case 3
            w.problems.reason = "recall";
        case 4
            w.log(find([w.log.kind]=="Drop",1)).place = "HOLD";
        case 5
            w.log(at(end)).outcome = "mismatch";
        case 6
            w.problems.timeS = w.problems.timeS+1;
        case 7
            w.requests.stage = "inbound";
        case 8
            w.log(at(1)) = [];
        case 9
            w.log(at(end)).outcome = "again";
    end
    try
        replay(w,inputs{k},options{k});
        error('test:CartScan','Corruption %d escaped.',n);
    catch ex
        assert(strcmp(ex.identifier,'rap:FlowAudit') && contains(ex.message,types(n)), ...
            'test:CartScan','Mutation %d raised %s',n,ex.message);
        fprintf('V61_DAMAGE %d %s\n',n,ex.message);
    end
end
end
