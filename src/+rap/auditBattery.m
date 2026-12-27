function issues = auditBattery(m,paths,jobs,log,tr)
%AUDITBATTERY Recompute energy, alerts, job feasibility and access to charging.
% Only the schedules, tracks and job records generate expectations. Compare
% the observations in log and tr without trusting the controller counters.
issues = strings(0,1);
try
    check(m,paths,jobs,log,tr);
catch ex
    issues(end+1,1) = string(ex.message);
end
end

function check(m,paths,jobs,log,tr)
cfg = m.battery;
n = numel(paths);
t = [log.timeS];
ticks = unique(t);
last = ticks(end);
[level,home,retired,broken] = rap.batteryProfile(m,paths);
need(size(level,1)==last+1 && size(level,2)==n,'time coverage');
need(all(level>0 & level<=cfg.capacity & level==fix(level),'all'),'empty or invalid energy');
need(isequal(tr.snapshots,[ticks.' level(ticks+1,:)]),'charge or waiting time');
low = false(size(home));
for j = 1:n
    away = find(~home(:,j) & level(:,j)<=cfg.low & (0:last).'<=retired(j));
    connected = cumsum(level(:,j)>cfg.low);
    [~,ix] = unique(connected(away),'first');
    low(away(ix),j) = true;
end
kinds = string({log.kind});
names = string({log.robotId});
marked = [log.type]=="LowBattery";
need(nnz(marked)==nnz(low),'low event count');
for j = 1:n
    times = t(marked & names=="R"+j);
    need(isequal(times(:),reshape(find(low(:,j))-1,[],1)),'low event time');
end
% Reconcile the original assignments with completed trips and cancellations.
% Recall diversions keep their original dispatch destination for the reserve.
first = tr.starts;
endings = [jobs.droppedS tr.cancelled.endedS];
robot = [jobs.robot tr.cancelled.robot];
start = [jobs.assignedS tr.cancelled.assignedS];
ids = [jobs.boxId tr.cancelled.boxId];
need(numel(first)==numel(start),'unfinished assignment');
busy = false(numel(ticks),n);
begins = false(size(busy));
for k = 1:numel(first)
    a = first(k);
    j = a.robot;
    hit = find(robot==j & start==a.assignedS & ids==a.boxId);
    need(isscalar(hit) && endings(hit)>a.assignedS && endings(hit)<=last,'unfinished assignment');
    index = find(ticks==a.assignedS,1);
    need(~isempty(index) && ~begins(index,j) && ~busy(index,j),'duplicate assignment');
    if hit<=numel(jobs)
        job = jobs(hit);
        need(isequal(job.fromCell,a.fromCell) && (isequal(job.toCell,a.toCell) || ...
            (job.kind=="Return" && isequal(job.toCell,m.returns))),'assignment changed');
    else
        allowed = ([log.type]=="RobotFailure" | [log.type]=="OrderChange" | kinds=="Rescue");
        need(any(t==endings(hit) & allowed),'unjustified job abandonment');
    end
    need(enough(j,a.assignedS,a.fromCell,a.toCell),'insufficient route reserve');
    begins(index,j) = true;
    busy(ticks>a.assignedS & ticks<endings(hit),j) = true;
end
active = false(1,n);
watch = false(1,n);
holds = strings(1,0);
releases = strings(1,0);
seen = 0;
floorEvents = 0;
previous = 0;
for i = 1:numel(ticks)
    at = ticks(i);
    row = at+1;
    live = retired>at;
    for j = find(~active & retired>previous)
        spans = previous+1:min(at,retired(j));
        due = find(level(spans+1,j)<=cfg.floor & level(spans+1,j)<level(spans,j),1);
        if ~isempty(due)
            need(spans(due)==at,'missed emergency charge');
            if ~low(at+1,j)
                need(nnz(t==at & kinds=="ReserveCheck" & names=="R"+j)==1,'floor event time');
                floorEvents = floorEvents+1;
            end
        end
    end
    % All qualified urgent decisions between observed ticks must have a receipt.
    for j = find(active & retired>previous)
        ix = previous+1:min(at,retired(j));
        eligible = ix(level(ix+1,j)>=cfg.high & home(ix,j) & home(ix+1,j) & ~broken(ix,j));
        if retired(j)<=at
            need(isempty(eligible),'missed release before retirement');
            releases(end+1) = string(at)+"|R"+j+"|retired";
            active(j) = false;
        elseif ~isempty(eligible)
            need(eligible(1)==at && nnz(t==at & kinds=="ChargeReady" & names=="R"+j)==1,'release before high');
            releases(end+1) = string(at)+"|R"+j+"|ready";
            active(j) = false;
        end
        if ~busy(i,j)
            visits = find(home(ix,j),1);
            if ~isempty(visits)
                need(all(home(ix(visits):row,j)),'left home during lockout');
            end
        end
    end
    watch = (watch & ~any(level(previous+1:row,:)>cfg.low,1)) | low(row,:);
    value = level(row,:);
    % Floor entries have priority and override capacity. Ordinary admissions
    % are the least charged eligible robots, ordered by ID on an exact tie.
    floorOnly = find(live & value<=cfg.floor & ~active);
    regular = find(live & watch & ~active & value>cfg.floor & ~busy(i,:));
    for group = {floorOnly regular}
        waiting = group{1};
        while ~isempty(waiting)
            [~,k] = min(value(waiting));
            j = waiting(k);
            if value(j)<=cfg.floor
                why = "floor";
            elseif nnz(active)<cfg.together
                why = "low";
            else
                break
            end
            holds(end+1) = string(at)+"|R"+j+"|"+why;
            active(j) = true;
            waiting(k) = [];
        end
    end
    for denial = tr.denials(tr.denials(:,1)==at,:).'
        seen = seen+1;
        j = denial(2);
        need(~active(j) && ~busy(i,j) && live(j) && ...
            ~enough(j,at,denial(3:4).',denial(5:6).'),'unjustified forced charge');
        active(j) = true;
        holds(end+1) = string(at)+"|R"+j+"|reserve";
    end
    need(~any(begins(i,:) & active),'assignment during forced charging');
    previous = at;
end
need(nnz(kinds=="ReserveCheck")==floorEvents,'floor event count');
need(seen==size(tr.denials,1) && isequal(holds,tr.holds),'quota or low priority');
need(isequal(releases,tr.ready) && ~any(active) && nnz(kinds=="ChargeReady")== ...
    nnz(endsWith(releases,"|ready")),'release before high');
plug = diff(level)>0;
need(isequal(tr.final.last,level(end,:)) && isequal(tr.final.minimum,min(level,[],1)) && ...
    isequal(tr.final.seconds,sum(plug,1)) && isequal(tr.final.sessions, ...
    sum(diff([false(1,n);plug])==1,1)),'session accounting');

    function ok = enough(j,time,pick,drop)
        route = [paths{j}(time+1,:);pick;drop;m.robots(j,:)];
        indices = m.index(sub2ind(size(m.index),route(:,2),route(:,1)));
        d = sum(m.distance(sub2ind(size(m.distance),indices(1:3),indices(2:4))));
        needed = d*m.time.cellS+m.time.pickS+m.time.dropS+ceil(cfg.floor/2);
        ok = level(time+1,j)>=needed;
    end
end

function need(ok,why)
if ~ok
    error('rap:BatteryAudit','Invalid battery evidence: %s.',why);
end
end
