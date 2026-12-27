function issues = auditTraffic(map,W)
%AUDITTRAFFIC Inspect final tracks independently of event dispatch and routing.
issues = strings(0,1);
try
    stops = W.stops;
    retire = Inf(size(W.paths));
    if isfield(map,'outages')
        retire = W.faultLog.retiredAt(1:numel(W.paths));
        for incident = map.outages
            if startsWith(incident.unit,"R")
                r = str2double(extractAfter(incident.unit,1));
                len = min(incident.lengthS,W.timeS-incident.startS);
                if len>0
                    stops(end+1,:) = [r incident.startS len];
                end
            end
        end
    end
    check(map,W.paths,W.jobs,stops,W.timeS,retire);
    require(~isfield(map,'express') || isfield(W,'cartTrace'),'missing express trace');
    if isfield(W,'cartTrace')
        if ~isfield(map,'express')
            map = rap.expressMap(rap.heavyMap(map));
        end
        if isfield(map,'outages')
            map.endCart = W.faultLog.retiredAt(map.faultUnits=="E1");
            map.endRobot = retire;
        end
        rap.auditCartTraffic(map,W.cartTrace,W.paths,W.timeS);
    end
catch ex
    issues(end+1,1) = string(ex.message);
end
end

function check(map,tracks,jobs,stops,last,retire)
n = numel(tracks);
require(iscell(tracks) && n>=1 && n<=size(map.robots,1),'fleet size');
require(isfinite(last) && last==fix(last) && last>=0,'end time');
require(isnumeric(stops) && ismatrix(stops) && (isempty(stops) || size(stops,2)==3) && ...
    all(isfinite(stops) & stops==fix(stops),'all'),'stop records');
disabled = false(last,n);
for row = stops.'
    r = row(1);
    from = row(2);
    until = from+row(3);
    require(r>=1 && r<=n && from>=0 && until>from && until<=last,'stop interval');
    disabled(from+1:until,r) = true;
end
cells = zeros(last+1,n);
for r = 1:n
    p = tracks{r};
    require(isnumeric(p) && isequal(size(p),[last+1 2]) && ...
        all(p==fix(p) & p>=1 & p<=[map.width map.height],'all'),'track extent');
    require(isequal(p(1,:),map.robots(r,:)),'start cell');
    cells(:,r) = sub2ind(size(map.walkable),p(:,2),p(:,1));
    require(all(map.walkable(cells(:,r))),'blocked cell');
    foreign = map.robots((1:size(map.robots,1))~=r,:);
    require(~any(ismember(p,foreign,'rows')),'reserved home');
    step = sum(abs(diff(p,1,1)),2);
    require(all(step<=1),'jump');
    if map.layout=="islands"
        from = p(1:end-1,:);
        dy = diff(p(:,2));
        blocked = (ismember(from(:,1),[5 16]) & from(:,2)>=3 & from(:,2)<=11 & dy==1) | ...
            (ismember(from(:,1),[7 18]) & from(:,2)>=4 & from(:,2)<=12 & dy==-1);
        require(~any(blocked),'wrong-way travel');
    end
    require(~any(step(disabled(:,r))),'motion during failure');
    if isfield(map,'outages')
        for block = map.closures
            rows = block.startS+1:min([last retire(r) block.startS+block.lengthS]);
            moving = rows(step(rows)>0);
            require(~any(ismember(p(moving+1,:),block.cells,'rows')),'entry into closure');
        end
        if isfinite(retire(r))
            require(~any(step(retire(r)+1:end)),'retired robot moved');
        end
    end
    for other = 1:r-1
        until = min([last retire(r) retire(other)]);
        require(~any(cells(1:until+1,r)==cells(1:until+1,other)) && ...
            ~any(cells(1:until,r)==cells(2:until+1,other)) && ...
            ~any(cells(2:until+1,r)==cells(1:until,other)),'shared step endpoint');
    end
end
available = zeros(1,n);
for a = jobs
    r = a.robot;
    times = [a.assignedS a.pickedS a.droppedS];
    require(all(isfinite(times) & times==fix(times)) && r>=1 && r<=n && ...
        a.assignedS>=available(r) && a.pickedS>=a.assignedS+map.time.pickS && ...
        a.droppedS>=a.pickedS+map.time.dropS && a.droppedS<=last,'job timing');
    require(a.assignedS<retire(r) && ~disabled(a.assignedS+1,r),'assignment during outage');
    dwell(tracks{r},disabled(:,r),a.fromCell,a.pickedS,map.time.pickS);
    dwell(tracks{r},disabled(:,r),a.toCell,a.droppedS,map.time.dropS);
    available(r) = a.droppedS;
end
end

function dwell(path,stopped,cell,done,seconds)
start = done-seconds;
require(all(path(start+1:done+1,:)==cell,'all'),'short pickup or drop');
require(~any(stopped(start+1:done)),'handling during failure');
end

function require(valid,why)
if ~valid
    error('rap:TrafficAudit','Invalid traffic evidence: %s.',why);
end
end
