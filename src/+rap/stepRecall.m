function [c,step] = stepRecall(station,c)
%STEPRECALL Complete at most one motion, close, or final handoff.
if nargin ~= 2
    error('rap:CellInput','Expected a station and a cell.');
end
v = rap.cellBoxes(station,c);
step = blank("Idle");
step.palletId = v.pid;
if ismissing(v.pid) || c.status == "handedToHuman"
    return
end
[tasks,~,extra] = rap.recallTasks(c.ledger);
if ~isempty(v.pending)
    c.agenda = c.agenda(:,[]);
    [item,fault] = requested(station,v,tasks,extra);
elseif ~isempty(v.store)
    [c,item,fault] = nextReturn(station,c,v);
else
    fault = "done";
end
if fault ~= ""
    [c,step] = boundary(station,c,v,tasks(1),fault);
    return
end
item.palletId = v.pid;
id = item.boxId;
i = find(v.ids == id,1);
if item.kind ~= "Shift"
    a = task(item.kind,v.pid,id);
    if item.kind == "PlaceBack"
        a.xyzMm = item.toMm(1:3);
        a.rotationDeg = item.rotationDeg;
    end
    d = rap.safetyGate(c.ledger,a);
    if ~d.accepted
        [c,step] = handover(c,tasks(1),"gate");
        return
    end
    c.ledger = record(c.ledger,"TaskCompletion",a);
    if item.kind == "Extract"
        c.ledger = record(c.ledger,"TaskCompletion",task("Return",v.pid,id));
    end
end
if any(v.deck == i) && (isempty(c.home) || ~any([c.home.boxId] == id))
    c.home(end+1) = struct('boxId',id,'boxMm',item.fromMm,'rotationDeg',v.rot(i));
end
c.stored(:,v.store == i) = [];
if ismember(item.kind,["Shift" "Buffer" "MakeRoom"])
    c.stored(end+1) = struct('boxId',id,'boxMm',item.toMm);
end
c.qDeg = item.plan.endDeg;
step = item;
end

function [c,step] = boundary(s,c,v,first,why)
p = c.ledger.pallets;
parked = any([p.state] == "Open" & ~[p.needsHuman] & [p.palletId] ~= v.pid);
atHome = all(abs(c.qDeg-s.homeDeg) <= 1e-9);
exchange = false;
switch why
    case "heavy"
        [c,step] = handover(c,first,why);
        return
    case {"access","buffer"}
        exchange = why == "access" && ~isempty(v.store) && ~isempty(v.deck) && ~parked && c.added < 2;
        if atHome && ~exchange
            [c,step] = handover(c,first,why);
            return
        end
    case {"arrange","attempts"}
        if isempty(v.deck) || (~parked && c.added >= 2)
            [c,step] = handover(c,first,why);
            return
        end
        exchange = ~parked;
end
if ~atHome
    plan = rap.homeMove(s,c.qDeg,v.rows([v.deck v.store],:));
    if ~plan.accepted
        [c,step] = handover(c,first,"home");
        return
    end
    step = blank("Home");
    step.plan = plan;
    step.palletId = v.pid;
    c.qDeg = plan.endDeg;
    return
end
step = blank("Close");
step.palletId = v.pid;
if exchange
    step.kind = "NewPallet";
    step.reason = why;
end
c.ledger = record(c.ledger,"TaskCompletion",task(step.kind,v.pid,string(missing)));
if exchange
    step.palletId = c.ledger.activePalletId;
    c.added = c.added+1;
elseif ~parked
    c.added = 0;
end
c.agenda = c.agenda(:,[]);
c.home = c.home(:,[]);
c.banned = c.banned(:,[]);
c.failures = 0;
c.fillOnly = exchange;
end

function [item,fault] = requested(s,v,tasks,extra)
item = [];
fault = "heavy";
above = rap.blockers(v.rows(v.deck,:));
cover = any(above(ismember(v.deck,v.pending),:),1);
for i = [v.pending v.deck(cover)]
    if rap.loadMargin(s,v.boxes(i).weightKg,v.boxes(i).heightMm) < -1e-6
        return
    end
end
buffered = v.pending(ismember(v.pending,v.store));
if ~isempty(buffered)
    item = fromStore(s,v,buffered);
    fault = "buffer";
else
    [~,ordinary] = ismember([tasks.boxId],v.ids);
    for i = ordinary
        if ~rap.graspCheck(s,v.rows(i,:),v.obstacles(s,v,i))
            continue
        end
        if tasks(1).kind == "Extract"
            item = extract(s,v,i);
        else
            item = tryStorage(s,v,i,"Buffer",0);
        end
        if ~isempty(item)
            break
        end
    end
    if isempty(item) && ~isempty(extra)
        [~,eligible] = ismember([extra.boxId],v.ids);
        item = clearAccess(s,v,above,ordinary,eligible);
    end
    fault = "access";
end
if ~isempty(item)
    fault = "";
end
end

