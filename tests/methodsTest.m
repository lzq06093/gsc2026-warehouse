classdef methodsTest < matlab.unittest.TestCase
    % Configuration and loading witnesses use synthetic recall probabilities.
    properties
        Reference
    end

    methods (TestClassSetup)
        function loadReference(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            path = fullfile(here,'fixtures','methods_expected.json');
            tc.Reference = jsondecode(fileread(path,Encoding="UTF-8"));
        end
    end

    methods (Test)
        function fixedCatalog(tc)
            configs = rap.methodConfigs();
            tc.verifySize(configs,[1 33]);
            tc.verifyEqual(fieldnames(configs),{'configId';'method';'theta';'lambdaMm';'muMm'});
            suffix = string(1:8);
            tc.verifyEqual([configs.configId],["B0" "B1-"+suffix "B2-"+suffix "M1-"+suffix "M1R-"+suffix]);
            tc.verifyEqual([configs.method],["B0" repelem(["B1" "B2" "M1" "M1R"],8)]);
            tc.verifyEqual([configs.theta],[0 (1:8)/8 zeros(1,16) 0 0 0.5 0.5 0.5 1 1 1]);
            tc.verifyEqual([configs.lambdaMm],[zeros(1,17) 100 200 350 500 750 1000 1500 2000 ...
                500 2000 500 1000 2000 500 1000 2000]);
            tc.verifyEqual([configs.muMm],[zeros(1,9) 10 25 50 75 100 150 200 400 zeros(1,16)]);
            tc.verifyTrue(isequal(configs,rap.methodConfigs()));
        end

        function workedSequence(tc)
            order = workedOrder();
            [actual,moved] = allShares(order);
            tc.verifyEqual(actual,[3 4 6 2 8 1 5 7;repmat([3 6 2 8 1 5 7 4],3,1); ...
                repmat([3 6 8 1 5 7 4 2],3,1);repmat([3 6 8 1 7 4 2 5],2,1)]);
            tc.verifyEqual(moved,[0 1 1 1 2 2 2 3 3]);
        end

        function halfUpAndMinimum(tc)
            tc.verifyEqual(countMoved(5),[1 1 2 3 3 4 4 5]);
            tc.verifyEqual(countMoved(14),[2 4 5 7 9 11 12 14]);
            tc.verifyEqual(countMoved(1),ones(1,8));
            tc.verifyEqual(countMoved(0),zeros(1,8));
            order = workedOrder();
            tc.verifyEqual(rap.boxOrder(order,eps),[3 6 2 8 1 5 7 4]);
        end

        function baseCoordinates(tc)
            configs = rap.methodConfigs();
            [plan,result] = rap.runConfig(workedOrder(),configs(1));
            tc.verifyEqual(fieldnames(result),{'orderId';'configId';'boxCount';'palletCount';'erc';'issueCount'});
            tc.verifyEqual(result.orderId,"SYN");
            tc.verifyEqual(result.configId,"B0");
            tc.verifyEqual([result.boxCount result.palletCount result.issueCount],[8 1 0]);
            tc.verifyEqual(result.erc,0.2239,'AbsTol',1e-9);
            tc.verifyEqual([plan.placements.boxId],compose("SYN-%03d",[3;4;6;2;8;1;5;7]).');
            tc.verifyEqual(vertcat(plan.placements.xyzMm),[0 0 0;0 400 0;600 0 0;0 0 300; ...
                0 400 300;800 400 0;800 400 200;600 0 300]);
        end

        function workedAllSettings(tc)
            [actual,valid] = workedRows();
            a = [1 0.2239 550];
            b = [1 0.38382 600];
            c = [2 0.02392 600];
            d = [1 0.03984 600];
            e = [1 0.1878 550];
            f = [1 0.045601 650];
            expected = [a;repmat(b,3,1);repmat(c,3,1);repmat(d,2,1); ...
                repmat(a,5,1);repmat(e,3,1);repmat(a,6,1);repmat(f,2,1); ...
                a;f;repmat(c,3,1);repmat(d,3,1)];
            tc.verifyEqual(actual(:,[1 3]),expected(:,[1 3]));
            tc.verifyEqual(actual(:,2),expected(:,2),'AbsTol',1e-9);
            tc.verifyTrue(valid);
        end

        function referenceSequences(tc)
            checks = compareSequences(tc.Reference.sequences);
            tc.verifyGreaterThanOrEqual(size(checks,1),30);
            tc.verifyEmpty(find(~all(checks,2)));
        end

        function referencePlans(tc)
            [checks,failures] = compareOrders(tc.Reference.orders);
            tc.verifyGreaterThanOrEqual(size(checks,1),8);
            tc.verifySize(checks,[numel(tc.Reference.orders) 33]);
            tc.verifyEqual(failures,strings(0,1));
            tc.verifyTrue(all(checks,'all'));
        end

        function equivalentRowsAndZeroSettings(tc)
            order = workedOrder();
            configs = rap.methodConfigs();
            tc.verifyTrue(isequal(rap.runConfig(order,configs(26)),rap.runConfig(order,configs(21))));
            tc.verifyTrue(isequal(rap.runConfig(order,configs(27)),rap.runConfig(order,configs(25))));
            tc.verifyTrue(all(compareToBase(order,configs)));
        end

        function labelsAndCustomNumbers(tc)
            order = workedOrder();
            configs = rap.methodConfigs();
            custom = configs(2);
            custom.configId = "B1-test";
            custom.theta = 0.37;
            custom.lambdaMm = 642.5;
            custom.muMm = 38.25;
            before = order;
            saved = custom;
            [p,r] = rap.runConfig(order,custom);
            [again,r2] = rap.runConfig(order,custom);
            tc.verifyEqual(p,rap.packOrder(order,rap.boxOrder(order,0.37),[642.5 38.25]));
            tc.verifyEqual(r.configId,"B1-test");
            tc.verifyTrue(isequal(p,again) && isequal(r,r2));
            tc.verifyTrue(isequaln(order,before) && isequal(custom,saved));
        end

        function columnAndLexicalIds(tc)
            order = fromBoxes(repmat([220 150 200 5],3,1),[]);
            order.boxes(1).boxId = "B-2";
            order.boxes(2).boxId = "B-10";
            order.boxes(3).boxId = "B-1";
            order.boxes = order.boxes.';
            tc.verifyEqual(rap.boxOrder(order,1),[3 2 1]);
            order.boxes(2).isHighRisk = true;
            tc.verifyEqual(rap.boxOrder(order,1),[3 1 2]);
        end

        function singleBox(tc)
            order = fromBoxes([600 400 200 8],1);
            configs = rap.methodConfigs();
            [plan,result] = rap.runConfig(order,configs(33));
            tc.verifyEqual(rap.boxOrder(order,0.5),1);
            tc.verifyEqual(plan.placements.xyzMm,[0 0 0]);
            tc.verifyEqual(result,struct('orderId',"SYN",'configId',"M1R-8", ...
                'boxCount',1,'palletCount',1,'erc',0,'issueCount',0));
        end

        function invalidOrders(tc)
            configs = rap.methodConfigs();
            order = workedOrder();
            empty = order;
            empty.boxes = empty.boxes([]);
            tc.verifyError(@() rap.boxOrder(empty,0),'rap:InvalidOrder');
            tc.verifyError(@() rap.runConfig(empty,configs(1)),'rap:InvalidOrder');
            bad = order;
            bad.boxes(1).lengthMm = -1;
            tc.verifyError(@() rap.runConfig(bad,configs(2)),'rap:InvalidOrder');
            bad = order;
            bad.boxes(1).recallProbability = 1;
            tc.verifyError(@() rap.runConfig(bad,configs(3)),'rap:InvalidOrder');
            bad.boxes(1).recallProbability = 1.2;
            tc.verifyError(@() rap.boxOrder(bad,0.5),'rap:InvalidOrder');
            huge = fromBoxes([1300 400 200 2],[]);
            tc.verifyError(@() rap.runConfig(huge,configs(4)),'rap:BoxTooLarge');
        end

        function invalidShares(tc)
            order = workedOrder();
            err = 'rap:PostponeShare';
            tc.verifyError(@() rap.boxOrder(order,-eps),err);
            tc.verifyError(@() rap.boxOrder(order,1+eps),err);
            tc.verifyError(@() rap.boxOrder(order,Inf),err);
            tc.verifyError(@() rap.boxOrder(order,NaN),err);
            tc.verifyError(@() rap.boxOrder(order,1i),err);
            tc.verifyError(@() rap.boxOrder(order,[]),err);
            tc.verifyError(@() rap.boxOrder(order,[0 1]),err);
            tc.verifyError(@() rap.boxOrder(order,"0"),err);
        end

        function invalidConfigurations(tc)
            order = workedOrder();
            configs = rap.methodConfigs();
            c = configs(1);
            err = 'rap:MethodConfig';
            tc.verifyError(@() rap.runConfig(order,[]),err);
            tc.verifyError(@() rap.runConfig(order,configs),err);
            tc.verifyError(@() rap.runConfig(order,rmfield(c,'muMm')),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'configId','B0')),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'configId',string(missing))),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'method',["B0" "B1"])),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'method'," ")),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'theta',-1)),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'theta',1.1)),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'theta',NaN)),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'theta',single(0.5))),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'lambdaMm',Inf)),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'lambdaMm',-eps)),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'lambdaMm',1i)),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'muMm',-1)),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'muMm',[0 0])),err);
            tc.verifyError(@() rap.runConfig(order,changed(c,'muMm',"10")),err);
        end

        function timedCatalog(tc)
            verified = [timeCatalog(43,20261230) timeCatalog(90,20261231)];
            tc.verifyTrue(all(verified));
        end
    end
