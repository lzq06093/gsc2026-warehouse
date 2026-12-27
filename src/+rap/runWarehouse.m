function W = runWarehouse(map,inbound,options)
%RUNWAREHOUSE Complete the entire earliest batch before dispatching once.
if nargin < 3
    options = struct();
end
W = rap.openWarehouse(map,inbound,options);
while ~isempty(W.events) || (isfield(W,'power') && any(W.power.forced))
    if isfield(W,'power')
        W = rap.batteryTick(W);
    end
    times = [W.events.timeS];
    now = min(times);
    if now > map.time.limitS
        error('rap:WarehouseStalled','The event horizon was exceeded.');
    end
    batch = rap.sortEvents(W.events(times == now));
    W.events(times == now) = [];
    if isfield(W,'fault')
        batch = rap.faultActions(batch);
    end
    for e = batch
        W = rap.applyWarehouse(W,e);
    end
    W = rap.decideWarehouse(W);
end
if isfield(W,'power')
    W.batteryLog.final = rap.batteryReport(W);
end
if isfield(W,'traffic')
    W.paths = rap.robotTracks(W);
end
if isfield(options,'oversize')
    W.oversize = rap.oversizeCollect(W,inbound,options.oversize);
end
end
