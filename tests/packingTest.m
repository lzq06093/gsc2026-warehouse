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

        function sixIdenticalBoxes(tc)
            order = syntheticOrder(repmat([600 400 200 10],6,1));
            plan = rap.packOrder(order,1:6);
            tc.verifyEqual(fieldnames(plan),{'placements';'pallets'});
            tc.verifyEqual(fieldnames(plan.placements),{'boxId';'palletId';'sequence';'xyzMm';'rotationDeg'});
            tc.verifyEqual(fieldnames(plan.pallets),{'palletId';'orderId';'state';'boxIds';'totalWeightKg';'topMm'});
            tc.verifySize(plan.placements,[1 6]);
            tc.verifySize(plan.pallets,[1 1]);
            tc.verifyEqual(vertcat(plan.placements.xyzMm), ...
                [0 0 0;0 400 0;600 0 0;600 400 0;0 0 200;0 400 200]);
            tc.verifyEqual([plan.placements.rotationDeg],zeros(1,6));
            tc.verifyEqual([plan.placements.sequence],1:6);
            tc.verifyEqual([plan.placements.boxId],[order.boxes.boxId]);
            tc.verifyEqual([plan.placements.palletId],repmat("SYN-P01",1,6));
            tc.verifyEqual(plan.pallets,struct('palletId',"SYN-P01",'orderId',"SYN", ...
                'state',"Closed",'boxIds',[order.boxes.boxId],'totalWeightKg',60,'topMm',400));
            tc.verifyEqual(rap.checkPlan(order,plan),strings(0,1));
        end

        function deferAndContinue(tc)
            order = syntheticOrder([1200 800 1000 10;1200 800 1000 10;500 300 300 5]);
            [placed,angles,indices,rest] = rap.packPallet(order.boxes,[1;2;3]);
            tc.verifyEqual(placed,[0 0 0 1200 800 1000;0 0 1000 500 300 300]);
            tc.verifyEqual(angles,[0;0]);
            tc.verifyEqual(indices,[1;3]);
            tc.verifyEqual(rest,2);
            plan = rap.packOrder(order,1:3);
            tc.verifySize(plan.pallets,[1 2]);
            tc.verifyEqual([plan.pallets.palletId],["SYN-P01" "SYN-P02"]);
            tc.verifyEqual([plan.pallets.totalWeightKg],[15 10]);
            tc.verifyEqual([plan.pallets.topMm],[1300 1000]);
            tc.verifyEqual(plan.pallets(1).boxIds,["SYN-001" "SYN-003"]);
            tc.verifyEqual(plan.pallets(2).boxIds,"SYN-002");
            tc.verifyEqual([plan.placements.sequence],[1 2 1]);
            tc.verifyEqual(vertcat(plan.placements.xyzMm),[0 0 0;0 0 1000;0 0 0]);
            tc.verifyEqual(rap.checkPlan(order,plan),strings(0,1));
        end

        function massSplitsPallets(tc)
            order = syntheticOrder(repmat([600 400 200 400],3,1));
            plan = rap.packOrder(order,[1;2;3]);
            tc.verifySize(plan.pallets,[1 2]);
            tc.verifyEqual(plan.pallets(1).boxIds,["SYN-001" "SYN-002"]);
            tc.verifyEqual(plan.pallets(2).boxIds,"SYN-003");
            tc.verifyEqual([plan.pallets.totalWeightKg],[800 400]);
            tc.verifyEqual([plan.pallets.topMm],[200 200]);
            tc.verifyEqual(rap.checkPlan(order,plan),strings(0,1));
            [~,~,indices,rest] = rap.packPallet(order.boxes,[3 1 2]);
            tc.verifyEqual(indices,[3;1]);
            tc.verifyEqual(rest,2);
        end

        function skipUnbalancedPosition(tc)
            order = syntheticOrder([900 700 200 5;1100 500 100 5;700 600 200 5;600 400 100 5]);
            plan = rap.packOrder(order,1:4);
            tc.verifySize(plan.pallets,[1 1]);
            tc.verifyEqual(plan.pallets.totalWeightKg,20);
            tc.verifyEqual(plan.pallets.topMm,600);
            tc.verifyEqual(vertcat(plan.placements.xyzMm),[0 0 0;0 0 200;0 0 300;0 0 500]);
            tc.verifyEqual(rap.checkPlan(order,plan),strings(0,1));
            [placed,~,~,~] = rap.packPallet(order.boxes,1:3);
            rows = rap.candidates(placed,[600 400 100],[0 90],15,5);
            tc.verifyEqual(rows(2,1:3),plan.placements(4).xyzMm);
            tc.verifyLessThan(rows(1,3),rows(2,3));
            bad = plan;
            bad.placements(4).xyzMm = rows(1,1:3);
            bad.placements(4).rotationDeg = rows(1,7);
            bad.pallets.topMm = max(500,rows(1,3)+100);
            tc.verifyEqual(issueCodes(order,bad),"balance");
        end

        function oversizedBoxIdentified(tc)
            order = syntheticOrder([100 100 100 5;1300 100 100 5]);
            tc.verifyError(@() rap.packOrder(order,[1 2]),'rap:BoxTooLarge');
            tc.verifyTrue(contains(boxFailure(order),"SYN-002"));
            heavy = syntheticOrder([100 100 100 1001]);
            tall = syntheticOrder([100 100 1501 5]);
            tc.verifyError(@() rap.packOrder(heavy,1),'rap:BoxTooLarge');
            tc.verifyError(@() rap.packOrder(tall,1),'rap:BoxTooLarge');
            turned = syntheticOrder([900 500 50 5]);
            turned.boxes.allowedRotationsDeg = 90;
            tc.verifyError(@() rap.packOrder(turned,1),'rap:BoxTooLarge');
        end

        function invalidOrderAndLoadingSequence(tc)
            order = syntheticOrder(repmat([400 300 100 10],4,1));
            fault = 'rap:LoadingOrder';
            tc.verifyError(@() rap.packOrder(order,[1 2 2 4]),fault);
            tc.verifyError(@() rap.packOrder(order,[1 2 3]),fault);
            tc.verifyError(@() rap.packOrder(order,[1 2 3 5]),fault);
            tc.verifyError(@() rap.packOrder(order,[0 2 3 4]),fault);
            tc.verifyError(@() rap.packOrder(order,[1 2;3 4]),fault);
            tc.verifyError(@() rap.packOrder(order,[1 2 3 3.5]),fault);
            tc.verifyError(@() rap.packOrder(order,[1 2 NaN 4]),fault);
            tc.verifyError(@() rap.packOrder(order,"1234"),fault);
            order.boxes(1).weightKg = 0;
            tc.verifyError(@() rap.packOrder(order,1:4),'rap:InvalidOrder');
            tc.verifyError(@() rap.packOrder(order,[]),'rap:InvalidOrder');
        end

        function permittedTurnsAndSequentialWeight(tc)
            order = syntheticOrder([300 900 100 0.1;200 150 100 0.2;150 200 100 0.3]);
            order.boxes(1).allowedRotationsDeg = 90;
            order.boxes(2).allowedRotationsDeg = 0;
            order.boxes = order.boxes.';
            plan = rap.packOrder(order,[1 2 3]);
            tc.verifyEqual(plan.placements(1).rotationDeg,90);
            tc.verifyEqual(plan.placements(2).rotationDeg,0);
            tc.verifyEqual(plan.pallets.totalWeightKg,(0.1+0.2)+0.3);
            tc.verifyEqual(rap.checkPlan(order,plan),strings(0,1));
            plan.placements(1).rotationDeg = 0;
            tc.verifyTrue(ismember("rotation",issueCodes(order,plan)));
        end

        function allReferenceOrders(tc)
            fixture = planFixture();
            checks = compareOrders(fixture.good);
            tc.verifyGreaterThanOrEqual(size(checks,1),12);
            tc.verifyEmpty(find(~all(checks,2)));
        end

        function allDamagedPlans(tc)
            fixture = planFixture();
            failures = compareDamage(fixture.bad);
            tc.verifyGreaterThanOrEqual(numel(fixture.bad),26);
            tc.verifyEqual(failures,strings(0,1));
        end

        function orderedViolationsAndPairs(tc)
            order = syntheticOrder(repmat([200 200 100 5],3,1));
            plan = rap.packOrder(order,1:3);
            plan.placements(1).xyzMm = [-1 0 0];
            plan.placements(2).xyzMm = [-2 0 0];
            plan.placements(3).xyzMm = [-3 0 0];
            plan.pallets.topMm = 500;
            messages = rap.checkPlan(order,plan);
            tc.verifyEqual(extractBefore(messages,": "), ...
                ["outside";"outside";"outside";"overlap";"overlap";"overlap";"totals"]);
            tc.verifyTrue(all(contains(messages(1:3), "SYN-")));
            tc.verifyTrue(contains(messages(1),"SYN-001"));
            tc.verifyTrue(contains(messages(2),"SYN-002"));
            tc.verifyTrue(contains(messages(3),"SYN-003"));
            tc.verifyTrue(contains(messages(end),"SYN-P01"));
            tc.verifyTrue(isequal(messages,rap.checkPlan(order,plan)));
        end

        function malformedRecordsDoNotAbort(tc)
            order = syntheticOrder(repmat([600 400 200 600],2,1));
            plan = rap.packOrder(order,[1 2]);
            plan.placements(1).xyzMm = {NaN};
            plan.placements(2).xyzMm = [601 0 0];
            plan.pallets(2).totalWeightKg = 123;
            tc.verifyEqual(issueCodes(order,plan),["record";"outside";"totals"]);
            tc.verifyEqual(issueCodes(order,rmfield(plan,'placements')),"record");
            tc.verifyEqual(issueCodes(order,struct([])),"record");
            plan.pallets(1).state = string(missing);
            tc.verifyEqual(issueCodes(order,plan),["record";"record";"outside";"totals"]);
        end

        function earlierSupportAndTolerance(tc)
            order = syntheticOrder([1200 800 200 5;1200 800 100 5]);
            plan = rap.packOrder(order,1:2);
            plan.placements(1).sequence = 2;
            plan.placements(2).sequence = 1;
            plan.pallets.boxIds = fliplr(plan.pallets.boxIds);
            tc.verifyEqual(issueCodes(order,plan),["support";"order"]);
            plan = rap.packOrder(order,1:2);
            plan.pallets.totalWeightKg = plan.pallets.totalWeightKg+5e-10;
            plan.pallets.topMm = plan.pallets.topMm+5e-7;
            tc.verifyEqual(rap.checkPlan(order,plan),strings(0,1));
            plan.pallets.totalWeightKg = plan.pallets.totalWeightKg+2e-9;
            tc.verifyEqual(issueCodes(order,plan),"totals");
        end

        function orderTiming(tc)
            ok = [timeOrder(43,20261230) timeOrder(90,20261231)];
            tc.verifyTrue(all(ok));
        end

        function independentDamageOnOnePallet(tc)
            order = syntheticOrder(repmat([200 200 100 5],2,1));
            plan = rap.packOrder(order,1:2);
            plan.pallets.state = "Open";
            plan.placements(2).xyzMm = plan.placements(1).xyzMm;
            tc.verifyEqual(issueCodes(order,plan),["record";"overlap"]);
            plan = rap.packOrder(order,1:2);
            plan.placements(2).boxId = "unknown";
            tc.verifyEqual(issueCodes(order,plan),["boxes";"boxes";"sequence"]);
            plan.placements(2).boxId = plan.placements(1).boxId;
            plan.placements(1).xyzMm = [-1 0 0];
            plan.placements(2).xyzMm = [-1 0 0];
            tc.verifyEqual(issueCodes(order,plan), ...
                ["boxes";"boxes";"sequence";"outside";"overlap"]);
        end

        function diagonalCenterAudit(tc)
            order = syntheticOrder([800 400 200 5;400 200 200 5;800 600 100 5;200 200 200 5]);
            plan = rap.packOrder(order,1:4);
            plan.placements(1).xyzMm = [0 0 0];
            plan.placements(2).xyzMm = [400 400 0];
            plan.placements(3).xyzMm = [0 0 200];
            plan.placements(4).xyzMm = [0 400 300];
            [plan.placements.rotationDeg] = deal(0);
            plan.pallets.topMm = 500;
            tc.verifyEqual(issueCodes(order,plan),"balance");
            plan.placements(4).xyzMm = [0 300 300];
            tc.verifyEqual(rap.checkPlan(order,plan),strings(0,1));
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

