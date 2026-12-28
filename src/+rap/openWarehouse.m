function W = openWarehouse(map,inbound,options)
%OPENWAREHOUSE Initialize the station resources and schedule all external input.
if nargin < 3
    options = struct();
end
must(isstruct(options) && isscalar(options) && isstruct(inbound) && isrow(inbound) && ...
    ~isempty(inbound) && all(isfield(inbound,{'order','knownS','dueS','arrivalS'})));
robots = 3;
count = numel(map.slots);
planner = @rap.warehousePlan;
if isfield(options,'robots')
    robots = options.robots;
end
if isfield(options,'slotCount')
    count = options.slotCount;
end
if isfield(options,'planner')
    planner = options.planner;
end
must(integer(robots) && isscalar(robots) && robots >= 1 && robots <= size(map.robots,1));
must(integer(count) && isscalar(count) && count <= numel(map.slots) && isa(planner,'function_handle'));
if isfield(options,'heavyZone')
    must(islogical(options.heavyZone) && isscalar(options.heavyZone));
    if options.heavyZone
        map = rap.heavyMap(map);
    end
end
W.map = map;
W.timeS = 0;
W.planner = planner;
W.slotCount = double(count);
W.serial = 0;
W.events = repmat(struct('eventId',"",'timeS',0,'type',"",'payload',struct()),1,0);
W.log = repmat(struct('eventId',"",'timeS',0,'type',"",'kind',"",'robotId',"",'boxId',"", ...
    'palletId',"",'orderId',"",'place',"",'outcome',""),1,0);
W.jobs = repmat(struct('kind',"",'robot',0,'boxId',"",'fromCell',[],'toCell',[], ...
    'assignedS',0,'pickedS',NaN,'droppedS',NaN,'fromPlace',"",'toPlace',""),1,0);
W.pallets = repmat(struct('palletId',"",'orderId',"",'state',"Open",'boxIds',strings(1,0), ...
    'totalWeightKg',0,'topMm',0),1,0);
W.orders = repmat(struct('orderId',"",'state',"Expected",'palletIds',strings(1,0), ...
    'releaseS',NaN,'closedS',NaN,'shippedS',NaN,'dueS',0),1,numel(inbound));
W.known = false(size(W.orders));
W.plans = cell(size(W.orders));
W.members = cell(size(W.orders));
W.owner = zeros(1,0);
arrivals = zeros(1,0);
for m = 1:numel(inbound)
    entry = inbound(m);
    o = entry.order;
    must(isstruct(o) && isscalar(o) && all(isfield(o,{'orderId','boxes'})) && label(o.orderId) && ...
        isstruct(o.boxes) && isvector(o.boxes) && ~isempty(o.boxes));
    must(integer(entry.dueS) && isscalar(entry.dueS) && integer(entry.knownS) && isscalar(entry.knownS) && ...
        integer(entry.arrivalS) && isequal(size(entry.arrivalS),[1 numel(o.boxes)]));
    for b = reshape(o.boxes,1,[])
        must(isfield(b,'boxId') && label(b.boxId) && isequal(b.orderId,o.orderId));
    end
    W.orders(m).orderId = o.orderId;
    W.orders(m).dueS = double(entry.dueS);
    W.members{m} = numel(arrivals)+(1:numel(o.boxes));
    W.owner(W.members{m}) = m;
    arrivals = [arrivals double(entry.arrivalS)];
    parts{m} = reshape(o.boxes,1,[]);
    W = rap.warehouseEvent(W,double(entry.knownS),"OrderArrival",o.orderId);
