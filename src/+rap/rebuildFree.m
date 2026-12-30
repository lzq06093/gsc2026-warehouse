function p = rebuildFree(ledger)
%REBUILDFREE Unload exposed cartons and refill fixed B0 targets in the first feasible order.
%   Inputs - One active pallet with one or more open requests.
%   Outputs - Accepted actions, timing, trial order, B0 layout and terminal diagnosis.
%   Units - mm, degrees, kg and seconds. Trial reasons are indices starting at zero.
%   Errors - rap:FreeInput, rap:FreeLayout or a replay error for inconsistent evidence.
s = rap.recallStation();
v = rap.cellBoxes(s,rap.openCell(s,ledger));
ids = v.pending;
assert(~isempty(ids) && isequal(v.deck,1:numel(v.ids)) && isempty(v.store), ...
    'rap:FreeInput','Expected one fresh, nonempty repair deck.');
kept = setdiff(v.deck,ids,'stable');
log = struct('trace',zeros(0,8),'segments',zeros(0,4),'trials',zeros(0,7), ...
    'targets',zeros(0,9),'stage',"none",'reason',"none");
pid = 1;
while ~isempty(v.deck)
    covered = any(rap.blockers(v.rows(v.deck,:)),2);
    choices = fliplr(reshape(v.deck(~covered),1,[]));
    assert(~isempty(choices),'rap:FreeLayout','No exposed carton.');
    for i = choices
        if ismember(i,ids)
            dims = v.rows(i,4:6);
            ports = [s.returnCenterMm-[dims(1:2)/2 0] dims v.rot(i)];
            kind = 4;
        else
            ports = v.destinations(s,v,i,0,8,false);
            kind = 1;
        end
        [v,log,why] = tryMove(s,v,log,kind,pid,i,ports);
        if why==""
            break
        end
    end
    if why~=""
        p = stop(s,v,ids,log,pid,"unload",why);
        return
    end
end
% The private store is implicit. Each unloaded survivor keeps the pose of
% its successful transfer. Only that survivor reappears for an attempted lift.
if ~isempty(kept)
    cfg = rap.config();
    b = v.boxes(kept);
    order = struct('boxes',b,'schemaVersion',cfg.schemaVersion,'orderId',b(1).orderId,'destination',b(1).destination);
    catalog = rap.methodConfigs();
    [plan,r] = rap.runConfig(order,catalog(1));
    assert(r.issueCount==0,'rap:FreeLayout','Invalid B0 refill.');
    decks = rap.pilotDecks(order,plan);
    for j = 1:numel(decks)
        deck = decks{j};
        log.targets = [log.targets;repmat(j,size(deck,1),1) reshape(kept(deck(:,1)),[],1) deck(:,2:8)];
    end
    for j = 1:numel(decks)
        if j>1
            [v,log,ok] = goHome(s,v,log,pid);
            if ~ok
                p = stop(s,v,ids,log,pid,"exchange","home");
                return
            end
            pid = pid+1;
            log = appendAction(s,log,7,0,pid,zeros(1,4),[]);
            v.deck = zeros(1,0);
        end
        goals = log.targets(log.targets(:,1)==pid,:);
        before = below(goals(:,3:8));
        pending = true(size(goals,1),1);
        while any(pending)
            ready = find(pending & ~any(before(:,pending),2));
            assert(~isempty(ready),'rap:FreeLayout','Cyclic refill precedence.');
            for k = ready.'
                i = goals(k,2);
                [v,log,why] = tryMove(s,v,log,5,pid,i,goals(k,3:9));
                if why==""
                    pending(k) = false;
                    break
                end
            end
            if why~=""
                p = stop(s,v,ids,log,pid,"refill",why);
                return
            end
        end
    end
end
[v,log,ok] = goHome(s,v,log,pid);
if ok
    log = appendAction(s,log,8,0,pid,zeros(1,4),[]);
    p = verified(s,v,ids,log);
else
    p = stop(s,v,ids,log,pid,"close","home");
end
end

function prior = below(poses)
% A lower footprint can be a prerequisite even across a vertical gap.
prior = poses(:,3)>poses(:,3).';
for a = 1:2
    b = poses(:,a);
    e = b+poses(:,a+3);
    prior = prior & min(e,e.')>max(b,b.');
end
end

function [v,log,why] = tryMove(s,v,log,kind,pid,i,ports)
phase = 1+double(kind==5);
prefix = [size(log.trace,1)+1 phase pid i];
why = "buffer";
if isempty(ports)
    log.trials(end+1,:) = [prefix 0 0 8];
    return
end
rejected = ["heavy" "pick" "approach" "reach" "covered" "place" "carry"];
others = v.rows(v.deck(v.deck~=i),:);
for j = 1:size(ports,1)
    dst = ports(j,1:6);
    move = struct('fromMm',v.rows(i,:),'toMm',dst,'weightKg',v.boxes(i).weightKg);
    plan = rap.planMove(s,v.qDeg,move,others);
    why = plan.reason;
    if plan.accepted
        log.trials(end+1,:) = [prefix j size(ports,1) 0];
        log = appendAction(s,log,kind,i,pid,[dst(1:3) ports(j,7)],plan);
        v.rows(i,:) = dst;
        v.rot(i) = ports(j,7);
        v.qDeg = plan.endDeg;
        if kind==5
            v.deck(end+1) = i;
        else
            v.deck(v.deck==i) = [];
        end
        return
    end
    code = find(rejected==why);
    assert(isscalar(code),'rap:FreeLayout','Unexpected motion refusal.');
    log.trials(end+1,:) = [prefix j size(ports,1) code];
    if ismember(why,["heavy" "pick" "approach"])
        return
    end
end
end

function [v,log,ok] = goHome(s,v,log,pid)
ok = true;
if max(abs(v.qDeg-s.homeDeg))>1e-9
    travel = rap.homeMove(s,v.qDeg,v.rows(v.deck,:));
    ok = travel.accepted;
    if ok
        log = appendAction(s,log,6,0,pid,zeros(1,4),travel);
        v.qDeg = travel.endDeg;
    end
end
end

function log = appendAction(s,log,kind,i,pid,pose,move)
seconds = 0;
if ~isempty(move)
    service = rap.cellTiming();
    legs = rap.cellTable(s,struct('plan',move));
    path = legs.data(:,[13 14 16]);
    log.segments = [log.segments;[repmat(size(log.trace,1)+1,size(path,1),1) path]];
    seconds = sum(legs.data(:,15))+service.gripS*nnz(path(:,3)==1)+service.releaseS*nnz(path(:,3)==2);
end
log.trace(end+1,:) = [kind i pid pose seconds];
end

function p = stop(s,v,ids,log,pid,stage,why)
log.stage = stage;
log.reason = why;
log = appendAction(s,log,9,0,pid,zeros(1,4),[]);
p = verified(s,v,ids,log);
end

function p = verified(s,v,ids,log)
p = rap.auditFree(s,v.boxes,ids,log);
p.trace = log.trace;
p.segments = log.segments;
p.trials = log.trials;
p.targets = log.targets;
p.stage = log.stage;
p.reason = log.reason;
end
