function issues = auditWarehouse(map,inbound,W,traffic)
%AUDITWAREHOUSE Independent replay. Only the planned decks and event log are evidence.
%   Inputs - Row map, inbound orders, warehouse and optional traffic flag.
%   Outputs - Mismatches between the planned decks and event history.
%   Units - grid cells for positions and model seconds for times.
%   Errors - Inspect the returned issues. Local identifiers include rap:WarehouseAudit.
issues = strings(0,1);
try
    if nargin<4
        traffic = false;
    end
    replay(map,inbound,W.plans,W.log,traffic);
catch ex
    issues(end+1,1) = string(ex.message);
end
end

function replay(map,inbound,plans,log,traffic)
t = map.time;
orders = [inbound.order];
keys = [orders.orderId];
n = numel(keys);
sizes = arrayfun(@(entry) numel(entry.boxes),orders);
owner = repelem(1:n,sizes);
parts = arrayfun(@(entry) reshape(entry.boxes,1,[]),orders,'UniformOutput',false);
boxes = [parts{:}];
times = double([inbound.arrivalS]);
ids = [boxes.boxId];
N = numel(ids);
[~,sorted] = sortrows([times.' (1:N).']);
arrival = zeros(1,N);
arrival(sorted) = n+(1:N);
[~,byName] = sort(keys);
lexical = zeros(n,1);
lexical(byName) = 1:n;
[~,priority] = sortrows([double([inbound.dueS]).' lexical]);
priority = priority.';
bad = strings(1,N);
for carton = 1:N
    bad(carton) = rap.inspectBox(map,boxes(carton));
end
[pids,sequence,parent] = palletIndex(orders,plans,boxes,owner,ids,bad);
require(~isempty(log) && numel(unique(ids))==N && numel(unique(pids))==numel(pids),'identities');
serial = eventNumbers(log,traffic);
where = strings(1,N);
since = NaN(1,N);
known = false(1,n);
released = false(1,n);
finished = false(1,n);
count = zeros(size(pids));
convey = NaN(size(pids));
out = false(size(pids));
loaded = false(size(pids));
shipped = false(size(pids));
lane = zeros(1,2);
waiting = [];
admission = [];
carry = zeros(1,size(map.robots,1));
position = map.robots;
available = zeros(size(carry));
pickSource = strings(size(carry));
nextSwap = NaN;
armFree = 0;
ready = t.truckS-t.openS;
depart = NaN;
truck = [];
nextLoad = [];
nextId = [];
for k = 1:numel(log)
    r = log(k);
    now = r.timeS;
    require(now >= 0 && now <= t.limitS && fix(now)==now,'clock');
    % Construct every expected column independently, including unused identifiers.
    robot = "";
    box = "";
    pid = "";
    order = "";
    place = "";
    outcome = "done";
    kind = "";
    if traffic && (r.type=="RobotFailure" || r.type=="RobotRecovery")
        robot = r.robotId;
        require(any(robot=="R"+string(1:numel(carry))),'robot identity');
    elseif r.type == "OrderArrival"
        m = serial(k);
        require(m<=n && ~known(m) && now==inbound(m).knownS,'order arrival');
        order = keys(m);
        known(m) = true;
    elseif r.type == "BoxArrival"
        i = find(arrival==serial(k),1);
        require(~isempty(i) && where(i)=="" && times(i)==now,'box arrival');
        box = ids(i);
        order = keys(owner(i));
        place = "IN-1";
        if nnz(where=="IN-2") < nnz(where=="IN-1")
            place = "IN-2";
        end
        outcome = bad(i);
        if outcome==""
            outcome = "accepted";
        end
        where(i) = place;
        since(i) = now;
    else
        kind = r.kind;
        switch kind
            case {"Pick","Drop"}
                transfer();
            case {"Place","NewPallet","Convey"}
                stationTask();
            case {"TruckReady","Load","Depart"}
                truckTask();
            otherwise
                error('rap:WarehouseAudit','Unknown task.');
        end
    end
    require(isequal([r.kind r.robotId r.boxId r.palletId r.orderId r.place r.outcome], ...
        [kind robot box pid order place outcome]),'log columns');
    if k < numel(log) && log(k+1).timeS == now
        continue
    end
    admit();
end
require(all(known) && all(finished) && all(shipped) && all(~loaded) && ...
    all(isnan(convey)) && isnan(ready) && isnan(depart) && isnan(nextSwap) && ...
    ~any(carry) && all(where(bad~="")=="HOLD"),'incomplete replay');
for deck = 1:numel(pids)
    require(all(where(sequence{deck})==pids(deck)),'final destination');
end

    function transfer()
        i = find(ids==r.boxId,1);
        j = find(("R"+string(1:numel(carry)))==r.robotId,1);
        require(~isempty(i) && ~isempty(j),'robot or box');
        box = ids(i);
        robot = "R"+string(j);
        if kind == "Pick"
            at = find(map.names==where(i),1);
            require(carry(j)==0 && ~isempty(at) && ...
                (startsWith(where(i),"IN-") || startsWith(where(i),"S")),'pickup ownership');
            source = map.stops(at,:);
            travel = map.travel(position(j,:),source)*t.cellS;
            earliest = max(available(j),since(i))+travel;
            if traffic
                % A returning robot can travel before a box arrives.
                earliest = max(available(j)+travel,since(i));
            end
            require(now >= earliest+t.pickS,'pickup time');
            carry(j) = i;
            position(j,:) = source;
            pickSource(j) = where(i);
            place = robot;
        else
            require(carry(j)==i && where(i)==robot,'drop ownership');
            place = r.place;
            at = find(map.names==place,1);
            require(~isempty(at),'drop address');
            dest = map.stops(at,:);
            earliest = since(i)+map.travel(position(j,:),dest)*t.cellS+t.dropS;
            require(now==earliest || (traffic && now>earliest),'drop time');
            if bad(i) ~= ""
                require(place=="HOLD",'reject destination');
                outcome = bad(i);
            else
                require(~any(where==place),'occupied destination');
                if startsWith(place,"S")
                    require(startsWith(pickSource(j),"IN-") && ...
                        boxes(i).heightMm<=map.slots(at-2).clearMm,'rack clearance or source');
                else
                    require(startsWith(place,"F"),'staging address');
                    p = lane(str2double(extractBetween(place,2,2)));
                    require(p>0 && ismember(i,sequence{p}(count(p)+1:min(end,count(p)+6))), ...
                        'staging window');
                end
            end
            carry(j) = 0;
            position(j,:) = dest;
            available(j) = now;
        end
        since(i) = now;
        where(i) = place;
    end

    function stationTask()
        switch kind
            case "Place"
                require(~isempty(admission) && isnan(nextSwap),'occupied arm');
                p = admission(1);
                i = sequence{p}(count(p)+1);
                line = find(lane==p,1);
                require(startsWith(where(i),"F"+string(line)+"-") && ...
                    now==max(armFree,since(i))+t.placeS,'packing sequence or duration');
                box = ids(i);
                pid = pids(p);
                place = pid;
                where(i) = place;
                count(p) = count(p)+1;
                armFree = now;
                if count(p)==numel(sequence{p})
                    outcome = "closed";
                    nextSwap = now+t.swapS;
                    convey(p) = now+t.conveyS;
                    lane(line) = 0;
                    admission(1) = [];
                end
            case "NewPallet"
                require(now==nextSwap,'empty pallet time');
                nextSwap = NaN;
                armFree = now;
            case "Convey"
                p = find(pids==r.palletId,1);
                require(~isempty(p) && now==convey(p),'conveyor time');
                pid = pids(p);
                place = "OUT";
                convey(p) = NaN;
                out(p) = true;
        end
    end

    function truckTask()
        switch kind
            case "TruckReady"
                require(now==ready && isempty(truck) && isnan(depart),'truck schedule');
                if now==t.truckS-t.openS
                    require(serial(k)==n+N+1,'first truck ID');
                end
                for rankIndex = priority
                    group = find(parent==rankIndex);
                    if isempty(group) || ~all(out(group))
                        continue
                    end
                    if (numel(truck)+numel(group))*t.loadS > t.openS
                        break
                    end
                    truck = [truck group];
                end
                nextLoad = now+(1:numel(truck))*t.loadS;
                nextId = truck;
                depart = now+t.openS;
                ready = NaN;
            case "Load"
                require(~isempty(nextLoad) && now==nextLoad(1),'load timing');
                p = nextId(1);
                pid = pids(p);
                place = "TRUCK";
                require(out(p) && ~loaded(p) && ~shipped(p),'load eligibility');
                loaded(p) = true;
                out(p) = false;
                nextLoad(1) = [];
                nextId(1) = [];
            case "Depart"
                require(now==depart && isempty(nextLoad) && all(loaded(truck)),'premature departure');
                shipped(truck) = true;
                loaded(truck) = false;
                finished(parent(truck)) = true;
                truck = [];
                depart = NaN;
                if ~all(finished)
                    ready = now+t.truckS-t.openS;
                end
        end
    end

    function admit()
        % Infer lane admissions from the inputs, finished work and arrival history.
        while any(lane==0)
            if isempty(waiting)
                due = priority(known(priority) & ~released(priority));
                eligible = due(arrayfun(@(m) all(where(owner==m)~=""),due));
                if isempty(eligible)
                    break
                end
                m = eligible(1);
                released(m) = true;
                waiting = find(parent==m);
                if isempty(waiting)
                    finished(m) = true;
                    continue
                end
            end
            lane(find(lane==0,1)) = waiting(1);
            admission(end+1) = waiting(1);
            waiting(1) = [];
        end
    end
end

function [pids,sequence,parent] = palletIndex(orders,plans,boxes,owner,ids,bad)
pids = strings(1,0);
sequence = {};
parent = [];
for m = 1:numel(orders)
    eligible = owner == m & bad == "";
    if ~any(eligible)
        require(isempty(plans{m}),'unexpected pallet plan');
        continue
    end
    original = orders(m);
    original.boxes = boxes(eligible);
    require(isempty(rap.checkPlan(original,plans{m})),'invalid planned layout');
    for p = plans{m}.pallets
        pids(end+1) = p.palletId;
        parent(end+1) = m;
        [~,members] = ismember(p.boxIds,ids);
        sequence{end+1} = members;
    end
end
end

function serial = eventNumbers(log,traffic)
serial = str2double(extractAfter([log.eventId],"ev-"));
validIds = isequal(sort(serial),1:numel(log));
if traffic
    validIds = all(serial>=1 & serial<=999999) && numel(unique(serial))==numel(log);
end
require(validIds && isequal([log.eventId],compose("ev-%06d",serial)), ...
    'event identity or missing event');
types = ["TaskCompletion" "BoxArrival" "OrderArrival"];
if traffic
    types = ["TaskCompletion" "RobotFailure" "RobotRecovery" "BoxArrival" "OrderArrival"];
end
[found,priorityCode] = ismember([log.type],types);
require(all(found) && issortedrows([[log.timeS].' priorityCode.' serial.']),'event order');
end

function require(ok,reason)
if ~ok
    error('rap:WarehouseAudit','Mismatch in %s.',reason);
end
end
