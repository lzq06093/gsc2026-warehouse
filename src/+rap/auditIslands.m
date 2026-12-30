function issues = auditIslands(map,inbound,recalls,labels,W)
%AUDITISLANDS Replay physical ownership, independent of the island scheduler.
% Use the configured input map with the run's enabled slot count.
issues = strings(0,1);
try
    admissions = [];
    if isfield(W,'admitLog')
        admissions = W.admitLog;
    end
    trail = [];
    promotions = [];
    if isfield(W,'priorityTrace')
        trail = W.priorityTrace;
        promotions = W.promotions;
    end
    cart = [];
    if isfield(map,'express')
        need(isfield(W,'cartTrace'),'missing cart trace');
        cart = rap.auditCart(map,inbound,W.log,W.deckLog,W.cartTrace,labels,W.problems);
    end
    if isfield(map,'outages')
        rap.auditFaults(map,inbound,recalls,labels,W.log,W.jobs,W.deckLog,W.faultLog,admissions);
        return
    end
    history = [];
    if isfield(map,'changes')
        history = W.changeTrace;
        history.actions = W.changeLog;
    end
    replay(map,inbound,recalls,labels,W.log,W.jobs,W.deckLog,W.armCalls,W.problems,admissions,trail,promotions,cart,history);
catch ex
    issues(end+1,1) = string(ex.message);
    if ~strcmp(ex.identifier,'rap:FlowAudit') && ~isempty(ex.stack)
        issues(end+1,1) = string(ex.identifier)+" at "+string(ex.stack(1).name)+" line "+ex.stack(1).line;
    end
end
end

