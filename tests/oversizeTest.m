classdef oversizeTest < matlab.unittest.TestCase
    % Aisle and integration tests use synthetic manifests only.
    properties
        Runs
        Inputs
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            fixture = jsondecode(fileread(fullfile(here,'fixtures','oversize.json'),Encoding="UTF-8"));
            [tc.Runs,tc.Inputs] = controls(fixture.cases);
        end
    end
    methods (Test)
        function geometry(tc)
            m = rap.oversizeMap();
            tc.verifyEqual(m.boundsMm,[23000 26000 0 17000]);
            tc.verifyEqual(m.vehicleMm,[1350 910 322]);
            tc.verifyEqual([m.payloadKg m.maxSpeedMmS m.nominalAisleMm m.batteryMin],[1350 1200 1800 405]);
            tc.verifyEqual(diff(m.boundsMm(1:2))/2-m.itemLimit(2)/2,900);
            tc.verifyEqual(m.yMm,[1000 3000 5000 7000 9000 11000 13000 15000 16500]);
            tc.verifyEqual(m.centerMm(m.out),16000);
            tc.verifyEqual([m.time.pickS m.time.dropS],[30 30]);
            tc.verifyEqual(rap.oversizeSeconds(2000,m),6);
            tc.verifyEqual(rap.oversizeSeconds(15500,m),19);
            tc.verifyEqual(rap.oversizeSeconds(0,m),0);
        end

        function twoGoods(tc)
            a = tc.Runs{2};
            tc.verifyEqual(a.summary,[11 0 0 1260 1800 0;11 0 0 1320 1800 0]);
            tc.verifyEqual(a.log(a.log(:,2)==8,1),[30;128]);
            tc.verifyEqual(a.log(a.log(:,2)==13,1),[79;177]);
            tc.verifyEqual(a.busyS,196);
            tc.verifyEqual(a.positions(50,:),[49 24500 16500 16000],'AbsTol',1e-7);
            tc.verifyEqual(a.positions(end,:),[1800 24500 1000 1000],'AbsTol',1e-7);
            tc.verifyEqual(tc.Runs{1}.endS,0);
        end

        function recalls(tc)
            tc.verifyEqual(tc.Runs{5}.summary,[8 0 0 -1 82 0]);
            tc.verifyEqual(tc.Runs{5}.log(ismember(tc.Runs{5}.log(:,2),[10 11]),1),[36;40]);
            tc.verifyEqual(tc.Runs{6}.log(tc.Runs{6}.log(:,2)==13,5),[9;8]);
            tc.verifyEqual(tc.Runs{10}.summary(1,1),8);
            tc.verifyEqual(tc.Runs{11}.summary,[11 0 0 1260 1800 1]);
            tc.verifyEqual(tc.Runs{12}.summary,[11 0 0 1260 1800 1]);
            tc.verifyEqual(tc.Runs{12}.endS,1900);
            tc.verifyEqual(tc.Runs{14}.summary(:,1),[8;12]);
        end

        function crowding(tc)
            a = tc.Runs{13};
            tc.verifyEqual(a.summary(3,3),30);
            tc.verifyEqual(a.summary(1:2,3),[0;0]);
            tc.verifyGreaterThan(max(a.summary(:,3)),5000);
            tc.verifyEqual(nnz(a.summary(:,1)==11),12);
            tc.verifyEqual(a.log(find(a.log(:,2)==16,1),3),9);
        end

        function rejected(tc)
            b = tc.Inputs{2}(1);
            tc.verifyEqual(limits(b),[11 12 12 12 12]);
            tc.verifyError(@() rap.runOversize([b b]),'rap:OversizeInput');
            tc.verifyError(@() rap.runOversize([b;b]),'rap:OversizeInput');
            tc.verifyError(@() rap.runOversize(struct()),'rap:OversizeInput');
            b.recallS = 1.5;
            tc.verifyError(@() rap.runOversize(b),'rap:OversizeInput');
        end

        function transfer(tc)
            [W,in,opts,m] = integration();
            r = rap.warehouseReport(W);
            tc.verifyEqual(r.sentAsItem,["Mix-002" "Mix-003" "Mix-004"]);
            tc.verifyEqual(r.orders.sentAsItem,3);
            tc.verifyEqual(r.orders.held,0);
            tc.verifyEqual(r.recalls.handedToHuman,0);
            tc.verifyEqual(r.recalls.accepted,0);
            tc.verifyEqual(r.orders.shipped,1);
            tc.verifyEqual(r.oversize.transferred,3);
            tc.verifyEqual(W.oversize.summary,[8 20 0 -1 98 0;11 30 0 1260 1800 0;11 50 10 1320 1800 0]);
            tc.verifyEqual(W.oversize.busyS,292);
            tc.verifyEqual([r.oversize.rejected r.oversize.returned r.oversize.sent],[0 1 2]);
            tc.verifyEqual([W.oversize.items.arrivalS],[20 30 40]);
            tc.verifyEqual([W.oversize.items.dueS],repmat(in.dueS,1,3));
            prior = rap.runWarehouse(m,in,rmfield(opts,'oversize'));
            tc.verifyFalse(isfield(prior,'oversize'));
            tc.verifyEqual(prior.log,W.log);
            tc.verifyEqual(prior.jobs,W.jobs);
            tc.verifyEqual(prior.paths,W.paths);
            tc.verifyEqual(prior.timeS,W.timeS);
            tc.verifyEqual(rap.warehouseReport(prior).orders.held,3);
        end

        function corruptions(tc)
            tc.verifyEqual(damage(tc.Inputs,tc.Runs),8);
        end

        function directOnly(tc)
            [~,in,o,m] = integration();
            in.order.boxes = in.order.boxes(1);
            in.arrivalS = in.arrivalS(1);
            o = rmfield(o,'recalls');
            empty = rap.runWarehouse(m,in,o);
            tc.verifyEmpty(empty.oversize.sentAsItem);
            tc.verifyEqual(empty.oversize.endS,0);
            o.oversize = tc.Inputs{2};
            W = rap.runWarehouse(m,in,o);
            tc.verifyEmpty(W.oversize.sentAsItem);
            tc.verifyEqual(W.oversize.summary,tc.Runs{2}.summary);
            o.oversize(1).itemId = in.order.boxes(1).boxId;
            tc.verifyError(@() rap.runWarehouse(m,in,o),'rap:OversizeInput');
        end

        function overhead(tc)
            [W,~,~,~] = integration();
            tc.verifyEqual(displayCheck(W),[1 3 1]);
        end
    end
