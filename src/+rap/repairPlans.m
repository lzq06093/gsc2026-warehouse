function result = repairPlans(ledger,includeAmple)
%REPAIRPLANS Use a common start for the original policies and optional ample storage.
if nargin<2
    includeAmple = false;
end
assert(islogical(includeAmple) && isscalar(includeAmple),'rap:RepairInput','Invalid storage option.');
s = rap.recallStation();
v = rap.cellBoxes(s,rap.openCell(s,ledger));
ids = v.pending;
assert(~isempty(ids) && isequal(v.deck,1:numel(v.ids)),'rap:RepairInput','Expected a single active deck.');
[final,steps] = rap.runRecall(s,ledger);
assert(isempty(rap.validateLedger(final.ledger)),'rap:RepairInput','Invalid local outcome.');
local = history(s,v,steps);
[restore,reason] = strict(s,v,ids,steps);
if reason~=0
    restore = local;
end
rebuild = unload(s,v,ids,false);
result = struct('rebuild',review(s,v,ids,rebuild,"rebuild",0), ...
    'restore',review(s,v,ids,restore,"restore",reason),'local',review(s,v,ids,local,"local",0));
if includeAmple
    ample = unload(s,v,ids,true);
    result.rebuildAmple = review(s,v,ids,ample,"rebuildAmple",0);
end
end

function response = review(s,v,ids,log,which,failure)
response = rap.auditRepair(s,v.boxes,ids,log.actions,log.segments,which,failure);
response.trace = log.actions;
response.segments = log.segments;
end

function log = emptyLog()
log = struct('actions',zeros(0,8),'segments',zeros(0,4));
end

function log = history(s,v,steps)
log = emptyLog();
kinds = ["Buffer" "MakeRoom" "Shift" "Extract" "PlaceBack" "Home" "NewPallet" "Close" "Handover"];
for step = steps
    code = find(kinds==step.kind,1);
    i = 0;
    point = zeros(1,4);
    if ~ismissing(step.boxId)
        i = find(v.ids==step.boxId,1);
        point = [step.toMm(1:3) step.rotationDeg];
    end
    pid = str2double(extractAfter(step.palletId,strlength(v.boxes(1).orderId)+2));
    log = put(s,log,code,i,pid,point,step.plan);
end
end

function log = put(s,log,kind,i,pid,point,plan)
seconds = 0;
if ~isempty(plan)
    assert(plan.accepted,'rap:RepairMotion','Refused move in history.');
    timing = rap.cellTiming();
    T = rap.cellTable(s,struct('plan',plan));
    seconds = sum(T.data(:,15))+timing.gripS*nnz(T.data(:,16)==1)+timing.releaseS*nnz(T.data(:,16)==2);
    log.segments = [log.segments;[repmat(size(log.actions,1)+1,size(T.data,1),1) T.data(:,[13 14 16])]];
end
log.actions(end+1,:) = [kind i pid point seconds];
end

function [log,failure] = strict(s,v,ids,steps)
% Reject an impossible restore before dispatch. Do not count failed previews as motions.
log = emptyLog();
failure = 1;
home = v.rows;
angle = v.rot;
if rap.repairMargin(v.rows(~ismember(v.deck,ids),:))<0
    return
end
failure = 2;
done = 0;
for k = 1:numel(steps)
    a = steps(k);
    if ~ismember(a.kind,["Buffer" "Extract"])
        return
    end
    i = find(v.ids==a.boxId,1);
    v.deck(v.deck==i) = [];
    if a.kind=="Buffer"
        v.store(end+1) = i;
        v.rows(i,:) = a.toMm;
    else
        done = done+1;
    end
    v.qDeg = a.plan.endDeg;
    if done==numel(ids)
        break
    end
end
if done~=numel(ids)
    return
end
log = history(s,v,steps(1:k));
for i = fliplr(v.store)
    if rap.repairMargin([v.rows(v.deck,:);home(i,:)])<0
        failure = 1;
        return
    end
    [v,log,ok] = transport(s,v,log,5,i,1,home(i,:),angle(i));
    if ~ok
        return
    end
end
[~,log,ok] = finish(s,v,log,1,false);
if ok
    failure = 0;
end
end

