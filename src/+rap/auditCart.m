function proof = auditCart(map,in,log,edits,tr,labels,problems,receipts)
%AUDITCART Reconcile an intake decision with the original labels and receipts.
%   Inputs - Configured map, inbound orders, log, deck edits, cart trace,
%   labels and problem ledger. Optionally supply the public request ledger.
%   Outputs - Diverted boxes, claim and release times, or scan proof under outages.
%   Units - Model seconds and millimetres.
%   Errors - rap:FlowAudit identifies the first inconsistency.
% No access to the scheduler, its reservations or its remaining-work state.
a = map.express;
t = map.time;
duration = t.scanS+t.handleS;
items = [in.order];
keys = [items.orderId];
parts = arrayfun(@(q) reshape(q.boxes,1,[]),items,'UniformOutput',false);
boxes = [parts{:}];
ids = [boxes.boxId];
[~,owner] = ismember([boxes.orderId],keys);
if nargin==5
    labels = struct('boxId',{},'problem',{});
    problems = struct('boxId',{},'palletId',{});
end
if nargin<8
    receipts = [];
end
label = strings(size(ids));
for row = labels
    label(ids==row.boxId) = row.problem;
end
unit = "U"+string(map.bigDoor);
read = [log.kind]=="Scan" & [log.robotId]==unit;
bad = ids(label~="");
need(~any(ismember(string({log([log.kind]=="Collect").boxId}),bad)),'bad label collected');
for row = edits(string({edits.why})=="collect")
    need(~any(ismember(string({row.boxes.boxId}),bad)),'bad label collected');
end
scrap = checkLabels(map,ids,owner,log,read,label,problems,receipts,tr,nargin==8);
if isfield(map,'outages')
    % Disrupted transfers and resource clocks are replayed by auditFaults.
    proof = struct('scrap',scrap);
    return
end
[~,ordinal] = sort(keys);
rank(ordinal) = 1:numel(keys);
[~,queue] = sortrows([[in.dueS].' rank.']);
urgent = false(size(keys));
if isfield(in,'class')
    urgent = [in.class]=="urgent";
end
chosen = false(size(keys));
started = Inf(size(keys));
release = Inf(size(keys));
accounted = false(size(ids));
accepted = false(size(ids));
asked = false(size(ids));
rejected = false(size(ids));
known = false(size(keys));
intake = zeros(1,0);
door = map.bigDoor;
activity = find(read | ismember([log.kind],["Collect" "CartStay"]) | ...
    ([log.kind]=="Unload" & [log.robotId]==unit));
ends = [log(activity).timeS];
starts = ends-duration+t.handleS*read(activity);
need(all(starts>=0) && all(starts(2:end)>=ends(1:end-1)) && ...
    all(ismember(starts,[log.timeS])),'intake scan time');
done = 0;
belt = 0;
actor = 0;
hand = 0;
group = 0;
basis = zeros(0,6);
kg = 0;
plate = "";
claims = 0;
cycles = 0;
trip = "dock";
last = 0;
go = 0;
cursor = 1;
issued = 1;
inventory = unique(string({edits.palletId}),'stable');
memo = edits(string({edits.why})=="collect");
pickup = 0;
forced = zeros(1,0);
retry = 0;
lastPause = -Inf;
retries = 0;
held = false(size(ids));
atFirst = false(size(ids));
divert = false(size(ids));
script = [];
index = 0;
if isfield(map,'changes')
    [~,seq] = sort([map.changes.timeS]);
    script = map.changes(seq);
