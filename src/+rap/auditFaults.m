function auditFaults(map,in,recalls,labels,log,jobs,changes,trace,admit)
%AUDITFAULTS Independent physical ownership replay for disrupted warehouses.
% Uses only the schedule, transaction histories and observed start receipts.
rap.auditFaultTime(map,log,trace,admit);
orders = [in.order];
keys = [orders.orderId];
groups = arrayfun(@(o) reshape(o.boxes,1,[]),orders,'UniformOutput',false);
boxes = [groups{:}];
ids = [boxes.boxId];
[~,owns] = ismember([boxes.orderId],keys);
where = strings(size(ids));
arrived = false(size(ids));
known = false(size(keys));
asked = false(size(ids));
removed = false(size(ids));
retained = false(size(ids));
rejected = false(size(ids));
bad = false(size(ids));
diverted = false(size(ids));
sent = false(size(ids));
manual = false(size(ids));
queue = repmat({zeros(1,0)},size(map.queueNames));
slot = [map.slots.slotId];
pids = unique(string({changes.palletId}),'stable');
layouts = cell(size(pids));
aboard = false(size(pids));
out = false(size(pids));
frozen = false(size(pids));
sealed = cell(size(pids));
moved = false(size(pids));
clock = -1;
ticket = 0;
cursor = 1;
request = 0;
loadCount = 0;
script = [];
if isfield(map,'changes')
    [~,ix] = sort([map.changes.timeS]);
    script = map.changes(ix);
end
types = ["TaskCompletion" "RobotFailure" "AisleClosure" "RobotRecovery" "AisleReopening" "LowBattery" ...
    "BoxArrival" "RecallRequest" "OrderChange" "OrderArrival"];
