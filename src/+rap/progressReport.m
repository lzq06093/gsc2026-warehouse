function v = progressReport(W)
%PROGRESSREPORT Replay transactions and actual tracks. No routing or dispatch.
m = W.map;
log = W.log;
t = [log.timeS];
last = W.timeS;
n = numel(W.paths);
paths = rap.robotTracks(W);
skip = false(last,1);
moving = 0;
if isfield(m,'battery')
    q = rap.batteryProfile(m,paths);
    skip = any(diff(q)>0,2);
end
for r = 1:n
    steps = any(diff(paths{r},1,1),2);
    ends = [log.robotId]=="R"+string(r) & ismember([log.kind],["Pick" "Drop"]);
    breaks = unique([0 t(ends) last]);
    for h = 2:numel(breaks)
        part = steps(breaks(h-1)+1:breaks(h));
        moving = max([moving;diff(find([true;~part;true]))-1]);
    end
end
machines = unique(string({log.robotId}));
for u = machines(machines~="")
    stopped = NaN;
    for e = log([log.robotId]==u)
        if e.type=="RobotFailure"
            if isnan(stopped)
                stopped = e.timeS;
            end
        elseif e.type=="RobotRecovery" || e.kind=="Rescue"
            if ~isnan(stopped)
                skip(stopped+1:e.timeS) = true;
                stopped = NaN;
            end
        elseif any(e.kind==["ManualRack" "ManualStore"])
            skip(max(1,e.timeS-m.time.manualS+1):e.timeS) = true;
        end
    end
    if ~isnan(stopped)
        skip(stopped+1:end) = true;
    end
end
actions = ["Unload" "Pick" "Drop" "Shelve" "Retrieve" "Sort" "Place" "Return" "Fetch" ...
    "Collect" "CartSwap" "Convey" "Load" "Depart" "ManualRack" "ManualStore"];
ids = W.ids;
[~,box] = ismember([log.boxId],ids);
keys = [W.orders.orderId];
robots = "R"+string(1:n);
known = false(size(keys));
waiting = false(size(ids));
places = strings(size(ids));
closed = strings(1,0);
ready = false(last,1);
progress = false(last,1);
active = false;
begin = 0;
fifo = repmat({strings(1,0)},size(m.queueNames));
at = 0;
for j = 1:numel(log)
    e = log(j);
    if e.timeS>at
        ready(at+1:e.timeS) = active;
        at = e.timeS;
    end
    i = box(j);
    changed = false;
    if e.type=="OrderArrival"
        known(keys==e.orderId) = true;
    elseif e.kind=="Rescue"
        for entry = W.faultLog.handling
            fields = split(entry,"|");
            if fields(1)==string(at) && fields(2)==e.robotId
                places(ids==fields(3)) = fields(4);
                changed = true;
            end
        end
    elseif e.type=="BoxArrival" || ismember(e.kind,actions)
        if e.kind=="Depart"
            changed = any(places=="TRUCK");
            places(places=="TRUCK") = "SENT";
        elseif i
            places(i) = e.place;
            changed = true;
        elseif e.palletId~=""
            if e.kind=="Load"
                places(places==e.palletId) = "TRUCK";
            elseif e.kind=="Convey"
                closed(end+1) = e.palletId;
            elseif e.kind=="Fetch"
                closed(closed==e.palletId) = [];
            end
            changed = true;
        end
    end
    if changed && at<last
        progress(at+1) = true;
    end
    if j==numel(t) || t(j+1)>at
        waiting = ismember(places,[m.queueNames m.feedList m.names(1:numel(m.belts)) robots]);
        storage = ismember(places,[m.slots.slotId]) & known(W.owner);
        if isfield(W,'edit')
            storage(W.edit.kept) = false;
        end
        deck = contains(places,"-P") & ~startsWith(places,"Q") & ~ismember(places,closed);
        active = any(waiting | storage | deck);
    end
end
ready(at+1:last) = active;
best = 0;
span = 0;
for j = 1:last
    if progress(j)
        span = 0;
    end
    if ready(j) && ~skip(j)
        span = span+1;
        if span>best
            best = span;
            begin = j-span;
        end
    else
        span = 0;
    end
end
% Replay the winning instant independently, including FIFO order.
status = repmat("idle",1,n);
cargo = strings(1,n);
task = strings(1,n);
for job = W.jobs
    if job.assignedS<=begin && (~isfinite(job.droppedS) || begin<job.droppedS)
        task(job.robot) = job.boxId;
        status(job.robot) = "active";
    end
end
for e = log(t<=begin)
    robot = find(robots==e.robotId,1);
    if ~isempty(robot)
        if e.kind=="Rescue"
            status(robot) = "gone";
            cargo(robot) = "";
        elseif e.type=="RobotFailure" && status(robot)~="gone"
            status(robot) = "down";
        elseif e.type=="RobotRecovery" && status(robot)~="gone"
            status(robot) = "idle";
            if task(robot)~=""
                status(robot) = "active";
            end
        elseif e.kind=="Pick"
            cargo(robot) = e.boxId;
        elseif e.kind=="Drop"
            cargo(robot) = "";
        end
    end
    if e.kind=="Rescue"
        for entry = W.faultLog.handling
            fields = split(entry,"|");
            if fields(1)==string(e.timeS) && fields(2)==e.robotId
                update(fields(3),fields(4));
            end
        end
    elseif e.boxId~="" && (e.type=="BoxArrival" || ismember(e.kind,actions))
        update(e.boxId,e.place);
    end
end
cars = strings(1,n);
for r = 1:n
    cars(r) = join([robots(r) string(paths{r}(begin+1,:)) status(r) task(r) cargo(r)],"|");
end
belts = m.queueNames+"|";
for j = 1:numel(fifo)
    if ~isempty(fifo{j})
        belts(j) = belts(j)+join(fifo{j},",");
    end
end
unfinished = any(~ismember([W.orders.state],["Empty" "Shipped" "Cancelled"])) || any(waiting);
if isfield(W,'requests')
    unfinished = unfinished || any(isnan([W.requests.endedS]));
end
beyond = last>m.time.limitS || (~isempty(W.events) && min([W.events.timeS])>m.time.limitS);
v = struct('quietS',best,'startS',begin,'endS',begin+best,'movingS',moving, ...
    'flags',[isempty(W.events) && unfinished beyond best>=3600 moving>=3600], ...
    'robots',cars,'belts',belts);

    function update(id,place)
        for k = 1:numel(fifo)
            fifo{k}(fifo{k}==id) = [];
        end
        line = find(m.queueNames==place,1);
        if ~isempty(line)
            fifo{line}(end+1) = id;
        end
    end
end
