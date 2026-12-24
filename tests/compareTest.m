classdef compareTest < matlab.unittest.TestCase
    % Synthetic inputs only. No comparison is a gate verdict.
    properties
        Reference
        Methods
    end

    methods (TestClassSetup)
        function loadReference(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            folder = fullfile(here,'fixtures');
            tc.Reference = jsondecode(fileread(fullfile(folder,'compare_expected.json'),Encoding="UTF-8"));
            previous = jsondecode(fileread(fullfile(folder,'methods_expected.json'),Encoding="UTF-8"));
            tc.Methods = previous.orders;
        end
    end

    methods (Test)
        function constants(tc)
            tc.verifyEqual(rap.gateSettings(),struct('tieTolerance',1e-9,'resamples',10000, ...
                'bootstrapSeed',20270108,'maxOverLimitShare',0.02));
        end

        function handSelection(tc)
            p = [1 2 3;3 2 1;2 2 1;3 2 1;2 2 3;4 3 3;3 2 2;2 2 2;3 2 1];
            e = [2 1 0;1 1+1e-12 4;1 1 4;1 1+1e-6 2;1 0 0;0 3 2;0 1 1+1e-12;1 1 1;0 1e-9 1.5e-9];
            limit = [2;3;3;3;2;2;1;1;3];
            [chosen,over] = rap.pickPlan(p,e,limit);
            tc.verifyEqual(chosen,[2;2;1;1;2;3;2;1;2]);
            tc.verifyEqual(over,logical([0;0;0;0;0;1;1;1;0]));
            tc.verifyEqual(rap.pickPlan([4 3 3],[0 1+1e-6 1],2),3);
            tc.verifyEqual(rap.pickPlan([1 2 3],[2 2 2],3),1);
        end

        function fourOrderExample(tc)
            [runs,tuned] = fourOrders();
            prior = runs;
            saved = tuned;
            result = rap.comparePlans(runs,tuned);
            tc.verifySize(result,[1 4]);
            tc.verifyEqual(fieldnames(result),{'budget';'proposal';'simpleRule';'orderCount'; ...
                'simpleMeanErc';'proposalMeanErc';'meanDifference';'bootstrapLow';'bootstrapHigh'; ...
                'tLow';'tHigh';'overLimitCount';'orders'});
            tc.verifyEqual(fieldnames(result(1).orders),{'orderId';'simpleConfigId';'simplePallets'; ...
                'simpleErc';'proposalConfigId';'proposalPallets';'proposalErc';'difference';'overLimit'});
            tc.verifyEqual(result(1).orders.difference,[-0.1;-0.1;-0.1;0],'AbsTol',1e-12);
            tc.verifyEqual(result(3).orders.difference,[0.1;-0.1;-0.1;0],'AbsTol',1e-12);
            tc.verifyEqual(result(1).orders.overLimit,logical([0;1;0;0]));
            tc.verifyEqual(result(3).orders.overLimit,logical([0;1;0;0]));
            tc.verifyEqual([result([1 3]).meanDifference],[-0.075 -0.025],'AbsTol',1e-12);
            tc.verifyEqual([result([1 3]).bootstrapLow],[-0.1 -0.1],'AbsTol',1e-12);
            tc.verifyEqual([result([1 3]).bootstrapHigh],[-0.025 0.05],'AbsTol',1e-12);
            tc.verifyEqual([result([1 3]).tLow],[-0.154561158 -0.177348018],'AbsTol',1e-9);
            tc.verifyEqual([result([1 3]).tHigh],[0.004561158 0.127348018],'AbsTol',1e-9);
            tc.verifyTrue(matchesComparison(result,runs,tuned,tc.Reference.four));
            tc.verifyTrue(isequal(prior,runs) && isequal(saved,tuned));
            tc.verifyTrue(isequal(result,rap.comparePlans(runs,tuned)));
        end

        function formulaTuning(tc)
            runs = formulaTable(50);
            before = runs;
            tuned = rap.tuneSettings(runs);
            tc.verifyEqual(fieldnames(tuned),{'simpleRule';'choices'});
            tc.verifySize(tuned.choices,[1 4]);
            tc.verifyEqual(fieldnames(tuned.choices),{'method';'configIds';'meanErc';'tiedCount';'allMeans'});
            tc.verifyEqual(tuned.simpleRule,"B2");
            tc.verifyEqual(tuned.choices(1).configIds,["B1-2" "B1-3" "B1-5" "B1-7"]);
            tc.verifyEqual(tuned.choices(2).configIds,["B2-3" "B2-5" "B2-6" "B2-7"]);
            tc.verifyEqual(tuned.choices(3).configIds,["M1-1" "M1-6" "M1-7" "M1-8"]);
            tc.verifyEqual(tuned.choices(4).configIds,["M1R-3" "M1R-6" "M1R-7" "M1R-8"]);
            tc.verifyEqual([tuned.choices.meanErc],[0.3375 0.2855 0.3935 0.2990],'AbsTol',1e-12);
            tc.verifyEqual([tuned.choices.tiedCount],[1 1 5 1]);
            tc.verifyTrue(matchesTuning(tuned,tc.Reference.formulaTune));
            tc.verifyTrue(isequal(tuned,rap.tuneSettings(runs)) && isequal(runs,before));
        end

        function formulaComparisons(tc)
            tuned = rap.tuneSettings(formulaTable(50));
            runs = formulaTable(61);
            result = rap.comparePlans(runs,tuned);
            expected = [0.300409836 0.440983607 0.140573770 0.034426230 0.249590164 0.030905958 0.250241583 2; ...
                0.300409836 0.525819672 0.225409836 0.086680328 0.372131148 0.078985399 0.371834274 2; ...
                0.366803279 0.448360656 0.081557377 -0.040573770 0.203688525 -0.042844332 0.205959086 2; ...
                0.366803279 0.525819672 0.159016393 0.007581967 0.316803279 0.001858334 0.316174453 2];
            tc.verifyEqual(summaryMatrix(result),expected,'AbsTol',1e-9);
            tc.verifyTrue(matchesComparison(result,runs,tuned,tc.Reference.formulaCompare));
            selected = ["B0" fliplr([tuned.choices.configIds])];
            [~,columns] = ismember(selected,runs.configId);
            tc.verifyTrue(isequal(result,rap.comparePlans(subtable(runs,columns),tuned)));
            extra = runs;
            unused = ~ismember(runs.configId,selected);
            extra.erc(:,unused) = 0;
            extra.pallets(:,unused) = 1;
            tc.verifyTrue(isequal(result,rap.comparePlans(extra,tuned)));
        end

        function firstGroupAndSimpleTie(tc)
            runs = tableOf(ones(3,33),10*ones(3,33));
            runs.erc(:,2:9) = 1+1e-12;
            runs.erc(:,9:17) = 1;
            tied = rap.tuneSettings(runs);
            tc.verifyEqual(tied.simpleRule,"B1");
            tc.verifyEqual(tied.choices(1).configIds,runs.configId(2:5));
            tc.verifyEqual(tied.choices(1).meanErc,1+1e-12,'AbsTol',1e-15);
            tc.verifyEqual([tied.choices.tiedCount],[70 70 70 70]);
            runs.erc(:,2:9) = 1+1e-6;
            lower = rap.tuneSettings(runs);
            tc.verifyEqual(lower.simpleRule,"B2");
        end

        function seededTables(tc)
            [tuning,comparisons] = verifySeeded(tc.Reference);
            tc.verifyGreaterThanOrEqual(numel(tuning),20);
            tc.verifyGreaterThanOrEqual(numel(comparisons),8);
            tc.verifyEmpty(find(~tuning));
            tc.verifyEmpty(find(~comparisons));
        end

        function syntheticEndToEnd(tc)
            [runs,clean] = methodTable(tc.Methods);
            tc.verifySize(runs.erc,[10 33]);
            tc.verifyTrue(clean);
            tuned = rap.tuneSettings(runs);
            tc.verifyTrue(matchesTuning(tuned,tc.Reference.integratedTune));
            result = rap.comparePlans(runs,tuned);
            tc.verifyTrue(matchesComparison(result,runs,tuned,tc.Reference.integratedCompare));
        end

        function sharedDrawsAndStream(tc)
            [low,high,trace] = rap.bootstrapMean([1;2;3;4]);
            tc.verifyEqual(trace.indices(1:12),[4 2 3 3 2 3 2 2 2 3 2 2]);
            tc.verifyEqual(trace.indices(1:12),tc.Reference.draws(:).');
            tc.verifySize(trace.indices,[4 10000]);
            tc.verifyEqual(replayShuffle(trace.z,101),rap.seededOrder(101,20270108));
            tc.verifyEqual(replayShuffle(trace.z,1001),rap.seededOrder(1001,20270108));
            tc.verifyLessThan(low,high);
            i = (1:13).';
            v = (-1).^i.*(i.^3+7*i)/1000;
            d = [v -2*v i/13 i.^2/7];
            before = d;
            [a,b] = rap.bootstrapMean(d);
            [c,e] = rap.bootstrapMean(d);
            [separateLow,separateHigh] = oneAtATime(d);
            tc.verifyEqual([a(1) b(1)],tc.Reference.boundary(:).','AbsTol',1e-12);
            tc.verifyTrue(isequal(a,c,separateLow) && isequal(b,e,separateHigh));
            tc.verifyTrue(isequal(d,before));
        end

        function constantAndTwoRows(tc)
            [a,b] = rap.bootstrapMean([1 3;1 7]);
            [p,q] = rap.tInterval([1 3;1 7]);
            tc.verifyEqual(a,[1 3]);
            tc.verifyEqual(b,[1 7]);
            tc.verifyEqual(p,[1 5-2*12.7062047361747],'AbsTol',1e-9);
            tc.verifyEqual(q,[1 5+2*12.7062047361747],'AbsTol',1e-9);
            d = repmat([-0.1 2.3 0],17,1);
            [a,b] = rap.bootstrapMean(d);
            [p,q] = rap.tInterval(d);
            tc.verifyTrue(isequal(a,b,p,q,d(1,:)));
        end

        function invalidRunLabels(tc)
            r = formulaTable(3);
            err = 'rap:RunTable';
            tc.verifyError(@() rap.tuneSettings([]),err);
            tc.verifyError(@() rap.tuneSettings([r r]),err);
            tc.verifyError(@() rap.tuneSettings(rmfield(r,'erc')),err);
            tc.verifyError(@() rap.tuneSettings(orderfields(r,[2 1 3 4])),err);
            tc.verifyError(@() rap.tuneSettings(changed(r,'orderId',["A";"B"])),err);
            tc.verifyError(@() rap.tuneSettings(changed(r,'orderId',r.orderId.')),err);
            tc.verifyError(@() rap.tuneSettings(changed(r,'orderId',["A";"A";"B"])),err);
            tc.verifyError(@() rap.tuneSettings(changed(r,'orderId',["A";" ";"B"])),err);
            tc.verifyError(@() rap.tuneSettings(changed(r,'orderId',["A";string(missing);"B"])),err);
            tc.verifyError(@() rap.tuneSettings(changed(r,'orderId',[1;2;3])),err);
            tc.verifyError(@() rap.tuneSettings(changed(r,'configId',r.configId.')),err);
            tc.verifyError(@() rap.tuneSettings(changed(r,'configId',cellstr(r.configId))),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'configId',string(missing))),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'configId',"")),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'configId',"unknown")),err);
            tc.verifyError(@() rap.tuneSettings(subtable(r,[])),err);
            tc.verifyError(@() rap.tuneSettings(subtable(r,[1 2 2 4:33])),err);
            tc.verifyError(@() rap.tuneSettings(subtable(r,[2 1 3:33])),err);
            tc.verifyError(@() rap.tuneSettings(subtable(r,[1 3 2 4:33])),err);
            tc.verifyError(@() rap.tuneSettings(subtable(r,1:32)),err);
            tc.verifyError(@() rap.tuneSettings(tableOf(zeros(0,33),zeros(0,33))),err);
        end

        function invalidRunValues(tc)
            r = formulaTable(3);
            err = 'rap:RunTable';
            tc.verifyError(@() rap.tuneSettings(changed(r,'pallets',ones(3,32))),err);
            tc.verifyError(@() rap.tuneSettings(changed(r,'erc',ones(2,33))),err);
            tc.verifyError(@() rap.tuneSettings(changed(r,'erc',ones(3,33,2))),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'pallets',0)),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'pallets',-1)),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'pallets',1.5)),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'pallets',NaN)),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'pallets',Inf)),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'pallets',1i)),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'erc',-eps)),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'erc',NaN)),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'erc',Inf)),err);
            tc.verifyError(@() rap.tuneSettings(broken(r,'erc',1i)),err);
            tc.verifyError(@() rap.tuneSettings(changed(r,'erc',strings(3,33))),err);
            tc.verifyError(@() rap.tuneSettings(changed(r,'pallets',true(3,33))),err);
            tc.verifyError(@() rap.pickPlan([1 2],[1 2],[1 2]),err);
            tc.verifyError(@() rap.pickPlan([1 2],[1 NaN],1),err);
        end

        function missingTunedColumns(tc)
            r = formulaTable(3);
            t = rap.tuneSettings(r);
            err = 'rap:RunTable';
            tc.verifyError(@() rap.comparePlans(subtable(r,2:33),t),err);
            tc.verifyError(@() rap.comparePlans(broken(r,'erc',NaN),t),err);
            tc.verifyError(@() rap.comparePlans(subtable(r,[1 2 2 4:33]),t),err);
            tc.verifyError(@() rap.comparePlans(subtable(r,1:25),t),err);
            tc.verifyError(@() rap.comparePlans(broken(r,'configId'," "),t),err);
            tc.verifyError(@() rap.comparePlans(changed(r,'orderId',["A";"A";"C"]),t),err);
            tc.verifyError(@() rap.comparePlans(r,changed(t,'simpleRule',"M1R")),err);
            t.choices(1).configIds(1) = "missing";
            tc.verifyError(@() rap.comparePlans(r,t),err);
        end

        function invalidDifferences(tc)
            err = 'rap:DifferenceTable';
            tc.verifyError(@() rap.bootstrapMean([1 2]),err);
            tc.verifyError(@() rap.tInterval([1 2]),err);
            tc.verifyError(@() rap.bootstrapMean(zeros(2,0)),err);
            tc.verifyError(@() rap.tInterval([]),err);
            tc.verifyError(@() rap.bootstrapMean([1;Inf]),err);
            tc.verifyError(@() rap.tInterval([NaN;2]),err);
            tc.verifyError(@() rap.bootstrapMean([1;1i]),err);
            tc.verifyError(@() rap.tInterval(["1";"2"]),err);
            tc.verifyError(@() rap.bootstrapMean(ones(2,2,2)),err);
            tc.verifyError(@() rap.tInterval(ones(2,2,2)),err);
        end
    end
