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
W.lanes = zeros(1,2);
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
if isfield(options,'arm')
    must(traffic && isa(options.arm,'function_handle') && isscalar(options.arm));
end
if isfield(options,'recalls')
    requests = options.recalls;
    must(traffic && (isempty(requests) || (isstruct(requests) && isrow(requests) && ...
        all(isfield(requests,{'boxId','timeS'})))));
    if isempty(requests)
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