function log = unload(s,v,ids,ample)
log = emptyLog();
pid = 1;
kept = setdiff(v.deck,ids,'stable');
for i = fliplr(v.deck)
    if ismember(i,ids)
        dims = v.rows(i,4:6);
        dest = [s.returnCenterMm-[dims(1:2)/2 0] dims];
        [v,log,ok] = transport(s,v,log,4,i,pid,dest,v.rot(i));
    else
        [v,log,ok] = buffer(s,v,log,i,pid,0);
        if ok && ample
            % The transfer used an actual reachable table pose. Store its
            % identity off the work surface and leave its pose unchanged.
            assert(isequal(v.store,i),'rap:RepairInput','Uncleared storage port.');
            v.store = zeros(1,0);
        end
    end
    if ~ok
        log = handoff(s,log,pid);
        return
    end
end
if ~isempty(kept)
    cfg = rap.config();
    b = v.boxes(kept);
    order = struct('boxes',b,'schemaVersion',cfg.schemaVersion,'orderId',b(1).orderId,'destination',b(1).destination);
    catalog = rap.methodConfigs();
    [plan,r] = rap.runConfig(order,catalog(1));
    assert(r.issueCount==0,'rap:RepairInput','Invalid B0 refill.');
    decks = rap.pilotDecks(order,plan);
    for j = 1:numel(decks)
        if j>1
            [v,log,ok] = finish(s,v,log,pid,true);
            if ~ok
                log = handoff(s,log,pid);
                return
            end
            pid = pid+1;
        end
        for dst = decks{j}.'
            i = kept(dst(1));
            if ample
                % Only the survivor selected by B0 returns to its saved pose.
                assert(isempty(v.store),'rap:RepairInput','Occupied storage port.');
                v.store = i;
            end
            while ~ample
                above = rap.blockers(v.rows(v.store,:));
                cover = above(v.store==i,:);
                top = find(cover & ~any(above,2).',1,'last');
                if isempty(top)
                    break
                end
                [v,log,ok] = buffer(s,v,log,v.store(top),pid,i);
                if ~ok
                    log = handoff(s,log,pid);
                    return
                end
            end
            [v,log,ok] = transport(s,v,log,5,i,pid,dst(2:7).',dst(8));
            if ~ok
                log = handoff(s,log,pid);
                return
            end
        end
    end
end
[~,log,ok] = finish(s,v,log,pid,false);
if ~ok
    log = handoff(s,log,pid);
end
end

function log = handoff(s,log,pid)
log = put(s,log,9,0,pid,zeros(1,4),[]);
end

function [v,log,ok] = buffer(s,v,log,i,pid,protect)
options = v.destinations(s,v,i,protect,8,false);
ok = false;
for z = options.'
    code = 1+2*(protect>0);
    [v,log,ok,reason] = transport(s,v,log,code,i,pid,z(1:6).',z(7));
    if ok || ismember(reason,["heavy" "pick" "approach"])
        return
    end
end
end

function [v,log,ok,why] = transport(s,v,log,code,i,pid,target,turn)
other = [v.deck v.store];
other(other==i) = [];
motion = struct('fromMm',v.rows(i,:),'toMm',target,'weightKg',v.boxes(i).weightKg);
plan = rap.planMove(s,v.qDeg,motion,v.rows(other,:));
ok = plan.accepted;
why = plan.reason;
if ~ok
    return
end
log = put(s,log,code,i,pid,[target(1:3) turn],plan);
v.rows(i,:) = target;
v.rot(i) = turn;
v.qDeg = plan.endDeg;
v.deck(v.deck==i) = [];
v.store(v.store==i) = [];
if code==5
    v.deck(end+1) = i;
elseif code~=4
    v.store(end+1) = i;
end
end

function [v,log,ok] = finish(s,v,log,pid,exchange)
ok = true;
if max(abs(v.qDeg-s.homeDeg))>1e-9
    plan = rap.homeMove(s,v.qDeg,v.rows([v.deck v.store],:));
    ok = plan.accepted;
    if ~ok
        return
    end
    log = put(s,log,6,0,pid,zeros(1,4),plan);
    v.qDeg = plan.endDeg;
end
log = put(s,log,8-exchange,0,pid+exchange,zeros(1,4),[]);
if exchange
    v.deck = zeros(1,0);
end
end