function item = fromStore(s,v,buffered)
item = [];
above = rap.blockers(v.rows(v.store,:));
for i = buffered
    covers = above(v.store == i,:);
    if ~any(covers)
        if rap.graspCheck(s,v.rows(i,:),v.obstacles(s,v,i))
            item = extract(s,v,i);
        end
    else
        for j = fliplr(v.store(covers & ~any(above,2).'))
            if rap.graspCheck(s,v.rows(j,:),v.obstacles(s,v,j))
                item = tryStorage(s,v,j,"Shift",i);
                if ~isempty(item)
                    return
                end
            end
        end
    end
    if ~isempty(item)
        return
    end
end
end

function item = clearAccess(s,v,above,front,eligible)
% Breadth first over arm contacts and the boxes above them.
seen = front;
while ~isempty(front)
    way = false(1,numel(v.deck));
    for i = front
        [obs,ids] = v.obstacles(s,v,i);
        [~,hits] = rap.graspCheck(s,v.rows(i,:),obs);
        way = way | ismember(v.deck,ids(hits(size(s.fixedMm,1)+1:end)));
    end
    way = way | any(above(way,:),1);
    front = v.deck(way & ~ismember(v.deck,seen));
    seen = [seen front];
    item = tryExtra(s,v,front(ismember(front,eligible)));
    if ~isempty(item)
        return
    end
end
item = tryExtra(s,v,eligible(~ismember(eligible,seen)));
end

function item = tryExtra(s,v,group)
item = [];
for i = v.highest(v,group)
    if rap.graspCheck(s,v.rows(i,:),v.obstacles(s,v,i))
        item = tryStorage(s,v,i,"MakeRoom",0);
        if ~isempty(item)
            return
        end
    end
end
end

function item = tryStorage(s,v,i,kind,protect)
options = v.destinations(s,v,i,protect,8,false);
item = [];
for k = 1:size(options,1)
    [item,why] = attempt(s,v,i,kind,options(k,1:6),options(k,7));
    if ~isempty(item) || independent(why)
        return
    end
end
end

function item = extract(s,v,i)
dims = v.rows(i,4:6);
dest = [s.returnCenterMm-[dims(1:2)/2 0] dims];
item = attempt(s,v,i,"Extract",dest,v.rot(i));
end

function [c,item,fault] = nextReturn(s,c,v)
blocked = strings(1,0);
item = [];
fault = "attempts";
while c.failures < 40
    if isempty(c.agenda)
        [c.agenda,c.fillOnly] = rap.arrangeBack(s,c,blocked);
        if isempty(c.agenda)
            fault = "arrange";
            return
        end
    end
    a = c.agenda(1);
    i = find(v.ids == a.boxId,1);
    if (a.kind == "MakeRoom" && ~any(v.deck == i)) || (a.kind == "PlaceBack" && ~any(v.store == i))
        error('rap:CellInput','Agenda source is no longer present.');
    end
    [item,why] = attempt(s,v,i,a.kind,a.boxMm,a.rotationDeg);
    if ~isempty(item)
        c.agenda(:,1) = [];
        fault = "";
        return
    end
    c.agenda = c.agenda(:,[]);
    c.failures = c.failures+1;
    if independent(why)
        blocked(end+1) = a.boxId;
    else
        c.banned(end+1) = struct('boxId',a.boxId,'boxMm',a.boxMm);
    end
end
end

function yes = independent(why)
yes = ismember(why,["heavy" "pick" "approach"]);
end

function [item,why] = attempt(s,v,i,kind,dest,angle)
[~,ids] = v.obstacles(s,v,i);
move = struct('fromMm',v.rows(i,:),'toMm',dest,'weightKg',v.boxes(i).weightKg);
plan = rap.planMove(s,v.qDeg,move,v.rows(ids,:));
why = plan.reason;
item = [];
if plan.accepted
    item = blank(kind);
    item.boxId = v.ids(i);
    item.fromMm = move.fromMm;
    item.toMm = dest;
    item.rotationDeg = angle;
    item.plan = plan;
end
end

function a = task(kind,pid,id)
a = struct('kind',kind,'actor',"system",'palletId',pid,'boxId',id, ...
    'xyzMm',NaN(1,3),'rotationDeg',NaN);
end

function L = record(L,type,payload)
last = max([0 str2double(extractAfter([L.events.eventId],"ev-"))]);
if last >= 999999
    error('rap:CellInput','Event ID space exhausted.');
end
e = struct('eventId',string(sprintf('ev-%06d',last+1)),'timeS',L.timeS,'type',type,'payload',payload);
L = rap.applyEvent(L,e);
end

function [c,step] = handover(c,first,why)
first.final = true;
first.reason = "motion: "+why;
c.ledger = record(c.ledger,"SafetyGateRejection",first);
c.status = "handedToHuman";
step = blank("Handover");
step.reason = why;
step.palletId = first.palletId;
end

function step = blank(kind)
step = struct('kind',kind,'boxId',string(missing),'fromMm',zeros(1,0), ...
    'toMm',zeros(1,0),'rotationDeg',NaN,'plan',zeros(1,0),'reason',"",'palletId',string(missing));
end