function order = syntheticOrder(data)
n = size(data,1);
compact = struct('orderId',"SYN",'destination',"Test",'boxCount',n,'firstBox',1, ...
    'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',data(:,1:3), ...
    'weightKg',data(:,4));
order = rap.makeOrder(compact,"SYN",1,0.03);
end

function message = boxFailure(order)
message = "";
try
    rap.packOrder(order,1:numel(order.boxes));
catch exception
    message = string(exception.message);
end
end

function fixture = planFixture()
path = fullfile(fileparts(mfilename('fullpath')),'fixtures','plans_expected.json');
fixture = jsondecode(fileread(path,Encoding="UTF-8"));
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

function checks = compareOrders(cases)
checks = false(numel(cases),6);
for k = 1:numel(cases)
    data = fixtureAt(cases,k);
    order = syntheticOrder(rowsOf(data.boxes,4));
    original = order;
    expected = readPlan(data.plan);
    actual = rap.packOrder(order,data.sequence);
    before = actual;
    checks(k,1) = isequal(actual.placements,expected.placements);
    checks(k,2) = isequal(actual.pallets,expected.pallets);
    checks(k,3) = isequal(rap.checkPlan(order,actual),strings(0,1));
    checks(k,4) = isequal(actual,rap.packOrder(order,data.sequence));
    checks(k,5) = isequaln(order,original) && isequal(actual,before);
    checks(k,6) = all(isnan(vertcat(order.boxes.positionMm)),'all') && ...
        all(ismissing([order.boxes.palletId]));
