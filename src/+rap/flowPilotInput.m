function [in,opts,meta] = flowPilotInput(control,orders)
%FLOWPILOTINPUT Five order values, anonymous only. No reader or simulator.
m = rap.warehouseMap("islands");
t = m.time;
assert(isrow(orders) && numel(orders)==5,'rap:FlowPilot','Expected five orders.');
group = control(1);
seed = control(end);
s = control(8);
level = control(9);
stress = rap.stressLevels();
amount = stress(max(s,1),level+1);
ranks = (group-1)*numel(orders)+(1:numel(orders));
n = sum(arrayfun(@(o)numel(o.boxes),orders));
notice = control(7)*t.truckS*ceil((n*t.arrivalGapS+t.truckS)/t.truckS);
urgent = rap.seededOrder(numel(orders),seed+12);
in = repmat(struct('order',struct(),'arrivalS',[],'class',"normal",'knownS',notice,'dueS',0),1,numel(orders));
ids = strings(1,n);
base = 0;
for j = 1:numel(orders)
    o = orders(j);
    o.orderId = compose("O%02d",j);
    count = numel(o.boxes);
    for k = 1:count
        ids(base+k) = o.orderId+compose("-%03d",k);
        o.boxes(k).boxId = ids(base+k);
        o.boxes(k).orderId = o.orderId;
    end
    in(j).order = o;
    if s==4 && any(urgent(1:level)==j)
        in(j).class = "urgent";
    end
    in(j).arrivalS(rap.seededOrder(count,seed+j)) = t.arrivalGapS*(base+(1:count));
    in(j).dueS = notice+t.firstDueS+(j-1)*t.truckS;
    base = base+count;
end
opts = struct('traffic',true,'twoArms',true,'robots',control(4),'slotCount',numel(m.slots), ...
    'stops',zeros(0,3),'labels',struct('boxId',{},'problem',{}),'recalls',struct('boxId',{},'timeS',{}), ...
    'heavyZone',true,'priority',true,'supply',"fixed",'feedLimit',control(6),'planner',@rap.flowPilotPlan, ...
    'arm',@rap.flowPilotArm);
meta.control = control;
meta.plan = struct('index',group,'series',"pilot",'knownS',notice,'ranks',ranks,'seed',seed);
meta.inputSha = rap.gate4Input(in,opts,meta.plan,ranks,join(string(control),"|"));
original = [in.order];
meta.truth = [original.boxes];
meta.swaps = zeros(0,2);
meta.asks = zeros(0,2);
if control(3)>0
    opts.jitter = struct('seed',seed+10,'maxS',control(5));
elseif s==1 && level
    offset = 0;
    for j = 1:numel(in)
        [b,changed] = rap.pilotRisk(in(j).order.boxes,amount,seed,j);
        in(j).order.boxes = b;
        meta.swaps = [meta.swaps;changed+offset];
        offset = offset+numel(b);
    end
elseif ismember(s,[2 3]) && level
    units = "R"+string(1:opts.robots);
    if s==3
        units = "K"+string(m.blockOrder(m.blockOrder~=m.strongIsland));
    end
    perm = rap.seededOrder(numel(units),seed+11);
    if amount<0
        amount = Inf;
    end
    for j = 1:1+(level==2)
        opts.outages(j) = struct('unit',units(perm(j)),'startS',j*t.openS,'lengthS',amount);
    end
elseif s==5 && level
    for j = 1:1+(level==3)
        pos = [m.inbound(j,1) m.dispatch(1,2)];
        opts.closures(j) = struct('cells',pos,'startS',j*t.openS,'lengthS',amount);
    end
elseif s==6
    defaults = rap.openBattery(struct('islands',true,'robotJobs',zeros(1,opts.robots), ...
        'stops',opts.stops,'map',m),struct('battery',struct()));
    opts.battery = struct('start',repmat(defaults.map.battery.capacity*amount/100,1,opts.robots));
elseif s==7 && level
    count = floor((n*amount+50)/100);
    members = rap.seededOrder(n,seed+13);
    ticks = rap.seededOrder(max(count,t.loadS),seed+14);
    meta.asks = sortrows([members(1:count).' (2*t.openS+mod(ticks(1:count)-1,t.loadS)).'],[2 1]);
    for j = 1:count
        opts.recalls(j) = struct('boxId',ids(meta.asks(j,1)),'timeS',meta.asks(j,2));
    end
end
end
