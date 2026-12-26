function [d,W] = flowCase(orders,index,series)
%FLOWCASE Replan after each request. Keep the last complete execution only.
timer = tic;
[in,opts,plan] = rap.flowScenario(orders,index,series);
m = rap.warehouseMap("islands");
choices = zeros(0,8);
for j = 1:numel(plan.desired)
    previous = rap.runWarehouse(m,in,opts);
    assert(isempty(previous.events),'rap:WarehouseStalled','Unprocessed events.');
    windows = rap.flowDwell(previous,plan.knownS);
    pick = rap.flowSelect(windows,previous.owner,plan.desired(j),choices,plan.seed+600+j);
    choices(j,:) = pick;
    opts.recalls(j) = struct('boxId',previous.ids(pick(3)),'timeS',pick(6));
end
[W,checks,calls] = finalRun(m,in,opts);
d = rap.flowEvidence(W,in,plan,opts,choices,checks,calls);
d.seconds = toc(timer);
end

function [W,c,calls] = finalRun(m,in,opts)
W = rap.openWarehouse(m,in,opts);
c = struct('events',0,'ticks',0,'lost',0,'duplicate',0,'issues',strings(0,1), ...
    'firstBadS',[],'traffic',strings(0,1),'island',strings(0,1),'collisions',0, ...
    'unstable',0,'mismatches',0,'poses',0,'replayed',0,'queueEmpty',false);
calls = cell(1,0);
n = numel(W.ids);
while ~isempty(W.events)
    times = [W.events.timeS];
    at = min(times);
    if at>m.time.limitS
        error('rap:WarehouseStalled','Event horizon exceeded at %g.',at);
    end
    batch = rap.sortEvents(W.events(times==at));
    W.events(times==at) = [];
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
        [reply,proof] = rap.warehouseArm(W.boxes(idx),call.wanted);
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
W.paths = rap.robotTracks(W);
c.traffic = rap.auditTraffic(m,W);
c.island = rap.auditIslands(m,in,opts.recalls,opts.labels,W);
c.queueEmpty = isempty(W.events);
S = rap.warehouseScene(W,unique([W.log.timeS]));
totals = sum(vertcat(S.counts),2);
c.lost = c.lost+sum(max(0,n-totals));
c.duplicate = c.duplicate+sum(max(0,totals-n));
if any(totals~=n) && isempty(c.firstBadS)
    c.firstBadS = S(find(totals~=n,1)).timeS;
end
end
