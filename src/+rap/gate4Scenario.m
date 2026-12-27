function [in,opts,plan,choices,meta] = gate4Scenario(name,orders,series)
%GATE4SCENARIO Frozen trial schedule. A number alone queries the B design.
if nargin==1
    in = rap.gate4Spec(name,"gate");
    return
end
s = rap.gate4Spec(name,series);
assert(numel(orders)==s.count,'rap:Gate4Input','Unexpected input prefix.');
m = rap.warehouseMap("islands");
t = m.time;
b = s.index*double(~s.a);
sizeByOrder = arrayfun(@(o) numel(o.boxes),orders(s.ranks));
keep = nnz(cumsum(sizeByOrder)<=400);
assert(keep>0,'rap:Gate4Input','No eligible orders.');
n = sum(sizeByOrder(1:keep));
notice = t.truckS*ceil((n*t.arrivalGapS+t.truckS)/t.truckS);
known = double(s.stock)*notice;
plan = struct('series',series,'index',s.index,'knownS',known,'stock',s.stock, ...
    'ranks',s.ranks(1:keep),'removed',s.ranks(keep+1:end),'seed',s.seed,'desired',strings(1,0));
ranks = plan.ranks;
serial = ranks+50*double(series~="rehearsal");
extra = b==17 || b==20;
if extra
    plan.ranks(end+1) = 0;
    serial(end+1) = 9000+b;
end
groups = draw(keep,18);
rush = ismember(b,[12 13 20])*groups(end);
in = repmat(struct('order',struct(),'knownS',known,'dueS',0,'class',"normal",'arrivalS',[]),1,numel(serial));
ids = strings(1,0);
owners = [];
for j = 1:numel(serial)
    if j<=keep
        o = orders(ranks(j));
    else
        o = rap.gate4Order([300 200 150 20;310 210 145 21;290 220 155 22],serial(j));
    end
    key = compose("O%02d",j);
    o.orderId = key;
    amount = numel(o.boxes);
    for r = 1:amount
        o.boxes(r).orderId = key;
        o.boxes(r).boxId = key+compose("-%03d",r);
    end
    if rush==j
        in(j).class = "urgent";
        if b==12
            in(j).knownS = notice;
        end
    end
    in(j).order = o;
    in(j).dueS = in(j).knownS+t.firstDueS+(j-1)*t.truckS;
    in(j).arrivalS(draw(amount,j)) = t.arrivalGapS*(numel(ids)+(1:amount));
    ids = [ids reshape([o.boxes.boxId],1,[])];
    owners = [owners repmat(j,1,amount)];
end
opts = struct('traffic',true,'twoArms',true,'robots',size(m.robots,1),'slotCount',numel(m.slots), ...
    'stops',zeros(0,3),'labels',struct('boxId',{},'problem',{}),'recalls',struct('boxId',{},'timeS',{}), ...
    'heavyZone',true,'priority',true,'supply',s.method,'expressCart',ismember(b,[13 20]));
vehicles = draw(opts.robots,12);
order = draw(numel(ids),11);
islands = draw(numel(m.blockOrder),16);
u = draw(t.openS,15);
start = t.loadS+mod(u(1),t.openS/2);
y = m.intake(1,2)-1+draw(4,22);
columns = m.inbound(:,1);
script = strings(1,0);
ask = zeros(0,2);
labels = strings(1,0);
side = struct('itemId',{},'orderId',{},'lengthMm',{},'widthMm',{},'heightMm',{}, ...
    'weightKg',{},'arrivalS',{},'dueS',{},'knownS',{},'recallS',{});
if s.a && s.index>=6
    for q = 1:2
        stopVehicle(vehicles(q),known+t.openS*q,(q+1)*t.loadS);
        ask(q,:) = [order(q) known+q*t.truckS/2];
    end
end
if ismember(b,[2 5 19])
    plain = rap.runWarehouse(m,in,opts);
    assert(isempty(plain.events),'rap:WarehouseStalled','Baseline did not finish.');
    [anchor,witness,labels] = rap.gate4Window(plain,b,s.seed);
    script(end+1) = witness;
end
switch b
    case 1
        for q = 1:3
            failure("R"+string(vehicles(q)),start+(q-1)*t.openS,2*t.loadS);
        end
    case {2,5}
        parts = split(witness,"|");
        failure(parts(3),anchor,t.truckS/(1+(b==2)));
    case 3
        for q = 1:2
            failure("R"+string(vehicles(q)),start+mod(u(q+1),t.loadS),-1);
        end
    case 4
        failure("A1",start,t.openS/2);
    case 6
        failure("K3",start,t.openS/2);
    case 7
        failure("K5",start,t.truckS);
    case 8
        failure("U1",start,t.truckS);
    case 9
        closeAt(columns(2),y(1),start,t.truckS/2);
    case 10
        closeAt(columns(2),y(1),start,t.openS);
        closeAt(columns(1),y(2),start+t.loadS,t.truckS/2);
        failure("R"+string(vehicles(1)),start+2*t.loadS,t.openS/2);
end
if ismember(b,[11 20])
    batteryOpts = opts;
    batteryOpts.battery = struct();
    defaults = rap.openWarehouse(m,in,batteryOpts);
    initial = 0.3*defaults.map.battery.capacity;
    opts.battery = struct('start',repmat(initial,1,opts.robots));
    script(end+1) = "energy|"+string(initial);
end
if opts.expressCart
    script(end+1) = "express|"+string(rush);
