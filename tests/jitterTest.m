classdef jitterTest < matlab.unittest.TestCase
    properties
        Witness
        Samples
    end
    methods (TestClassSetup)
        function loadControls(tc)
            root = fileparts(fileparts(mfilename('fullpath')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(root,'src')));
            f = fullfile(root,'tests','fixtures','jitter.json');
            tc.Witness = jsondecode(fileread(f));
            tc.Samples = prepare(tc.Witness.cases);
        end
    end
    methods (Test)
        function paired(tc)
            tc.verifyEqual(compare(tc.Samples,tc.Witness.cases),2);
            tc.verifyEqual(tc.Samples(1).history.delay(1:2,:),[2 1 1 1 28 38 0 9;2 1 2 1 28 51 10 10]);
            tc.verifyEqual(tc.Samples(1).W.jobs(1).droppedS,61);
            tc.verifyEqual(tc.Samples(2).W.jobs(1).pickedS,43);
        end

        function disabled(tc)
            a = tc.Samples(1);
            raw = rmfield(a.opts,{'jitter','feedLimit'});
            zero = raw;
            zero.feedLimit = 6;
            zero.jitter = struct('seed',1,'maxS',0);
            tc.verifyEqual(legacy(a.in,zero),legacy(a.in,raw));
        end

        function capacity(tc)
            a = tc.Samples(2);
            tc.verifyEqual(a.W.map.feeds,[1 2;7 8;13 14]);
            tc.verifyEqual(numel(a.W.map.feedList),18);
            tc.verifyEqual(a.W.map.window,6);
            tc.verifyError(@() corrupt(a,1),'rap:FeedAudit');
        end

        function timing(tc)
            a = tc.Samples(1);
            tc.verifyError(@() corrupt(a,2),'rap:JitterAudit');
            tc.verifyError(@() corrupt(a,3),'rap:JitterAudit');
            tc.verifyError(@() corrupt(a,4),'rap:JitterAudit');
            tc.verifyError(@() corrupt(a,5),'rap:JitterAudit');
            tc.verifyError(@() corrupt(a,6),'rap:JitterAudit');
            tc.verifyError(@() corrupt(a,7),'rap:JitterAudit');
            tc.verifyEqual(interruption(tc.Samples(2)),[121 27 121 27]);
        end

        function blind(tc)
            tc.verifyTrue(noLookahead(tc.Samples(2)));
        end

        function invalid(tc)
            a = tc.Samples(1);
            tc.verifyError(@() invalid(a,1,1,1),'rap:WarehouseInput');
            tc.verifyError(@() invalid(a,7,1,1),'rap:WarehouseInput');
            tc.verifyError(@() invalid(a,2.5,1,1),'rap:WarehouseInput');
            tc.verifyError(@() invalid(a,2,0,1),'rap:WarehouseInput');
            tc.verifyError(@() invalid(a,2,1,-1),'rap:WarehouseInput');
            tc.verifyError(@() invalid(a,2,1,0.1),'rap:WarehouseInput');
            tc.verifyError(@() invalid(a,2,1,Inf),'rap:WarehouseInput');
        end
    end
end

function samples = prepare(cases)
for k = 1:2
    x = cases(k);
    for j = 1:5
        a = x.cargo(x.cargo(:,1)==j,2:end);
        orders(j) = rap.pilotBoxes([a ones(size(a,1),1)],j);
    end
    [in,opts,m] = rap.flowPilotInput(reshape(x.control,1,[]),orders);
    opts.supply = string(x.method);
    [obs,history,W] = rap.flowObservation(in,opts,m);
    assert(obs.status=="ok",'test:FlowPilot','Bad handling sample.');
    samples(k) = struct('in',in,'opts',opts,'W',W,'history',history);
end
end

function k = compare(samples,cases)
for k = 1:numel(samples)
    d = samples(k).history;
    b = cases(k).baseline;
    assert(isequal(d.delay,b.delay));
    for name = ["events" "jobs" "tracks" "decks"]
        assert(isequal(d.(name)(:),string(b.(name)(:))));
    end
end
end

function result = legacy(in,opts)
W = rap.runWarehouse(rap.warehouseMap("islands"),in,opts);
assert(~isfield(W,'jitter'));
result = {W.log W.jobs W.paths W.deckLog rap.warehouseReport(W)};
end

function invalid(a,width,seed,top)
opts = a.opts;
opts.feedLimit = width;
opts.jitter = struct('seed',seed,'maxS',top);
rap.openWarehouse(rap.warehouseMap("islands"),a.in,opts);
end

function corrupt(a,key)
w = a.W;
x = w.jitter.service;
switch key
    case 1
        w.jobs(1).toPlace = "F1-3";
    case 2
        x(1,7) = x(1,7)+1;
    case 3
        x(2,8) = x(2,8)+1;
    case 4
        w.reroutes = w.reroutes-1;
    case 5
        x(1,:) = [];
    case 6
        w.jobs(1).droppedS = w.jobs(1).droppedS-1;
    case 7
        w.paths{1}(60,:) = w.map.robots(1,:);
end
rap.auditJitter(w.map,a.opts,w.ids,w.log,w.jobs,w.paths,x,w.reroutes);
end

function result = interruption(a)
m = rap.warehouseMap("islands");
stop = a.opts;
stop.stops = [3 56 30];
fault = a.opts;
fault.outages = struct('unit',"R3",'startS',56,'lengthS',30);
result = zeros(1,0);
for o = {stop,fault}
    opts = o{1};
    w = rap.runWarehouse(m,a.in,opts);
    assert(isempty(rap.auditIslands(w.map,a.in,opts.recalls,opts.labels,w)));
    assert(isempty(rap.auditTraffic(w.map,w)));
    rap.auditJitter(w.map,opts,w.ids,w.log,w.jobs,w.paths,w.jitter.service,w.reroutes);
    result = [result numel(w.log) size(w.jitter.service,1)];
end
end

function same = noLookahead(a)
w = rap.openWarehouse(rap.warehouseMap("islands"),a.in,a.opts);
raw = rmfield(a.opts,'jitter');
u = rap.openWarehouse(rap.warehouseMap("islands"),a.in,raw);
while ~any(w.jitter.padding)
    assert(~isempty(w.events));
    assert(isequaln(w.events,u.events) && isequaln(w.paths,u.paths));
    before = w;
    w = advance(w);
    u = advance(u);
end
r = find(w.jitter.padding>0,1);
i = find(w.assigned==w.robotJobs(r),1);
assert(before.pickDue(r)==w.timeS && w.jobs(w.robotJobs(r)).boxId==w.ids(i));
assert(isnan(w.jobs(w.robotJobs(r)).pickedS));
old = rap.supplySnapshot(w,1,i);
w.jitter.pool(:) = 0;
w.jitter.padding(r) = 99;
w.pickDue(r) = w.timeS+99;
now = rap.supplySnapshot(w,1,i);
same = isequaln(old,now) && old.jobs(1,7)==w.timeS;
end

function W = advance(W)
times = [W.events.timeS];
take = times==min(times);
batch = rap.sortEvents(W.events(take));
W.events(take) = [];
for e = batch
    W = rap.applyWarehouse(W,e);
end
W = rap.decideWarehouse(W);
end
