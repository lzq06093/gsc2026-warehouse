function issues = auditRecallFlow(map,inbound,recalls,W)
%AUDITRECALLFLOW Reconstruct ownership and shipment from independent evidence.
%   Inputs - Map, inbound manifest, requests and completed warehouse.
%   Outputs - Replay discrepancies for pre-load withdrawal.
%   Units - grid cells for positions and model seconds for times.
%   Errors - Inspect the returned issues. Local identifiers include rap:FlowAudit.
issues = strings(0,1);
try
    replay(map,inbound,recalls,W.log,W.jobs,W.deckLog,W.armCalls);
catch ex
    issues(end+1,1) = string(ex.message);
    if ~strcmp(ex.identifier,'rap:FlowAudit') && ~isempty(ex.stack)
        issues(end+1,1) = string(ex.identifier)+" at "+string(ex.stack(1).name)+" line "+ex.stack(1).line;
    end
end
end

function replay(map,inbound,recalls,log,jobs,changes,calls)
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
types = ["TaskCompletion" "RobotFailure" "RobotRecovery" "BoxArrival" "RecallRequest" "OrderArrival"];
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
swap = NaN;
intervals = zeros(0,2);
used = false(size(calls));
back = zeros(1,n);
returnedBy = zeros(1,n);
requestNo = 0;
cursor = 1;
clock = 0;
for eventIndex = 1:numel(log)
    event = log(eventIndex);
    clock = event.timeS;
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
    for callIndex = find([calls.timeS]==clock)
        validateCall(callIndex);
    end
end
need(requestNo==numel(recalls) && all(known) && all(where~=""),'unseen input');
need(cursor==numel(changes)+1 && all(ismember([calls.timeS],[log.timeS])),'unused evidence');
need(all(picked) && all(dropped) && ~any(carrying),'incomplete jobs');
need(all(isnan(convey)) && all(isnan(loadAt)) && isnan(depart) && isnan(swap) && isnan(window), ...
    'outstanding shipment work');