end
end

function codes = issueCodes(order,plan)
codes = extractBefore(rap.checkPlan(order,plan),": ");
end

function failures = compareDamage(cases)
failures = strings(0,1);
for k = 1:numel(cases)
    data = fixtureAt(cases,k);
    order = syntheticOrder(rowsOf(data.boxes,4));
    plan = readPlan(data.plan);
    original = plan;
    saved = order;
    expected = reshape(string(data.expected),[],1);
    messages = rap.checkPlan(order,plan);
    codes = extractBefore(messages,": ");
    if ~isequal(codes,expected) || ~isequaln(original,plan) || ~isequaln(order,saved) || ...
            ~isequal(messages,rap.checkPlan(order,plan)) || any(strlength(extractAfter(messages,": ")) == 0)
        failures(end+1,1) = string(data.name) + " got " + strjoin(codes,",");
    end
end
end

function ok = timeOrder(n,seed)
values = reshape(rap.seededOrder(4*n,seed),n,4);
data = [160+mod(values(:,1)*13,280) 130+mod(values(:,2)*17,240) ...
    80+mod(values(:,3)*11,200) 5+mod(values(:,4)*7,21)];
order = syntheticOrder(data);
sequence = rap.seededOrder(n,seed+100);
warm = rap.packOrder(order,sequence);
ok = isempty(rap.checkPlan(order,warm)) && numel(warm.placements) == n;
seconds = zeros(1,5);
for k = 1:numel(seconds)
    start = tic;
    plan = rap.packOrder(order,sequence);
    seconds(k) = toc(start);
    ok = ok && isequal(plan,warm);
end
fprintf('V11_PACK_ORDER boxes=%d seed=%d pallets=%d median_s=%.9f samples_s=', ...
    n,seed,numel(warm.pallets),median(seconds));
fprintf(' %.9f',seconds);
fprintf('\n');
end
