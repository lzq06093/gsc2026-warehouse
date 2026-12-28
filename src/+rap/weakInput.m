function [in,opts,plan,choices,extra] = weakInput(s,i,reference)
%WEAKINPUT Convert only physical fields to an island warehouse and incident script.
m = rap.warehouseMap("islands");
names = ["urgent" "timed" "official" "normal"];
count = sum(s.boxes);
d = s.sizeMm;
lo = d(1:2:end);
hi = d(2:2:end);
geom = lo+floor(reshape(rap.seededUniform(3*count,s.seed),3,[]).' .*(hi-lo+1));
arrival = reshape(rap.seededOrder(count,s.seed+1),1,[])*s.gapS;
weight = 3*ones(count,1);
offset = [0 cumsum(s.boxes)];
for id = s.heavy.'
    weight(offset(id(1))+id(2)) = 20;
end
ranks = 1:numel(s.boxes);
if isfield(s,'fixed')
    % Only the reducer attaches preserved physical rows. readScenario rejects extra fields.
    fixed = s.fixed;
    assert(isequal(size(fixed.rows),[count 5]) && numel(fixed.ranks)==numel(s.boxes));
    geom = fixed.rows(:,1:3);
    weight = fixed.rows(:,4);
    arrival = fixed.rows(:,5).';
    ranks = fixed.ranks;
end
for j = 1:numel(s.boxes)
    key = compose("O%02d",j);
    r = offset(j)+(1:s.boxes(j));
    physical = struct('orderId',key,'destination',"Test",'boxCount',numel(r),'firstBox',1, ...
        'articles',"Test",'articleIndex',ones(numel(r),1),'dimensionsMm',geom(r,:),'weightKg',weight(r));
    order = rap.makeOrder(physical,key,ranks(j),.03);
    level = "normal";
    if ~reference && any(s.urgent==j)
        level = "urgent";
    end
    in(j) = struct('order',order,'class',level,'arrivalS',arrival(r), ...
        'knownS',5*m.time.loadS*(s.mode=="stock"),'dueS',m.time.firstDueS+(ranks(j)-1)*m.time.truckS);
end
plan = struct('series',"rehearsal",'index',3,'knownS',0,'stock',false,'ranks',ranks, ...
    'removed',zeros(1,0),'seed',20283900+i,'desired',strings(1,0));
opts = struct('traffic',true,'twoArms',true,'priority',true,'heavyZone',true,'expressCart',true, ...
    'robots',s.fleet,'slotCount',numel(m.slots),'supply',s.supply,'stops',zeros(0,3));
opts.labels = struct('boxId',{},'problem',{});
opts.recalls = struct('boxId',{},'timeS',{});
opts.changes = struct('orderId',{},'timeS',{},'kind',{},'value',{});
choices = zeros(0,8);
charge = 100;
if ~reference
    charge = s.chargePct;
    requests = sortrows(s.recalls,3);
    for k = 1:size(requests,1)
        o = requests(k,1);
        b = requests(k,2);
        t = requests(k,3);
        opts.recalls(k) = struct('boxId',in(o).order.boxes(b).boxId,'timeS',t);
        choices(k,:) = [2 2 offset(o)+b t t+1 t 1 1];
    end
    plan.desired = repmat("inbound",1,numel(opts.recalls));
    for row = s.unreadable.'
        opts.labels(end+1) = struct('boxId',in(row(1)).order.boxes(row(2)).boxId,'problem',"unreadable");
    end
    opts.stops = s.stops;
    for q = s.changes
        o = in(q.order).order;
        v = q.value;
        switch q.kind
            case "drop"
                v = o.boxes(q.value).boxId;
            case "cancel"
                v = [];
            case "class"
                v = names(q.value);
        end
        opts.changes(end+1) = struct('orderId',o.orderId,'timeS',q.timeS,'kind',q.kind,'value',v);
    end
    script = struct('outages',s.failures,'approach',[],'closures',struct('cells',{},'startS',{},'lengthS',{}));
    % Index the same six approved closure sites as the v44 search.
    sites = [m.parking(2,:);m.inbound(1,1) m.islands(1,2);m.inbound(1,1) m.dispatch(1,2); ...
        m.inbound(1,1) m.islands(end,2);m.exit(1) m.islands(1,2)-1;m.returns-[0 1]];
    for v = s.closures.'
        script.closures(end+1) = struct('cells',sites(v(1),:),'startS',v(2),'lengthS',v(3));
    end
    opts = rap.faultInputs(opts,script);
end
limits = rap.openBattery(struct('map',m,'robotJobs',zeros(1,s.fleet),'stops',opts.stops, ...
    'islands',true),struct('battery',struct()));
opts.battery = struct('start',limits.map.battery.start*charge/100);
extra = struct('itemId',{},'orderId',{},'lengthMm',{},'widthMm',{},'heightMm',{}, ...
    'weightKg',{},'arrivalS',{},'dueS',{},'knownS',{},'recallS',{});
if ~isempty(s.oversize)
    wide = rap.oversizeMap();
    cap = wide.itemLimit;
end
for k = 1:size(s.oversize,1)
    at = s.oversize(k,2);
    if reference || at<0
        at = NaN;
    end
    key = k;
    if isfield(s,'fixed')
        key = s.fixed.side(k);
    end
    extra(k) = struct('itemId',compose("IT%03d",key),'orderId',"",'lengthMm',cap(1),'widthMm',cap(2), ...
        'heightMm',cap(3),'weightKg',cap(4),'arrivalS',s.oversize(k,1),'dueS',2500,'knownS',0,'recallS',at);
end
end