function replay(map,inbound,recalls,labels,log,jobs,changes,calls,problems,admissions,trail,promotions,cart,history)
carrier = isstruct(cart);
onCart = strings(1,0);
t = map.time;
orders = [inbound.order];
keys = [orders.orderId];
groups = arrayfun(@(o) reshape(o.boxes,1,[]),orders,'UniformOutput',false);
boxes = [groups{:}];
ids = [boxes.boxId];
n = numel(ids);
arrivals = [inbound.arrivalS];
[~,owner] = ismember([boxes.orderId],keys);
[~,names] = sort(keys);
rank = zeros(numel(keys),1);
rank(names) = 1:numel(keys);
[~,priority] = sortrows([[inbound.dueS].' rank]);
types = ["TaskCompletion" "RobotFailure" "RobotRecovery" "LowBattery" "BoxArrival" "RecallRequest" "OrderChange" "OrderArrival"];
changing = isstruct(history);
script = [];
changeNo = 0;
receipts = 0;
keep = false(1,n);
keepAt = Inf(1,n);
removed = false(1,n);
cancelled = false(size(keys));
external = false(1,n);
classes = strings(size(keys));
if changing
    [~,sequence] = sort([map.changes.timeS]);
    script = map.changes(sequence);
    if ~isfield(inbound,'class') || ~map.serviceChanges
        [inbound.class] = deal("normal");
    end
    classes = [inbound.class];
end
[found,prio] = ismember([log.type],types);
serial = str2double(extractAfter([log.eventId],"ev-"));
need(~isempty(log) && all(found) && numel(unique(serial))==numel(log) && ...
    all(serial>0 & serial<=999999) && isequal(compose("ev-%06d",serial),[log.eventId]) && ...
    issortedrows([[log.timeS].' prio.' serial.']),'event order');
need(all(diff([changes.timeS])>=0) && all(diff([calls.timeS])>=0),'history order');
known = false(size(keys));
where = strings(1,n);
bad = strings(1,n);
asked = false(1,n);
requestAt = Inf(1,n);
recalled = false(1,n);
handed = false(1,n);
carrying = zeros(1,size(map.robots,1));
available = zeros(size(carrying));
picked = false(size(jobs));
dropped = false(size(jobs));
pids = strings(1,0);
belongs = zeros(1,0);
mode = strings(1,0);
layout = {};
built = zeros(1,0);
convey = zeros(1,0);
loadAt = zeros(1,0);
window = t.truckS-t.openS;
depart = NaN;
loadCount = 0;
swap = NaN(1,map.armCount);
intervals = cell(1,map.armCount);
attempt = zeros(1,n);
label = strings(1,n);
for item = labels
    label(ids==item.boxId) = item.problem;
end
lastScan = zeros(1,n);
reason = strings(1,n);
problem = false(1,n);
problemCursor = 1;
stock = repmat({zeros(0,6)},1,map.armCount);
mass = zeros(1,map.armCount);
number = ones(1,map.armCount);
extraTime = zeros(1,n);
aligned = zeros(1,0);
rework = false(1,0);
aboard = false(size(keys));
exclusive = 0;
activeCall = 0;
station = 0;
table = 0;
rankAsked = zeros(1,n);
fetch = find([log.kind]=="Fetch");
intakeReads = false(size(log));
if carrier
    intakeReads = [log.kind]=="Scan" & [log.robotId]=="U"+string(map.bigDoor);
end
diverted = false(1,n);
scans = find([log.kind]=="Scan" & ~intakeReads);
started = false(size(log));
used = false(size(calls));
back = zeros(1,n);
returnedBy = zeros(1,n);
requestNo = 0;
cursor = 1;
clock = 0;
queues = map.queueNames;
lines = repmat({zeros(1,0)},size(queues));
doorLine = repmat({zeros(1,0)},size(map.belts));
handlers = ["U"+string(1:numel(map.belts)) "K"+string(1:numel(map.rackIn))];
lastService = zeros(size(handlers));
arrivedAt = Inf(1,n);
slotNames = [map.slots.slotId];
stored = zeros(size(slotNames));
heavy = false(1,n);
zone = size(admissions,2)==4;
ordered = isstruct(trail);
need(~isfield(map,'priority') || ~map.priority || ordered,'missing priority history');
tick = 0;
up = 1;
levels = [];
rackJobs = [];
if ordered
    need(isfield(inbound,'class') && isequal(trail.classes,[inbound.class]),'input classes');
    [valid,levels] = ismember([inbound.class],["urgent" "timed" "official" "normal"]);
    need(all(valid) && (changing || any(levels<4)),'service classification');
    [~,priority] = sortrows([levels(:) [inbound.dueS].' rank]);
    need(~zone || isequal(admissions,trail.admissions),'admission histories differ');
    admissions = trail.admissions;
    rackJobs = find(ismember([log.kind],["Retrieve" "Shelve"]));
end
need(~isfield(map,'heavyZone') || ~map.heavyZone || zone,'missing admission log');
overs = false(1,n);
special = false(size(keys));
nextLane = 1;
registered = zeros(1,0);
if zone
    need(all(diff(admissions(:,1))>=0) && all(diff(admissions(:,4))>=0),'admission clock');
    for u = 1:n
        [~,~,overs(u)] = screen(boxes(u),true);
        if overs(u)
            special(owner(u)) = true;
        end
    end
end
lineup = zeros(1,0);
onLane = zeros(1,map.armCount);
planMembers = {};
lastPlan = -Inf(1,n);
current = false(1,n);
postAdmission = false(1,map.armCount);
for eventIndex = 1:numel(log)
    event = log(eventIndex);
    clock = event.timeS;
    lastPlan(current) = clock;
    need(clock>=0 && clock==fix(clock) && clock<=t.limitS,'clock');
    observe(event);
    if eventIndex<numel(log) && log(eventIndex+1).timeS==clock
        continue
    end
    % Decision-only changes follow completions at this timestamp.
    while cursor<=numel(changes) && changes(cursor).timeS==clock
        change = changes(cursor);
        cursor = cursor+1;
        interpret(change);
    end
    % A fetch starts at dispatch, not when the pallet reaches the stand.
    for ix = fetch([log(fetch).timeS]==clock+t.conveyS)
        e = log(ix);
        d = find(pids==e.palletId,1);
        need(exclusive==0 && mode(d)=="out" && isnan(loadAt(d)) && ...
            any(where==e.palletId & asked),'fetch eligibility');
        exclusive = armNumber(e);
        need(~zone || exclusive==map.armCount || ~any(overs & where==e.palletId),'UR20 fetched heavy deck');
        table = d;
        mode(d) = "fetch";
        rework(d) = true;
        started(ix) = true;
    end
    for ix = scans([log(scans).timeS]==clock+t.scanS)
        e = log(ix);
        b = find(ids==e.boxId,1);
        arm = armNumber(e);
        need(any(where(b)==map.feedNames(arm,:)) && ...
            ~any(string({jobs.boxId})==ids(b) & [jobs.assignedS]<=clock & [jobs.pickedS]>clock),'scan source');
        if e.palletId==""
            need(asked(b),'unplanned scan');
        elseif ~lastScan(b)
            d = find(pids==e.palletId,1);
            need(mode(d)=="stack" && layout{d}(built(d)+1).boxId==ids(b) && ~asked(b),'scan plan');
        end
        started(ix) = true;
    end
    for callIndex = find([calls.timeS]==clock)
        validateCall(callIndex);
    end
    need(~exclusive || mode(table)=="fetch" || activeCall>0,'unattended stand');
    refreshLanes();
    if changing
        % Once the last requested or rejected deck is retired, the order
        % is terminal even when the last removal was an external recall.
        unnecessary = keep | asked | where=="HOLD" | problem | ismember(reason,["unreadable" "mismatch"]);
        live = ~ismember(mode,["retired" "manual"]);
        for groupIndex = find(known & ~cancelled)
            if ~any(live & belongs==groupIndex) && all(unnecessary(owner==groupIndex))
                cancelled(groupIndex) = true;
            end
        end
    end
end
if ordered
    need(up==numel(promotions)+1 && tick==size(trail.history,1) && tick==size(trail.feed,1) && ...
            tick==numel(trail.active) && tick==numel(trail.transfers),'unused priority evidence');
end
need(nextLane==size(admissions,1)+1,'unused admission');
need(all(cellfun(@isempty,lines)) && all(cellfun(@isempty,doorLine)),'unemptied belt');
retained = keep & ~asked & bad=="";
if changing
    need(changeNo==numel(script) && receipts==numel(history.actions),'incomplete change history');
    need(isequal(sort(stored(stored>0)),reshape(find(retained),1,[])) || ...
        (~any(stored) && ~any(retained)),'retained stock count');
    shipped = false(size(keys));
    shipped(belongs(mode=="sent")) = true;
    need(isequal(history.states=="Shipped",shipped) && isequal(history.states=="Cancelled",~shipped), ...
        'order still waiting or false departure');
    need(isequal(history.dueS,[inbound.dueS]) && isequal(history.classes,classes),'final order metadata');
    need(all(~cancelled | ~shipped),'cancelled order shipped');
else
    need(~any(stored),'unemptied slots');
end
need(requestNo==numel(recalls) && all(known) && all(where~=""),'unseen input');
need(cursor==numel(changes)+1 && all(ismember([calls.timeS],[log.timeS])),'unused evidence');
need(all(picked) && all(dropped) && ~any(carrying),'incomplete jobs');
need(all(isnan(convey)) && all(isnan(loadAt)) && isnan(depart) && all(isnan(swap)) && isnan(window), ...
    'outstanding shipment work');
need(all(ismember(mode,["sent" "manual" "retired"])),'unfinished order');
need(all(~asked | recalled | handed),'unfinished request');
need(all(retained | where=="RET" | problem | where=="HOLD" | ismember(where,pids(mode=="sent"))),'lost inventory');
need(all(returnedBy(back>0)>0),'return without extraction');
need(isequal((where=="RET" | problem) & asked,recalled) && ...
    all(where~="RET" | asked | diverted),'unrequested return');
need(all(where(bad~="")=="HOLD"),'missing rejection');
need(all(used) && ~exclusive && ~any(lastScan) && problemCursor==numel(problems)+1,'unfinished arm');
for arm = 1:map.armCount
    spans = sortrows(intervals{arm});
    if ~isempty(spans)
        need(all(spans(2:end,1)>=spans(1:end-1,2)),'arm overlap');
    end
end

    function refreshLanes()
        % Reconstruct the queue independently from admissions, splits and
        % departures. Preserve the last instant each live plan contained a box.
        if ~isempty(lineup)
            lineup = lineup(mode(lineup)=="stack");
        end
        if ordered
            checkPromotions();
        end
        % Completions and cancellations free lanes before admission. A full
        % deck noticed by an idle arm still holds its lane for the first pass.
        % All such arms finish that pass before any of their lanes can refill.
        for pass = 1:2
            for lane = find(onLane>0)
                if mode(onLane(lane))~="stack" && (pass==2 || ~postAdmission(lane))
                    onLane(lane) = 0;
                end
            end
            for lane = find(onLane==0)
                if isempty(lineup)
                    break
                end
                at = 1;
                if zone || ordered
                    flags = special(belongs(lineup));
                    if lane~=map.armCount && all(flags)
                        continue
                    end
                    need(nextLane<=size(admissions,1),'missing lane assignment');
                    receipt = admissions(nextLane,:);
                    need(receipt(1)==clock && receipt(2)==lane && receipt(4)<cursor,'lane admission order');
                    at = find(~flags,1);
                    if ordered && lane==map.armCount
                        at = 1;
                    elseif lane==map.armCount && any(flags)
                        at = find(flags,1);
                    end
                    candidate = lineup(at);
                    need(registered(candidate)<=receipt(4),'premature lane assignment');
                    need(receipt(3)>=1 && receipt(3)<=numel(pids) && receipt(3)==fix(receipt(3)),'admission identity');
                    need(lane==map.armCount || ~special(belongs(receipt(3))),'heavy order on UR20 lane');
                    if ordered
                        need(candidate==receipt(3),'priority admission');
                    else
                        need(lane~=map.armCount || ~any(flags) || special(belongs(receipt(3))),'heavy priority');
                    end
                    need(candidate==receipt(3),'lane FIFO');
                    nextLane = nextLane+1;
                end
                onLane(lane) = lineup(at);
                lineup(at) = [];
            end
        end
        if ordered
            checkPriorityState();
        end
        postAdmission(:) = false;
        current = false(1,n);
        for pallet = onLane(onLane>0)
            current(planMembers{pallet}) = true;
        end
        lastPlan(current) = clock;
    end

    function checkPromotions()
        % Count unfinished boxes on lanes still resident at this decision.
        unbuilt = 0;
        for deck = onLane(onLane>0)
            if mode(deck)=="stack"
                unbuilt = unbuilt+numel(planMembers{deck})-built(deck);
            end
        end
        orderQueue();
        for group = names
            if levels(group)~=2 || ~any(belongs(lineup)==group)
                continue
            end
            through = find(belongs(lineup)==group,1,'last');
            pending = unbuilt;
            for deck = lineup(1:through)
                pending = pending+numel(layout{deck});
            end
            seconds = ceil((t.scanS+t.placeS)*pending/map.armCount);
            estimate = clock+seconds+ceil(through/map.armCount)*t.swapS+t.conveyS;
            latest = inbound(group).dueS-mod(inbound(group).dueS,t.truckS)-t.openS;
            if estimate>latest
                need(up<=numel(promotions),'missing promotion');
                change = promotions(up);
                need(change.orderId==keys(group) && change.timeS==clock && ...
                    change.estimatedS==estimate && change.latestS==latest,'promotion calculation');
                up = up+1;
                levels(group) = 1;
                orderQueue();
            end
        end
        need(up>numel(promotions) || promotions(up).timeS>clock,'unearned promotion');
    end

    function orderQueue()
        [~,priority] = sortrows([levels(:) [inbound.dueS].' rank]);
        sorted = zeros(1,0);
        for group = priority.'
            sorted = [sorted lineup(belongs(lineup)==group)];
        end
        lineup = sorted;
    end

    function checkPriorityState()
        tick = tick+1;
        need(tick<=size(trail.history,1) && trail.history(tick,1)==clock,'priority clock');
        snapshot = trail.history(tick,2:end);
        count = numel(keys);
        need(isequal(snapshot(1:count),levels),'level reversal');
        if changing
            need(isequal(trail.classHistory(tick,:),classes),'service class at decision');
        end
        need(isequal(snapshot(count+(1:map.armCount)),onLane),'interrupted deck');
        expected = [lineup zeros(1,5)];
        need(isequal(snapshot(end-4:end),expected(1:5)),'priority queue');
        % Read the observed admission rows in sequence, including split decks.
        admitted = admissions(1:nextLane-1,3).';
        present = admitted(ismember(admitted,onLane));
        urgent = levels(belongs(present))==1;
        need(isequal(reshape(trail.active{tick},1,[]),reshape([present(urgent) present(~urgent)],1,[])),'active priority');
        offers = trail.transfers{tick};
        if ~isempty(offers)
            supply = offers(:,2)>0;
            tier = 4*ones(size(supply));
            tier(supply) = 3;
            tier(offers(:,2)<0) = 2;
            tier(supply & reshape(levels(owner(offers(:,1)))==1,[],1)) = 1;
            need(issorted(tier),'supply priority');
            % A committed task can later be diverted for recall. Check the
            % initial ordering by box, independent of its final destination.
            issued = find([jobs.assignedS]==clock);
            [seen,ordinal] = ismember(string({jobs(issued).boxId}),ids(offers(:,1)));
            need(all(seen) && issorted(ordinal),'robot assignment priority');
        else
            need(~any([jobs.assignedS]==clock),'missing offers');
        end
        % Verify the active ordering and all rack dispatches at their start,
        % before a later recall or label failure can change the queues.
        served = rackJobs([log(rackJobs).timeS]==clock+t.rackS);
        if isempty(served)
            return
        end
        feed = trail.feed(tick,:);
        for step = served
            op = log(step);
            island = str2double(extractAfter(op.robotId,1));
            if numel(lines{numel(map.belts)+numel(map.rackIn)+island})>=map.beltCount
                continue
            end
            rackLine = lines{numel(map.belts)+island};
            candidates = stored([map.slots.block]==island & stored>0);
            if ~isempty(rackLine)
                candidates(end+1) = rackLine(1);
            end
            rush = candidates(levels(owner(candidates))==1);
            for box = rush
                possible = asked(box);
                for lane = find(onLane>0)
                    deck = onLane(lane);
                    part = planMembers{deck};
                    tail = part(built(deck)+1:min(end,built(deck)+map.feedCount));
                    idx = find(tail==box,1);
                    if ~isempty(idx)
                        spots = feed(map.feeds(lane,:));
                        % Only legally committed earlier or physical loads
                        % can block a reservation for this head window.
                        others = spots(spots>0 & ~ismember(spots,tail(1:idx)));
                        possible = possible || any(spots==box) || numel(others)+idx<=map.feedCount;
                        for held = others
                            if ~any(held==tail)
                                need(any(where(held)==map.feedNames(lane,:)) || any(where(held)==map.rackOut) || ...
                                    startsWith(where(held),"R") || any(string({jobs.boxId})==ids(held) & ...
                                    [jobs.assignedS]<=clock & [jobs.droppedS]>clock) || ...
                                    any(string({log(rackJobs).boxId})==ids(held) & [log(rackJobs).timeS]>clock & ...
                                    [log(rackJobs).timeS]<=clock+t.rackS),'spurious feed hold');
                            end
                        end
                    end
                end
                if possible
                    selected = op.kind=="Retrieve" || (changing && op.kind=="Shelve" && ...
                        op.outcome=="redirected" && where(ids==op.boxId)==map.rackIn(island));
                    need(selected && levels(owner(ids==op.boxId))==1,'urgent rack precedence');
                end
            end
        end
    end

    function expected = revise(e)
        changeNo = changeNo+1;
        need(changing && changeNo<=numel(script),'unexpected order change');
        row = script(changeNo);
        m = find(keys==e.orderId,1);
        need(row.orderId==e.orderId && row.timeS==clock && ~isempty(m),'change sequence');
        linesNeeded = 1;
        if row.kind=="drop"
            linesNeeded = numel(row.value);
        elseif row.kind=="cancel"
            linesNeeded = nnz(owner==m);
        end
        chosenRows = history.actions(receipts+(1:linesNeeded));
        receipts = receipts+linesNeeded;
        env = struct('clock',clock,'keys',keys,'cancelled',cancelled,'boarding',aboard, ...
            'ids',ids,'owner',owner,'where',where,'mode',mode,'belongs',belongs,'asked',asked, ...
            'keep',keep,'reason',reason,'pids',pids,'map',map,'slotNames',slotNames,'log',log, ...
            'jobs',jobs,'carrying',carrying);
        [receiptsAt,expected] = rap.auditChange(row,chosenRows,env);
        if expected=="applied"
            if row.kind=="due"
                inbound(m).dueS = double(row.value);
                if classes(m)=="timed"
                    levels(m) = 2;
                end
            else
                if row.value~="timed" || classes(m)~="timed"
                    levels(m) = find(["urgent" "timed" "official" "normal"]==row.value);
                end
                classes(m) = row.value;
            end
            orderQueue();
        end
        for action = receiptsAt
            if action.outcome=="kept"
                keep(ids==action.value) = true;
                keepAt(ids==action.value) = clock;
            elseif action.outcome=="returned"
                b = find(ids==action.value,1);
                removed(b) = true;
                asked(b) = true;
                requestAt(b) = clock;
                rankAsked(b) = nnz(asked);
                p = find(pids==where(b),1);
                if ~isempty(p)
                    loadAt(p) = NaN;
                end
            end
        end
        if any(row.kind==["drop" "cancel"])
            unused = keep | asked | where=="HOLD" | ismember(reason,["unreadable" "mismatch"]);
            cancelled(m) = all(unused(owner==m)) && ~any(belongs==m & ismember(mode,["loaded" "sent"]));
        end
    end

    function enqueue(address,idx)
        q = find(queues==address,1);
        need(~isempty(q) && numel(lines{q})<map.beltCount,'belt capacity');
        lines{q}(end+1) = idx;
    end

    function pop(address,idx)
        q = find(queues==address,1);
        need(~isempty(q) && ~isempty(lines{q}) && lines{q}(1)==idx,'belt FIFO');
        lines{q}(1) = [];
    end

    function [target,outcome] = handle(e,idx)
        need(~isempty(idx) && e.palletId=="" && e.orderId=="",'handler identity');
        actor = find(handlers==e.robotId,1);
        need(~isempty(actor) && (e.kind=="Unload")==startsWith(e.robotId,"U"),'handler identity');
        if overs(idx)
            if e.kind=="Unload"
                need(actor==numel(map.belts),'UR20 unloaded heavy box');
            else
                need(actor-numel(map.belts)==map.strongIsland,'heavy island');
            end
        end
        duration = t.rackS;
        if e.kind=="Unload"
            duration = t.handleS;
            if carrier
                duration = duration+t.scanS;
            end
        end
        startS = clock-duration;
        need(startS>=lastService(actor) && arrivedAt(idx)<=startS,'handler interval');
        lastService(actor) = clock;
        outcome = "done";
        from = where(idx);
        if e.kind=="Unload"
            need(from==map.names(actor),'door ownership');
            front = doorLine{actor};
            if carrier && actor==map.bigDoor
                need(any(front==idx),'cart door identity');
                doorLine{actor}(front==idx) = [];
            else
                need(~isempty(front) && front(1)==idx,'door order');
                doorLine{actor}(1) = [];
            end
            target = map.belts(actor);
            enqueue(target,idx);
        else
            k = actor-numel(map.belts);
            need(~heavy(idx) || k==map.strongIsland,'heavy island');
            if from==map.rackIn(k)
                pop(from,idx);
                if e.kind=="Retrieve"
                    outcome = "passed";
                end
            else
                s = find(slotNames==from,1);
                need(e.kind=="Retrieve" && ~isempty(s) && map.slots(s).block==k && ...
                    stored(s)==idx,'rack ownership');
                stored(s) = 0;
            end
            if e.kind=="Retrieve"
                need(asked(idx) || lastPlan(idx)>=startS,'retrieval authorization');
                target = map.rackOut(k);
                enqueue(target,idx);
            else
                if e.outcome=="redirected"
                    need(changing && keepAt(idx)>startS && keepAt(idx)<clock && ...
                        from==map.rackIn(k) && lastPlan(idx)>=startS,'invalid storage redirection');
                    outcome = "redirected";
                end
                target = e.place;
                s = find(slotNames==target,1);
                need(~isempty(s) && s<=map.slotCount && map.slots(s).block==k && ...
                    stored(s)==0,'slot identity or occupancy');
                stored(s) = idx;
            end
        end
        arrivedAt(idx) = clock;
        where(idx) = target;
    end

    function j = armNumber(e)
        j = find(e.robotId=="A"+string(1:map.armCount),1);
        need(~isempty(j),'station ID');
    end

    function observe(e)
        i = find(ids==e.boxId,1);
        p = find(pids==e.palletId,1);
        expected = "done";
        place = "";
        if e.type~="TaskCompletion"
            need(e.kind=="" && e.palletId=="",'input fields');
        end
        switch e.type
            case "OrderArrival"
                m = find(keys==e.orderId,1);
                need(~isempty(m) && ~known(m) && inbound(m).knownS==clock,'order arrival');
                known(m) = true;
            case "BoxArrival"
                need(~isempty(i) && where(i)=="" && arrivals(i)==clock && e.orderId==keys(owner(i)),'arrival');
                place = "IN-1";
                if nnz(where=="IN-1")>nnz(where=="IN-2")
                    place = "IN-2";
                end
                [bad(i),heavy(i)] = screen(boxes(i),zone);
                if carrier && cart.divert(i)
                    place = map.names(map.bigDoor);
                end
                if overs(i)
                    place = map.names(numel(map.belts));
                    need(e.place==place,'heavy door');
                end
                arrivedAt(i) = clock;
                expected = "accepted";
                if bad(i)~=""
                    expected = bad(i);
                    handed(i) = asked(i);
                    place = "HOLD";
                else
                    d = find(map.names==place,1);
                    doorLine{d}(end+1) = i;
                end
                where(i) = place;
            case "OrderChange"
                expected = revise(e);
            case "RecallRequest"
                requestNo = requestNo+1;
                need(requestNo<=numel(recalls) && recalls(requestNo).boxId==e.boxId && ...
                    recalls(requestNo).timeS==clock && ~isempty(i),'request input');
                place = where(i);
                if external(i)
                    expected = "duplicate";
                elseif removed(i)
                    expected = "accepted";
                else
                    asked(i) = true;
                    requestAt(i) = clock;
                    rankAsked(i) = nnz(asked);
                    recalled(i) = problem(i) && (~diverted(i) || where(i)=="RET");
                    j = find(pids==place,1);
                    if bad(i)~="" || place=="HOLD" || (~isempty(j) && ismember(mode(j),["loaded" "sent"]))
                        expected = "handedToHuman";
                        handed(i) = true;
                    else
                        expected = "accepted";
                        if ~isempty(j)
                            loadAt(j) = NaN;
                        end
                    end
                end
                external(i) = true;
            case "LowBattery"
                need(isfield(map,'battery'),'unexpected battery observation');
            case {"RobotFailure","RobotRecovery"}
                need(any(e.robotId=="R"+string(1:numel(carrying))),'stop ID');
            case "TaskCompletion"
                if ~isempty(i)
                    need(bad(i)=="",'rejected box handled');
                end
                if intakeReads(eventIndex)
                    need(where(i)==map.names(map.bigDoor) && e.place==where(i),'intake scan custody');
                    if any(e.outcome==["unreadable" "mismatch"])
                        need(problemCursor<=numel(problems) && problems(problemCursor).boxId==ids(i) && ...
                            cart.scrap(i) && ~asked(i) && ~keep(i),'express problem sequence');
                        problemCursor = problemCursor+1;
                        problem(i) = true;
                        diverted(i) = true;
                        reason(i) = e.outcome;
                    elseif keep(i) && ~asked(i)
                        need(e.outcome=="kept",'express withdrawal timing');
                    else
                        need(e.outcome~="kept",'express withdrawal timing');
                    end
                    return
                end
                if any(e.kind==["Scan" "Sort" "Place" "Return" "Fetch" "Recall" "NewPallet"])
                    station = armNumber(e);
                    if ~isempty(i)
                        need(~overs(i) || station==map.armCount,'UR20 handled heavy box');
                    end
                end
                switch e.kind
                    case {"ChargeReady","ReserveCheck"}
                        need(isfield(map,'battery'),'unexpected battery check');
                    case "CartStay"
                        need(carrier && keep(i) && where(i)==map.names(map.bigDoor),'retained cart lift');
                        place = where(i);
                    case "Collect"
                        need(~keep(i),'collected kept box');
                        need(carrier && where(i)==map.names(map.bigDoor),'cart intake identity');
                        need(cursor<=numel(changes),'missing cart deck');
                        row = changes(cursor);
                        cursor = cursor+1;
                        need(row.why=="collect" && row.palletId==e.palletId && row.timeS==clock,'cart revision');
                        if isempty(p)
                            register(row,false);
                            p = numel(pids);
                            mode(p) = "carrier";
                            rework(p) = false;
                            convey(p) = NaN;
                            onCart(end+1) = pids(p);
                        else
                            need(mode(p)=="carrier" && isequal(row.boxes(1:end-1),layout{p}),'cart stacked prefix');
                            layout{p} = row.boxes;
                            built(p) = row.stacked;
                            verifyDeck(layout{p},boxes,ids,keys(belongs(p)));
                        end
                        need(ids(i)==layout{p}(end).boxId,'cart pickup');
                        doorLine{map.bigDoor}(doorLine{map.bigDoor}==i) = [];
                        where(i) = e.palletId;
                        place = e.palletId;
                    case {"CartGo","CartSwap"}
                        need(carrier && ~isempty(p) && mode(p)=="carrier",'cart deck');
                        place = "E-OUT";
                        if e.kind=="CartSwap"
                            mode(p) = "sealed";
                            convey(p) = clock+t.conveyS;
                        end
                    case "CartBack"
                        need(carrier,'unexpected vehicle');
                        place = "E-DOCK";
                    case "CartRetry"
                        need(carrier,'unexpected retry');
                    case {"Unload","Shelve","Retrieve"}
                        need(e.kind~="Retrieve" || ~keep(i) || external(i),'moved retained stock');
                        [place,expected] = handle(e,i);
                    case "ServiceWait"
                        need(isfield(map,'jitter') && isscalar(i) && startsWith(e.robotId,"R"),'unexpected delay');
                        place = where(i);
                    case {"Pick","Drop"}
                        [place,expected] = transfer(e,i);
                    case "Scan"
                        need(started(eventIndex) && any(where(i)==map.feedNames(station,:)),'scan location');
                        if lastScan(i)
                            checkScan(i,"again",t.scanS);
                            need(log(lastScan(i)).palletId==e.palletId,'retry plan');
                        end
                        occupy(clock-t.scanS,clock);
                        lastScan(i) = eventIndex;
                        attempt(i) = attempt(i)+1;
                        place = where(i);
                        if removed(i)
                            expected = "dropped";
                        elseif asked(i)
                            expected = "recall";
                        elseif label(i)==""
                            expected = "stack";
                        elseif attempt(i)<t.scanTries
                            expected = "again";
                        else
                            expected = label(i);
                        end
                        reason(i) = expected;
                    case "Sort"
                        need(e.palletId=="" && any(reason(i)==["recall" "unreadable" "mismatch" "dropped"]), ...
                            'unexpected sort');
                        place = deposit(i,reason(i));
                        duration = t.placeS+extraTime(i);
                        checkScan(i,reason(i),duration);
                        lastScan(i) = 0;
                        occupy(clock-duration,clock);
                    case "Place"
                        checkScan(i,"stack",t.placeS);
                        need(label(i)=="" && requestAt(i)>=clock-t.placeS && ...
                            log(lastScan(i)).palletId==pids(p),'unsafe placement');
                        lastScan(i) = 0;
                        need(~aligned(p) || aligned(p)==station,'two stations on one deck');
                        aligned(p) = station;
                        need(onLane(station)==p && mode(p)=="stack" && startsWith(where(i),"F"),'place source');
                        built(p) = built(p)+1;
                        need(layout{p}(built(p)).boxId==ids(i) && bad(i)=="",'placement sequence');
                        place = pids(p);
                        where(i) = place;
                        occupy(clock-t.placeS,clock);
                        if built(p)==numel(layout{p})
                            expected = finishDeck(p);
                        end
                    case "Return"
                        need(where(i)==pids(p) && asked(i) && ~recalled(i) && ~handed(i) && ...
                            ismember(mode(p),["stack" "table"]),'arm return ownership');
                        need(exclusive==station && table==p,'return station');
                        why = "recall";
                        if removed(i)
                            why = "dropped";
                        end
                        place = deposit(i,why);
                        back(i) = clock;
                    case "Recall"
                        expected = rebuild(p);
                    case "Fetch"
                        need(started(eventIndex) && mode(p)=="fetch" && exclusive==station && table==p, ...
                            'fetch ownership');
                        place = "CELL"+string(station);
                        occupy(clock-t.conveyS,clock);
                        mode(p) = "table";
                    case "NewPallet"
                        need(clock==swap(station),'swap time');
                        occupy(clock-t.swapS,clock);
                        swap(station) = NaN;
                    case "Convey"
                        need(mode(p)=="sealed" && convey(p)==clock,'convey time');
                        convey(p) = NaN;
                        if any(onCart==pids(p))
                            need(e.robotId==map.express.id,'cart handoff');
                            onCart(onCart==pids(p)) = [];
                        else
                            need(e.robotId=="",'unexpected conveyor actor');
                        end
                        mode(p) = "out";
                        place = "OUT";
                        m = belongs(p);
                        if carrier && e.robotId==map.express.id
                            need(all(label(where==pids(p))==""),'bad label collected');
                        end
                        if rework(p) && clock<depart && ~any(asked & where==pids(p)) && ...
                                (~carrier || ~cart.chosen(m) || cart.release(m)<clock) && ...
                                (aboard(m) || nnz(belongs==m & ~ismember(mode,["retired" "manual" "sent"]))==1) && ...
                                loadCount+nnz(isfinite(loadAt))<floor(t.openS/t.loadS)
                            due = max([clock loadAt(isfinite(loadAt))])+t.loadS;
                            if due<depart
                                loadAt(p) = due;
                                aboard(m) = true;
                            end
                        end
                    case "TruckReady"
                        openTruck();
                    case "Load"
                        if ordered
                            need(~isempty(p) && loadAt(p)==clock,'priority truck order');
                        end
                        group = find(where==pids(p));
                        need(~any(removed(group) | keep(group)),'dropped box loaded');
                        need(~isempty(group) && ~any(asked(group)),'recalled box loaded');
                        need(mode(p)=="out" && loadAt(p)==clock && loadCount<floor(t.openS/t.loadS) && ...
                            clock<=depart,'loading window or location');
                        need(all(label(group)==""),'label problem loaded');
                        verifyDeck(layout{p},boxes,ids,keys(belongs(p)));
                        need(isequal(sort(ids(group)),sort([layout{p}.boxId])),'load membership');
                        loadAt(p) = NaN;
                        mode(p) = "loaded";
                        loadCount = loadCount+1;
                        place = "TRUCK";
                    case "Depart"
                        need(depart==clock && all(isnan(loadAt)) && nnz(mode=="loaded")==loadCount, ...
                            'departure without load');
                        mode(mode=="loaded") = "sent";
                        depart = NaN;
                        aboard(:) = false;
                        if any(~known & ~cancelled) || any(~ismember(mode,["sent" "manual" "retired"])) || ...
                                any(asked & ~recalled & ~handed) || any(~asked & ~keep & (where=="" | ...
                                (bad=="" & ~problem & ~ismember(where,["HOLD" "RET" pids(mode=="sent")]))))
                            window = clock+t.truckS-t.openS;
                        end
                    otherwise
                        error('rap:FlowAudit','Unknown completion.');
                end
        end
        if ~isempty(i) && removed(i) && (any(e.kind==["Return" "Sort"]) || (e.kind=="Drop" && place=="RET"))
            expected = "dropped";
        end
        need(e.outcome==expected && e.place==place,'place or outcome');
    end

    function checkScan(i,outcome,duration)
        need(lastScan(i)>0,'missing scan');
        s = log(lastScan(i));
        need(armNumber(s)==station && s.timeS+duration==clock && s.outcome==outcome,'scan chain');
    end

    function pid = deposit(i,why)
        need(problemCursor<=numel(problems) && ~problem(i),'missing or duplicate problem');
        q = problems(problemCursor);
        problemCursor = problemCursor+1;
        b = boxes(i);
        dims = [b.lengthMm b.widthMm b.heightMm];
        list = rap.openSpots(stock{station},dims,b.allowedRotationsDeg,mass(station),b.weightKg);
        if isempty(list)
            number(station) = number(station)+1;
            extraTime(i) = t.swapS;
            stock{station} = zeros(0,6);
            mass(station) = 0;
            list = rap.openSpots(stock{station},dims,b.allowedRotationsDeg,0,b.weightKg);
        end
        pid = string(sprintf('Q%d-P%02d',station,number(station)));
        need(q.boxId==ids(i) && q.reason==why && q.timeS==clock && q.palletId==pid && ...
            isequal(q.xyzMm,list(1,1:3)) && q.rotationDeg==list(1,7),'problem pose or reason');
        stock{station}(end+1,:) = list(1,1:6);
        mass(station) = mass(station)+b.weightKg;
        problem(i) = true;
        recalled(i) = asked(i);
        where(i) = pid;
    end

    function [dest,outcome] = transfer(e,i)
        r = find(e.robotId=="R"+string(1:numel(carrying)),1);
        outcome = "done";
        if e.kind=="Pick"
            j = find([jobs.robot]==r & [jobs.pickedS]==clock);
            need(isscalar(j) && ~picked(j) && carrying(r)==0,'duplicate pickup');
            job = jobs(j);
            need(job.boxId==ids(i) && where(i)==job.fromPlace && ...
                (any([map.belts map.rackOut]==where(i)) || any(map.feedList==where(i))) && ...
                job.assignedS>=available(r) && job.assignedS+t.pickS<=clock,'pickup source');
            need(isequal(job.fromCell,map.stops(map.names==where(i),:)),'pickup cell');
            if startsWith(where(i),"F")
                need(~lastScan(i) && (~asked(i) || ...
                    (job.assignedS<requestAt(i) && job.kind=="Return")),'late lane pickup');
            else
                pop(where(i),i);
                need(job.assignedS>=arrivedAt(i),'premature assignment');
            end
            dest = e.robotId;
            picked(j) = true;
            carrying(r) = j;
        else
            j = carrying(r);
            need(j>0 && ~dropped(j) && where(i)==e.robotId,'drop ownership');
            job = jobs(j);
            dest = job.toPlace;
            need(ids(i)==job.boxId && job.droppedS==clock && job.pickedS+t.dropS<=clock && ...
                isequal(job.toCell,map.stops(map.names==dest,:)),'drop cell or time');
            switch job.kind
                case "Return"
                    need((asked(i) || diverted(i)) && ~handed(i) && ~recalled(i) && dest=="RET",'unrequested return');
                    recalled(i) = asked(i);
                case "Store"
                    k = find(map.rackIn==dest,1);
                    need(~isempty(k) && any(job.fromPlace==map.belts),'rack destination');
                    need(~heavy(i) || k==map.strongIsland,'heavy island');
                    enqueue(dest,i);
                case "Supply"
                    need(~overs(i) || any(dest==map.feedNames(map.armCount,:)),'heavy supply lane');
                    need(any(dest==map.feedList) && ~any(where==dest),'duplicate feed occupancy');
                otherwise
                    error('rap:FlowAudit','Unknown job.');
            end
            carrying(r) = 0;
            dropped(j) = true;
            available(r) = clock;
        end
        arrivedAt(i) = clock;
        where(i) = dest;
    end
    function register(change,initial)
        pid = change.palletId;
        m = find(arrayfun(@(key) startsWith(pid,key+"-P"),keys),1);
        need(~isempty(m) && pid==keys(m)+compose("-P%02d",1+nnz(belongs==m)), ...
            'pallet order or reused ID');
        verifyDeck(change.boxes,boxes,ids,keys(m));
        p = numel(pids)+1;
        pids(p) = pid;
        belongs(p) = m;
        registered(p) = cursor-1;
        aligned(p) = 0;
        rework(p) = ~initial;
        built(p) = change.stacked;
        layout{p} = change.boxes;
        convey(p) = NaN;
        loadAt(p) = NaN;
        if initial
            present = where(owner==m);
            need(known(m) && all((present~="" & ~startsWith(present,"IN-")) | asked(owner==m) | keep(owner==m)) && ...
                built(p)==0 && ~isempty(change.boxes),'release');
            [~,idx] = ismember([change.boxes.boxId],ids);
            planMembers{p} = idx;
            if change.why=="plan"
                lineup(end+1) = p;
            end
            availableNow = ~asked(idx) | (change.why=="split" & requestAt(idx)==clock);
            need(all(bad(idx)=="" & availableNow & (~keep(idx) | change.why=="split")),'unavailable plan member');
            for q = 1:p-1
                need(isempty(intersect(string({change.boxes.boxId}),string({layout{q}.boxId}))),'shared plan member');
            end
            mode(p) = "stack";
        else
            need(built(p)==numel(change.boxes) && built(p)>0,'extra deck');
            mode(p) = "sealed";
            convey(p) = clock+t.conveyS;
        end
    end

    function interpret(change)
        if change.why=="plan"
            register(change,true);
            return
        end
        p = find(pids==change.palletId,1);
        need(~isempty(p) && mode(p)=="stack" && change.stacked==built(p),'deck status');
        poses = change.boxes;
        prior = layout{p};
        verifyDeck(poses,boxes,ids,keys(belongs(p)));
        need(isequal(poses(1:built(p)),prior(1:built(p))),'changed stacked prefix');
        switch change.why
            case "supply"
                need(isfield(map,'supply') && numel(poses)==numel(prior),'unexpected supply');
                [same,order] = ismember([poses.boxId],[prior.boxId]);
                need(all(same) && isequal(poses,prior(order)),'supply geometry');
                layout{p} = poses;
                [~,planMembers{p}] = ismember([poses.boxId],ids);
            case "removed"
                before = string({prior.boxId});
                after = string({poses.boxId});
                layout{p} = poses;
                [~,planMembers{p}] = ismember(after,ids);
                firstNew = numel(pids)+1;
                while cursor<=numel(changes) && changes(cursor).timeS==clock && changes(cursor).why=="split"
                    part = changes(cursor);
                    cursor = cursor+1;
                    need(startsWith(part.palletId,keys(belongs(p))+"-P"),'split ownership');
                    register(part,true);
                    after = [after string({part.boxes.boxId})];
                end
                lineup = [firstNew:numel(pids) lineup];
                lost = setdiff(before,after);
                need(numel(lost)==1 && numel(before)==numel(after)+1 && numel(unique(after))==numel(after) && ...
                    any(ids(asked | keep | reason=="unreadable" | reason=="mismatch")==lost),'invalid plan removal');
                if built(p)<numel(prior)
                    i = find(ids==prior(built(p)+1).boxId,1);
                    if lastScan(i) && reason(i)=="stack"
                        need(isequal(prior(built(p)+1),poses(built(p)+1)),'moving placement');
                    end
                end
            case "cancelled"
                need(isempty(prior) && isempty(poses) && built(p)==0,'cancelled stock');
                mode(p) = "retired";
            case "closed"
                need(isequal(poses,prior) && built(p)==numel(poses) && ~isempty(poses),'closure');
                station = aligned(p);
                need(station>0 && onLane(station)==p,'closing lane');
                postAdmission(station) = true;
                need(finishDeck(p)=="closed",'premature closure');
            otherwise
                error('rap:FlowAudit','Unexpected plan revision.');
        end
    end

    function result = finishDeck(p)
        if any(where==pids(p) & asked) && ~exclusive
            exclusive = station;
            table = p;
            rework(p) = true;
            mode(p) = "table";
            result = "done";
        else
            mode(p) = "sealed";
            result = "closed";
            need(isnan(swap(station)),'overlapping swap');
            swap(station) = clock+t.swapS;
            convey(p) = clock+t.conveyS;
        end
    end

    function validateCall(j)
        a = calls(j);
        p = find(pids==a.palletId,1);
        need(~isempty(p) && any(a.arm==1:map.armCount),'call station');
        if mode(p)=="stack"
            % A removal can complete the deck without a Place event.
            need(~exclusive && aligned(p)==a.arm && built(p)==numel(layout{p}),'incomplete deck');
            need(onLane(a.arm)==p,'retained lane');
            postAdmission(a.arm) = true;
            exclusive = a.arm;
            table = p;
            mode(p) = "table";
            rework(p) = true;
        end
        need(mode(p)=="table" && exclusive==a.arm && table==p,'call ownership');
        idx = find(where==a.palletId & asked);
        [~,order] = sort(rankAsked(idx));
        need(~isempty(idx) && isequal(a.wanted,ids(idx(order))),'arm input');
        need(~activeCall,'simultaneous recalls');
        if zone
            need(a.arm==map.armCount || ~any(overs & where==a.palletId),'UR20 extraction of heavy box');
            if a.arm==map.armCount
                poses = layout{p}(1:built(p));
                [found,index] = ismember([poses.boxId],ids);
                need(all(found),'opening heavy deck');
                source = boxes(index);
                for step = 1:numel(source)
                    source(step).positionMm = poses(step).xyzMm;
                    source(step).rotationDeg = poses(step).rotationDeg;
                end
                rap.auditTopDown(source,a.wanted,a.reply,a.moves,map);
            else
                need(isempty(a.moves),'unexpected top-down action');
            end
        end
        activeCall = j;
        need(a.reply.takesS>=0 && a.reply.takesS==fix(a.reply.takesS),'arm timing');
    end

    function result = rebuild(p)
        j = activeCall;
        activeCall = 0;
        need(j>0 && mode(p)=="table" && exclusive==station && table==p,'unmatched arm finish');
        used(j) = true;
        a = calls(j);
        need(a.arm==station && a.palletId==pids(p),'wrong arm call');
        reply = a.reply;
        out = strings(1,0);
        delay = 0;
        for taken = reply.back
            i = find(ids==taken.boxId,1);
            delay = delay+extraTime(i);
            need(~isempty(i) && any(a.wanted==ids(i)) && recalled(i) && returnedBy(i)==0 && ...
                back(i)==a.timeS+taken.afterS+delay && taken.afterS<=reply.takesS,'extraction');
            returnedBy(i) = j;
            out(end+1) = ids(i);
        end
        need(a.timeS+reply.takesS+delay==clock,'recall duration');
        occupy(a.timeS,clock);
        exclusive = 0;
        table = 0;
        prior = layout{p};
        old = [prior(1:built(p)).boxId];
        left = setdiff(old,out);
        if ~reply.ok
            need(isnan(swap(station)),'handoff during swap');
            mode(p) = "manual";
            members = where==pids(p);
            need(isequal(sort(ids(members)),sort(left)),'lost manual stock');
            where(members) = "HOLD";
            handed(members & asked) = true;
            swap(station) = clock+t.swapS;
            result = "handedToHuman";
            return
        end
        need(isequal(sort(out),sort(a.wanted)) && ~isempty(reply.decks),'missing extraction');
        expected = "after";
        moved = strings(1,0);
        for d = 1:numel(reply.decks)
            ch = changes(cursor);
            cursor = cursor+1;
            prefix = reply.decks{d};
            need(ch.timeS==clock && ch.stacked==numel(prefix) && ch.stacked==numel(ch.boxes) && ...
                isequal(ch.boxes(1:ch.stacked),prefix),'arm result');
            verifyDeck(ch.boxes,boxes,ids,keys(belongs(p)));
            if d==1
                need(ch.palletId==pids(p) && ch.why==expected,'rebuild order');
                layout{p} = ch.boxes;
                built(p) = ch.stacked;
            else
                need(ch.why=="extra" && startsWith(ch.palletId,keys(belongs(p))+"-P"),'extra source');
                register(ch,false);
            end
            for pose = prefix
                i = find(ids==pose.boxId,1);
                need(where(i)==pids(p),'rebuild ownership');
                where(i) = ch.palletId;
                moved(end+1) = ids(i);
            end
        end
        need(isequal(sort(moved),sort(reshape(left,1,[]))),'arm conservation');
        if isempty(layout{p})
            ch = changes(cursor);
            cursor = cursor+1;
            need(ch.timeS==clock && ch.palletId==pids(p) && ch.why=="cancelled" && ...
                ch.stacked==0 && isempty(ch.boxes),'retirement');
            mode(p) = "retired";
            result = "empty";
        elseif built(p)==numel(layout{p})
            result = finishDeck(p);
        else
            result = "done";
        end
    end

    function openTruck()
        need(window==clock && isnan(depart),'truck interval');
        window = NaN;
        depart = clock+t.openS;
        loadCount = 0;
        count = 0;
        limit = floor(t.openS/t.loadS);
        for m = priority.'
            if carrier && cart.chosen(m) && (cart.release(m)>=clock || any(ismember(pids(belongs==m),onCart)))
                continue
            end
            group = find(belongs==m & ~ismember(mode,["retired" "manual" "sent"]));
            pending = arrayfun(@(p) any(asked & where==pids(p)),group);
            ready = mode(group)=="out" & ~pending;
            ignored = rework(group) | (mode(group)=="sealed" & pending) | (mode(group)=="out" & pending);
            if ~any(ready) || ~all(ready | ignored)
                continue
            end
            group = group(ready);
            if count>0 && count+numel(group)>limit
                break
            end
            group = group(1:min(limit,numel(group)));
            loadAt(group) = clock+(count+(1:numel(group)))*t.loadS;
            aboard(m) = true;
            count = count+numel(group);
        end
    end

    function occupy(start,finish)
        need(start>=0 && finish>=start,'arm duration');
        if finish>start
            intervals{station}(end+1,:) = [start finish];
        end
    end
end

function [why,heavy,big] = screen(b,zone)
big = false;
why = "";
heavy = false;
if ~isempty(rap.validateBox(b))
    why = "invalid";
elseif max(b.lengthMm,b.widthMm)>670 || min(b.lengthMm,b.widthMm)>480 || b.heightMm>430
    why = "size";
elseif b.weightKg>250
    why = "weight";
elseif rap.loadMargin(rap.recallStation(),b.weightKg,b.heightMm)<-1e-6
    why = "armLoad";
    if zone
        kg = b.weightKg;
        moment = 9.81*(kg*(0.4+max(b.lengthMm,b.widthMm)/2000)+2.4);
        if kg<=39.5+1e-6 && moment<=195.7+1e-6
            why = "";
            heavy = true;
            big = true;
        else
            why = "bigArm";
        end
    end
else
    mass = b.weightKg+1.7;
    lever = (b.weightKg*(200+max(b.lengthMm,b.widthMm)/2)+170)/mass;
    short = min(b.lengthMm,b.widthMm);
    long = max(b.lengthMm,b.widthMm);
    pad = min(200,b.heightMm-20);
    suction = 0.03*pad*min(300,short-20);
    force = 0.5*suction-2*b.weightKg*(9.81+1.8);
    torque = (suction*pad/2-b.weightKg*(11.61*long+1.8*b.heightMm))/1000;
    heavy = b.heightMm<100 || min([force torque 0.95*min(20,24-lever/50)-mass]) < -1e-6;
end
end

function verifyDeck(poses,boxes,ids,key)
rap.auditDeckGeometry(poses,boxes,ids,key);
end

function need(ok,reason)
if ~ok
    error('rap:FlowAudit','Invalid recall evidence: %s.',reason);
end
end
