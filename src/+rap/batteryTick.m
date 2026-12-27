function W = batteryTick(W)
%BATTERYTICK Advance to the earliest real event or charging threshold.
cfg = W.map.battery;
p = W.power;
t = W.timeS;
if isempty(W.events)
    edge = W.map.time.limitS;
else
    edge = min([W.events.timeS]);
end
n = numel(p.level);
if edge<=t
    if isempty(W.events)
        error('rap:WarehouseStalled','Forced recharge did not finish.');
    end
    return
end
gone = false(1,n);
if isfield(W,'fault')
    gone = W.map.withdrawn;
end
% Evaluate only a bounded prefix. A threshold invalidates the unused future.
while t<edge
    dt = min(edge-t,ceil(cfg.capacity/cfg.rate));
    stopped = false(dt,n);
    parked = false(dt,n);
    for r = find(~gone)
        road = W.paths{r};
        home = all(road(min(t+(1:dt+1),size(road,1)),:)==W.map.robots(r,:),2);
        parked(:,r) = home(2:end);
        stopped(:,r) = home(1:end-1) & home(2:end) & ~W.failed(r);
    end
    step = (1+cfg.rate)*double(stopped)-1;
    step(:,gone) = 0;
    raw = p.level+cumsum(step,1);
    level = raw-cummax(max(0,raw-cfg.capacity),1);
    rise = [p.level;level(1:end-1,:)]<level;
    available = cummax(level>cfg.low,1) | ~p.warned;
    signal = ~parked & level<=cfg.low & available & ~gone;
    below = level<=cfg.floor & ~p.forced & ~gone;
    done = stopped & level>=cfg.high & p.forced;
    first = find(any(signal | below | done | level<=0,2),1);
    count = dt;
    if ~isempty(first)
        count = first;
    end
    t = t+count;
    p.level = level(count,:);
    if any(p.level<=0)
        error('rap:BatteryEmpty','A robot ran out of charge at second %g.',t);
    end
    p.minimum = min(p.minimum,min(level(1:count,:),[],1));
    p.seconds = p.seconds+sum(rise(1:count,:),1);
    p.sessions = p.sessions+sum(rise(1:count,:) & ~[p.plug;rise(1:count-1,:)],1);
    p.plug = rise(count,:);
    p.warned = (p.warned & ~any(level(1:count,:)>cfg.low,1)) | signal(count,:);
    if isempty(first)
        continue
    end
    for r = find(signal(count,:) | below(count,:) | done(count,:))
        type = "TaskCompletion";
        label = "ReserveCheck";
        if signal(count,r)
            type = "LowBattery";
            label = "";
        elseif done(count,r)
            label = "ChargeReady";
        end
        W.serial = W.serial+1;
        a = struct('battery',true,'robotId',"R"+string(r),'kind',label);
        W.events(end+1) = struct('eventId',compose("ev-%06d",W.serial),'timeS',t,'type',type,'payload',a);
    end
    break
end
if isempty(W.events)
    error('rap:WarehouseStalled','No recharge completion within horizon.');
end
W.power = p;
end
