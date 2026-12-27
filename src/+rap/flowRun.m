function [d,W] = flowRun(in,opts,plan,choices,timer)
%FLOWRUN Validate a single final history for a supplied request schedule.
if nargin<5
    timer = tic;
end
m = rap.warehouseMap("islands");
[W,checks,calls] = finalRun(m,in,opts);
d = rap.flowEvidence(W,in,plan,opts,choices,checks,calls);
if isfield(W,'bargains')
    d.bargains = rap.supplyText(W.bargains);
    d.bargainSeconds = [W.bargains.seconds];
end
d.seconds = toc(timer);
end

function [W,c,calls] = finalRun(m,in,opts)
W = rap.openWarehouse(m,in,opts);
if isfield(opts,'approach')
    [unit,prefix] = rap.faultApproach(m,opts.approach);
    assert(numel(opts.outages)==1 && opts.outages.unit=="R"+string(unit) && ...
        opts.outages.startS==size(prefix,1)-1 && all([in.arrivalS]>opts.outages.startS));
    W.paths{unit} = prefix;
end
c = struct('events',0,'ticks',0,'lost',0,'duplicate',0,'issues',strings(0,1), ...
    'firstBadS',[],'traffic',strings(0,1),'island',strings(0,1),'collisions',0, ...
    'unstable',0,'mismatches',0,'poses',0,'replayed',0,'queueEmpty',false);
calls = cell(1,0);
n = numel(W.ids);
while ~isempty(W.events) || (isfield(W,'power') && any(W.power.forced))
    if isfield(W,'power')
        W = rap.batteryTick(W);
    end
    times = [W.events.timeS];
    at = min(times);
    if at>m.time.limitS
        error('rap:WarehouseStalled','Event horizon exceeded at %g.',at);
    end
    batch = rap.sortEvents(W.events(times==at));
    W.events(times==at) = [];
    if isfield(W,'fault')
        batch = rap.faultActions(batch);
    end
    for e = batch
        W = rap.applyWarehouse(W,e);
        occupants = [W.boxes.boxId];
        c.events = c.events+1;
        if ~isequal(W.ids,occupants)
            c.lost = c.lost+nnz(~ismember(W.ids,occupants));
            c.duplicate = c.duplicate+numel(occupants)-numel(unique(occupants));
            if isempty(c.firstBadS)
                c.firstBadS = at;
            end
        end
    end
    W = rap.decideWarehouse(W);
    c.ticks = c.ticks+1;
    issues = rap.validateWarehouse(W);
    if ~isempty(issues) && isempty(c.issues)
        c.issues = issues;
        c.firstBadS = at;
    end
    for i = numel(calls)+1:numel(W.armCalls)
        call = W.armCalls(i);
        p = find([W.pallets.palletId]==call.palletId,1);
        [found,idx] = ismember(W.pallets(p).boxIds,W.ids);
        assert(all(found),'rap:FlowGateInput','Missing extraction member.');
        if isfield(W,'big') && call.arm==W.map.bigLane
            [reply,moves] = rap.topDownArm(W.boxes(idx),call.wanted,W.map);
            rap.auditTopDown(W.boxes(idx),call.wanted,call.reply,call.moves,W.map);
            assert(isequal(moves,call.moves),'rap:FlowGateInput','Top-down trace changed.');
            proof = struct('topDown',true,'steps',moves,'issues',strings(0,1), ...
                'outcome',"ready",'finalDeg',[],'audit',struct('collisions',0,'unstable',0, ...
                'mismatches',0,'poses',0,'replayedSteps',numel(moves)));
        else
            [reply,proof] = rap.warehouseArm(W.boxes(idx),call.wanted);
        end
        proof.timeS = at;
        proof.station = call.arm;
        proof.palletId = call.palletId;
        proof.wanted = call.wanted;
        proof.members = W.ids(idx);
        proof.takesS = reply.takesS;
        proof.same = isequaln(reply,call.reply);
        calls{i} = proof;
        c.collisions = c.collisions+proof.audit.collisions;
        c.unstable = c.unstable+proof.audit.unstable;
        c.mismatches = c.mismatches+proof.audit.mismatches+~proof.same;
        c.poses = c.poses+proof.audit.poses;
        c.replayed = c.replayed+1;
    end
end
if isfield(W,'power')
    W.batteryLog.final = rap.batteryReport(W);
end
W.paths = rap.robotTracks(W);
c.traffic = rap.auditTraffic(W.map,W);
if isfield(W,'power')
    c.traffic = [c.traffic;rap.auditBattery(W.map,W.paths,W.jobs,W.log,W.batteryLog)];
end
c.island = rap.auditIslands(W.map,in,opts.recalls,opts.labels,W);
if isfield(W,'supply')
    c.island = [c.island;rap.auditSupply(W.map,in,W.log,W.deckLog,W.paths,W.supply,W.bargains,W.supplyTrace)];
end
c.queueEmpty = isempty(W.events);
S = rap.warehouseScene(W,unique([W.log.timeS]));
totals = sum(vertcat(S.counts),2);
c.lost = c.lost+sum(max(0,n-totals));
c.duplicate = c.duplicate+sum(max(0,totals-n));
if any(totals~=n) && isempty(c.firstBadS)
    c.firstBadS = S(find(totals~=n,1)).timeS;
end
end