end
due = [in.dueS];
for i = 1:numel(log)
    e = log(i);
    now = e.timeS;
    b = find(ids==e.boxId,1);
    if e.robotId==a.id
        need(ismember(e.kind,["Collect" "CartStay" "CartGo" "CartSwap" "CartBack" "CartRetry" "Convey"]),'vehicle action');
    end
    switch e.type
        case "OrderArrival"
            known(keys==e.orderId) = true;
        case "BoxArrival"
            divert(b) = chosen(owner(b)) || (urgent(owner(b)) && isinf(started(owner(b))));
            atFirst(b) = e.place==map.names(1);
            if e.place=="HOLD"
                rejected(b) = true;
            elseif e.place==map.names(door)
                intake(end+1) = b;
            end
        case "RecallRequest"
            asked(b) = true;
        case "OrderChange"
            index = index+1;
            x = script(index);
            m = find(keys==x.orderId,1);
            g = find(owner==m);
            if x.kind=="drop" || x.kind=="cancel"
                if x.kind=="drop"
                    [~,g] = ismember(x.value,ids);
                end
                why = split(e.outcome,",");
                held(g(why=="kept")) = true;
                asked(g(why=="returned")) = true;
            elseif e.outcome=="applied"
                if x.kind=="class"
                    urgent(m) = x.value=="urgent" && ~any(atFirst(g));
                else
                    due(m) = double(x.value);
                    [~,queue] = sortrows([due.' rank.']);
                end
            end
    end
    switch e.kind
        case "Scan"
            if read(i)
                need(hand==b && actor==i && trip=="dock" && group==owner(b),'express scan identity');
                if any(e.outcome==["unreadable" "mismatch"])
                    rejected(b) = true;
                end
                hand = 0;
            end
        case "CartStay"
            need(hand==b && actor==i && held(b) && trip=="dock" && e.robotId==a.id,'cart retained lift');
            hand = 0;
        case "Collect"
            need(~held(b),'collection after removal');
            need(e.robotId==a.id && trip=="dock" && group>0 && owner(b)==group && ...
                startsWith(e.palletId,keys(group)+"-P"),'mixed cart orders');
            need(hand==b && actor==i && ~accounted(b),'cart collection identity');
            hand = 0;
            pickup = pickup+1;
            need(pickup<=numel(memo),'missing cart placement');
            change = memo(pickup);
            if plate==""
                plate = e.palletId;
            end
            need(plate==e.palletId && change.palletId==plate && change.timeS==now && ...
                change.stacked==size(basis,1)+1 && numel(change.boxes)==change.stacked,'cart deck identity');
            pose = change.boxes(end);
            need(pose.boxId==ids(b) && isequal(pose.xyzMm,spot(1:3)) && ...
                pose.rotationDeg==spot(7),'cart first position');
            basis(end+1,:) = spot(1:6);
            kg = kg+boxes(b).weightKg;
            accounted(b) = true;
            intake(intake==b) = [];
        case "Unload"
            if e.robotId=="U"+string(door)
                need(actor==i && hand==0 && any(intake==b),'cart fallback order');
                intake(intake==b) = [];
                belt = belt+1;
            end
        case "Pick"
            if ~isempty(b) && accepted(b)
                belt = belt-1;
                accepted(b) = false;
            end
        case {"Retrieve","Shelve"}
            need(~chosen(owner(b)) || held(b),'cart cargo on shelf');
        case "CartGo"
            need(trip=="go" && e.robotId==a.id && e.palletId==plate,'cart outbound');
            checkLeg(go,now,a.out);
            trip = "swap";
            last = now;
        case "CartSwap"
            need(trip=="swap" && e.robotId==a.id && e.palletId==plate && ...
                now==last+t.swapS,'cart exchange');
            trip = "back";
            last = now;
            kg = 0;
            basis = zeros(0,6);
            plate = "";
        case "CartBack"
            need(trip=="back" && e.robotId==a.id && e.palletId=="",'cart return');
            checkLeg(last,now,a.dock);
            trip = "dock";
            if isfinite(release(group))
                group = 0;
            end
        case "CartRetry"
            need(e.robotId==a.id && any(trip==["go" "back"]) && now>lastPause,'cart retry');
            lastPause = now;
            pauseStep = any(tr.moves(:,1)+a.moveS==now);
            if ~pauseStep
                retries = retries+1;
                retry = retry+1;
                if retry==a.escalateS
                    forced(end+1) = now;
                end
            end
    end
    if e.kind=="Unload" && e.robotId=="U"+string(door)
        accepted(b) = true;
    end
    if i<numel(log) && log(i+1).timeS==now
        continue
    end
    if trip=="dock" && ~hand
        while true
            if group==0
                disabled = false(size(keys));
                for j = find(urgent)
                    disabled(j) = any(held(owner==j)) && all(held(owner==j) | asked(owner==j) | rejected(owner==j));
                end
                k = find(urgent(queue) & known(queue) & ~disabled(queue) & ~chosen(queue) & isinf(started(queue)),1);
                if isempty(k)
                    break
                end
                group = queue(k);
                claims = claims+1;
                need(claims<=size(tr.claims,1) && isequal(tr.claims(claims,:),[now group]),'cart assignment');
                chosen(group) = true;
            end
            outstanding = owner==group & ~(asked | rejected | accounted | held);
            full = any(outstanding);
            if full
                if now<done
                    break
                end
                waiting = intake(outstanding(intake));
                if isempty(waiting)
                    break
                end
                for candidate = waiting
                    item = boxes(candidate);
                    list = rap.openSpots(basis,[item.lengthMm item.widthMm item.heightMm], ...
                        item.allowedRotationsDeg,kg,item.weightKg);
                    if ~isempty(list)
                        hand = candidate;
                        spot = list(1,:);
                        break
                    end
                end
                if hand
                    break
                end
            else
                release(group) = now;
                if plate==""
                    group = 0;
                    continue
                end
            end
            cycles = cycles+1;
            need(plate~="" && cycles<=size(tr.cycles,1),'empty or missing cart trip');
            evidence = tr.cycles(cycles,:);
            need(evidence(1)==now && evidence(3)==full,'early or late cart departure');
            need(isequal(inventory(evidence(2)),plate),'mixed cart orders');
            go = now;
            trip = "go";
            break
        end
    end
    if now>=done
        available = intake(owner(intake)~=group | asked(intake) | held(intake) | rejected(intake));
        needCollect = hand>0;
        needUnload = ~needCollect && ~isempty(available) && belt<map.beltCount;
        scheduled = issued<=numel(starts) && starts(issued)==now;
        need(scheduled==(needCollect || needUnload),'cart door dispatch');
        if scheduled
            actor = activity(issued);
            job = log(actor);
            if needCollect
                if label(hand)==""
                    need(any(job.kind==["Collect" "CartStay"]) && job.boxId==ids(hand),'cart collection priority');
                else
                    need(read(actor) && job.boxId==ids(hand),'express scan priority');
                end
            else
                need(job.kind=="Unload" && job.boxId==ids(available(1)),'cart unloading priority');
                g = owner(available(1));
                started(g) = min(started(g),now);
            end
            issued = issued+1;
            done = ends(issued-1);
        end
    end
