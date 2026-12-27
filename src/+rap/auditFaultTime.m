function auditFaultTime(map,log,tr,admit)
%AUDITFAULTTIME Reconstruct unavailable intervals directly from the script.
units = map.faultUnits;
ids = string({log.robotId});
t = [log.timeS];
kinds = string({log.kind});
types = string({log.type});
for j = 1:numel(map.closures)
    c = map.closures(j);
    site = "Z"+string(j);
    at = [log.place]==site;
    need(isequal(t(at & types=="AisleClosure"),c.startS) && ...
        isequal(t(at & types=="AisleReopening"),c.startS+c.lengthS),'closure clock');
end
need(nnz(ismember(types,["AisleClosure" "AisleReopening"]))==2*numel(map.closures),'closure count');
need(numel(tr.retiredAt)==numel(units),'equipment count');
work = tr.history;
names = string({work.unit});
orders = string({work.kind});
start = [work.timeS];
planned = [work.finishS];
prefix = [work.prefix];
need(all(prefix>=0 & prefix<=numel(log) & prefix==fix(prefix)) && issorted(prefix),'start sequence');
head = 0;
alarm = find(kinds=="Rescue");
calls = 0;
for j = 1:numel(units)
    u = units(j);
    plannedOut = map.outages(string({map.outages.unit})==u);
    if isempty(plannedOut)
        need(isinf(tr.retiredAt(j)),'unexpected retirement');
        continue
    end
    [~,order] = sort([plannedOut.startS]);
    plannedOut = plannedOut(order);
    need(isequal(t(ids==u & types=="RobotFailure"),[plannedOut.startS]),'fault clock');
    ends = [plannedOut.startS]+[plannedOut.lengthS];
    recorded = t(ids==u & types=="RobotRecovery");
    need(isequal(reshape(recorded,1,[]),reshape(ends(isfinite(ends)),1,[])),'repair clock');
    off = Inf;
    for d = plannedOut
        lo = d.startS;
        hi = lo+d.lengthS;
        if lo>=off
            continue
        end
        code = extractBefore(u,2);
        index = str2double(extractAfter(u,1));
        if d.lengthS>map.time.rescueS
            expected = ["robot" "intake" "rack" "outbound" "cart"];
            reason = expected(["R" "U" "K" "A" "E"]==code);
            tick = lo+map.time.rescueS;
            hits = alarm(ids(alarm)==u & t(alarm)==tick);
            need(isscalar(hits) && log(hits).outcome==reason,'rescue clock or cause');
            calls = calls+1;
            if any(code==["R" "E"])
                off = tick;
                hi = Inf;
            end
        end
        automatic = ids==u & types=="TaskCompletion" & ~ismember(kinds,["Rescue" "Convey" "ChargeReady" "ReserveCheck"]);
        need(~any(automatic & t>lo & t<=hi),'completion during outage');
        % A completed pickup or scan can schedule its continuation in the
        % same second, before the failure is observed. It is then cancelled.
        mark = find(t==lo & ids==u & types=="RobotFailure",1);
        before = start==lo & prefix<mark & ~ismember(orders,["Pick" "Unload" "Collect"]) & ...
            ismember(prefix+1,find(t==lo & ids==u & types=="TaskCompletion"));
        need(~any(names==u & orders~="Convey" & start>=lo & start<hi & ~before),'start during outage');
        if code=="U" && index==numel(map.belts)
            need(~any(kinds=="Collect" & t>lo & t<=hi) && ...
                ~any(orders=="Collect" & start>=lo & start<hi),'collection during outage');
        elseif code=="A"
            need(~any(admit(:,2)==index & admit(:,1)>=lo & admit(:,1)<hi),'failed lane admission');
        elseif code=="R"
            assigned = [tr.started.robot]==index;
            need(~any(assigned & [tr.started.timeS]>=lo & [tr.started.timeS]<hi),'assignment during outage');
            picked = find(names==u & orders=="Pick" & start<lo & planned>lo,1,'last');
            if ~isempty(picked) && planned(picked)-map.time.pickS>lo
                box = work(picked).item;
                % Replans and pre-pick order withdrawals supersede obsolete starts.
                old = tr.started;
                current = find([old.robot]==index & [old.timeS]<=start(picked),1,'last');
                if ~isempty(current) && old(current).boxId==box && ...
                        ~any(ids==u & t>start(picked) & t<=lo & kinds=="Pick") && ...
                        ~any(types=="OrderChange" & t>=start(picked) & t<lo)
                    result = tr.reassignments;
                    key = join([string(lo) u box old(current).kind old(current).target],"|");
                    need(any(result==key),'unpicked task retained');
                    head = head+1;
                end
            end
        end
    end
    need(tr.retiredAt(j)==off,'retirement time');
end
need(calls==numel(alarm),'unexpected rescue');
need(head<=numel(tr.reassignments),'reassignment count');
for item = tr.reassignments
    fields = split(item,"|");
    at = str2double(fields(1));
    need(any(t==at & ids==fields(2) & types=="RobotFailure"),'release without failure');
    actual = tr.started([tr.started.timeS]>=at & string({tr.started.boxId})==fields(3));
    if ~isempty(actual) && actual(1).kind==fields(4)
        need(actual(1).target==fields(5),'lost reserved destination');
    end
end
for h = tr.interrupted
    need(any(t==h.timeS & ids==h.unit & types=="RobotFailure"),'foreign interruption');
    mark = find(t==h.timeS & ids==h.unit & types=="RobotFailure",1);
    active = string({work.item})==h.item & start>=h.timeS & prefix>=mark & ...
        ~ismember(orders,["Return" "NewPallet" "Convey"]);
    delay = -1;
    if any(active)
        delay = min(start(active))-h.timeS;
    end
    need(delay==h.delayS,'restart delay');
end
for row = tr.handling
    fields = split(row,"|");
    at = str2double(fields(1));
    u = fields(2);
    if startsWith(fields(4),"K")
        need(any(ids=="H"+u & [log.boxId]==fields(3) & t==at & [log.place]==fields(4)), ...
            'unsupported manual rack receipt');
        prior = find(ids==u & t<=at-map.time.manualS & kinds=="Rescue",1,'last');
        need(~isempty(prior) && ~any(ids==u & types=="RobotRecovery" & ...
            t>t(prior) & t<=at-map.time.manualS),'rack help without rescue');
        need(any(names=="H"+u & planned==at & start==at-map.time.manualS & ...
            string({work.item})==fields(3)),'manual transfer duration');
    else
        need(any(ids==u & t==at & kinds=="Rescue"),'manual move without call');
    end
end
end

function need(ok,why)
if ~ok
    error('rap:FlowAudit','Invalid incident evidence: %s.',why);
end
end
