classdef supplyTest < matlab.unittest.TestCase
    % Committed routes, ranking, fixed geometry and independent damage probes.
    properties
        D
        W
        I
        O
        Small
    end
    methods (TestClassSetup)
        function load(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            a = jsondecode(fileread(fullfile(here,'fixtures','supply.json'),Encoding="UTF-8"));
            [tc.D,tc.W,tc.I,tc.O] = examples(a.cases);
            b = jsondecode(fileread(fullfile(here,'fixtures','supply_small.json'),Encoding="UTF-8"));
            tc.Small = b.cases;
        end
    end
    methods (Test)
        function defaults(tc)
            m = rap.warehouseMap("islands");
            tc.verifyEqual(m.window,6);
            o = rmfield(tc.O{1},'supply');
            w = rap.runWarehouse(m,tc.I{1},o);
            tc.verifyEqual(w.log,tc.W{1}.log);
            tc.verifyEqual(w.paths,tc.W{1}.paths);
            tc.verifyEqual(w.jobs,tc.W{1}.jobs);
            tc.verifyEqual(w.deckLog,tc.W{1}.deckLog);
            tc.verifyEqual(rap.warehouseReport(w),tc.D{1}.report);
            tc.verifyFalse(isfield(w,'bargains'));
            o.supply = "both";
            tc.verifyError(@() rap.openWarehouse(m,tc.I{1},o),'rap:WarehouseInput');
            o.supply = ["oneway" "twoway"];
            tc.verifyError(@() rap.openWarehouse(m,tc.I{1},o),'rap:WarehouseInput');
        end

        function local(tc)
            w = tc.W{2};
            a = w.bargains(1);
            tc.verifyEqual(a.timeS,800);
            tc.verifyEqual(a.lane,1);
            tc.verifyEqual(a.window,["O01-003" "O01-002" "O01-001"]);
            tc.verifyEqual([a.rounds a.asked a.originalJ a.chosenJ],[0 0 9347 9347]);
            tc.verifyEqual(a.chosen,1:3);
            tc.verifyEqual(w.supplyTrace{1}.local,[28 12 2;39 23 3;28 12 1]);
            tc.verifyEqual(tc.W{5}.bargains(1).chosen,[2 1 3 4]);
            tc.verifyEqual(tc.W{5}.bargains(1).chosenJ,9570);
        end

        function transport(tc)
            w = tc.W{3};
            a = w.bargains(1);
            tc.verifyEqual([a.rounds a.asked a.originalJ a.chosenJ],[1 6 9437 9437]);
            tc.verifyEqual(a.offers(:,3).',[9437 9643 9653 9461 9627 9631]);
            tc.verifyEqual(a.offers(1,:),[1 123 9437 77 876 895 914]);
            saved = w;
            [t,d] = rap.predictArrivals(w.map,w.supplyTrace{1},[1 2 3]);
            tc.verifyEqual(t,[876 895 914]);
            tc.verifyEqual(d,77);
            tc.verifyTrue(isequaln(w,saved));
        end

        function rounds(tc)
            a = tc.W{6}.bargains(1);
            tc.verifyEqual([a.rounds a.asked a.originalJ a.chosenJ],[2 13 9881 9871]);
            tc.verifyEqual(a.chosen,[1 2 4 3]);
            tc.verifyEqual(a.offers(9,2),1234);
            tc.verifyEqual(a.offers(10,1:3),[2 1243 9871]);
            tc.verifyEqual(numel(unique(a.offers(:,2))),13);
            tc.verifyEqual(tc.W{9}.bargains(1).rounds,3);
            tc.verifyEqual(tc.W{12}.bargains(1).asked,18);
            tc.verifyTrue(all([tc.W{12}.bargains.chosenJ]<=[tc.W{12}.bargains.originalJ]));
        end

        function geometry(tc)
            tc.verifyEqual(fair(tc.W(1:12)),4);
            frozen = rap.supplyFair(tc.W{12});
            tc.verifyGreaterThan(frozen.erc,0);
            tc.verifyEqual(size(rap.supplyOrders(tc.W{12}.supplyTrace{1}.poses,1,6),1),180);
            a = [0 0 0 300 300 120;0 0 120 300 300 120;350 0 0 300 300 110];
            tc.verifyEqual(rap.supplyOrders(a,1,3),[1 2 3;1 3 2;3 1 2]);
            tc.verifyError(@() rap.supplyOrders(a([2 1 3],:),1,3),'rap:Supply');
            a(2,1) = 120;
            tc.verifyError(@() rap.supplyOrders(a,1,3),'rap:Supply');
        end

        function queue(tc)
            m = tc.W{2}.map;
            s = conveyor(m);
            x = rap.supplyChoice(m,s);
            tc.verifyEqual(x.initial,1776);
            tc.verifyEqual(x.order,1:3);
            before = s;
            [t,d] = rap.predictArrivals(m,s,[3 2 1]);
            tc.verifyEqual(t,[136 153 196]);
            tc.verifyEqual(d,63);
            tc.verifyEqual(s,before);
        end

        function recall(tc)
            tc.verifyEqual(tc.D{15}.report.recalls.accepted,1);
            tc.verifyEqual(tc.D{16}.report.recalls.accepted,1);
            tc.verifyEqual(tc.D{17}.report.recalls.accepted,1);
            tc.verifyTrue(all(tc.D{18}.faultChecks));
            tc.verifyEqual(tc.W{20}.bargains(5).offers(:,4),[76;76]);
            tc.verifyEqual(tc.W{20}.bargains(5).chosenJ,3226);
            tc.verifyTrue(any(startsWith(tc.D{18}.bargains,"108|2|O01-P01|O01-002,O01-001|")));
        end

        function staticBenchmark(tc)
            tc.verifyEqual(enumerate(tc.Small),270);
        end

        function independent(tc)
            tc.verifyEqual(corrupt(tc),9);
        end
    end
end

function [d,w,in,o] = examples(rows)
for i = 1:numel(rows)
    [d{i},w{i},in{i},o{i}] = rap.changeSynthetic(rows(i));
    if ~all(d{i}.faultChecks)
        disp(d{i}.checks);
        error('test:Supply','Control %d',i);
    end
end
end

function k = fair(w)
for k = 1:numel(w)/3
    base = 3*k-2;
    a = rap.supplyFair(w{base});
    assert(isequal(a,rap.supplyFair(w{base+1}),rap.supplyFair(w{base+2})));
end
end

function count = enumerate(rows)
count = 0;
for row = reshape(rows,1,[])
    checked = rap.supplySmall(row);
    assert(isequal(checked.sequences(:),string(row.sequences(:))));
    assert(isequal(checked.methods(:),row.methods(:)) && isequal(checked.finish(:),row.finish(:)));
    count = count+numel(checked.finish);
end
end

function s = conveyor(m)
s.now = 0;
s.first = 1;
s.start = 0;
s.poses = [0 0 0 300 200 100;300 0 0 300 200 100;600 0 0 300 200 100];
s.window = 1:3;
s.local = repmat([28 12 1],3,1);
s.racks = zeros(1,numel(m.rackIn));
s.ahead = [1 2];
s.booked = 0;
node = @(xy) m.index(sub2ind(size(m.index),xy(:,2),xy(:,1)));
s.fleet = [100*ones(3,1) node(m.robots(1:3,:))];
s.jobs = repmat([node(m.dispatch(1,:)) node(m.lanes(1,:)) 0 0 1 -1 -1],3,1);
s.jobs(3,4) = 1;
end

function k = corrupt(tc)
cases = [12 6 6 6 2 6 6 6 6];
want = ["precedence" "round limit" "prediction changed position" "original missing" ...
    "local arrival evidence" "shortlist or duplicate" "predicted service or drive" "winner or stop" "supply order or pose"];
for k = 1:numel(cases)
    j = cases(k);
    w = tc.W{j};
    switch k
        case 1
            w.bargains(1).chosen = 6:-1:1;
        case 2
            w.bargains(1).rounds = 4;
        case 3
            w.supplyTrace{1}.locations(1,1) = 1;
        case 4
            w.bargains(1).offers(9,:) = [];
            w.bargains(1).asked = 12;
        case 5
            w.supplyTrace{1}.local(:,3) = 0;
        case 6
            w.bargains(1).offers(2,:) = w.bargains(1).offers(1,:);
        case 7
            w.bargains(1).offers(1,5) = 800;
        case 8
            w.bargains(1).chosenJ = 0;
        case 9
            a = find([w.deckLog.why]=="supply",1);
            w.deckLog(a).boxes(1).xyzMm(1) = 1;
    end
    issues = rap.auditSupply(w.map,tc.I{j},w.log,w.deckLog,w.paths,w.supply,w.bargains,w.supplyTrace);
    assert(any(contains(issues,want(k))),'test:SupplyDamage','Mutation %d got %s',k,join(issues));
    fprintf('V43_DAMAGE %d %s\n',k,issues(1));
end
end
