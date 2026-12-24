classdef packingTest < matlab.unittest.TestCase
    % Geometry only. No order data, pallet records or packing policy.
    properties
        Reference
    end

    methods (TestClassSetup)
        function readExamples(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            path = fullfile(here,'fixtures','packing_expected.json');
            tc.Reference = jsondecode(fileread(path,Encoding="UTF-8"));
        end
    end

    methods (Test)
        function inheritedOverhang(tc)
            a = [0 0 0 800 400 200];
            b = [0 0 200 1000 400 100];
            d = [0 0 300 400 400 200];
            c = [760 0 300 300 400 200];
            [pa,ra,oa] = rap.supportPolygon(zeros(0,6),cell(0,1),a);
            [pb,rb,ob] = rap.supportPolygon(a,{pa},b);
            [pd,rd,od] = rap.supportPolygon([a;b],{pa;pb},d);
            [pc,rc,oc] = rap.supportPolygon([a;b;d],{pa;pb;pd},c);
            tc.verifyEqual([ra rb rd rc],[1 0.8 1 0.8],'AbsTol',1e-12);
            tc.verifyEqual([oa ob od oc],[true true true false]);
            tc.verifyEqual(pa,[0 0;800 0;800 400;0 400]);
            tc.verifyEqual(pb,pa);
            tc.verifyEqual(pd,[0 0;400 0;400 400;0 400]);
            tc.verifyEqual(pc,[760 0;800 0;800 400;760 400]);
        end

        function diagonalSupport(tc)
            a = [0 0 0 800 400 200];
            b = [400 400 0 400 200 200];
            c = [0 0 200 800 600 100];
            d = [0 300 300 300 300 200];
            e = [0 400 300 200 200 200];
            [pa,ra,oa] = rap.supportPolygon(zeros(0,6),cell(0,1),a);
            [pb,rb,ob] = rap.supportPolygon(a,{pa},b);
            [pc,rc,oc] = rap.supportPolygon([a;b],{pa;pb},c);
            [pd,rd,od] = rap.supportPolygon([a;b;c],{pa;pb;pc},d);
            [pe,re,oe] = rap.supportPolygon([a;b;c],{pa;pb;pc},e);
            tc.verifyEqual([ra rb rc rd re],[1 1 5/6 1 1],'AbsTol',1e-12);
            tc.verifyEqual([oa ob oc od oe],[true true true true false]);
            tc.verifyEqual(pa,[0 0;800 0;800 400;0 400]);
            tc.verifyEqual(pb,[400 400;800 400;800 600;400 600]);
            tc.verifyEqual(pc,[0 0;800 0;800 600;400 600;0 400]);
            tc.verifyEqual(pd,[0 300;300 300;300 550;0 400],'AbsTol',1e-6);
            tc.verifyEqual(pe,[0 400;200 400;200 500],'AbsTol',1e-6);
            margin = abs(det([pd(4,:)-pd(3,:); [150 450]-pd(3,:)]))/norm(pd(4,:)-pd(3,:));
            tc.verifyEqual(margin,22.3607,'AbsTol',0.00005);
        end

        function candidateCountsAndLeadingRows(tc)
            p = [0 0 0 600 400 200];
            a = rap.candidates(p,[600 400 200],[0 90],10,5);
            b = rap.candidates(p,[400 400 200],[0 90],10,5);
            c = rap.candidates(p,[300 200 150],[0 90],10,5);
            d = rap.candidates(p,[500 300 250],[0 90],10,5);
            tc.verifySize(a,[8 7]);
            tc.verifySize(b,[8 7]);
            tc.verifySize(c,[32 7]);
            tc.verifySize(d,[22 7]);
            tc.verifyEqual(a(1:3,:),[0 400 0 600 400 200 0;600 0 0 600 400 200 0;600 0 0 400 600 200 90]);
            tc.verifyEqual(b(1:2,:),[0 400 0 400 400 200 0;200 400 0 400 400 200 0]);
            tc.verifyEqual(c(1:2,:),[0 400 0 300 200 150 0;0 400 0 200 300 150 90]);
            tc.verifyEqual(d(1:2,:),[0 400 0 500 300 250 0;0 500 0 500 300 250 0]);
            tc.verifyEqual(rap.candidates(p,[500 300 250],[0 90],995,5),d);
            tc.verifyEqual(rap.candidates(p,[500 300 250],[0 90],996,5),zeros(0,7));
        end

        function heightLimit(tc)
            a = rap.candidates([0 0 0 1200 800 1300],[500 300 200],[0 90],10,5);
            b = rap.candidates([0 0 0 1200 800 1301],[500 300 200],[0 90],10,5);
            tc.verifySize(a,[8 7]);
            tc.verifyEqual(a(:,3)+a(:,6),1500*ones(8,1));
            tc.verifyEqual(b,zeros(0,7));
        end

        function noPlacedBoxes(tc)
            p = zeros(0,6);
            [poly,r,ok] = rap.supportPolygon(p,cell(0,1),[1 2 0 100 80 10]);
            tc.verifyEqual(poly,[1 2;101 2;101 82;1 82]);
            tc.verifyEqual(r,1);
            tc.verifyTrue(ok);
            [poly,r,ok] = rap.supportPolygon(p,cell(0,1),[1 2 10 100 80 10]);
            tc.verifyEqual(poly,zeros(0,2));
            tc.verifyEqual(r,0);
            tc.verifyFalse(ok);
            tc.verifyEqual(rap.candidates(p,[1200 800 10],[90 0],0,1),[0 0 0 1200 800 10 0]);
            tc.verifyEqual(rap.candidates(p,[1201 801 10],[0 90],0,1),zeros(0,7));
        end

        function squareAngleAndDeferredStability(tc)
            both = rap.candidates(zeros(0,6),[200 200 100],[90 0],0,2);
            turned = rap.candidates(zeros(0,6),[200 200 100],90,0,2);
            tc.verifyEqual(both(:,7),zeros(4,1));
            tc.verifyEqual(turned(:,7),90*ones(4,1));
            tc.verifyEqual(both(:,1:6),turned(:,1:6));
            placed = [0 0 0 800 400 200;0 0 200 1000 400 100];
            rows = rap.candidates(placed,[300 400 200],0,20,5);
            tc.verifyTrue(ismember([700 0 300 300 400 200 0],rows,'rows'));
        end

        function supportAndContactThresholds(tc)
            cfg = rap.config();
            t = cfg.toleranceMm;
            lower = [0 0 0 100 100 10];
            footprint = [0 0;100 0;100 100;0 100];
            [~,r1,ok1] = rap.supportPolygon(lower,{footprint},[0 0 10+t/2 100 100 1]);
            [p2,r2,ok2] = rap.supportPolygon(lower,{footprint},[0 0 10+2*t 100 100 1]);
            tc.verifyTrue(ok1);
            tc.verifyEqual([r1 r2],[1 0]);
            tc.verifyEqual(p2,zeros(0,2));
            tc.verifyFalse(ok2);
            sliver = [0 0 0 t 100 10];
            [~,r3,ok3] = rap.supportPolygon(sliver,{[0 0;t 0;t 100;0 100]},[0 0 10 100 100 1]);
            tc.verifyEqual(r3,0);
            tc.verifyFalse(ok3);
            below = [0 0 0 80-t/2 100 10];
            [~,r4,ok4] = rap.supportPolygon(below,{[0 0;80-t/2 0;80-t/2 100;0 100]},[0 0 10 100 100 1]);
            tc.verifyLessThan(r4,0.8);
            tc.verifyFalse(ok4);
            rows = rap.candidates(below,[100 100 1],0,1,1);
            tc.verifyFalse(ismember([0 0 10 100 100 1 0],rows,'rows'));
        end

        function centerClearanceAndDegenerateHull(tc)
            cfg = rap.config();
            t = cfg.toleranceMm;
            placed = [0 0 0 100 100 10];
            box = [0 0 10 100 100 1];
            [~,~,near] = rap.supportPolygon(placed,{[0 0;50+t/2 0;50+t/2 100;0 100]},box);
            [~,~,inside] = rap.supportPolygon(placed,{[0 0;50+2*t 0;50+2*t 100;0 100]},box);
            [~,~,exact] = rap.supportPolygon(placed,{[0 0;2*t 0;2*t 1;0 1]},[0 0 10 2*t 1 1]);
            tc.verifyFalse(near);
            tc.verifyTrue(inside);
            tc.verifyTrue(exact);
            [p,r,ok] = rap.supportPolygon(placed,{[0 0;40 0;40 100;0 100]},[40 0 10 60 100 1]);
            tc.verifyEqual(p,zeros(0,2));
            tc.verifyEqual(r,1);
            tc.verifyFalse(ok);
        end

        function canonicalVertices(tc)
            cfg = rap.config();
            t = cfg.toleranceMm;
            p = [0 0;t/2 0;100 0;100 50;100 100;0 100;0 0];
            [actual,~,ok] = rap.supportPolygon([0 0 0 100 100 10],{p},[0 0 10 100 100 1]);
            tc.verifyEqual(actual,[0 0;100 0;100 100;0 100]);
            tc.verifyTrue(ok);
            % The two short bevels are non-collinear. Only the closer pair merges.
            tiny = [0 t/2;t/2 0;100 0;100 100;0 100];
            wider = [0 t;t 0;100 0;100 100;0 100];
            merged = rap.supportPolygon([0 0 0 100 100 10],{tiny},[0 0 10 100 100 1]);
            kept = rap.supportPolygon([0 0 0 100 100 10],{wider},[0 0 10 100 100 1]);
            tc.verifySize(merged,[4 2]);
            tc.verifyEqual(kept,wider);
        end

        function exactSupportFixtures(tc)
            results = checkSupports(tc.Reference.support);
            tc.verifyGreaterThanOrEqual(size(results,1),60);
            tc.verifyEmpty(find(~all(results,2)));
        end

        function exactCandidateFixtures(tc)
            results = checkCandidates(tc.Reference.candidates);
            tc.verifyGreaterThanOrEqual(size(results,1),20);
            tc.verifyEmpty(find(~all(results,2)));
        end

        function invalidSupportRows(tc)
            p = [0 0 0 20 40 5];
            cells = {[0 0;20 0;20 40;0 40]};
            err = 'rap:PlacementInput';
            tc.verifyError(@() rap.supportPolygon(p(1:5),cells,p),err);
            tc.verifyError(@() rap.supportPolygon(zeros(1,6,2),cells,p),err);
            tc.verifyError(@() rap.supportPolygon(p,cells,[p;p]),err);
            tc.verifyError(@() rap.supportPolygon(p,cells,p.'),err);
            tc.verifyError(@() rap.supportPolygon(single(p),cells,p),err);
            tc.verifyError(@() rap.supportPolygon(p,cells,single(p)),err);
            tc.verifyError(@() rap.supportPolygon([NaN 0 0 1 1 1],cells,p),err);
            tc.verifyError(@() rap.supportPolygon(p,cells,[0 0 0 1 Inf 1]),err);
            tc.verifyError(@() rap.supportPolygon(p,cells,p+1i),err);
            tc.verifyError(@() rap.supportPolygon([0 0 0 0 1 1],cells,p),err);
            tc.verifyError(@() rap.supportPolygon(p,cells,[0 0 0 1 1 -1]),err);
        end

        function invalidPolygonInputs(tc)
            p = [0 0 0 20 40 5];
            err = 'rap:PlacementInput';
            tc.verifyError(@() rap.supportPolygon(p,p,p),err);
            tc.verifyError(@() rap.supportPolygon(p,cell(0,1),p),err);
            tc.verifyError(@() rap.supportPolygon([p;p],{zeros(3,2) zeros(3,2)},p),err);
            tc.verifyError(@() rap.supportPolygon(p,{ones(3,3)},p),err);
            tc.verifyError(@() rap.supportPolygon(p,{[0 0;NaN 2;0 2]},p),err);
            tc.verifyError(@() rap.supportPolygon(p,{[0 0;1i 2;0 2]},p),err);
        end

        function invalidCandidateGeometry(tc)
            p = [0 0 0 20 40 5];
            s = [10 20 30];
            err = 'rap:PlacementInput';
            tc.verifyError(@() rap.candidates(p(1:5),s,0,1,1),err);
            tc.verifyError(@() rap.candidates(single(p),s,0,1,1),err);
            tc.verifyError(@() rap.candidates(p+1i,s,0,1,1),err);
            tc.verifyError(@() rap.candidates([0 0 0 NaN 1 1],s,0,1,1),err);
            tc.verifyError(@() rap.candidates([0 0 0 1 -1 1],s,0,1,1),err);
            tc.verifyError(@() rap.candidates(p,s.',0,1,1),err);
            tc.verifyError(@() rap.candidates(p,[1 2],0,1,1),err);
            tc.verifyError(@() rap.candidates(p,[1 2 0],0,1,1),err);
            tc.verifyError(@() rap.candidates(p,[1 -1 1],0,1,1),err);
            tc.verifyError(@() rap.candidates(p,[Inf 2 1],0,1,1),err);
            tc.verifyError(@() rap.candidates(p,s+1i,0,1,1),err);
        end

        function invalidRotationsAndWeights(tc)
            p = zeros(0,6);
            s = [10 20 30];
            err = 'rap:PlacementInput';
            tc.verifyError(@() rap.candidates(p,s,[],0,5),err);
            tc.verifyError(@() rap.candidates(p,s,[0;90],0,5),err);
            tc.verifyError(@() rap.candidates(p,s,[0 0],0,5),err);
            tc.verifyError(@() rap.candidates(p,s,45,0,5),err);
            tc.verifyError(@() rap.candidates(p,s,NaN,0,5),err);
            tc.verifyError(@() rap.candidates(p,s,0,-1,1),err);
            tc.verifyError(@() rap.candidates(p,s,0,[0 1],1),err);
            tc.verifyError(@() rap.candidates(p,s,0,NaN,1),err);
            tc.verifyError(@() rap.candidates(p,s,0,0,0),err);
            tc.verifyError(@() rap.candidates(p,s,0,0,-1),err);
            tc.verifyError(@() rap.candidates(p,s,0,0,Inf),err);
            tc.verifyError(@() rap.candidates(p,s,0,0,1i),err);
            tc.verifyError(@() rap.candidates(p,s,0,0,[1 2]),err);
        end

        function candidateTimingNinety(tc)
            [rows,equal] = benchmarkNinety();
            tc.verifyEqual(size(rows,2),7);
            tc.verifyNotEmpty(rows);
            tc.verifyTrue(equal);
        end
    end
end

function entry = fixtureAt(cases,k)
if iscell(cases)
    entry = cases{k};
else
    entry = cases(k);
end
end

function x = rowsOf(x,width)
% Restore the column count lost when JSON encodes an empty matrix as [].
if isempty(x)
    x = zeros(0,width);
elseif isvector(x)
    x = reshape(x,1,width);
end
end

function checks = checkSupports(cases)
checks = false(numel(cases),6);
for k = 1:numel(cases)
    entry = fixtureAt(cases,k);
    p = rowsOf(entry.placed,6);
    box = rowsOf(entry.box,6);
    target = rowsOf(entry.polygon,2);
    inherited = cell(size(p,1),1);
    prior = true;
    for j = 1:size(p,1)
        [inherited{j},~,valid] = rap.supportPolygon(p(1:j-1,:),inherited(1:j-1,:),p(j,:));
        prior = prior && valid;
    end
    [poly,ratio,ok] = rap.supportPolygon(p,inherited,box);
    [again,r2,o2] = rap.supportPolygon(p,inherited,box);
    [reordered,r3,o3] = rap.supportPolygon(flipud(p),flipud(inherited),box);
    checks(k,1) = prior;
    checks(k,2) = isequal(ok,entry.ok);
    checks(k,3) = abs(ratio-entry.ratio) <= 1e-12;
    checks(k,4) = isequal(size(poly),size(target)) && all(abs(poly-target) <= 1e-6,'all');
    checks(k,5) = isequal(poly,again) && isequal(ratio,r2) && isequal(ok,o2);
    checks(k,6) = isequal(poly,reordered) && isequal(ratio,r3) && isequal(ok,o3);
end
end

function checks = checkCandidates(cases)
checks = false(numel(cases),3);
for k = 1:numel(cases)
    entry = fixtureAt(cases,k);
    placed = rowsOf(entry.placed,6);
    args = {rowsOf(entry.sizeMm,3),reshape(entry.rotationsDeg,1,[]),entry.loadKg,entry.weightKg};
    list = rap.candidates(placed,args{:});
    checks(k,1) = isequal(list,rowsOf(entry.expected,7));
    checks(k,2) = isequal(list,rap.candidates(placed,args{:}));
    checks(k,3) = isequal(list,rap.candidates(flipud(placed),args{:}));
end
end

function [rows,equal] = benchmarkNinety()
% One non-overlapping box per cell, with uneven offsets, sizes and heights.
k = (0:89).';
p = [120*mod(k,10)+mod(7*k,19) 88*floor(k/10)+mod(5*k,17) zeros(90,1) ...
    86+mod(9*k,13) 60+mod(7*k,11) 100+20*mod(k,4)];
args = {p,[80 55 100],[0 90],450,5};
rows = rap.candidates(args{:});
seconds = zeros(7,1);
equal = true;
for j = 1:numel(seconds)
    start = tic;
    sample = rap.candidates(args{:});
    seconds(j) = toc(start);
    equal = equal && isequal(sample,rows);
end
fprintf('V10_CANDIDATES_90 rows=%d median_s=%.9f samples_s=',size(rows,1),median(seconds));
fprintf(' %.9f',seconds);
fprintf('\n');
end
