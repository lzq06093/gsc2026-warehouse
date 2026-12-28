function auditJitter(m,opts,ids,events,jobs,paths,service,reroutes)
%AUDITJITTER Check actual dated receipts without invoking routing or dispatch.
limit = size(m.lanes,1)/m.armCount;
if isfield(opts,'feedLimit')
    limit = opts.feedLimit;
end
require(m.feedCount==limit && size(m.feeds,2)==limit,'Feed','Capacity');
allFeeds = m.names(startsWith(m.names,"F"));
addresses = reshape(allFeeds,[],m.armCount).';
permitted = addresses(:,1:limit);
require(isequal(m.feedNames,permitted) && isequal(allFeeds(m.feeds),permitted),'Feed','Address prefix');
visits = [string({jobs.fromPlace}) string({jobs.toPlace}) string({events.place})];
require(all(ismember(visits(startsWith(visits,"F")),permitted)),'Feed','Position outside lane prefix');
waits = events([events.kind]=="ServiceWait");
if ~isfield(opts,'jitter') || opts.jitter.maxS==0
    require(isempty(service) && isempty(waits),'Jitter','Unexpected overrun');
    return
end
require(size(service,2)==8 && all(isfinite(service) & fix(service)==service,'all'),'Jitter','Receipt dimensions');
a = opts.jitter;
draw = rap.seededUniform(8*numel(ids),a.seed);
box = service(:,1);
purpose = service(:,2);
leg = service(:,3);
unit = service(:,4);
at = service(:,6);
delay = service(:,7);
key = service(:,8);
require(all(box>=1 & box<=numel(ids) & purpose>=1 & purpose<=4 & ismember(leg,[1 2]) & ...
    unit>=1 & unit<=numel(paths)) && issorted(at),'Jitter','Task index');
require(isequal(key,8*box+2*purpose+leg-10) && ...
    isequal(delay,floor((1+double(a.maxS))*draw(key))),'Jitter','Task draw');
extra = delay>0;
require(isequal(reshape([waits.timeS],[],1),at(extra)) && ...
    isequal(string({waits.boxId}),reshape(ids(box(extra)),1,[])) && ...
    isequal(string({waits.robotId}),"R"+string(unit(extra)).'),'Jitter','Observation clock');
rising = [at(extra);at(extra)+delay(extra)];
external = any([events.type]=="RobotFailure") || any([events.type]=="RecallRequest") || ...
    isfield(m,'outages') || isfield(m,'express') || isfield(m,'changes');
if ~external
    require(reroutes==numel(unique(rising)),'Jitter','Missing route reset');
end
ledger = false(numel(jobs),2);
assigned = [jobs.assignedS];
robot = [jobs.robot];
faults = events([events.type]=="RobotFailure");
roles = ["Store" "Supply" "Return" "Reject"];
for k = 1:numel(at)
    h = leg(k);
    r = unit(k);
    last = at(k)+delay(k);
    j = find(assigned==service(k,5) & robot==r,1);
    failure = ~isempty(faults) && any(string({faults.robotId})=="R"+string(r) & ...
        [faults.timeS]>=at(k) & [faults.timeS]<last);
    if failure
        continue
    end
    require(~isempty(j) && ~ledger(j,h),'Jitter','Missing or repeated job');
    job = jobs(j);
    require(job.boxId==ids(box(k)) && (job.kind==roles(purpose(k)) || ...
        (external && job.kind=="Return" && h==1)),'Jitter','Changed task');
    if h==1
        begin = at(k)-m.time.pickS;
        place = job.fromCell;
        correct = last==job.pickedS && begin>=job.assignedS;
    else
        begin = at(k)-m.time.dropS;
        place = job.toCell;
        correct = last==job.droppedS && begin>=job.pickedS;
    end
    require(correct && last<size(paths{r},1) && all(paths{r}(begin+1:last+1,:)==place,'all'), ...
        'Jitter','Dwell or service completion');
    ledger(j,h) = true;
end
require(all(ledger,'all'),'Jitter','Omitted handling');
end

function require(ok,kind,what)
if ~ok
    error(['rap:' kind 'Audit'],'%s',what);
end
end