end

function c = changed(c,key,value)
c.(key) = value;
end

function order = syntheticOrder(data)
n = size(data,1);
compact = struct('orderId',"SYN",'destination',"Test",'boxCount',n,'firstBox',1, ...
    'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',data(:,1:3), ...
    'weightKg',data(:,4));
order = rap.makeOrder(compact,"SYN",1,0.03);
end

function order = fromBoxes(data,high)
order = syntheticOrder(data);
for j = 1:numel(order.boxes)
    flagged = ismember(j,high);
    order.boxes(j).recallProbability = 0.01+0.19*double(flagged);
    order.boxes(j).isHighRisk = flagged;
end
end

function order = workedOrder()
order = fromBoxes([400 300 200 8;600 400 250 12;600 400 300 12;800 300 300 10; ...
    400 300 200 8;600 400 300 12;300 200 150 4;500 300 200 9],[2 4 5]);
end

function [sequences,moved] = allShares(order)
n = numel(order.boxes);
sequences = zeros(9,n);
moved = zeros(1,9);
for k = 0:8
    sequence = rap.boxOrder(order,k/8);
    sequences(k+1,:) = sequence;
    moved(k+1) = n-find(~[order.boxes(sequence).isHighRisk],1,'last');
end
end

function counts = countMoved(k)
order = fromBoxes(repmat([100 100 50 5],k+1,1),1:k);
[~,moved] = allShares(order);
counts = moved(2:9);
end