serial = str2double(extractAfter([log.eventId],"ev-"));
[ok,precedence] = ismember([log.type],types);
need(all(ok) && all(isfinite(serial)) && numel(unique(serial))==numel(log) && ...
    issortedrows([[log.timeS].' precedence.' serial.']),'event order');
arrivals = [in.arrivalS];
for n = 1:numel(log)
    e = log(n);
    clock = e.timeS;
    b = find(ids==e.boxId,1);
    p = find(pids==e.palletId,1);
    unit = e.robotId;
    switch e.type
        case "LowBattery"
            need(isfield(map,'battery'),'battery disabled');
        case "BoxArrival"
            need(~isempty(b) && ~arrived(b) && e.orderId==keys(owns(b)) && arrivals(b)==clock,'arrival');
            rejected(b) = e.outcome~="accepted";
            need((rejected(b) && e.place=="HOLD") || (~rejected(b) && ...
                ismember(e.place,map.names(1:numel(map.belts)))),'unidentified receipt');
            arrived(b) = true;
            where(b) = e.place;
        case "OrderArrival"
            g = find(keys==e.orderId,1);
            need(~known(g) && in(g).knownS==clock,'order time');
            known(g) = true;
        case "RecallRequest"
            request = request+1;
            need(recalls(request).boxId==e.boxId && recalls(request).timeS==clock,'recall time');
            asked(b) = true;
        case "OrderChange"
            ticket = ticket+1;
            x = script(ticket);
            need(x.orderId==e.orderId && x.timeS==clock,'edit order');
            if any(x.kind==["drop" "cancel"])
                list = find(owns==find(keys==x.orderId,1));
                if x.kind=="drop"
                    [~,list] = ismember(x.value,ids);
                end
                response = split(e.outcome,",");
                need(numel(list)==numel(response),'removal coverage');
                removed(list(response=="returned")) = true;
                retained(list(response=="kept")) = true;
            end
        case "TaskCompletion"
            switch e.kind
                case {"ChargeReady","ReserveCheck"}
                    need(isfield(map,'battery'),'battery disabled');
                case "Rescue"
                    for value = trace.handling
                        fields = split(value,"|");
                        if str2double(fields(1))~=clock || fields(2)~=unit
                            continue
                        end
                        k = find(ids==fields(3),1);
                        need(arrived(k) && ~sent(k) && ~manual(k),'rescue inventory');
                        if fields(4)=="HOLD"
                            take(k);
                            manual(k) = true;
                        else
                            need(startsWith(unit,"U") && where(k)=="IN-"+extractAfter(unit,1) && ...
                                fields(4)~=where(k) && any(fields(4)==["IN-1" "IN-2"]),'door reroute');
                        end
                        where(k) = fields(4);
                    end
                case {"Unload","Collect","CartStay"}
                    src = "IN-"+extractAfter(unit,1);
                    if e.kind~="Unload"
                        src = map.names(map.bigDoor);
                    end
                    need(arrived(b) && where(b)==src,'intake custody');
                    if e.kind=="Collect"
                        need(~retained(b) && ~isempty(p) && e.place==pids(p),'carrier owner');
                    elseif e.kind=="CartStay"
                        need(e.place==src && retained(b),'retained load');
                    else
                        need(e.place=="B"+extractAfter(unit,1),'intake belt');
                        put(b,e.place);
                    end
                    where(b) = e.place;
                case {"Shelve","Retrieve","ManualRack","ManualStore"}
                    u = str2double(extractAfter(unit,"K"));
                    input = where(b)==map.rackIn(u);
                    stored = find(slot==where(b),1);
                    need(input || (~isempty(stored) && map.slots(stored).block==u),'rack ownership');
                    take(b);
                    if any(e.kind==["Shelve" "ManualStore"])
                        target = find(slot==e.place,1);
                        need(input && ~isempty(target) && map.slots(target).block==u && ...
                            target<=map.slotCount && ~any(where==e.place),'occupied slot');
                    else
                        need(e.place==map.rackOut(u) && (~retained(b) || asked(b)),'rack transfer');
                        put(b,e.place);
                    end
                    where(b) = e.place;
                case "ServiceWait"
                    need(isfield(map,'jitter') && isscalar(b) && startsWith(unit,"R") && ...
                        arrived(b) && e.place==where(b),'delayed service custody');
                case "Pick"
                    need(arrived(b) && ~sent(b) && ~manual(b) && (ismember(where(b),map.queueNames) || ...
                        ismember(where(b),map.feedList)) && ~any(where==unit) && e.place==unit,'robot pickup');
                    take(b);
                    where(b) = unit;
                case "Drop"
                    need(where(b)==unit,'robot delivery');
                    r = str2double(extractAfter(unit,1));
                    match = find([jobs.robot]==r & [jobs.droppedS]==clock,1);
                    need(~isempty(match) && jobs(match).boxId==e.boxId && jobs(match).toPlace==e.place,'delivery receipt');
                    if ismember(e.place,map.rackIn)
                        put(b,e.place);
                    elseif e.place=="RET"
                        need(asked(b) || removed(b) || diverted(b),'return authorization');
                    else
                        need(ismember(e.place,map.feedList) && ~any(where==e.place),'feed conflict');
                    end
                    where(b) = e.place;
                case {"Scan","Place","Sort"}
                    if isfield(map,'express') && e.kind=="Scan" && unit=="U"+string(map.bigDoor)
                        need(where(b)==map.names(map.bigDoor) && where(b)==e.place && ...
                            (~retained(b) || asked(b) || e.outcome=="kept") && ...
                            (e.outcome~="kept" || retained(b)),'express scan custody');
                        diverted(b) = ismember(e.outcome,["mismatch" "unreadable"]);
                        bad(b) = diverted(b);
                    else
                        arm = str2double(extractAfter(unit,1));
                        need(any(where(b)==map.feedNames(arm,:)),'wrong feed');
                        if e.kind=="Scan"
                            bad(b) = ismember(e.outcome,["mismatch" "unreadable"]);
                            if bad(b)
                                need(any(string({labels.boxId})==e.boxId),'unknown bad label');
                            end
                        elseif e.kind=="Place"
                            need(~isempty(p) && e.place==pids(p) && ~frozen(p) && ~bad(b) && ...
                                any([layouts{p}.boxId]==e.boxId),'placement identity');
                            where(b) = e.place;
                        else
                            need(startsWith(e.place,"Q") && (bad(b) || removed(b) || asked(b)),'sort reason');
                            where(b) = e.place;
                        end
                    end
                case "Return"
                    need(where(b)==pids(p) && (asked(b) || removed(b)) && startsWith(e.place,"Q"),'arm removal');
                    where(b) = e.place;
                case "Convey"
                    need(~isempty(p) && ~aboard(p) && e.outcome=="done" && e.place=="OUT",'conveyor');
                    out(p) = true;
                case "Fetch"
                    need(out(p) && any(where==pids(p) & (asked | removed)),'fetch');
                    out(p) = false;
                case "Recall"
                    if e.outcome=="handedToHuman"
                        held = where==pids(p);
                        where(held) = "HOLD";
                        manual(held) = true;
                    end
                case "TruckReady"
                    loadCount = 0;
                case "Load"
                    present = where==pids(p);
                    need(out(p) && ~aboard(p) && ~moved(p) && any(present) && ...
                        ~any(present & (bad | asked | removed | retained | manual | sent)),'unsafe load');
                    need(isequal(sort(ids(present)),sort([layouts{p}.boxId])),'load identity');
                    if frozen(p) && ~any(ismember(string({sealed{p}.boxId}),ids(asked | removed)))
                        need(isequal(sealed{p},layouts{p}),'rejoined split');
                    end
                    aboard(p) = true;
                    out(p) = false;
                    loadCount = loadCount+1;
                    need(loadCount<=floor(map.time.openS/map.time.loadS),'truck capacity');
                case "Depart"
                    sent = sent | ismember(where,pids(aboard));
                    moved = moved | aboard;
                    aboard(:) = false;
                case {"CartGo","CartBack","CartSwap","CartRetry","NewPallet"}
                otherwise
                    need(false,'unrecognized action');
            end
    end
    if n<numel(log) && log(n+1).timeS==clock
        continue
    end
    while cursor<=numel(changes) && changes(cursor).timeS==clock
        row = changes(cursor);
        cursor = cursor+1;
        index = find(pids==row.palletId,1);
        m = find(arrayfun(@(id) startsWith(row.palletId,id+"-P"),keys),1);
        need(~isempty(m) && row.stacked<=numel(row.boxes),'plan identity');
        rap.auditDeckGeometry(row.boxes,boxes,ids,keys(m));
        if row.why=="faultSeal"
            prior = layouts{index};
            need(row.stacked>0 && isequal(row.boxes,prior(1:row.stacked)) && ...
                all(ismember([row.boxes.boxId],ids(where==row.palletId))),'split prefix');
            frozen(index) = true;
            sealed{index} = row.boxes;
        elseif row.why=="extra"
            where(ismember(ids,[row.boxes.boxId])) = row.palletId;
        elseif frozen(index) && ~any(row.why==["after" "cancelled"])
            need(false,'rejoined split');
        end
        layouts{index} = row.boxes;
    end
end
need(all(arrived) && all(known) && request==numel(recalls) && ticket==numel(script) && ...
    cursor==numel(changes)+1 && ~any(aboard),'incomplete evidence');
need(all(cellfun(@isempty,queue)),'nonempty transfer belts');
back = where=="RET" | startsWith(where,"Q");
inventory = retained & ismember(where,slot);
need(all(sent+back+inventory+manual+rejected==1),'missing or duplicate parcel');
need(all(~asked | back | manual | rejected | sent),'unresolved request');
need(isequal(trace.finalPlaces,where),'terminal locations');

    function take(i)
        q = find(map.queueNames==where(i),1);
        if ~isempty(q)
            need(~isempty(queue{q}) && queue{q}(1)==i,'belt FIFO');
            queue{q}(1) = [];
        end
    end

    function put(i,location)
        q = find(map.queueNames==location,1);
        need(~isempty(q) && numel(queue{q})<map.beltCount,'belt overflow');
        queue{q}(end+1) = i;
    end
end

function need(ok,why)
if ~ok
    error('rap:FlowAudit','Invalid incident evidence: %s.',why);
end
end
