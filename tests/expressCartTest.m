classdef expressCartTest < matlab.unittest.TestCase
    % Vehicle occupancy, full-order release, handoff and replay.
    properties
        Rows
        Runs
        Inputs
        Options
    end
    methods (TestClassSetup)
        function load(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            raw = jsondecode(fileread(fullfile(here,'fixtures','express_cart.json'),Encoding="UTF-8"));
            update = jsondecode(fileread(fullfile(here,'fixtures','cart_scan.json'),Encoding="UTF-8"));
            % Only the superseded whole-deck hold in control 14 changes.
            assert(isequal(raw.cases(14).orders,update.cases(14).orders));
            assert(isequal(raw.cases(14).reference.labels,update.cases(14).reference.labels));
            raw.cases(14).reference = update.cases(14).reference;
            [tc.Rows,tc.Runs,tc.Inputs,tc.Options] = examples(raw.cases);
        end
    end
    methods (Test)
        function scope(tc)
            m = rap.warehouseMap("islands");
            o = tc.Options{1};
            in = tc.Inputs{1};
            o.priority = false;
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.priority = true;
            o.heavyZone = false;
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.heavyZone = true;
            o.expressCart = 1;
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.expressCart = [true true];
            tc.verifyError(@() rap.openWarehouse(m,in,o),'rap:WarehouseInput');
            o.expressCart = false;
            b = rap.runWarehouse(m,in,o);
            c = rap.runWarehouse(m,in,rmfield(o,'expressCart'));
            tc.verifyTrue(same(b,c));
            tc.verifyFalse(isfield(c.map,'express'));
            tc.verifyEqual(size(m.parking,1)-size(tc.Runs{1}.map.parking,1),8);
        end

        function connectivity(tc)
            m = tc.Runs{1}.map;
            [legs,radius,links] = geometry(m);
            tc.verifyEqual(legs,[15 17]);
            tc.verifyEqual(radius,hypot(1100,1350),'AbsTol',1e-9);
            tc.verifyLessThan(radius,rap.bigArm().reachMm);
            tc.verifyEqual(links,2*2*size(m.robots,1));
            tc.verifyGreaterThan(norm(rap.config().palletSizeMm),m.cellMm);
            fprintf('V39_GEOMETRY loaded=%d empty=%d farthest=%.6f directions=%d\n',legs,radius,links);
        end

        function handClock(tc)
            w = tc.Runs{1};
            tc.verifyEqual([w.log.timeS],[0 10 20 30 30 50 70 100 130 164 190 1200 1260 1800]);
            tc.verifyEqual([w.log([w.log.robotId]=="E1").kind], ...
                ["Collect" "Collect" "Collect" "CartGo" "CartSwap" "CartBack" "Convey"]);
            tc.verifyEqual(w.cartTrace.cycles,[70 1 0]);
            tc.verifyEqual(w.cartTrace.moves(:,1).',[70:2:98 130:2:162]);
            tc.verifyEmpty(w.jobs);
            tc.verifyEqual(w.orders.shippedS,1800);
            tc.verifyEqual(tc.Rows{1}.report.expressCart.scanS,6);
        end

        function multiple(tc)
            w = tc.Runs{2};
            tc.verifyEqual(tc.Rows{2}.report.expressCart.cycles,["130|O01-P01|1" "264|O01-P02|0"]);
            tc.verifyEqual(tc.Rows{2}.report.orders(1).departures,1);
            tc.verifyEqual(tc.Rows{2}.report.orders(1).pallets,2);
            tc.verifyEqual(tc.Rows{2}.report.orders(1).shipped,8);
            tc.verifyEqual(w.cartTrace.claims,[0 1]);
            tc.verifyTrue(all(startsWith([w.log([w.log.kind]=="Collect").boxId],"O01-")));
            tc.verifyEmpty(tc.Runs{7}.cartTrace.cycles);
            tc.verifyEqual(tc.Runs{7}.requests.state,"Completed");
        end

        function ordering(tc)
            tc.verifyEmpty(tc.Runs{5}.cartTrace.claims);
            tc.verifyEqual(tc.Runs{6}.cartTrace.claims,[0 2]);
            tc.verifyEqual(tc.Runs{10}.cartTrace.claims,[0 1;164 2]);
            tc.verifyEqual(tc.Runs{10}.orders(2).closedS,290);
            tc.verifyEqual(tc.Rows{6}.report.expressCart.collected,3);
            tc.verifyGreaterThan(tc.Rows{6}.report.jobs,0);
        end

        function returns(tc)
            tc.verifyEqual(tc.Rows{3}.where(3),"RET");
            tc.verifyEqual(tc.Rows{12}.where(3),"RET");
            tc.verifyEqual(tc.Rows{4}.requests.endedS,268);
            tc.verifyEqual(tc.Rows{11}.requests.endedS,268);
            tc.verifyEqual(tc.Rows{4}.requests.stage,"closed");
            tc.verifyEqual(tc.Rows{11}.requests.stage,"inbound");
            tc.verifyEqual(tc.Rows{4}.report.expressCart.collected,3);
            tc.verifyTrue(startsWith(tc.Rows{4}.where(1),"Q"));
            tc.verifyEqual(tc.Rows{3}.report.expressCart.collected,2);
        end

        function blocked(tc)
            w = tc.Runs{9};
            tc.verifyEqual(w.cartTrace.forced,207);
            tc.verifyEqual(w.cartTrace.retries,132);
            tc.verifyEqual(w.cartTrace.moves(1,1),236);
            tc.verifyEqual(w.paths{6}(74,:),[18 9]);
            tc.verifyEqual(tc.Runs{13}.stops,[1 69 67]);
            tc.verifyEqual(nnz([tc.Runs{13}.log.kind]=="CartGo"),1);
        end

        function scanOnly(tc)
            m = rap.warehouseMap("islands");
            o = tc.Options{8};
            in = tc.Inputs{8};
            tc.verifyEmpty(tc.Runs{8}.cartTrace.claims);
            tc.verifyEqual(tc.Rows{8}.report.expressCart.scanS,6);
            m.time.scanS = 0;
            b = rap.runWarehouse(m,in,o);
            o.expressCart = false;
            c = rap.runWarehouse(m,in,o);
            tc.verifyTrue(same(b,c));
        end

        function outboundFault(tc)
            d = tc.Rows{14};
            tc.verifyEqual(d.conditions,true(1,6));
            tc.verifyEqual(d.report.expressCart.collected,2);
            tc.verifyEqual(d.report.orders.withHuman,0);
            tc.verifyEqual(d.where,["RET" "O01-P01" "O01-P01"]);
            tc.verifyEqual(d.report.problems.mismatch,1);
            tc.verifyEqual(d.report.orders.shipped,2);
            tc.verifyEqual(nnz([tc.Runs{14}.log.kind]=="Load"),1);
        end

        function evidence(tc)
            tc.verifyEqual(corrupt(tc.Runs,tc.Inputs,tc.Options),12);
            w = tc.Runs{1};
            changed = w.paths;
            changed{1}(72,:) = [18 3];
            tc.verifyError(@() rap.auditCartTraffic(w.map,w.cartTrace,changed,w.timeS),'rap:TrafficAudit');
            changed{1}(72,:) = [8 1];
            changed{1}(8,:) = [19 3];
            tc.verifyError(@() rap.auditCartTraffic(w.map,w.cartTrace,changed,w.timeS),'rap:TrafficAudit');
        end

        function display(tc)
            tc.verifyEqual(picture(tc.Runs{1}),[3 0]);
        end
    end
end

function [d,w,in,o] = examples(rows)
for k = 1:numel(rows)
    [d{k},w{k},in{k},o{k}] = rap.cartSynthetic(rows(k));
    assert(all(d{k}.conditions));
    assert(d{k}.checks.lost==0 && d{k}.checks.duplicate==0 && isempty(d{k}.checks.traffic) && ...
        isempty(d{k}.checks.island) && isempty(d{k}.checks.issues));
end
end

function yes = same(b,c)
yes = isequaln(b.log,c.log) && isequaln(b.jobs,c.jobs) && isequaln(b.paths,c.paths) && ...
    isequaln(b.deckLog,c.deckLog) && isequaln(rap.warehouseReport(b),rap.warehouseReport(c));
end

function [legs,radius,n] = geometry(m)
a = m.express;
a.moves = zeros(0,9);
m.express = a;
path = rap.cartRoute(m,{},0,a.out);
m.express.moves = path;
back = rap.cartRoute(m,{},path(end,1)+a.moveS,a.dock);
legs = [size(path,1) size(back,1)];
c = rap.config();
xy = a.centerMm+([-1 -1;-1 1;1 -1;1 1].*c.palletSizeMm/2);
radius = max(vecnorm(xy-m.doorBaseMm(m.bigDoor,1:2),2,2));
n = 0;
stops = unique([m.inbound;m.intake;m.dispatch;m.returns;m.lanes],'rows');
want = m.index(sub2ind(size(m.index),stops(:,2),stops(:,1)));
for pos = [a.dock;a.out].'
    for r = 1:size(m.robots,1)
        forbidden = [pos.'+a.offset;m.robots((1:size(m.robots,1))~=r,:)];
        free = ~ismember(m.cells,forbidden,'rows');
        for j = 1:2
            directed = m.distance==1;
            if j==2
                directed = directed.';
            end
            reached = all(m.cells==m.robots(r,:),2);
            while true
                expanded = reached | (free & any(directed(reached,:),1).');
                if isequal(expanded,reached)
                    break
                end
                reached = expanded;
            end
            n = n+all(reached(want));
        end
    end
end
end

function j = corrupt(runs,inputs,opts)
reasons = ["early or late cart departure" "mixed cart orders" "six swept cells" "cart cargo on shelf" ...
    "express jump" "express step time" "express direction" "cart assignment" "cart first position" ...
    "cart escalation" "cart exchange" "cart handoff"];
for j = 1:numel(reasons)
    k = 1+(j==4)+8*(j==10);
    w = runs{k};
    o = opts{k};
    switch j
        case 1
            w.cartTrace.cycles(1,1) = 50;
        case 2
            w.log(find([w.log.kind]=="Collect",1)).palletId = "O02-P01";
        case 3
            w.cartTrace.moves(1,5:9) = w.cartTrace.moves(1,4);
        case 4
            i = find(ismember([w.log.kind],["Retrieve" "Shelve"]),1);
            w.log(i).boxId = "O01-001";
        case 5
            w.cartTrace.moves(1,3) = 4;
        case 6
            w.cartTrace.moves(2,1) = 71;
        case 7
            w.cartTrace.moves(3,3) = 2;
        case 8
            w.cartTrace.claims(1,1) = 1;
        case 9
            w.deckLog(1).boxes(1).xyzMm = [4 0 0];
        case 10
            w.cartTrace.forced(1) = 206;
        case 11
            w.log([w.log.kind]=="CartSwap").timeS = 129;
        case 12
            w.log([w.log.kind]=="Convey").robotId = "";
    end
    if any(j==[3 5 6 7])
        problems = rap.auditTraffic(w.map,w);
    else
        problems = rap.auditIslands(w.map,inputs{k},o.recalls,o.labels,w);
    end
    assert(any(contains(problems,reasons(j))),'test:CartAudit','Mutation %d failed with %s',j,join(problems));
    fprintf('V39_DAMAGE %d %s\n',j,problems(1));
end
end

function pair = picture(w)
s = rap.warehouseScene(w,[71 140]);
h = rap.drawWarehouse(w.map,[w.orders.orderId],s(1));
cleanup = onCleanup(@() close(h.figure));
assert(isequal(s(1).cart.anchor,[17.5 2]) && s(1).cart.moving);
pair = str2double(string(h.carrier.qty.String));
h = rap.drawWarehouse(w.map,[w.orders.orderId],s(2),h);
pair(2) = str2double(string(h.carrier.qty.String));
end