function [values,ok] = workedRows()
configs = rap.methodConfigs();
order = workedOrder();
values = zeros(33,3);
ok = true;
for i = 1:33
    [plan,result] = rap.runConfig(order,configs(i));
    values(i,:) = [result.palletCount result.erc max([plan.pallets.topMm])];
    ok = ok && result.issueCount == 0 && result.boxCount == 8 && ...
        result.orderId == order.orderId && result.configId == configs(i).configId;
end
end

function checks = compareToBase(order,configs)
base = rap.runConfig(order,configs(1));
checks = false(1,numel(configs));
for k = 1:numel(configs)
    c = configs(k);
    c.theta = 0;
    c.lambdaMm = 0;
    c.muMm = 0;
    checks(k) = isequal(rap.runConfig(order,c),base);
end
end

function c = item(cases,k)
if iscell(cases)
    c = cases{k};
else
    c = cases(k);
end
end

function checks = compareSequences(cases)
checks = false(numel(cases),9);
for i = 1:numel(cases)
    c = item(cases,i);
    rows = c.rows;
    if isvector(rows)
        rows = reshape(rows,1,5);
    end
    n = size(rows,1);
    order = fromBoxes([rows(:,2:4) ones(n,1)],find(rows(:,5)));
    for j = 1:n
        order.boxes(j).boxId = string(sprintf('SYN-%03d',rows(j,1)));
    end
    shuffled = order;
    shuffled.boxes = order.boxes(rap.seededOrder(n,20270800+i));
    for k = 0:8
        seq = rap.boxOrder(order,k/8);
        other = rap.boxOrder(shuffled,k/8);
        checks(i,k+1) = isequal(seq,c.sequences(k+1,:)) && ...
            isequal([order.boxes(seq).boxId],[shuffled.boxes(other).boxId]);
    end
