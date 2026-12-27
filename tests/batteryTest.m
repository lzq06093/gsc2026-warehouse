classdef batteryTest < matlab.unittest.TestCase
    % Checks for accounting, limits, mandatory returns and interaction with outages.
    properties
        D
        W
        I
        O
    end
    methods (TestClassSetup)
        function load(tc)
            root = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(root),'src')));
            file = fullfile(root,'fixtures','battery.json');
            a = jsondecode(fileread(file,Encoding="UTF-8"));
            [tc.D,tc.W,tc.I,tc.O] = examples(a.cases);
        end
    end
    methods (Test)
        function defaults(tc)
            o = tc.O{8};
            o.battery = struct();
            w = rap.openWarehouse(rap.warehouseMap("islands"),tc.I{8},o);
            a = w.map.battery;
            tc.verifyEqual([a.capacity a.rate a.low a.high a.floor a.together],[46800 16 9360 37440 4680 2]);
            tc.verifyEqual(a.start,repmat(46800,1,7));
            tc.verifyEqual(badInputs(tc),13);
        end

        function hand(tc)
            w = tc.W{1};
            tc.verifyEqual(w.log([w.log.type]=="LowBattery").timeS,576);
            tc.verifyEqual([w.jobs.assignedS w.jobs.pickedS w.jobs.droppedS],[28 38 612]);
            profile = rap.batteryProfile(w.map,w.paths);
            tc.verifyEqual(profile(1+[0 28 576 630 2388 2389]).',[9460 9908 9360 9306 37434 37450]);
            tc.verifyEqual(tc.D{1}.report.battery.holds,"612|R1|low");
            tc.verifyEqual(tc.D{1}.report.battery.ready,"2389|R1|ready");
            tc.verifyEqual(tc.D{1}.report.battery.seconds,1787);
            tc.verifyEqual(tc.D{1}.report.battery.sessions,2);
            tc.verifyFalse(any([tc.W{9}.log.type]=="LowBattery"));
        end

        function preciseReserve(tc)
            rejected = tc.D{3}.report.battery;
            tc.verifyEqual(rejected.denials,"28|R1|6|1|3|14");
            tc.verifyEqual(rejected.ready,"44|R1|ready");
            tc.verifyEqual(tc.W{3}.jobs.assignedS,44);
            tc.verifyEmpty(tc.D{4}.report.battery.denials);
            tc.verifyEqual(tc.W{4}.jobs.assignedS,28);
            tc.verifyEqual(tc.D{4}.report.battery.minimum,30);
            tc.verifyEqual(tc.D{4}.report.battery.holds,"50|R1|floor");
            tc.verifyEqual(tc.W{4}.jobs.droppedS,62);
            tc.verifyEqual(tc.W{15}.jobs.robot,2);
            tc.verifyEqual(tc.W{15}.jobs.assignedS,28);
            tc.verifyEqual(tc.D{16}.report.battery.denials,"28|R1|6|1|3|14");
        end

        function slots(tc)
            tc.verifyEqual(tc.D{5}.report.battery.holds,"51|R1|low");
            tc.verifyEqual(tc.D{6}.report.battery.holds,["51|R1|low" "68|R3|low"]);
            tc.verifyEqual(tc.D{7}.report.battery.holds,["0|R1|floor" "0|R2|floor" "0|R3|floor"]);
            tc.verifyEqual(tc.D{2}.report.battery.ready,"2048|R1|ready");
            tc.verifyEqual(tc.D{13}.report.battery.holds,["51|R1|low" "115|R2|low" "205|R1|low"]);
            tc.verifyEqual(tc.D{20}.report.battery.holds,["51|R1|low" "95|R2|low" "208|R3|low"]);
        end

        function ties(tc)
            w = rap.openWarehouse(rap.warehouseMap("islands"),tc.I{6},tc.O{6});
            w.power.warned(:) = true;
            w.power.level = [5550 5300 5300];
            w = rap.batteryQueue(w);
            tc.verifyEqual(w.batteryLog.holds,["0|R2|low" "0|R3|low"]);
            a = tc.W{14}.log;
            tc.verifyEqual([a([a.timeS]==576).type],["TaskCompletion" "LowBattery"]);
            tc.verifyEqual(tc.W{14}.jobs.droppedS,576);
        end

        function oneRobot(tc)
            tc.verifyEqual(tc.D{12}.report.battery.holds,"611|R1|low");
            tc.verifyEqual(tc.D{12}.report.battery.ready,"2385|R1|ready");
            tc.verifyEqual(tc.D{12}.report.orders.shipped,12);
            tc.verifyEqual(tc.D{17}.report.faults.reassignments,"61|R1|O01-002|Store|K3-IN");
            tc.verifyEqual(tc.W{17}.jobs(4).toPlace,"K3-IN");
            tc.verifyEqual(tc.W{18}.jobs(4).toPlace,"K3-IN");
            tc.verifyEqual(tc.D{21}.report.faults.reassignments,"92|R1|O01-003|Supply|F1-3");
            tc.verifyEqual(tc.W{21}.jobs(5).toPlace,"F1-3");
        end

        function failure(tc)
            x = tc.D{10}.report;
            tc.verifyEqual(x.faults.retired,"R1");
            tc.verifyEqual(x.battery.minimum(1),4835);
            tc.verifyEqual(x.battery.last(1),4835);
            tc.verifyEqual(tc.D{11}.report.battery.minimum,90);
            tc.verifyEqual(tc.D{11}.report.battery.ready,"79|R1|ready");
            o = tc.O{3};
            o.outages.lengthS = 150;
            m = rap.warehouseMap("islands");
            tc.verifyError(@() rap.runWarehouse(m,tc.I{3},o),'rap:BatteryEmpty');
            o.battery.start = 0;
            tc.verifyError(@() rap.openWarehouse(m,tc.I{3},o),'rap:BatteryEmpty');
        end

        function view(tc)
            s = rap.warehouseScene(tc.W{1},[40 576 630 631 2389]);
            tc.verifyFalse(s(2).battery.charging);
            tc.verifyEqual(s(2).battery.level,9360);
            tc.verifyEqual(s(1).battery.level-s(2).battery.level,536);
            tc.verifyTrue(s(3).battery.charging);
            tc.verifyEqual(s(4).battery.level-s(3).battery.level,16);
            tc.verifyEqual(s(5).battery.level,37450);
        end

        function baseline(tc)
            o = rmfield(tc.O{8},'battery');
            m = rap.warehouseMap("islands");
            a = rap.runWarehouse(m,tc.I{8},o);
            b = tc.W{8};
            tc.verifyEqual(b.log,a.log);
            tc.verifyEqual(b.jobs,a.jobs);
            tc.verifyEqual(b.paths,a.paths);
            tc.verifyEqual(b.deckLog,a.deckLog);
            tc.verifyFalse(isfield(a.map,'battery'));
            tc.verifyFalse(isfield(a,'power'));
            tc.verifyEqual(rmfield(rap.warehouseReport(b),'battery'),rap.warehouseReport(a));
            tc.verifyEmpty(tc.D{8}.report.battery.holds);
        end

        function audit(tc)
            tc.verifyEqual(damage(tc),8);
        end
    end
end

function [d,w,in,o] = examples(rows)
for k = 1:numel(rows)
    [d{k},w{k},in{k},o{k}] = rap.changeSynthetic(rows(k));
    if ~all(d{k}.faultChecks)
        disp(d{k}.checks);
        error('test:Energy','Failure %d %s',k,mat2str(d{k}.faultChecks));
    end
end
end

function n = badInputs(tc)
o = tc.O{1};
m = rap.warehouseMap("islands");
invalid = {false,[],repmat(struct(),1,2),struct('max',11),struct('floor',0),struct('low',4680), ...
    struct('low',37440),struct('start',46801),struct('high',Inf),struct('start',[11 12]), ...
    struct('start',0.5),struct('together',0),struct('together',2)};
for n = 1:numel(invalid)
    o.battery = invalid{n};
    tc.verifyError(@() rap.openWarehouse(m,tc.I{1},o),'rap:WarehouseInput');
end
end

function j = damage(tc)
k = [1 2 1 5 14 6 4 1];
tags = ["unfinished assignment" "assignment during forced charging" "charge or waiting time" ...
    "quota or low priority" "low event time" "release before high" "session accounting" "low event count"];
for j = 1:numel(k)
    w = tc.W{k(j)};
    tr = w.batteryLog;
    switch j
        case 1
            w.jobs(1) = [];
        case 2
            w.jobs(1).assignedS = 28;
            tr.starts(1).assignedS = 28;
        case 3
            tr.snapshots(tr.snapshots(:,1)==576,2) = 9897;
        case 4
            tr.holds(end+1) = "68|R3|low";
        case 5
            w.log(find([w.log.type]=="LowBattery",1)).timeS = 577;
            tr.snapshots = [tr.snapshots;577 9359];
            tr.snapshots = sortrows(tr.snapshots);
        case 6
            tr.ready(1) = "2059|R1|ready";
        case 7
            tr.final.seconds = tr.final.seconds+1;
        case 8
            w.log(find([w.log.type]=="LowBattery",1)).type = "RobotRecovery";
    end
    issues = rap.auditBattery(w.map,w.paths,w.jobs,w.log,tr);
    assert(any(contains(issues,tags(j))),'test:Energy','Mutation %d got %s',j,join(issues));
    fprintf('V42_DAMAGE %d %s\n',j,issues(1));
end
end
