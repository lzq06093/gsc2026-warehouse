classdef ercTest < matlab.unittest.TestCase
    % Exact fixtures use synthetic recall probabilities and synthetic geometry.
    properties
        Reference
        Previous
    end

    methods (TestClassSetup)
        function loadFixtures(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            folder = fullfile(here,'fixtures');
            tc.Reference = jsondecode(fileread(fullfile(folder,'erc_expected.json'),Encoding="UTF-8"));
            previous = jsondecode(fileread(fullfile(folder,'plans_expected.json'),Encoding="UTF-8"));
            tc.Previous = previous.good;
        end
    end

    methods (Test)
        function fourBoxExample(tc)
            placed = bridgeStack();
            D = rap.blockers(placed);
            tc.verifyEqual(D,logical([0 0 1 1;0 0 1 1;0 0 0 1;0 0 0 0]));
            [total,each] = rap.erc(D,[0.01;0.20;0.01;0.05]);
            tc.verifyEqual(each,[0;0;0.20592;0.205124],'AbsTol',1e-12);
            tc.verifyEqual(total,0.411044,'AbsTol',1e-12);
        end

        function interveningGap(tc)
            placed = [0 0 0 600 400 200;600 0 0 600 400 300;500 0 300 700 400 100];
            D = rap.blockers(placed);
            tc.verifyEqual(D,logical([0 0 1;0 0 1;0 0 0]));
            [total,each] = rap.erc(D,[0.20;0.01;0.05]);
            tc.verifyEqual(each,[0;0;0.1976],'AbsTol',1e-12);
            tc.verifyEqual(total,0.1976,'AbsTol',1e-12);
        end

        function reverseRiskOrder(tc)
            D = rap.blockers([0 0 0 200 200 100;0 0 100 200 200 100]);
            tc.verifyEqual(rap.erc(D,[0.20;0.01]),0.198,'AbsTol',1e-12);
            tc.verifyEqual(rap.erc(D,[0.01;0.20]),0.008,'AbsTol',1e-12);
            tc.verifyEqual(rap.erc(D,zeros(2,1)),0);
        end

        function sixCandidates(tc)
            placed = bridgeStack();
            placed = placed(1:3,:);
            rows = rap.candidates(placed,[400 400 200],[0 90],30,10);
            risk = [0.01 0;0.20 1;0.01 0];
            [ranked,delta,mixed,score] = rap.rankCandidates(rows,placed,rap.blockers(placed), ...
                risk,[0.05 0],[500 75]);
            tc.verifyEqual(ranked,[[0 400 0;200 400 0;600 400 0;800 400 0;200 0 400;600 0 400] ...
                repmat([400 400 200 0],6,1)]);
            tc.verifyEqual(delta,[zeros(4,1);0.205124;0.205124],'AbsTol',1e-12);
            tc.verifyEqual(mixed,[0;0;0;0;1;1]);
            tc.verifyEqual(score,[200;200;200;200;777.562;777.562],'AbsTol',1e-10);
        end

        function scoreTieAndSwitch(tc)
            order = makeSynthetic([1200 400 300 10;1200 400 200 10;1200 400 200 10], ...
                [0.01 0;0.20 1;0.01 0]);
            weights = [0 0;500 0;0 75;0 100;750 0;0 150];
            [xyz,totals] = examplePlans(order,weights);
            tc.verifyEqual(xyz(1:2,:,:),repmat([0 0 0;0 400 0],1,1,6));
            tc.verifyEqual(reshape(xyz(3,:,:),3,[]).',[repmat([0 400 200],4,1);repmat([0 0 300],2,1)]);
            tc.verifyEqual(totals,[0.198;0.198;0.198;0.198;0.0099;0.0099],'AbsTol',1e-12);
            [placed,~,~,~] = rap.packPallet(order.boxes,1:2);
            [ranked,~,~,score] = rankNext(order,placed,3,[0 100]);
            tc.verifyEqual(score,[500;500]);
            tc.verifyEqual(ranked(:,1:3),[0 400 200;0 0 300]);
        end

        function stabilityAfterRanking(tc)
            order = makeSynthetic([900 700 200 5;1100 500 100 5;700 600 200 5;600 400 100 5], ...
                [0.01 0;0.20 1;0.01 0;0.01 0]);
            [xyz,totals] = examplePlans(order,[500 0;0 100]);
            tc.verifyEqual(xyz,repmat([0 0 0;0 0 200;0 0 300;0 0 500],1,1,2));
            tc.verifyEqual(totals,[0.4276808;0.4276808],'AbsTol',1e-12);
            [placed,~,~,~] = rap.packPallet(order.boxes,1:3);
            first = rankNext(order,placed,4,[500 0]);
            second = rankNext(order,placed,4,[0 100]);
            tc.verifyEqual(first(1:2,1:3),[700 0 300;0 0 500]);
            tc.verifyEqual(second(1:2,1:3),[700 0 300;0 0 500]);
            trial = rap.packOrder(order,1:4,[500 0]);
            trial.placements(4).xyzMm = first(1,1:3);
            trial.placements(4).rotationDeg = first(1,7);
            trial.pallets.topMm = 500;
            tc.verifyEqual(extractBefore(rap.checkPlan(order,trial),": "),"balance");
        end

        function emptyAndTolerance(tc)
            empty = zeros(0,6);
            D = rap.blockers(empty);
            tc.verifyEqual(D,false(0,0));
            [total,each] = rap.erc(D,zeros(0,1));
            tc.verifyEqual(total,0);
            tc.verifyEqual(each,zeros(0,1));
            [ranked,d,m,s] = rap.rankCandidates(zeros(0,7),empty,D,zeros(0,2),[0 0],[0 0]);
            tc.verifyEqual(ranked,zeros(0,7));
            tc.verifyEqual([d m s],zeros(0,3));
            c = rap.config();
            t = c.toleranceMm;
            base = [0 0 0 500 500 100];
            tc.verifyEqual(rap.blockers([base;0 0 100 t 20 1]),false(2));
            tc.verifyEqual(rap.blockers([base;0 0 100 20 t 1]),false(2));
            tc.verifyEqual(rap.blockers([base;0 0 100-2*t 20 20 1]),false(2));
            tc.verifyEqual(rap.blockers([base;0 0 100-t/2 20 20 1]),logical([0 1;0 0]));
            tc.verifyEqual(rap.blockers([base;500 0 300 50 50 1]),false(2));
        end

        function enumerationAndPermutations(tc)
            checks = compareLifts(tc.Reference.lifts);
            tc.verifyEqual(size(checks,1),50);
            tc.verifyEmpty(find(~all(checks,2)));
        end

        function allRankings(tc)
            checks = compareRanks(tc.Reference.ranks);
            tc.verifyGreaterThanOrEqual(size(checks,1),12);
            tc.verifyEmpty(find(~all(checks,2)));
        end

        function rankingAcrossBlockBoundary(tc)
            c = tc.Reference.largeRanking;
            index = mod((0:4351).'*1013+349,4352);
            x = mod(index,68);
            z = 100 + 50*(x < 32) + 100*(x >= 36);
            rows = [17*x 12*floor(index/68) z repmat([8 8 80 0],4352,1)];
            args = {c.placed,rap.blockers(c.placed),c.risk,c.own(:).',c.weights(:).'};
            [ranked,delta,mixed,score] = rap.rankCandidates(rows,args{:});
            target = rows(c.permutation(:),:);
            [found,level] = ismember(target(:,3),c.metrics(:,1));
            tc.verifyGreaterThan(size(rows,1),4096);
            tc.verifyTrue(all(found));
            tc.verifyEqual(sort(c.permutation(:)),(1:4352).');
            tc.verifyEqual(ranked,target);
            tc.verifyEqual(delta,c.metrics(level,2),'AbsTol',1e-12);
            tc.verifyEqual(mixed,c.metrics(level,3));
            tc.verifyEqual(score,c.metrics(level,4),'AbsTol',1e-9);
            tc.verifyEqual([ranked delta mixed score],mergeSmallCalls(rows,args));
        end

        function weightedOrders(tc)
            checks = compareWeighted(tc.Reference.orders);
            tc.verifyGreaterThanOrEqual(size(checks,1),16);
            tc.verifyEmpty(find(~all(checks,2)));
        end

        function previousPlansPreserved(tc)
            checks = comparePrevious(tc.Previous);
            tc.verifyEqual(size(checks,1),15);
            tc.verifyTrue(all(checks,'all'));
        end

        function productOrderAndSharedPaths(tc)
            D = false(5);
            D(1:4,5) = true;
            p = [0.01;0.1;0.05;0.025;0.01];
            [~,each] = rap.erc(D,p);
            expected = (1-0.01)*(1-((((1-0.01)*(1-0.025))*(1-0.05))*(1-0.1)));
            tc.verifyEqual(each(5),expected);
            placed = [0 0 0 400 400 100;0 0 100 200 400 100;200 0 100 200 400 100];
            row = [0 0 200 400 400 100 0];
            [~,delta,mixed] = rap.rankCandidates(row,placed,rap.blockers(placed), ...
                [0.2 1;0.1 1;0.1 0],[0.05 0],[750 25]);
            tc.verifyEqual(mixed,2);
            tc.verifyEqual(delta,0.95*(1-0.9*0.9*0.8),'AbsTol',1e-12);
        end

        function invalidProbabilities(tc)
            err = 'rap:RiskInput';
            tc.verifyError(@() rap.erc(false(2),[0 0]),err);
            tc.verifyError(@() rap.erc(false(2),0),err);
            tc.verifyError(@() rap.erc(false(2,3),[0;0]),err);
            tc.verifyError(@() rap.erc(zeros(2),[0;0]),err);
            tc.verifyError(@() rap.erc(false(2),[0;1]),err);
            tc.verifyError(@() rap.erc(false(2),[-eps;0]),err);
            tc.verifyError(@() rap.erc(false(2),[0;Inf]),err);
            tc.verifyError(@() rap.erc(false(2),[NaN;0]),err);
            tc.verifyError(@() rap.erc(false(2),[0;1i]),err);
            tc.verifyError(@() rap.erc(false(1),"0.1"),err);
        end

        function invalidRankInputs(tc)
            p = [0 0 0 200 100 50];
            rows = [0 0 50 200 100 50 0];
            r = [0.1 1];
            err = 'rap:RiskInput';
            tc.verifyError(@() rap.rankCandidates(rows,p,false(2),r,r,[0 0]),err);
            tc.verifyError(@() rap.rankCandidates(rows,p,false,r.',r,[0 0]),err);
            tc.verifyError(@() rap.rankCandidates(rows,p,false,r,r.',[0 0]),err);
            tc.verifyError(@() rap.rankCandidates(rows,p,false,[1 0],r,[0 0]),err);
            tc.verifyError(@() rap.rankCandidates(rows,p,false,r,[-0.1 0],[0 0]),err);
            tc.verifyError(@() rap.rankCandidates(rows,p,false,[0.1 2],r,[0 0]),err);
            tc.verifyError(@() rap.rankCandidates(rows,p,false,r,[0.1 NaN],[0 0]),err);
            tc.verifyError(@() rap.rankCandidates(p,p,false,r,r,[0 0]),'rap:PlacementInput');
            tc.verifyError(@() rap.blockers(rows),'rap:PlacementInput');
        end

        function invalidWeightsAndPlan(tc)
            order = makeSynthetic([200 100 50 2],[0.1 1]);
            err = 'rap:ScoreWeights';
            args = {zeros(0,7),zeros(0,6),false(0),zeros(0,2),[0.1 1]};
            tc.verifyError(@() rap.rankCandidates(args{:},[-eps 0]),err);
            tc.verifyError(@() rap.rankCandidates(args{:},[0 NaN]),err);
            tc.verifyError(@() rap.rankCandidates(args{:},[0;0]),err);
            tc.verifyError(@() rap.rankCandidates(args{:},[1i 0]),err);
            tc.verifyError(@() rap.packPallet(order.boxes,1,[0 -1]),err);
            tc.verifyError(@() rap.packOrder(order,1,[Inf 0]),err);
            tc.verifyError(@() rap.packOrder(order,1,[]),err);
            tc.verifyError(@() rap.packOrder(order,1,"00"),err);
            plan = rap.packOrder(order,1);
            plan.pallets.topMm = 0;
            tc.verifyError(@() rap.planErc(order,plan),'rap:InvalidPlan');
            tc.verifyError(@() rap.planErc(order,struct()),'rap:InvalidPlan');
        end

        function timedOrders(tc)
            stable = [timeWeighted(43,20261230) timeWeighted(90,20261231)];
            tc.verifyTrue(all(stable));
        end
    end
end

function combined = mergeSmallCalls(rows,args)
% Both calls fit within a single block. Merge by the documented global keys.
[a,d1,m1,s1] = rap.rankCandidates(rows(1:2176,:),args{:});
[b,d2,m2,s2] = rap.rankCandidates(rows(2177:end,:),args{:});
both = [a d1 m1 s1;b d2 m2 s2];
[~,order] = sortrows([both(:,10) both(:,3) sum(both(:,1:2),2) both(:,1) both(:,7)]);
combined = both(order,:);
end

function placed = bridgeStack()
placed = [0 0 0 600 400 200;600 0 0 600 400 200;200 0 200 800 400 200;200 0 400 400 400 200];
end

function order = syntheticOrder(data)
n = size(data,1);
compact = struct('orderId',"SYN",'destination',"Test",'boxCount',n,'firstBox',1, ...
    'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',data(:,1:3), ...
    'weightKg',data(:,4));
order = rap.makeOrder(compact,"SYN",1,0.03);
end

function order = makeSynthetic(data,risk)
order = syntheticOrder(data);
for j = 1:numel(order.boxes)
    order.boxes(j).recallProbability = risk(j,1);
    order.boxes(j).isHighRisk = logical(risk(j,2));
end
end

function [ranked,delta,mixed,score] = rankNext(order,placed,k,w)
boxes = order.boxes;
risk = [[boxes.recallProbability].' double([boxes.isHighRisk].')];
b = boxes(k);
rows = rap.candidates(placed,[b.lengthMm b.widthMm b.heightMm],b.allowedRotationsDeg, ...
    sum([boxes(1:k-1).weightKg]),b.weightKg);
[ranked,delta,mixed,score] = rap.rankCandidates(rows,placed,rap.blockers(placed),risk(1:k-1,:),risk(k,:),w);
end

function [xyz,totals] = examplePlans(order,weights)
n = numel(order.boxes);
xyz = zeros(n,3,size(weights,1));
totals = zeros(size(weights,1),1);
for k = 1:size(weights,1)
    plan = rap.packOrder(order,1:n,weights(k,:));
    xyz(:,:,k) = vertcat(plan.placements.xyzMm);
    totals(k) = rap.planErc(order,plan);
end
end

function entry = item(cases,k)
if iscell(cases)
    entry = cases{k};
else
    entry = cases(k);
end
end

function data = matrix(data,width)
if isvector(data)
    data = reshape(data,1,width);
end
end

function plan = readPlan(plan)
% Restore row orientation and MATLAB strings lost in JSON serialization.
plan.placements = reshape(plan.placements,1,[]);
plan.pallets = reshape(plan.pallets,1,[]);
for j = 1:numel(plan.placements)
    a = plan.placements(j);
    a.boxId = string(a.boxId);
    a.palletId = string(a.palletId);
    if isfield(a,'xyzMm') && isnumeric(a.xyzMm)
        a.xyzMm = reshape(a.xyzMm,1,[]);
    end
    plan.placements(j) = a;
end
for j = 1:numel(plan.pallets)
    p = plan.pallets(j);
    p.palletId = string(p.palletId);
    p.orderId = string(p.orderId);
    p.state = string(p.state);
    p.boxIds = reshape(string(p.boxIds),1,[]);
    plan.pallets(j) = p;
end
end

function checks = compareLifts(cases)
checks = false(numel(cases),7);
for k = 1:numel(cases)
    c = item(cases,k);
    placed = matrix(c.placed,6);
    p = c.p(:);
    D = rap.blockers(placed);
    [total,each] = rap.erc(D,p);
    idx = rap.seededOrder(numel(p),20270400+k);
    shuffled = rap.blockers(placed(idx,:));
    [reordered,parts] = rap.erc(shuffled,p(idx(:)));
    checks(k,1) = isequal(D,c.D) && islogical(D);
    checks(k,2) = abs(total-c.total) <= 1e-9;
    checks(k,3) = isequal(size(each),size(p)) && all(abs(each-c.each(:)) <= 1e-9);
    checks(k,4) = isequal(shuffled,D(idx,idx));
    checks(k,5) = abs(reordered-total) <= 1e-12 && isequal(parts,each(idx(:)));
    checks(k,6) = rap.erc(D,zeros(size(p))) == 0;
    checks(k,7) = isequal(D,rap.blockers(placed)) && isequal(total,rap.erc(D,p));
end
end

function checks = compareRanks(cases)
checks = false(numel(cases),7);
for k = 1:numel(cases)
    c = item(cases,k);
    placed = matrix(c.placed,6);
    rows = rap.candidates(placed,c.sizeMm(:).',[0 90],10*size(placed,1),10);
    risk = matrix(c.risk,2);
    D = rap.blockers(placed);
    args = {rows,placed,D,risk,c.own(:).',c.weights(:).'};
    [ranked,delta,mixed,score] = rap.rankCandidates(args{:});
    [again,d2,m2,s2] = rap.rankCandidates(args{:});
    [flipped,d3,m3,s3] = rap.rankCandidates(flipud(rows),flipud(placed), ...
        D(end:-1:1,end:-1:1),flipud(risk),c.own(:).',c.weights(:).');
    checks(k,1) = isequal(rows,c.rows);
    checks(k,2) = isequal(ranked,c.ranked);
    checks(k,3) = isequal(mixed,c.mixed(:));
    checks(k,4) = isequal(size(delta),size(mixed)) && all(abs(delta-c.delta(:)) <= 1e-12);
    checks(k,5) = isequal(size(score),size(mixed)) && all(abs(score-c.score(:)) <= 1e-9);
    checks(k,6) = isequal([ranked delta mixed score],[again d2 m2 s2]);
    checks(k,7) = isequal([ranked delta mixed score],[flipped d3 m3 s3]);
end
end

function ok = checkIncrements(order,plan,weights,per)
ok = true;
for k = 1:numel(plan.pallets)
    rows = plan.placements([plan.placements.palletId] == plan.pallets(k).palletId);
    [~,idx] = ismember([rows.boxId],[order.boxes.boxId]);
    boxes = order.boxes(idx);
    risk = [[boxes.recallProbability].' double([boxes.isHighRisk].')];
    placed = zeros(0,6);
    accumulated = 0;
    for j = 1:numel(boxes)
        side = [boxes(j).lengthMm boxes(j).widthMm];
        if rows(j).rotationDeg == 90
            side = fliplr(side);
        end
        row = [rows(j).xyzMm side boxes(j).heightMm rows(j).rotationDeg];
        [~,d] = rap.rankCandidates(row,placed,rap.blockers(placed),risk(1:j-1,:),risk(j,:),weights);
        accumulated = accumulated+d;
        placed(j,:) = row(1:6);
    end
    computed = rap.erc(rap.blockers(placed),risk(:,1));
    ok = ok && abs(accumulated-computed) <= 1e-12 && abs(per(k)-computed) <= 1e-12;
end
end

function checks = compareWeighted(cases)
checks = false(numel(cases),8);
for k = 1:numel(cases)
    c = item(cases,k);
    order = makeSynthetic(matrix(c.boxes,4),matrix(c.risk,2));
    before = order;
    w = c.weights(:).';
    plan = rap.packOrder(order,c.sequence,w);
    saved = plan;
    [total,per] = rap.planErc(order,plan);
    [total2,per2] = rap.planErc(order,plan);
    checks(k,1) = isequal(plan,readPlan(c.plan));
    checks(k,2) = isempty(rap.checkPlan(order,plan));
    checks(k,3) = abs(total-c.total) <= 1e-9;
    checks(k,4) = isrow(per) && numel(per) == numel(c.perPallet) && all(abs(per-c.perPallet(:).') <= 1e-9);
    checks(k,5) = checkIncrements(order,plan,w,per);
    checks(k,6) = isequal(plan,rap.packOrder(order,c.sequence,w));
    checks(k,7) = isequal([total per],[total2 per2]);
    checks(k,8) = isequaln(order,before) && isequal(plan,saved);
end
end

function checks = comparePrevious(cases)
checks = false(numel(cases),3);
for k = 1:numel(cases)
    c = item(cases,k);
    order = syntheticOrder(matrix(c.boxes,4));
    expected = readPlan(c.plan);
    checks(k,1) = isequal(rap.packOrder(order,c.sequence),expected);
    checks(k,2) = isequal(rap.packOrder(order,c.sequence,[0 0]),expected);
    [a,b,d,e] = rap.packPallet(order.boxes,c.sequence);
    [x,y,z,r] = rap.packPallet(order.boxes,c.sequence,[0 0]);
    checks(k,3) = isequal(a,x) && isequal(b,y) && isequal(d,z) && isequal(e,r);
end
end

function ok = timeWeighted(n,seed)
% Keep the v11 dimensions, mass, loading order and synthetic mean fixed.
values = reshape(rap.seededOrder(4*n,seed),n,4);
data = [160+mod(values(:,1)*13,280) 130+mod(values(:,2)*17,240) ...
    80+mod(values(:,3)*11,200) 5+mod(values(:,4)*7,21)];
[p,high] = rap.assignRecall(n,0.03,100001);
order = makeSynthetic(data,[p double(high)]);
sequence = rap.seededOrder(n,seed+100);
weights = [0 0;2000 0;0 100];
ok = abs(mean(p)-0.03) <= 1e-12;
for j = 1:size(weights,1)
    w = weights(j,:);
    warm = rap.packOrder(order,sequence,w);
    ok = ok && isempty(rap.checkPlan(order,warm)) && numel(warm.placements) == n;
    seconds = zeros(1,5);
    for k = 1:numel(seconds)
        start = tic;
        actual = rap.packOrder(order,sequence,w);
        seconds(k) = toc(start);
        ok = ok && isequal(actual,warm);
    end
    fprintf('V12_PACK_ORDER boxes=%d seed=%d lambda=%d mu=%d pallets=%d median_s=%.9f samples_s=', ...
        n,seed,w(1),w(2),numel(warm.pallets),median(seconds));
    fprintf(' %.9f',seconds);
    fprintf('\n');
end
end