end
end

function plan = decodePlan(entry)
pallets = reshape(entry.pallets,1,[]);
for j = 1:numel(pallets)
    pallets(j).palletId = string(pallets(j).palletId);
    pallets(j).orderId = string(pallets(j).orderId);
    pallets(j).state = string(pallets(j).state);
    pallets(j).boxIds = reshape(string(pallets(j).boxIds),1,[]);
end
rows = entry.positions;
blank = struct('boxId',"",'palletId',"",'sequence',0,'xyzMm',zeros(1,3),'rotationDeg',0);
placements = repmat(blank,1,size(rows,1));
for j = 1:size(rows,1)
    placements(j).boxId = string(sprintf('SYN-%03d',rows(j,1)));
    placements(j).palletId = pallets(rows(j,2)).palletId;
    placements(j).sequence = rows(j,3);
    placements(j).xyzMm = rows(j,4:6);
    placements(j).rotationDeg = rows(j,7);
end
plan = struct('placements',placements,'pallets',pallets);
end

function [checks,failures] = compareOrders(cases)
configs = rap.methodConfigs();
checks = false(numel(cases),numel(configs));
failures = strings(0,1);
for k = 1:numel(cases)
    c = item(cases,k);
    order = fromBoxes(c.boxes,c.high);
    before = order;
    for j = 1:numel(configs)
        link = c.links(j);
        target = item(c.plans,link.planIndex);
        [actual,result] = rap.runConfig(order,configs(j));
        checks(k,j) = configs(j).configId == string(link.configId) && ...
            isequal(actual,decodePlan(target)) && isempty(rap.checkPlan(order,actual)) && ...
            result.orderId == order.orderId && result.configId == configs(j).configId && ...
            result.boxCount == numel(order.boxes) && result.palletCount == numel(target.pallets) && ...
            result.issueCount == 0 && abs(result.erc-target.erc) <= 1e-9 && isequaln(order,before);
        if ~checks(k,j)
            failures(end+1,1) = "Order " + k + " setting " + configs(j).configId;
        end
    end
end
end

function ok = timeCatalog(n,seed)
% Repeat the v12 inputs. Each setting supplies its own loading order.
values = reshape(rap.seededOrder(4*n,seed),n,4);
data = [160+mod(values(:,1)*13,280) 130+mod(values(:,2)*17,240) ...
    80+mod(values(:,3)*11,200) 5+mod(values(:,4)*7,21)];
order = syntheticOrder(data);
[p,high] = rap.assignRecall(n,0.03,100001);
ok = isequal([order.boxes.recallProbability].',p) && isequal([order.boxes.isHighRisk].',high);
configs = rap.methodConfigs();
seconds = zeros(1,numel(configs));
for k = 1:numel(configs)
    start = tic;
    [plan,result] = rap.runConfig(order,configs(k));
    seconds(k) = toc(start);
    ok = ok && result.issueCount == 0 && isfinite(result.erc) && ...
        numel(plan.placements) == n && result.configId == configs(k).configId;
end
[longest,index] = max(seconds);
fprintf('V13_RUN_CONFIG boxes=%d seed=%d count=%d median_s=%.9f max_s=%.9f longest=%s samples_s=', ...
    n,seed,numel(configs),median(seconds),longest,configs(index).configId);
fprintf(' %.9f',seconds);
fprintf('\n');
end