need(all(ismember(mode,["sent" "manual" "retired"])),'unfinished order');
need(all(~asked | recalled | handed),'unfinished request');
need(all(where=="RET" | where=="HOLD" | ismember(where,pids(mode=="sent"))),'lost inventory');
need(all(returnedBy(back>0)>0),'return without extraction');
need(isequal(where=="RET",recalled) && all(~recalled | asked),'unrequested return');
need(all(where(bad~="")=="HOLD"),'missing rejection');
intervals = sortrows(intervals);
need(all(intervals(2:end,1)>=intervals(1:end-1,2)),'arm overlap');
for ci = find(~used)
    need(~calls(ci).reply.ok || ~isempty(calls(ci).reply.decks),'malformed deferred offer');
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
                bad(i) = rap.inspectBox(map,boxes(i));
                expected = "accepted";
                if bad(i)~=""
                    expected = bad(i);
                    handed(i) = asked(i);
                end
                where(i) = place;
            case "RecallRequest"
                requestNo = requestNo+1;
                need(requestNo<=numel(recalls) && recalls(requestNo).boxId==e.boxId && ...
                    recalls(requestNo).timeS==clock && ~isempty(i),'request input');
                place = where(i);
                if asked(i)
                    expected = "duplicate";
                else
                    asked(i) = true;
                    requestAt(i) = clock;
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
            case {"RobotFailure","RobotRecovery"}
                need(any(e.robotId=="R"+string(1:numel(carrying))),'stop ID');
            case "TaskCompletion"
                switch e.kind
                    case {"Pick","Drop"}
                        [place,expected] = transfer(e,i);
                    case "Place"
                        need(mode(p)=="stack" && startsWith(where(i),"F"),'place source');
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
                        place = "RET";
                        where(i) = place;
                        recalled(i) = true;
                        back(i) = clock;
                    case "Recall"
                        expected = rebuild(p);
                    case "Fetch"
                        need(mode(p)=="out" && isnan(loadAt(p)) && ...
                            any(where==pids(p) & requestAt<=clock-t.conveyS),'fetch eligibility');
                        place = "CELL";
                        occupy(clock-t.conveyS,clock);
                        mode(p) = "table";
                    case "NewPallet"
                        need(clock==swap,'swap time');
                        occupy(clock-t.swapS,clock);
                        swap = NaN;
                    case "Convey"
                        need(mode(p)=="sealed" && convey(p)==clock,'convey time');
                        convey(p) = NaN;
                        mode(p) = "out";
                        place = "OUT";
                    case "TruckReady"
                        openTruck();
                    case "Load"
                        group = find(where==pids(p));
                        need(~isempty(group) && ~any(asked(group)),'recalled box loaded');
                        need(mode(p)=="out" && loadAt(p)==clock && loadCount<10 && ...
                            clock<=depart,'loading window or location');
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
                        if any(~known) || any(~ismember(mode,["sent" "manual" "retired"])) || ...
                                any(asked & ~recalled & ~handed) || any(~asked & (where=="" | ...
                                (bad=="" & ~ismember(where,["HOLD" "RET" pids(mode=="sent")]))))
                            window = clock+t.truckS-t.openS;
                        end
                    otherwise
                        error('rap:FlowAudit','Unknown completion.');
                end
        end
        need(e.outcome==expected && e.place==place,'place or outcome');
    end

    function [dest,outcome] = transfer(e,i)
        r = find(e.robotId=="R"+string(1:numel(carrying)),1);
        outcome = "done";
        if e.kind=="Pick"
            j = find([jobs.robot]==r & [jobs.pickedS]==clock);
            need(isscalar(j) && ~picked(j) && carrying(r)==0,'duplicate pickup');
            job = jobs(j);
            need(job.boxId==ids(i) && where(i)==job.fromPlace && ...
                (startsWith(where(i),"IN-") || startsWith(where(i),"S") || startsWith(where(i),"F")) && ...
                job.assignedS>=available(r) && job.assignedS+t.pickS<=clock,'pickup source');
            need(isequal(job.fromCell,map.stops(map.names==where(i),:)),'pickup cell');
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
                    need(asked(i) && ~handed(i) && ~recalled(i) && dest=="RET",'unrequested return');
                    recalled(i) = true;
                case "Reject"
                    need(bad(i)~="" && dest=="HOLD",'rejection');
                    outcome = bad(i);
                case {"Store","Supply"}
                    need(~any(where==dest) && bad(i)=="",'duplicate occupancy');
                    if job.kind=="Store"
                        slot = find([map.slots.slotId]==dest,1);
                        need(~isempty(slot) && boxes(i).heightMm<=map.slots(slot).clearMm,'shelf');
                    else
                        need(startsWith(dest,"F"),'lane');
                    end
                otherwise
                    error('rap:FlowAudit','Unknown job.');
            end
            carrying(r) = 0;
            dropped(j) = true;
            available(r) = clock;
        end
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
        built(p) = change.stacked;
        layout{p} = change.boxes;
        convey(p) = NaN;
        loadAt(p) = NaN;
        if initial
            need(known(m) && all(where(owner==m)~="" | asked(owner==m)) && ...
                built(p)==0 && ~isempty(change.boxes),'release');
            [~,idx] = ismember([change.boxes.boxId],ids);
            need(all(bad(idx)=="" & ~asked(idx)),'unavailable plan member');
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
            case "removed"
                before = string({prior.boxId});
                after = string({poses.boxId});
                lost = setdiff(before,after);
                need(isscalar(lost) && numel(before)==numel(after)+1 && ...
                    any(ids(asked)==lost),'invalid plan removal');
                layout{p} = poses;
            case "cancelled"
                need(isempty(prior) && isempty(poses) && built(p)==0,'cancelled stock');
                mode(p) = "retired";
            case "closed"
                need(isequal(poses,prior) && built(p)==numel(poses) && ~isempty(poses),'closure');
                need(finishDeck(p)=="closed",'premature closure');
            otherwise
                error('rap:FlowAudit','Unexpected plan revision.');
        end
    end

    function result = finishDeck(p)
        if any(where==pids(p) & asked)
            mode(p) = "table";
            result = "done";
        else
            mode(p) = "sealed";
            result = "closed";
            need(isnan(swap),'overlapping swap');
            swap = clock+t.swapS;
            convey(p) = clock+t.conveyS;
        end
    end

    function validateCall(j)
        a = calls(j);
        p = find(pids==a.palletId,1);
        [ok,idx] = ismember(a.wanted,ids);
        need(~isempty(p) && ~isempty(idx) && all(ok) && numel(unique(idx))==numel(idx) && ...
            all(asked(idx)) && all(where(idx)==pids(p)) && all(diff(requestAt(idx))>=0), ...
            'arm input');
        need(a.reply.takesS>=0 && a.reply.takesS==fix(a.reply.takesS),'arm timing');
    end

    function result = rebuild(p)
        candidates = find(~used & arrayfun(@(a) a.palletId==pids(p) && ...
            a.timeS+a.reply.takesS==clock,calls));
        need(~isempty(candidates) && ismember(mode(p),["stack" "table"]),'unmatched arm finish');
        j = candidates(end);
        used(j) = true;
        a = calls(j);
        reply = a.reply;
        occupy(a.timeS,clock);
        early = mode(p)=="stack";
        out = strings(1,0);
        for taken = reply.back
            i = find(ids==taken.boxId,1);
            need(~isempty(i) && any(a.wanted==ids(i)) && recalled(i) && returnedBy(i)==0 && ...
                back(i)==a.timeS+taken.afterS && taken.afterS<=reply.takesS,'extraction');
            returnedBy(i) = j;
            out(end+1) = ids(i);
        end
        prior = layout{p};
        old = [prior(1:built(p)).boxId];
        left = setdiff(old,out);
        if ~reply.ok
            need(~early,'failed early run');
            need(isnan(swap),'handoff during swap');
            mode(p) = "manual";
            members = where==pids(p);
            need(isequal(sort(ids(members)),sort(left)),'lost manual stock');
            where(members) = "HOLD";
            handed(members & asked) = true;
            swap = clock+t.swapS;
            result = "handedToHuman";
            return
        end
        need(isequal(sort(out),sort(a.wanted)) && ~isempty(reply.decks),'missing extraction');
        expected = "after";
        if early
            expected = "early";
            need(isscalar(reply.decks),'early exchange');
        end
        moved = strings(1,0);
        for d = 1:numel(reply.decks)
            ch = changes(cursor);
            cursor = cursor+1;
            prefix = reply.decks{d};
            need(ch.timeS==clock && ch.stacked==numel(prefix) && ...
                isequal(ch.boxes(1:ch.stacked),prefix),'arm result');
            verifyDeck(ch.boxes,boxes,ids,keys(belongs(p)));
            if d==1
                need(ch.palletId==pids(p) && ch.why==expected,'rebuild order');
                tail = ch.boxes(ch.stacked+1:end);
                rest = prior(built(p)+1:end);
                need(isequal(sort(string({tail.boxId})),sort(string({rest.boxId}))),'remaining plan');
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
        if ~early && isempty(layout{p})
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
            group = find(belongs==m & ~ismember(mode,["retired" "manual" "sent"]));
            if isempty(group) || any(mode(group)~="out") || any(asked & ismember(where,pids(group)))
                continue
            end
            if count>0 && count+numel(group)>limit
                break
            end
            group = group(1:min(limit,numel(group)));
            loadAt(group) = clock+(count+(1:numel(group)))*t.loadS;
            count = count+numel(group);
        end
    end

    function occupy(start,finish)
        need(start>=0 && finish>=start,'arm duration');
        if finish>start
            intervals(end+1,:) = [start finish];
        end
    end
