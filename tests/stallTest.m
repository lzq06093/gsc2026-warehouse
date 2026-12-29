classdef stallTest < matlab.unittest.TestCase
    % Thresholds, replayed episodes, guards and historical counterexamples.
    properties
        D
        W
        Reduced
    end
    methods (TestClassSetup)
        function examples(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            a = jsondecode(fileread(fullfile(here,'fixtures','stall.json'),Encoding="UTF-8"));
            [tc.D,tc.W] = compareAll(a.cases);
            b = jsondecode(fileread(fullfile(here,'fixtures','stall_reduced.json'),Encoding="UTF-8"));
            tc.Reduced = b.cases;
        end
    end
    methods (Test)
        function histories(tc)
            tc.verifyEqual(numel(tc.D),11);
            tc.verifyEqual(tc.D{1}.proof.home,1190);
            tc.verifyEqual(tc.D{1}.progress.quietS,60);
            tc.verifyEqual(tc.D{1}.progress.startS,1407);
            tc.verifyEqual(tc.D{1}.progress.endS,1467);
            tc.verifyEqual(tc.D{1}.progress.movingS,26);
            tc.verifyEqual(tc.D{1}.opposing.times,[11 10]);
            tc.verifyEqual(tc.D{10}.progress.quietS,59);
            tc.verifyEqual(tc.D{10}.proof.requests,1);
            tc.verifyEqual(tc.D{11}.requests(2).stage,"problem");
            tc.verifyEqual(tc.D{11}.requests(2).endedS,265);
        end

        function reductions(tc)
            tc.verifyEqual(recover(tc.Reduced),50);
            here = fileparts(mfilename('fullpath'));
            z = jsondecode(fileread(fullfile(here,'fixtures','stress_reduced.json'),Encoding="UTF-8"));
            tc.verifyEqual(regressed(z.cases),10);
            tc.verifyEqual(tc.W{1}.admitLog(:,1:3),[684 1 1;684 2 2;1287 1 2;1287 2 1;1287 1 1;1287 2 2]);
            tc.verifyEqual(size(tc.W{2}.admitLog,1),4);
            tc.verifyEqual(size(tc.W{10}.admitLog,1),4);
        end

        function eligibility(tc)
            w = pair(tc.W{1});
            a = rap.exchangeFullFeeds(w);
            tc.verifyEqual(a.lanes(1:2),[1 2]);
            tc.verifyEqual(a.feed,w.feed);
            tc.verifyEqual(a.boxes,w.boxes);
            tc.verifyEqual(a.paths,w.paths);
            tc.verifyEqual(a.jobs,w.jobs);
            tc.verifyEqual(rap.exchangeFullFeeds(a),a);
            tc.verifyEqual(skips(w),9);
        end

        function unfinished(tc)
            w = tc.W{1};
            w.orders(1).state = "Released";
            s = rap.progressReport(w);
            tc.verifyEqual(s.flags,[true false false false]);
            w.events = struct('timeS',w.map.time.limitS);
            s = rap.progressReport(w);
            tc.verifyFalse(any(s.flags));
            w.events.timeS = w.events.timeS+1;
            s = rap.progressReport(w);
            tc.verifyEqual(s.flags,[false true false false]);
        end

        function quietBoundary(tc)
            w = stopped(tc.W{1});
            w.timeS = 3599;
            s = rap.progressReport(w);
            tc.verifyEqual(s.quietS,3599);
            tc.verifyFalse(s.flags(3));
            w.timeS = 3600;
            s = rap.progressReport(w);
            tc.verifyEqual(s.flags,[true false true false]);
            tc.verifyEqual([s.startS s.endS],[0 3600]);
            tc.verifyEqual(s.robots(1),"R1|8|1|idle||");
            tc.verifyEqual(s.belts(1),"B1|"+w.log.boxId);
        end

        function interruptions(tc)
            w = stopped(tc.W{1});
            e = w.log;
            e.type = "RobotFailure";
            e.timeS = 100;
            e.robotId = "A1";
            e.boxId = "";
            e.place = "";
            w.log(2) = e;
            e.type = "RobotRecovery";
            e.timeS = 1100;
            w.log(3) = e;
            s = rap.progressReport(w);
            tc.verifyEqual([s.startS s.quietS],[1100 2500]);
            tc.verifyFalse(s.flags(3));
            w = stopped(tc.W{1});
            w.map.battery = tc.W{1}.map.battery;
            w.map.battery.start(1) = w.map.battery.capacity-2*w.map.battery.rate;
            s = rap.progressReport(w);
            tc.verifyEqual([s.startS s.quietS],[2 3598]);
        end

        function walking(tc)
            w = stopped(tc.W{1});
            w.paths{1} = w.map.robots(1,:)+[zeros(3601,1) mod((0:3600).',2)];
            s = rap.progressReport(w);
            tc.verifyEqual(s.movingS,3600);
            tc.verifyTrue(s.flags(4));
            e = w.log;
            e.timeS = 1800;
            e.type = "TaskCompletion";
            e.kind = "Pick";
            e.place = "R1";
            e.robotId = "R1";
            w.log(2) = e;
            s = rap.progressReport(w);
            tc.verifyEqual(s.movingS,1800);
            tc.verifyFalse(s.flags(4));
        end

        function corrupt(tc)
            w = tc.W{1};
            w.map.distance(:) = Inf;
            tc.verifyError(@() rap.progressChecks(w),'test:Stall');
            w = tc.W{1};
            k = find([w.jobs.kind]=="Store",1);
            w.jobs(k).toPlace = "RET";
            tc.verifyError(@() rap.progressChecks(w),'test:StallInput');
            w = tc.W{1};
            k = find(ismember([w.jobs.fromPlace],w.map.rackOut),1);
            w.jobs(k).toPlace = "NOWHERE";
            tc.verifyError(@() rap.progressChecks(w),'test:StallOutput');
            w = tc.W{1};
            w.jobs(k).toPlace = w.map.feedNames(3,1);
            tc.verifyError(@() rap.progressChecks(w),'test:StallFeed');
        end
    end
end

function [d,w] = compareAll(rows)
for i = 1:numel(rows)
    [d{i},w{i}] = rap.stallCase(rows(i));
    s = d{i}.progress;
    r = rows(i).progress;
    assert(isequal([r.startS r.endS r.quietS r.movingS],[s.startS s.endS s.quietS s.movingS]) && ...
        isequal(s.belts(:),string(r.belts(:))) && isequal(s.robots(:),string(r.robots(:))) && ...
        all(d{i}.faultChecks) && isequal(s.flags(:),r.flags(:)) && ~any(s.flags));
end
end

function count = recover(rows)
count = 0;
for r = reshape(rows,1,[])
    row = r.spec;
    assert(row.index==3+4*count && string(r.before.problem)=="limit" && r.tried==17);
    row.reference = struct('requests',[],'labels',[],'stops',[],'choices',[]);
    [in,opts] = rap.syntheticInputs(row);
    opts = rap.faultInputs(opts,row);
    opts.expressCart = false;
    opts.battery = struct();
    opts.supply = string(row.supply);
    w = rap.runWarehouse(rap.warehouseMap("islands"),in,opts);
    s = rap.progressReport(w);
    assert(all([w.orders.state]=="Shipped") && all([w.boxes.state]=="Shipped") && ...
        ~any(s.flags) && size(w.admitLog,1)==6 && isempty(rap.validateWarehouse(w)));
    count = count+1;
end
end

function w = pair(w)
w.lanes(1:2) = [2 1];
for j = 1:2
    [~,idx] = ismember(w.pallets(j).boxIds,w.ids);
    w.pallets(j).boxIds = strings(1,0);
    w.sequence{j} = idx;
    w.feed(w.map.feeds(j,:)) = idx;
    for k = 1:numel(idx)
        w.boxes(idx(k)).place = w.map.feedNames(j,k);
    end
end
end

function k = skips(base)
i = base.sequence{1}(1);
for k = 1:9
    w = base;
    switch k
        case 1
            w.pallets(1).boxIds = w.ids(i);
        case 2
            w.arms(2).mode = "Scan";
        case 3
            w.returning(i) = true;
        case 4
            w.assigned(i) = 1;
        case 5
            w.feed(w.map.feeds(1,end)) = 0;
        case 6
            w.boxes(i).place = "RET";
        case 7
            w.heavyOrders(1) = true;
        case 8
            w.fault.down(w.map.faultUnits=="A1") = 1;
        case 9
            w.sequence{1}(1) = w.sequence{2}(1);
    end
    assert(isequaln(rap.exchangeFullFeeds(w),w),'test:Exchange','Invalid swap %d.',k);
end
end

function w = stopped(w)
e = w.log(find([w.log.type]=="BoxArrival",1));
e.timeS = 0;
e.place = w.map.queueNames(1);
w.log = e;
w.timeS = 3600;
w.map = rmfield(w.map,'battery');
w.jobs = w.jobs([]);
w.paths = num2cell(w.map.robots(1:numel(w.paths),:),2).';
end

function total = regressed(rows)
% Each original and the corresponding deletion-minimal case must finish.
total = 0;
for j = 1:numel(rows)
    history = rows(j);
    assert(history.before.index==history.original.index && history.reduced.index==history.original.index);
    for key = ["original" "reduced"]
        entry = history.(key);
        [d,w] = rap.stallCase(entry);
        assert(all(d.faultChecks) && ~any(d.progress.flags) && isempty(w.events) && ...
            all(ismember([w.orders.state],["Shipped" "Cancelled" "Empty"])));
        assert(numel(w.requests)==1 && w.requests.state=="Completed" && isfinite(w.requests.endedS));
        item = w.requests.boxId;
        assert(~any([w.log.boxId]==item & [w.log.kind]=="Place"));
        if history.original.index==24559
            route = w.cartTrace.moves;
            a = w.map.express;
            assert(isequal(route(end-2,2:3),a.dock) && isequal(route(end,2:3),a.dock));
            assert(isequal(route(end-2:end,1).',140+[-1 0 1]*a.moveS));
            assert(sum(abs(route(end-1,2:3)-a.dock))==1 && w.cartTrace.retries==0);
            final = w.log([w.log.kind]=="CartBack");
            assert(numel(final)==1 && final.timeS==140+2*a.moveS);
        else
            q = find(startsWith(string({entry.outages.unit}),"A"),1);
            fail = entry.outages(q).startS;
            scan = w.log([w.log.boxId]==item & [w.log.kind]=="Scan" & [w.log.outcome]=="stack");
            assert(numel(scan)==1 && scan.timeS<w.requests.timeS && w.requests.timeS<fail && ...
                fail<scan.timeS+w.map.time.placeS && scan.robotId==string(entry.outages(q).unit));
            assert(~any(cellfun(@(x) any(x==find(w.ids==item,1)),w.sequence)));
            changes = w.deckLog([w.deckLog.timeS]==fail & [w.deckLog.why]=="removed" & ...
                [w.deckLog.palletId]==scan.palletId);
            assert(numel(changes)==1 && ~any([changes.boxes.boxId]==item));
            if history.original.index==9070
                assert(changes.stacked==1 && numel(changes.boxes)==1 && changes.boxes.boxId=="O02-002");
                assert(w.requests.endedS==817);
            end
            if history.original.index==99652
                job = w.jobs([w.jobs.boxId]==item & [w.jobs.kind]=="Return");
                assert(numel(job)==1 && job.assignedS==fail+w.map.time.rescueS && job.toPlace=="RET");
            end
        end
        total = total+1;
    end
end
end
