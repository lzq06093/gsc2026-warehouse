classdef smallExactTest < matlab.unittest.TestCase
    % Small-grid lower bounds with synthetic recall probabilities.
    properties
        Cases
    end

    methods (TestClassSetup)
        function loadFixture(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            path = fullfile(here,'fixtures','small_expected.json');
            data = jsondecode(fileread(path,Encoding="UTF-8"));
            tc.Cases = data.cases;
        end
    end

    methods (Test)
        function twoFullLayers(tc)
            order = fullLayers(2,1);
            saved = order;
            [row,exact] = rap.compareSmall(order);
            tc.verifyEqual(fieldnames(exact),{'status';'erc';'placed';'rotationsDeg';'seconds'; ...
                'variableCount';'constraintCount'});
            tc.verifyEqual(fieldnames(row),{'orderId';'boxCount';'status';'exactErc'; ...
                'configId';'methodErc';'gap'});
            tc.verifyEqual(exact.status,"optimal");
            tc.verifyEqual(exact.placed,[0 0 300 1200 800 300;0 0 0 1200 800 300]);
            tc.verifyEqual(exact.rotationsDeg,zeros(2,1));
            tc.verifyEqual(row.orderId,order.orderId);
            tc.verifyEqual(row.boxCount,2);
            tc.verifyEqual(row.status,"optimal");
            tc.verifyEqual(row.configId,"M1R-3");
            tc.verifyEqual([exact.erc row.exactErc row.methodErc row.gap],[0.008 0.008 0.008 0],'AbsTol',1e-9);
            tc.verifyGreaterThan(exact.variableCount,0);
            tc.verifyGreaterThan(exact.constraintCount,0);
            tc.verifyGreaterThanOrEqual(exact.seconds,0);
            tc.verifyTrue(isequaln(saved,order));
        end

        function fiveFullLayers(tc)
            [row,exact] = rap.compareSmall(fullLayers(5,2),30);
            tc.verifyEqual(exact.status,"optimal");
            tc.verifyEqual(exact.placed(2,3),1200);
            tc.verifyEqual(sort(exact.placed(:,3)),(0:300:1200).');
            tc.verifyEqual([exact.erc row.exactErc row.methodErc],repmat(0.090528182,1,3),'AbsTol',1e-9);
            tc.verifyEqual(row.configId,"M1R-3");
            tc.verifyEqual(row.gap,0,'AbsTol',1e-9);
        end

        function sixFullLayers(tc)
            [row,exact] = rap.compareSmall(fullLayers(6,1));
            tc.verifyEqual(row.status,"infeasible");
            tc.verifyEqual(exact.status,"infeasible");
            tc.verifyEqual(exact.placed,zeros(0,6));
            tc.verifyEqual(exact.rotationsDeg,zeros(0,1));
            tc.verifyEqual(row.configId,"");
            tc.verifyTrue(all(isnan([exact.erc row.exactErc row.methodErc row.gap])));
        end

        function excludeCheaperTwoPalletPlans(tc)
            order = smallOrder([2 1 2 1;2 1 1 20;2 2 1 20;3 2 1 20]);
            [row,exact] = rap.compareSmall(order);
            tc.verifyEqual(exact.status,"optimal");
            tc.verifyEqual(row.configId,"B0");
            tc.verifyEqual([exact.erc row.exactErc row.methodErc row.gap], ...
                [0.5244 0.5244 0.646 0.1216],'AbsTol',1e-9);
            [counts,values] = lastSix(order);
            tc.verifyEqual(counts,2*ones(1,6));
            tc.verifyEqual(values,0.16*ones(1,6),'AbsTol',1e-9);
            tc.verifyLessThan(max(values),row.exactErc);
        end

        function singleBoxAndTurnRestrictions(tc)
            order = smallOrder([2 1 1 20]);
            order.boxes.allowedRotationsDeg = 90;
            exact = rap.smallExact(order);
            tc.verifyEqual(exact.status,"optimal");
            tc.verifyEqual(exact.rotationsDeg,90);
            tc.verifyEqual(exact.placed(1,4:6),[400 800 300]);
            tc.verifyEqual(exact.erc,0);
            order.boxes.allowedRotationsDeg = 0;
            straight = rap.smallExact(order);
            tc.verifyEqual(straight.status,"optimal");
            tc.verifyEqual(straight.rotationsDeg,0);
            tc.verifyEqual(straight.placed(1,4:6),[800 400 300]);
            order.boxes.lengthMm = 1200;
            order.boxes.allowedRotationsDeg = 90;
            noFit = rap.smallExact(order);
            tc.verifyEqual(noFit.status,"infeasible");
        end

        function weightLimit(tc)
            order = fullLayers(2,1);
            order.boxes(1).weightKg = 980;
            exact = rap.smallExact(order);
            tc.verifyEqual(exact.status,"optimal");
            order.boxes(1).weightKg = 981;
            rejected = rap.smallExact(order);
            tc.verifyEqual(rejected.status,"infeasible");
            tc.verifyTrue(isnan(rejected.erc));
            tc.verifyEqual(rejected.placed,zeros(0,6));
            tc.verifyEqual(rejected.rotationsDeg,zeros(0,1));
            tc.verifyEqual([rejected.seconds rejected.variableCount rejected.constraintCount],[0 0 0]);
        end

        function invalidSmallOrders(tc)
            err = 'rap:SmallExactInput';
            order = fullLayers(2,1);
            tc.verifyError(@() rap.smallExact(fullLayers(7,1)),err);
            tc.verifyError(@() rap.smallExact(struct()),err);
            tc.verifyError(@() rap.smallExact(changed(order,'lengthMm',1100)),err);
            tc.verifyError(@() rap.smallExact(changed(order,'widthMm',750)),err);
            tc.verifyError(@() rap.smallExact(changed(order,'heightMm',450)),err);
            tc.verifyError(@() rap.smallExact(changed(order,'weightKg',-1)),err);
            tc.verifyError(@() rap.smallExact(changed(order,'recallProbability',1)),err);
            order.boxes = order.boxes([]);
            tc.verifyError(@() rap.smallExact(order),err);
            tc.verifyError(@() rap.compareSmall(order),err);
        end

        function invalidTimeLimits(tc)
            order = fullLayers(2,1);
            err = 'rap:SmallExactInput';
            tc.verifyError(@() rap.smallExact(order,0),err);
            tc.verifyError(@() rap.smallExact(order,-1),err);
            tc.verifyError(@() rap.smallExact(order,Inf),err);
            tc.verifyError(@() rap.smallExact(order,NaN),err);
            tc.verifyError(@() rap.smallExact(order,1i),err);
            tc.verifyError(@() rap.smallExact(order,[]),err);
            tc.verifyError(@() rap.smallExact(order,[1 2]),err);
            tc.verifyError(@() rap.compareSmall(order,"30"),err);
        end

        function threeThroughFiveBoxes(tc)
            [counts,failed] = compareCases(tc.Cases,1:20);
            tc.verifyEqual(counts,[5 7 8 0]);
            tc.verifyEqual(failed,strings(0,1));
        end

        function sixBoxes(tc)
            [counts,failed] = compareCases(tc.Cases,21:30);
            tc.verifyEqual(counts,[0 0 0 10]);
            tc.verifyEqual(failed,strings(0,1));
        end
    end
end

function order = smallOrder(data)
n = size(data,1);
compact = struct('orderId',"SYN",'destination',"Test",'boxCount',n,'firstBox',1, ...
    'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',data(:,1:3).*[400 400 300], ...
    'weightKg',20*ones(n,1));
order = rap.makeOrder(compact,"SYN",1,0.03);
for j = 1:n
    order.boxes(j).recallProbability = data(j,4)/100;
    order.boxes(j).isHighRisk = data(j,4) == 20;
end
end

function order = fullLayers(n,high)
data = repmat([3 2 1 1],n,1);
data(high,4) = 20;
order = smallOrder(data);
end

function order = changed(order,key,value)
order.boxes(1).(key) = value;
end

function [counts,values] = lastSix(order)
configs = rap.methodConfigs();
counts = zeros(1,6);
values = zeros(1,6);
for j = 1:6
    [~,result] = rap.runConfig(order,configs(27+j));
    counts(j) = result.palletCount;
    values(j) = result.erc;
end
end

function ok = matches(value,expected,tolerance)
if isempty(expected)
    ok = isnan(value);
else
    ok = isfinite(value) && abs(value-expected) <= tolerance;
end
end

function [counts,failed] = compareCases(cases,indices)
counts = zeros(1,4);
failed = strings(0,1);
for k = indices
    c = cases(k);
    order = smallOrder(c.boxes);
    original = order;
    n = numel(order.boxes);
    counts(n-2) = counts(n-2)+1;
    [row,exact] = rap.compareSmall(order,30);
    fprintf('\nV14_SMALL_GAP case=%02d boxes=%d status=%s exact=%.15g config=%s method=%.15g gap=%.15g seconds=%.9f variables=%d constraints=%d\n', ...
        k,n,row.status,row.exactErc,row.configId,row.methodErc,row.gap,exact.seconds, ...
        exact.variableCount,exact.constraintCount);
    ok = isequaln(order,original) && c.caseId == k && row.orderId == order.orderId && ...
        row.boxCount == n && row.status == exact.status && row.configId == string(c.configId) && ...
        matches(row.methodErc,c.methodErc,1e-9) && isequaln(row.exactErc,exact.erc);
    if row.status == "timeout"
        ok = ok && n == 6 && isnan(row.exactErc) && isnan(row.gap);
    else
        ok = ok && row.status == string(c.status) && matches(row.exactErc,c.exactErc,1e-6) && ...
            matches(row.gap,c.gap,1e-6);
    end
    if exact.status == "optimal"
        ok = ok && isequal(size(exact.placed),[n 6]) && isequal(size(exact.rotationsDeg),[n 1]) && ...
            all(mod(exact.placed,[400 400 300 400 400 300]) == 0,'all') && ...
            abs(rap.erc(rap.blockers(exact.placed),[order.boxes.recallProbability].')-exact.erc) <= 1e-12;
    else
        ok = ok && isnan(exact.erc) && isequal(exact.placed,zeros(0,6)) && ...
            isequal(exact.rotationsDeg,zeros(0,1));
    end
    if ~ok
        failed(end+1,1) = "case " + k + " expected " + string(c.status) + " " + string(c.configId);
    end
end
end