end
if ismember(b,[14 20])
    assert(keep>=4+(b==20),'rap:Gate4Input','Insufficient distinct editable orders.');
    picked = draw(numel(in(groups(3)).order.boxes),19);
    editOrder(groups(1),"due",t.firstDueS+u(2),start);
    editOrder(groups(2),"class","timed",start+t.loadS);
    editOrder(groups(3),"drop",in(groups(3)).order.boxes(picked(1)).boxId,start+2*t.loadS);
    editOrder(groups(4),"cancel",[],start+3*t.loadS);
end
switch b
    case 15
        at = min(t.truckS/2,floor(t.arrivalGapS*numel(ids)/2))+mod(u(2),t.loadS);
        arrivals = [in.arrivalS];
        phase = (arrivals>at)+(arrivals>at-2*t.loadS);
        assert(numel(order)>=10,'rap:Gate4Input','Insufficient recall candidates.');
        for q = 1:numel(order)
            for zone = 0:2
                candidates = order(phase(order)==zone);
                if q<=numel(candidates) && size(ask,1)<10
                    ask(end+1,:) = [candidates(q) at];
                end
            end
            if size(ask,1)==10
                break
            end
        end
    case 16
        labels = ids(order(1:5));
        ask = [order(6:7).' [start;start+t.loadS]];
end
if extra
    sequence = draw(numel(in(end).order.boxes),20);
    ask(end+1,:) = [n+sequence(1) (n+1)*t.arrivalGapS+mod(u(6),t.loadS)];
end
if ismember(b,[18 20])
    sideMap = rap.oversizeMap();
    dims = sideMap.itemLimit;
    chosen = draw(4,21);
    for j = 1:4
        at = mod(u(j+1),t.loadS)+j*t.loadS;
        due = 0;
        recall = NaN;
        if chosen(1)==j
            due = at+t.loadS;
            recall = due;
        end
        side(j) = struct('itemId',compose("IT%03d",j),'orderId',"",'lengthMm',dims(1), ...
            'widthMm',dims(2),'heightMm',dims(3),'weightKg',dims(4),'arrivalS',at, ...
            'dueS',t.firstDueS,'knownS',0,'recallS',recall);
        script(end+1) = join(["side" string([j at due])],"|");
    end
end
if b==19
    at = anchor+4*t.loadS;
    failure("R"+string(vehicles(1)),at+mod(u(2),t.loadS),t.loadS*2);
    failure("K"+string(islands(1)),at+mod(u(3),t.loadS),t.loadS*2);
    pool = order(~ismember(ids(order),labels));
    ask = [pool(1:3).' at+sort(mod(u(4:6),t.loadS)).'];
elseif b==20
    failure("R"+string(vehicles(1)),start,2*t.loadS);
    failure("K"+string(islands(1)),start+t.loadS,t.openS/2);
    failure("A1",start+2*t.loadS,t.openS/2);
    failure("U1",start+3*t.loadS,2*t.loadS);
    closeAt(columns(1),y(2),start+t.loadS,t.openS/2);
    stopVehicle(vehicles(2),start+t.openS,2*t.loadS);
    pool = order(ismember(owners(order),groups(1:2)));
    labels = ids(pool(1:2));
    ask = [ask;pool(3:4).' start+(1:2).'*t.loadS];
end
for label = labels
    opts.labels(end+1) = struct('boxId',label,'problem',"unreadable");
    script(end+1) = "label|"+label+"|unreadable";
end
ask = sortrows(ask,2);
choices = zeros(size(ask,1),8);
for j = 1:size(ask,1)
    id = ids(ask(j,1));
    at = ask(j,2);
    opts.recalls(j) = struct('boxId',id,'timeS',at);
    choices(j,:) = [2 2 ask(j,1) at at+1 at 1 1];
    script(end+1) = "ask|"+id+"|"+string(at);
end
plan.desired = repmat("inbound",1,numel(opts.recalls));
meta = struct('script',script,'items',side,'inputSha',rap.gate4Input(in,opts,plan,serial,script));

    function out = draw(amount,delta)
        out = rap.seededOrder(amount,s.seed+delta);
    end

    function stopVehicle(r,when,d)
        opts.stops(end+1,:) = [r when d];
        script(end+1) = join(["stop" string([r when d])],"|");
    end

    function failure(unit,when,d)
        script(end+1) = join(["fail" unit string([when d])],"|");
        if d<0
            d = Inf;
        end
        if ~isfield(opts,'outages')
            opts.outages = struct('unit',{},'startS',{},'lengthS',{});
        end
        opts.outages(end+1) = struct('unit',unit,'startS',when,'lengthS',d);
    end

    function closeAt(x,y0,when,d)
        if ~isfield(opts,'closures')
            opts.closures = struct('cells',{},'startS',{},'lengthS',{});
        end
        opts.closures(end+1) = struct('cells',[x y0],'startS',when,'lengthS',d);
        script(end+1) = join(["closed" string([x y0 when d])],"|");
    end

    function editOrder(group,kind,value,when)
        if ~isfield(opts,'changes')
            opts.changes = struct('timeS',{},'kind',{},'value',{},'orderId',{});
        end
        oid = in(group).order.orderId;
        opts.changes(end+1) = struct('timeS',when,'kind',kind,'value',value,'orderId',oid);
        token = "";
        if ~isempty(value)
            token = string(value);
        end
        script(end+1) = join(["edit" string(when) oid kind token],"|");
    end
end