end

function [observed,inputs] = controls(rows)
for i = 1:numel(rows)
    [d,items] = rap.oversizeCase(rows(i));
    issues = rap.auditOversize(items,d.map,d);
    assert(isempty(issues),'test:Oversize','%s',join(issues));
    observed{i} = d;
    inputs{i} = items;
end
end

function states = limits(b)
fields = ["lengthMm" "widthMm" "heightMm" "weightKg"];
states = zeros(1,5);
for k = 1:5
    row = b;
    if k>1
        row.(fields(k-1)) = row.(fields(k-1))+1;
    end
    r = rap.runOversize(row);
    states(k) = r.summary(1);
end
end

function [W,in,opts,m] = integration()
x = struct('orderId',"Mix",'destination',"Test",'boxCount',4,'firstBox',1,'articles',"Test", ...
    'articleIndex',ones(4,1),'dimensionsMm',[300 200 150;900 400 200;300 200 150;300 200 150], ...
    'weightKg',[3;5;251;32]);
in = struct('order',rap.makeOrder(x,"Mix",1,0.03),'knownS',0,'dueS',5400,'arrivalS',10:10:40);
m = rap.warehouseMap("islands");
opts = struct('traffic',true,'twoArms',true,'heavyZone',true, ...
    'recalls',struct('boxId',"Mix-002",'timeS',50));
extra = rap.oversizeMap();
opts.oversize = repmat(cell2struct(cell(1,numel(extra.fields)),cellstr(extra.fields),2),1,0);
W = rap.runWarehouse(m,in,opts);
end

function n = damage(input,runs)
reasons = ["exit capacity" "recalled item loaded" "bay capacity" "duplicate or missing transfer" ...
    "travel time" "vehicle overlap" "aisle overlaps" "braking profile"];
for n = 1:numel(reasons)
    ix = [2 2 13 2 2 2 2 5];
    x = runs{ix(n)};
    items = input{ix(n)};
    log = x.log;
    m = x.map;
    switch n
        case 1
            j = find(log(:,2)==13,1,'last');
            log = [log(1:j,:);log(j,:);log(j+1:end,:)];
        case 2
            items(1).recallS = 1259;
        case 3
            j = find(log(:,2)==13,1);
            log = [log(1:j,:);log(j,:);log(j+1:end,:)];
        case 4
            x.sentAsItem = [items(1).itemId items(1).itemId];
        case 5
            j = find(log(:,2)==12,1);
            log(j,1) = log(j,1)-1;
        case 6
            j = find(log(:,2)==6,1);
            log = [log(1:j,:);log(j,:);log(j+1:end,:)];
        case 7
            m.boundsMm(1) = m.wallMm-1;
        case 8
            x.legs(2,5) = x.legs(2,5)+1;
    end
    x.log = log;
    faults = rap.auditOversize(items,m,x);
    assert(~isempty(faults) && contains(faults(1),reasons(n)),'test:Damage','%d %s',n,join(faults));
    fprintf('V37_DAMAGE %d %s\n',n,faults(1));
end
end

function values = displayCheck(W)
t = [65 W.oversize.combinedEndS];
s = rap.warehouseScene(W,t);
h = rap.drawWarehouse(W.map,[W.orders.orderId],s(1));
finish = onCleanup(@() close(h.figure));
assert(isfield(h,'aisle') && numel(h.aisle.qty)==numel(W.oversize.map.places));
before = numel(findall(h.figure));
h = rap.drawWarehouse(W.map,[W.orders.orderId],s(2),h);
assert(numel(findall(h.figure))==before);
values = [sum(s(2).counts) s(2).oversize.sent+s(2).oversize.counts(W.oversize.map.ret) ...
    double(isequal(h.aisle.value(3).String,'2'))];
end
