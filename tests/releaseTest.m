classdef releaseTest < matlab.unittest.TestCase
    % Fresh walkthroughs and evidence-only presentation clocks.
    properties
        Warehouse
        Evidence
        Inputs
    end
    methods (TestClassSetup)
        function prepare(tc)
            root = fileparts(fileparts(mfilename('fullpath')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(root,'src')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(root,'examples')));
            tc.Inputs = jsondecode(fileread(fullfile(root,'tests','fixtures','walkthrough.json'),Encoding="UTF-8"));
            [tc.Warehouse,tc.Evidence] = rap.demoWarehouse();
        end
    end
    methods (Test)
        function helpLookup(tc)
            item = rap_help("rap.stageBudget");
            tc.verifyEqual(item,rap_help('stageBudget'));
            tc.verifyTrue(contains(item,"Inputs"));
            tc.verifyTrue(contains(item,"Outputs"));
            tc.verifyTrue(contains(item,"Units"));
            tc.verifyTrue(contains(item,"Errors"));
            tc.verifyTrue(contains(rap_help("FigurePage"),"FigurePage(mode,interval)"));
            tc.verifyTrue(contains(rap_help("demoClock"),"demo:Clock"));
            tc.verifyError(@() rap_help("../private"),'demo:Help');
            tc.verifyError(@() rap_help("notARegisteredEntry"),'demo:Help');
            tc.verifyError(@() rap_help(["demoTravel" "demoClock"]),'demo:Help');
        end

        function pallet(tc)
            d = demo_pallet();
            tc.verifyEqual(d.erc,(2/35)*(349/350),'AbsTol',1e-12);
            tc.verifyEqual(d.motions,["Buffer" "Extract" "PlaceBack" "Home" "Close"]);
            tc.verifyEqual([d.returned d.restored],[1 2]);
            tc.verifyGreaterThan(d.poses,0);
            tc.verifyEqual(size(imread(d.image)),[900 1600 3]);
            tc.verifyLessThan(d.elapsedS,60);
        end

        function warehouse(tc)
            d = demo_warehouse();
            tc.verifyEqual([d.events d.outages d.askedS d.endedS],[82 1 125 221]);
            tc.verifyEqual([d.shipped d.returned],[7 1]);
            tc.verifyEqual(size(imread(d.image)),[1080 1920 3]);
            tc.verifyLessThan(d.elapsedS,120);
        end

        function bargaining(tc)
            r = demo_bargain();
            tc.verifyEqual(r.method,["fixed";"twoway"]);
            tc.verifyEqual(r.lastSealS,[978;976]);
            tc.verifyEqual(r.returnS,[221;219]);
            tc.verifyEqual(r.departureS,[1800;1800]);
            tc.verifyEqual(r.rounds,[0;10]);
        end

        function cellMotion(tc)
            start = pwd;
            r = demo_cell();
            tc.verifyEqual(pwd,start);
            tc.verifyTrue(isfile(r.model));
            tc.verifyEqual([r.samples r.grips r.releases],[7044 1 1]);
            tc.verifyEqual(r.timeS,14.088,'AbsTol',1e-9);
            tc.verifyGreaterThan(r.blocks,0);
        end

        function replay(tc)
            d = tc.Evidence;
            tc.verifyTrue(all(d.faultChecks));
            tc.verifyEqual([numel(d.events) numel(d.jobs) numel(d.ids) numel(d.requests)],[229 33 22 3]);
            tc.verifyEqual([d.requests.timeS],[208 272 332]);
            tc.verifyEqual([d.requests.endedS],[296 321 459]);
            tc.verifyEqual(d.report.expressCart.collected,3);
            tc.verifyEqual(sum([d.report.orders.shipped]),11);
            tc.verifyEqual(d.side.items(:,1),[8;11;11;11]);
        end

        function damagedReplay(tc)
            x = tc.Inputs.fixed;
            [d,~] = rap.changeSynthetic(x);
            d.events([1 2]) = d.events([2 1]);
            tc.verifyError(@() rap.demoAudit(d,x),'demo:Audit');
            d.events([1 2]) = d.events([2 1]);
            d.report.orders(1).shippedS = d.report.orders(1).shippedS-1;
            tc.verifyError(@() rap.demoAudit(d,x),'demo:Audit');
            x.outages.startS = 160;
            tc.verifyError(@() rap.demoAudit(rap.changeSynthetic(tc.Inputs.fixed),x),'demo:Audit');
            tc.verifyError(@() rap.demoFolder("other"),'demo:Name');
        end

        function handClock(tc)
            [a,b] = rap.demoClock("aisle",[0 60 150 225 300 360 420 510 570 660 690 719]);
            tc.verifyEqual(a,[60 69 99 108.5 118 129 148 178 183 213 231 231]);
            tc.verifyEqual(b,[1 2 3 3 4 5 6 7 8 9 10 10]);
            tc.verifyEqual(rap.demoClock("overview",[0 1080 1410 3570 3599]),[0 212 272 3600 3600]);
            tc.verifyEqual(rap.demoClock("cart",[240 300 360 450 510 660]),[200 212 224 242 272 306]);
            tc.verifyEqual(rap.demoClock("overview",[36 1084 1085 1086 1125 1906 2643 2673 3190 3363]), ...
                [7 212.8 213 213.2 221 381 634 654 1380 1920]);
            tc.verifyEqual(rap.demoClock("aisle",[486 507 582 627 636 685].'),[170 177 187 202 205 228].');
            tc.verifyEqual(floor(rap.demoClock("aisle",581:583)),[186 187 187]);
        end

        function invalidFrame(tc)
            tc.verifyError(@() rap.demoClock("overview",3600),'demo:Clock');
            tc.verifyError(@() rap.demoClock("aisle",720),'demo:Clock');
            tc.verifyError(@() rap.demoClock("cart",-1),'demo:Clock');
            tc.verifyError(@() rap.demoClock("cell",1),'demo:Clock');
            tc.verifyError(@() rap.demoClock("cart",1.5),'demo:Clock');
            tc.verifyError(@() rap.demoClock("cart",NaN),'demo:Clock');
        end

        function travel(tc)
            segment = [0 4 0 0 12 12 1 1 1 4];
            tc.verifyEqual(rap.demoTravel(segment,0,0:5),[0 2 6 10 12 12],'AbsTol',1e-12);
            segment(2) = 2;
            brake = [2 3 6 6 8 8 1 2 1 1];
            tc.verifyEqual(rap.demoTravel([segment;brake],0,[0 1 2 2.5 3]),[0 2 6 7.5 8],'AbsTol',1e-12);
            tc.verifyError(@() rap.demoTravel(segment,1,1),'demo:Track');
            tc.verifyError(@() rap.demoTravel([segment;segment],0,0:3),'demo:Track');
            overlapping = [segment;1 5 6 6 18 18 1 1 1 4];
            tc.verifyError(@() rap.demoTravel(overlapping,0,0:5),'demo:Track');
            tc.verifyError(@() rap.demoTravel(brake,6,-1),'demo:Track');
            tc.verifyError(@() rap.demoTravel(zeros(0,10),NaN,0),'demo:Track');
            tc.verifyEqual(rap.demoTravel(zeros(0,10),42,[0 4]),[42 42]);
            broken = segment;
            broken(6) = NaN;
            tc.verifyError(@() rap.demoTravel(broken,0,1),'demo:Track');
            broken = segment;
            broken(9) = 3;
            tc.verifyError(@() rap.demoTravel(broken,0,1),'demo:Track');
            broken = segment;
            broken(8) = 3;
            tc.verifyError(@() rap.demoTravel(broken,0,1),'demo:Track');
            broken = segment;
            broken(2) = 5;
            tc.verifyError(@() rap.demoTravel(broken,0,1),'demo:Track');
        end

        function vehicleCustody(tc)
            side = tc.Warehouse.oversize;
            s = rap.demoAisle(side,[98 99 118 129 147 148 177 178 183 212 213]);
            tc.verifyEqual([s.load],[0 1 1 1 1 0 0 1 1 1 0]);
            tc.verifyEqual([s.asks],[0 0 0 1 1 1 1 1 1 1 0]);
            c = vertcat(s.counts);
            tc.verifyEqual(c(:,side.map.ret).',[zeros(1,10) 1]);
            tc.verifyEqual(c(:,side.map.out).',[0 0 0 0 0 1 1 0 0 0 0]);
            tc.verifyEqual(rap.demoAisle(side,178),s(8));
        end

        function invalidTransfer(tc)
            side = tc.Warehouse.oversize;
            tc.verifyError(@() rap.demoAisle(side,[98 98]),'demo:Custody');
            tc.verifyError(@() rap.demoAisle(side,Inf),'demo:Custody');
            tc.verifyError(@() rap.demoAisle(side,99.5),'demo:Custody');
            tc.verifyError(@() rap.demoAisle(side,zeros(1,0)),'demo:Custody');
            raw = side.log;
            j = find(raw(:,2)==5,1);
            side.log(j,4) = side.map.in;
            tc.verifyError(@() rap.demoAisle(side,69),'demo:Custody');
            j = find(raw(:,1)==178,1);
            side.log = [raw(1:j,:);179 8 2 side.map.in side.map.out;raw(j+1:end,:)];
            tc.verifyError(@() rap.demoAisle(side,179),'demo:Custody');
            side.log = raw;
            side.log(find(raw(:,2)==8,1),:) = [];
            tc.verifyError(@() rap.demoAisle(side,148),'demo:Custody');
            side.log = raw;
            side.log(find(raw(:,2)==8,1),4) = side.map.out;
            tc.verifyError(@() rap.demoAisle(side,99),'demo:Custody');
            side.log = raw;
            side.log(find(raw(:,2)==13,1),:) = [];
            tc.verifyError(@() rap.demoAisle(side,178),'demo:Custody');
            side.log = raw;
            side.log(find(raw(:,2)==13,1),4) = side.map.in;
            tc.verifyError(@() rap.demoAisle(side,148),'demo:Custody');
        end

        function rackGraphics(tc)
            clip = rap.rackClip();
            t = [clip.gripped(1)+2 clip.placed(2)-0.7];
            handles = rap.drawRack(clip,rap.rackFrame(clip,t(1)),1);
            tc.addTeardown(@() close(handles.figure));
            other = rap.drawRack(clip,rap.rackFrame(clip,t(2)),1,handles);
            tc.verifyEqual(other.figure,handles.figure);
            tc.verifyTrue(isgraphics(other.figure));
        end
    end
end