end

function verifyDeck(poses,boxes,ids,key)
% Rebuild physical contact from the bottom up, independently of pose choice.
if isempty(poses)
    return
end
[ok,index] = ismember([poses.boxId],ids);
need(all(ok) && numel(unique(index))==numel(index) && all([boxes(index).orderId]==key),'deck IDs');
c = rap.config();
stock = zeros(0,6);
polys = cell(0,1);
mass = 0;
for k = 1:numel(poses)
    b = boxes(index(k));
    dims = [b.lengthMm b.widthMm b.heightMm];
    rot = poses(k).rotationDeg;
    need(ismember(rot,b.allowedRotationsDeg),'rotation');
    if rot==90
        dims = dims([2 1 3]);
    end
    pos = poses(k).xyzMm;
    mass = mass+b.weightKg;
    need(all(pos>=0) && all(pos+dims<=[c.palletSizeMm c.maxHeightMm]) && mass<=c.maxWeightKg,'bounds');
    under = all(stock(:,1:2)<pos(1:2)+dims(1:2) & stock(:,1:2)+stock(:,4:5)>pos(1:2),2);
    need(pos(3)==max([0;stock(under,3)+stock(under,6)]),'nonvertical insertion or overlap');
    [poly,~,stable] = rap.supportPolygon(stock,polys,[pos dims]);
    need(stable,'support or balance');
    stock(k,:) = [pos dims];
    polys{k,1} = poly;
end
end

function need(ok,reason)
if ~ok
    error('rap:FlowAudit','Invalid recall evidence: %s.',reason);
end
end