end
need(issued==numel(activity)+1 && pickup==numel(memo) && trip=="dock" && group==0 && ...
    isempty(intake) && cursor==size(tr.moves,1)+1 && cycles==size(tr.cycles,1) && ...
    claims==size(tr.claims,1) && all(isfinite(release(chosen))),'unfinished cart work');
need(retries==tr.retries && isequal(forced,tr.forced),'cart escalation');
need(all(~chosen(owner) | accounted | asked | rejected | held),'uncollected express cargo');
proof = struct('divert',divert,'began',started,'chosen',chosen,'release',release,'scrap',scrap);

    function checkLeg(start,finish,target)
        ix = find(tr.moves(:,1)<finish,1,'last');
        need(~isempty(ix) && cursor<=ix && tr.moves(cursor,1)>=start && ...
            tr.moves(ix,1)+a.moveS==finish && all(tr.moves(ix,2:3)==target),'cart arrival timing');
        cursor = ix+1;
        retry = 0;
    end
end

function scrap = checkLabels(map,ids,owner,log,read,label,problems,receipts,tr,withReceipts)
% Verify the per-parcel chain separately from normal and disrupted dispatch.
scrap = false(size(ids));
port = map.names(map.bigDoor);
belt = map.belts(map.bigDoor);
q = problems(string({problems.palletId})=="");
members = [log.boxId];
kinds = [log.kind];
types = [log.type];
t = [log.timeS];
need(all(ismember(members(read),ids(label~=""))),'unexpected express scan');
for b = find(label~="")
    own = members==ids(b);
    trials = find(own & read);
    rec = find(own & types=="RecallRequest");
    fail = find(own & read & ismember([log.outcome],["unreadable" "mismatch"]));
    rows = q(string({q.boxId})==ids(b));
    if isempty(trials) && isempty(rows)
        continue
    end
    need(numel(trials)<=map.time.scanTries,'express scan count');
    for j = 1:numel(trials)
        ix = trials(j);
        e = log(ix);
        start = e.timeS-map.time.scanS;
        need(e.type=="TaskCompletion" && e.place==port && e.palletId=="" && e.orderId=="" && ...
            any(tr.claims(:,2)==owner(b) & tr.claims(:,1)<=start) && ...
            any(own & types=="BoxArrival" & t<=start & [log.place]==port) && ...
            any(t==start) && (j==1 || start>=t(trials(j-1))),'express scan source or clock');
        need(e.outcome~="recall" || any(rec<ix),'express problem recorded as recall');
        if any(rec<ix)
            need(e.outcome=="recall" && j==numel(trials) && t(rec(1))>start,'express recall timing');
        elseif e.outcome=="kept"
            need(isfield(map,'changes') && any(types=="OrderChange" & t>start & t<=e.timeS) && ...
                j==numel(trials),'express withdrawal timing');
        elseif j<map.time.scanTries
            need(e.outcome=="again",'express scan count');
        else
            need(e.outcome==label(b),'express scan reason');
        end
    end
    if isempty(fail) && isempty(rows)
        % A request, a withdrawal or a rescue may preempt the next attempt.
        need(~isempty(rec) || any([log(trials).outcome]=="kept") || ...
            any(types=="OrderChange" & t>=t(trials(end))) || ...
            any(kinds=="Rescue" & ismember([log.robotId],[map.express.id "U"+string(map.bigDoor)])), ...
            'express scan count');
        continue
    end
    need(numel(fail)==1 && numel(trials)==map.time.scanTries && fail==trials(end),'express scan count');
    need(isscalar(rows),'express problem inventory');
    need(rows.reason~="recall" && ~any(rec<fail),'express problem recorded as recall');
    need(rows.timeS==t(fail) && rows.reason==label(b) && isequal(rows.xyzMm,zeros(1,3)) && ...
        rows.rotationDeg==0,'express problem record');
    path = find(own & ismember(kinds,["Unload" "Pick" "Drop"]));
    need(numel(path)==3 && isequal(kinds(path),["Unload" "Pick" "Drop"]),'express problem return');
    regular = log(path(1)).place==belt && log(path(1)).robotId=="U"+string(map.bigDoor);
    redirected = isfield(map,'outages') && any(kinds=="Rescue" & ...
        [log.robotId]=="U"+string(map.bigDoor) & t>t(fail) & t<t(path(1)));
    need(path(1)>fail && (regular || redirected) && log(path(2)).robotId==log(path(3)).robotId && ...
        log(path(3)).place=="RET" && ~any(own & ([log.place]=="HOLD" | [log.outcome]=="handedToHuman")), ...
        'express problem return');
    if withReceipts
        ticket = receipts(string({receipts.boxId})==ids(b));
        need(numel(ticket)==double(~isempty(rec)) && (isempty(ticket) || ...
            (ticket.stage=="problem" && ticket.timeS==t(rec(1)) && ticket.state=="Completed" && ...
            ticket.endedS==max(t(rec(1)),t(path(3))))),'express problem recorded as recall');
    end
    scrap(b) = true;
end
need(nnz(scrap)==numel(q),'express problem inventory');
end

function need(ok,reason)
if ~ok
    error('rap:FlowAudit','Invalid recall evidence: %s.',reason);
end
end