end
W.headers = rmfield([inbound.order],'boxes');
W.boxes = [parts{:}];
W.ids = [W.boxes.boxId];
n = numel(W.ids);
must(numel(unique(W.ids)) == n && numel(unique([W.orders.orderId])) == numel(W.orders));
[~,lex] = sort([W.orders.orderId]);
ranks = zeros(numel(lex),1);
ranks(lex) = 1:numel(lex);
[~,rank] = sortrows([[W.orders.dueS].' ranks]);
W.priority = rank.';
for i = 1:n
    W.boxes(i).positionFrame = "Unknown";
    W.boxes(i).rotationDeg = NaN;
    W.boxes(i).arrived = false;
    W.boxes(i).place = "";
    W.boxes(i).handoff = "";
end
[~,idx] = sortrows([arrivals.' (1:n).']);
W.arrivalOrder = idx.';
for i = W.arrivalOrder
    W = rap.warehouseEvent(W,arrivals(i),"BoxArrival",W.ids(i));
end
W = rap.warehouseEvent(W,map.time.truckS-map.time.openS,"TruckReady");
W.robotCells = map.robots(1:robots,:);
W.robotJobs = zeros(1,robots);
W.assigned = zeros(1,n);
W.shelf = zeros(1,numel(map.slots));
W.feed = zeros(1,size(map.lanes,1));
W.lanes = zeros(1,map.armCount);
W.waiting = zeros(1,0);
W.sequence = cell(1,0);
W.outbound = false(1,0);
W.xyz = NaN(n,3);
W.rotation = NaN(1,n);
W.armBusy = false;
W.peakStored = 0;
W.peakInbound = 0;
if isfield(options,'traffic')
    must(islogical(options.traffic) && isscalar(options.traffic));
end
traffic = isfield(options,'traffic') && options.traffic;
if isfield(options,'stops')
    must(traffic);
end
if traffic
    W.traffic = true;
    W.paths = num2cell(W.robotCells,2).';
    W.failed = false(size(W.robotJobs));
    W.pickDue = NaN(size(W.robotJobs));
    W.dropDue = NaN(size(W.robotJobs));
    W.reroutes = 0;
    W.resetRoutes = false;
    W.stops = zeros(0,3);
    if isfield(options,'stops')
        stops = options.stops;
        must(integer(stops) && ismatrix(stops) && (size(stops,2)==3 || isequal(size(stops),[0 0])));
        if ~isempty(stops)
            must(all(stops(:,1)>=1 & stops(:,1)<=robots & stops(:,3)>=1));
            W.stops = sortrows(double(stops),[2 1]);
        end
    end
    last = -Inf(size(W.robotJobs));
    for row = W.stops.'
        r = row(1);
        id = "R"+string(r);
        must(row(2)>last(r));
        last(r) = row(2)+row(3);
        W = rap.warehouseEvent(W,row(2),"RobotFailure","","",id);
        W = rap.warehouseEvent(W,last(r),"RobotRecovery","","",id);
    end
end
if isfield(options,'feedLimit')
    width = options.feedLimit;
    must(integer(width) && isscalar(width) && width>=2 && width<=map.feedCount);
    W.map.feedCount = double(width);
    W.map.feeds = map.feeds(:,1:width);
    W.map.feedNames = map.feedNames(:,1:width);
end
if isfield(options,'jitter')
    spec = options.jitter;
    must(traffic && isstruct(spec) && isscalar(spec) && ...
        isequal(sort(fieldnames(spec)),{'maxS';'seed'}) && ...
        integer(spec.seed) && isscalar(spec.seed) && spec.seed>=1 && spec.seed<=4294944442 && ...
        integer(spec.maxS) && isscalar(spec.maxS) && spec.maxS<=flintmax-1);
    if spec.maxS>0
        W.map.jitter = spec;
        W.jitter = struct('pool',floor((1+double(spec.maxS))*rap.seededUniform(8*n,spec.seed)), ...
            'padding',zeros(1,robots),'service',zeros(0,8));
    end
end
if isfield(options,'arm')
    must(traffic && isa(options.arm,'function_handle') && isscalar(options.arm));
end
dual = false;
if isfield(options,'twoArms')
    must(traffic && islogical(options.twoArms) && isscalar(options.twoArms));
    dual = options.twoArms;
end
if map.layout=="islands"
    must(dual && traffic);
end
if isfield(options,'labels')
    must(dual);
end
if dual && ~isfield(options,'recalls')
    options.recalls = struct('boxId',{},'timeS',{});
end
if isfield(options,'recalls')
    requests = options.recalls;
    must(traffic && (isempty(requests) || (isstruct(requests) && isrow(requests) && ...
        all(isfield(requests,{'boxId','timeS'})))));
    if isempty(requests) && ~dual
        W = rap.openChanges(W,inbound,options);
        W = rap.prioritySetup(W,inbound,options);
        W = rap.openCart(W,inbound,options);
        W = rap.openFaults(W,options);
        W = rap.openBattery(W,options);
        W = rap.openSupply(W,inbound,options);
        return
    end
    previous = 0;
    for a = requests
        must(label(a.boxId) && integer(a.timeS) && isscalar(a.timeS));
        i = find(W.ids==a.boxId,1);
        must(~isempty(i) && a.timeS>=previous && a.timeS>=inbound(W.owner(i)).knownS);
        previous = double(a.timeS);
        W = rap.warehouseEvent(W,previous,"RecallRequest",a.boxId);
    end
    W.arm = @rap.warehouseArm;
    if isfield(options,'arm')
        W.arm = options.arm;
    end
    W.requests = repmat(struct('boxId',"",'timeS',0,'stage',"",'state',"",'endedS',NaN,'deferred',false),1,0);
    W.deckLog = repmat(struct('timeS',0,'palletId',"",'why',"",'stacked',0,'boxes',struct([])),1,0);
    W.armCalls = repmat(struct('timeS',0,'palletId',"",'wanted',strings(1,0),'reply',struct()),1,0);
    W.request = zeros(1,n);
    W.processed = false(1,n);
    W.returning = false(1,n);
    W.loading = false(1,0);
    W.cancelled = false(1,0);
    W.placing = 0;
    W.stand = 0;
    W.take = [];
    W.departures = zeros(size(W.orders));
    W.metrics = struct('earlyRuns',0,'finalRuns',0,'failedRuns',0,'armS',0, ...
        'extraPallets',0,'cancelledPallets',0,'cancelledLoads',0);
    W.pallets = repmat(struct('palletId',"",'orderId',"",'state',"Open",'boxIds',strings(1,0), ...
        'totalWeightKg',0,'topMm',0,'needsHuman',false),1,0);
end
if dual
    W.twoArms = true;
    W.labels = strings(1,n);
    if isfield(options,'labels')
        entries = options.labels;
        must(isstruct(entries) && (isrow(entries) || isequal(size(entries),[0 0])) && ...
            all(isfield(entries,{'boxId','problem'})));
        for entry = entries
            must(label(entry.boxId) && label(entry.problem) && ...
                any(entry.problem==["unreadable" "mismatch"]));
            i = find(W.ids==entry.boxId,1);
            must(~isempty(i) && W.labels(i)=="");
            W.labels(i) = entry.problem;
        end
    end
    W.armCalls = struct('timeS',{},'palletId',{},'wanted',{},'reply',{},'arm',{});
    W.arms = repmat(struct('mode',"Idle",'p',0,'i',0),1,map.armCount);
    W.armStats = repmat(struct('placed',0,'scans',0,'setAside',0,'busyS',0),1,map.armCount);
    W.badScans = zeros(size(W.arms));
    W.attempts = zeros(1,n);
    W.qStock = repmat(struct('number',1,'geometry',zeros(0,6),'mass',0),1,map.armCount);
    W.qPlan = repmat(struct('boxId',"",'reason',"",'timeS',NaN,'palletId',"", ...
        'xyzMm',zeros(1,3),'rotationDeg',0),1,n);
    W.problems = W.qPlan(1:0);
    W.metrics.splitPallets = 0;
    W.metrics.boarded = 0;
    W.reworked = false(1,0);
    W.admissions = zeros(1,0);
    if map.layout=="islands"
        W = rap.openIslands(W);
    end
end
W = rap.openChanges(W,inbound,options);
W = rap.prioritySetup(W,inbound,options);
W = rap.openCart(W,inbound,options);
W = rap.openFaults(W,options);
W = rap.openBattery(W,options);
W = rap.openSupply(W,inbound,options);
end

function ok = integer(x)
ok = isnumeric(x) && isreal(x) && all(isfinite(x) & x >= 0 & fix(x) == x,'all');
end

function ok = label(x)
ok = isstring(x) && isscalar(x) && ~ismissing(x) && strlength(strip(x)) > 0;
end

function must(valid)
if ~valid
    error('rap:WarehouseInput','Invalid warehouse options, identities or integer times.');
end
end