end

function r = changed(r,key,value)
r.(key) = value;
end

function r = broken(r,key,value)
r.(key)(1,2) = value;
end

function r = subtable(r,columns)
r.configId = r.configId(columns);
r.pallets = r.pallets(:,columns);
r.erc = r.erc(:,columns);
end

function r = tableOf(pallets,erc)
configs = rap.methodConfigs();
ids = "SYN-"+string((1:size(pallets,1)).');
r = struct('orderId',ids,'configId',[configs.configId],'pallets',pallets,'erc',erc);
end

function runs = formulaTable(n)
i = (1:n).';
c = 0:32;
p = 2+(mod(i.*(c+2),7) == 0)+(mod(i+c.^2,5) == 0)-(mod(i.*c,11) == 5);
e = mod(13*i.^2+29*i.*c+7*c.^2,97)/40+3*(c >= 17 & c <= 21);
runs = tableOf(p,e);
end

function runs = seededTable(seed)
n = mod(seed,1000);
pairs = reshape(rap.seededOrder(66*n,seed)-1,2,[]);
p = reshape(1+mod(pairs(1,:),3),33,n).';
e = reshape(mod(pairs(2,:),6)/8,33,n).';
runs = tableOf(p,e);
end

function [r,t] = fourOrders()
p = [2 3 2 4 4 3 2 4 4;3 2 3 3 4 3 4 4 4;2 3 2 3 3 3 2 4 4;ones(1,9)];
e = [1 0.5 0.8 0.1 0.1 0.4 0.9 0.05 0.05;0.6 0.3 0.4 0.5 0.7 0.2 0.1 0.1 0.1; ...
    0.9 0.5 0.5 0.7 0.8 0.1 0.4 0.1 0.1;0.2*ones(1,9)];
r = tableOf(repmat(p(:,1),1,33),repmat(e(:,1),1,33));
r.orderId = ["A";"B";"C";"D"];
names = ["B1" "B2" "M1" "M1R"];
t = struct('simpleRule',"B1",'choices',repmat(struct('method',"",'configIds',strings(1,4)),1,4));
for k = 1:4
    cols = 1+8*(k-1)+(1:4);
    source = 1+4*(k > 2)+(1:4);
    r.pallets(:,cols) = p(:,source);
    r.erc(:,cols) = e(:,source);
    t.choices(k).method = names(k);
    t.choices(k).configIds = r.configId(cols);
end
end

function correct = matchesTuning(tuned,expected)
choices = tuned.choices;
% JSON arrays of string arrays decode as one cell column per family.
selected = strings(4,4);
for j = 1:4
    selected(j,:) = reshape(string(expected.selected{j}),1,4);
end
correct = tuned.simpleRule == string(expected.simpleRule) && ...
    isequal([choices.method],["B1" "B2" "M1" "M1R"]) && ...
    isequal(vertcat(choices.configIds),selected) && ...
    isequal([choices.tiedCount],expected.tiedCount(:).') && ...
    all(abs([choices.meanErc]-expected.meanErc(:).') <= 1e-9) && ...
    isequal(size([choices.allMeans]),[70 4]) && ...
    all(abs([choices.allMeans]-expected.allMeans.'/expected.units) <= 1e-9,'all');
end

function values = summaryMatrix(r)
values = [[r.simpleMeanErc].' [r.proposalMeanErc].' [r.meanDifference].' ...
    [r.bootstrapLow].' [r.bootstrapHigh].' [r.tLow].' [r.tHigh].' [r.overLimitCount].'];
end

function correct = matchesComparison(result,runs,tuned,expected)
n = numel(runs.orderId);
values = summaryMatrix(result);
correct = isequal([result.budget],["loose" "loose" "tight" "tight"]) && ...
    isequal([result.proposal],["M1R" "M1" "M1R" "M1"]) && ...
    all([result.simpleRule] == tuned.simpleRule) && all([result.orderCount] == n) && ...
    all(abs(values(:,1:7)-expected.summary(:,1:7)) <= 1e-9,'all') && ...
    isequal(values(:,8),expected.summary(:,8));
for k = 1:4
    targets = expected.selections(:,3*(k-1)+(1:3));
    simple = sub2ind(size(runs.erc),(1:n).',targets(:,1));
    proposal = sub2ind(size(runs.erc),(1:n).',targets(:,2));
    orders = result(k).orders;
    correct = correct && isequal(orders.orderId,runs.orderId) && ...
        isequal(orders.simpleConfigId,reshape(runs.configId(targets(:,1)),[],1)) && ...
        isequal(orders.proposalConfigId,reshape(runs.configId(targets(:,2)),[],1)) && ...
        isequal(orders.simplePallets,runs.pallets(simple)) && ...
        isequal(orders.proposalPallets,runs.pallets(proposal)) && ...
        islogical(orders.overLimit) && isequal(orders.overLimit,logical(targets(:,3))) && ...
        all(abs(orders.simpleErc-runs.erc(simple)) <= 1e-9) && ...
        all(abs(orders.proposalErc-runs.erc(proposal)) <= 1e-9) && ...
        all(abs(orders.difference-(runs.erc(proposal)-runs.erc(simple))) <= 1e-9);
end
end

function [tuning,comparisons] = verifySeeded(reference)
tuning = false(numel(reference.tuning),1);
comparisons = false(numel(reference.comparisons),1);
for j = 1:numel(reference.tuning)
    c = reference.tuning(j);
    r = seededTable(c.seed);
    before = r;
    actual = rap.tuneSettings(r);
    tuning(j) = matchesTuning(actual,c.answer) && isequal(r,before);
end
for j = 1:numel(reference.comparisons)
    c = reference.comparisons(j);
    r = seededTable(c.seed);
    before = r;
    tuned = rap.tuneSettings(seededTable(c.tuningSeed));
    saved = tuned;
    start = tic;
    actual = rap.comparePlans(r,tuned);
    elapsed = toc(start);
    if numel(r.orderId) == 200
        fprintf('\nV15_COMPARE orders=200 comparisons=%d seconds=%.9f\n',numel(actual),elapsed);
    end
    comparisons(j) = matchesComparison(actual,r,tuned,c.answer) && ...
        isequal(before,r) && isequal(saved,tuned);
end
end

function [runs,clean] = methodTable(cases)
configs = rap.methodConfigs();
runs = tableOf(zeros(numel(cases),33),zeros(numel(cases),33));
clean = true;
for i = 1:numel(cases)
    c = cases(i);
    n = size(c.boxes,1);
    compact = struct('orderId',runs.orderId(i),'destination',"Test",'boxCount',n,'firstBox',1, ...
        'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',c.boxes(:,1:3), ...
        'weightKg',c.boxes(:,4));
    order = rap.makeOrder(compact,runs.orderId(i),1,0.03);
    for j = 1:n
        high = ismember(j,c.high);
        order.boxes(j).isHighRisk = high;
        order.boxes(j).recallProbability = 0.01+0.19*double(high);
    end
    for k = 1:numel(configs)
        [~,result] = rap.runConfig(order,configs(k));
        runs.erc(i,k) = result.erc;
        runs.pallets(i,k) = result.palletCount;
        link = c.links(k);
        expected = c.plans(link.planIndex);
        clean = clean && result.issueCount == 0 && result.orderId == runs.orderId(i) && ...
            result.configId == string(link.configId) && result.palletCount == numel(expected.pallets) && ...
            abs(result.erc-expected.erc) <= 1e-9;
    end
end
end

function order = replayShuffle(z,n)
order = 1:n;
for i = n:-1:2
    j = floor(i*z(n-i+1)/4294967088)+1;
    order([i j]) = order([j i]);
end
end

function [low,high] = oneAtATime(d)
low = zeros(1,size(d,2));
high = low;
for i = 1:size(d,2)
    [low(i),high(i)] = rap.bootstrapMean(d(:,i));
end
end
