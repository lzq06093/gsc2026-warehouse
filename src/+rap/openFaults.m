function W = openFaults(W,opts)
%OPENFAULTS Validate the full schedule, then enqueue independent observations.
if (~isfield(opts,'outages') || isempty(opts.outages)) && (~isfield(opts,'closures') || isempty(opts.closures))
    return
end
check(isfield(W,'islands'));
rules = struct('unit',{},'startS',{},'lengthS',{});
closures = struct('cells',{},'startS',{},'lengthS',{});
if isfield(opts,'outages') && ~isempty(opts.outages)
    rules = opts.outages;
end
if isfield(opts,'closures') && ~isempty(opts.closures)
    closures = opts.closures;
end
check(isstruct(rules) && (isempty(rules) || isrow(rules)) && ...
    all(isfield(rules,{'unit','startS','lengthS'})));
check(isstruct(closures) && (isempty(closures) || isrow(closures)) && ...
    all(isfield(closures,{'cells','startS','lengthS'})));
m = W.map;
m.time.rescueS = 600;
m.time.manualS = 60;
units = ["R"+string(1:numel(W.robotJobs)) "U"+string(1:numel(m.belts)) ...
    "K"+string(m.blockOrder) "A"+string(1:m.armCount)];
if isfield(W,'cart')
    units(end+1) = m.express.id;
end
for j = 1:numel(rules)
    d = rules(j);
    check(isstring(d.unit) && isscalar(d.unit) && ~ismissing(d.unit) && ismember(d.unit,units) && ...
        second(d.startS) && (second(d.lengthS) || isequal(d.lengthS,Inf)) && d.lengthS>0);
    check(~ismember(d.unit,"R"+string(W.stops(:,1))));
    for k = 1:j-1
        other = rules(k);
        check(d.unit~=other.unit || d.startS>=other.startS+other.lengthS || other.startS>=d.startS+d.lengthS);
    end
end
lost = string({rules(isinf([rules.lengthS]) | ...
    (startsWith(string({rules.unit}),"R") & [rules.lengthS]>m.time.rescueS)).unit});
for code = ["R" "U" "A"]
    check(any(startsWith(units,code) & ~ismember(units,lost)));
end
if isfield(W,'big') && any(W.heavyOrders)
    check(~any(ismember(["A"+m.bigLane "U"+m.bigDoor "K"+m.strongIsland],lost)));
end
for row = closures
    check(second(row.startS) && second(row.lengthS) && row.lengthS>0 && isnumeric(row.cells) && ...
        isreal(row.cells) && ismatrix(row.cells) && size(row.cells,2)==2 && ~isempty(row.cells) && ...
        all(row.cells==fix(row.cells) & row.cells>=1 & row.cells<=[m.width m.height],'all'));
end
for at = reshape(unique([closures.startS]),1,[])
    mask = [closures.startS]<=at & [closures.startS]+[closures.lengthS]>at;
    check(connected(m,unique(vertcat(closures(mask).cells),'rows')));
end
m.blocked = zeros(size(m.cells,1),1);
m.withdrawn = false(size(W.robotJobs));
m.outages = rules;
m.closures = closures;
m.faultUnits = units;
W.map = m;
if ~isfield(W,'admitLog')
    W.admitLog = zeros(0,4);
end
f.down = NaN(size(units));
f.rescued = false(size(units));
f.retired = false(size(units));
f.elapsed = zeros(size(units));
f.inService = false(size(W.robotJobs));
f.reserve = false(size(W.ids));
f.claimed = false(size(W.ids));
f.manual = false(size(W.ids));
f.help = false(size(W.racking));
f.start = zeros(size(W.arms));
f.pause = cell(size(W.arms));
f.prune = zeros(1,0);
f.front = zeros(1,0);
W.fault = f;
W.faultLog = struct('handling',strings(1,0),'reassignments',strings(1,0),'retiredAt',Inf(size(units)), ...
    'interrupted',struct('timeS',{},'unit',{},'item',{},'delayS',{}), ...
    'history',struct('timeS',{},'kind',{},'unit',{},'item',{},'finishS',{},'prefix',{}), ...
    'started',struct('timeS',{},'robot',{},'boxId',{},'kind',{},'target',{},'pickS',{}));
for i = 1:numel(rules)
    u = rules(i);
    add(u.startS,"RobotFailure",u.unit,i);
    if isfinite(u.lengthS)
        add(u.startS+u.lengthS,"RobotRecovery",u.unit,i);
    end
end
for i = 1:numel(closures)
    c = closures(i);
    add(c.startS,"AisleClosure","",i);
    add(c.startS+c.lengthS,"AisleReopening","",i);
end

    function add(t,kind,unit,index)
        W.serial = W.serial+1;
        W.events(end+1) = struct('eventId',compose("ev-%06d",W.serial),'timeS',double(t), ...
            'type',kind,'payload',struct('robotId',unit,'incident',index));
    end
end

function pass = connected(m,places)
protected = unique([m.inbound;m.robots;m.intake;m.dispatch;m.lanes;m.returns],'rows');
if isfield(m,'express')
    a = m.express;
    check(~any(ismember(places,[a.dock+a.offset;a.out+a.offset],'rows')));
end
check(all(ismember(places,m.cells,'rows')) && ~any(ismember(places,protected,'rows')));
home = ismember(m.cells,m.robots,'rows');
free = ~ismember(m.cells,places,'rows') & ~home;
mustReach = ismember(m.cells,protected,'rows');
edges = m.distance==1;
for k = 1:2
    seen = false(size(free));
    seen(find(free & mustReach,1)) = true;
    while true
        more = any(edges(seen,:),1).';
        wider = seen | (free & more);
        if isequal(seen,wider)
            break
        end
        seen = wider;
    end
    check(all(~mustReach | seen | (home & more)));
    edges = edges.';
end
if isfield(m,'express')
    allowed = ~any(ismember(a.cells,find(~free)),2);
    for k = 1:2
        seen = all(a.positions==a.dock,2);
        while true
            wider = seen | (allowed & any(a.edges(seen,:),1).');
            if isequal(seen,wider)
                break
            end
            seen = wider;
        end
        check(any(seen & all(a.positions==a.out,2)));
        a.edges = a.edges.';
    end
end
pass = true;
end

function ok = second(v)
ok = isnumeric(v) && isreal(v) && isscalar(v) && isfinite(v) && v==fix(v) && v>=0;
end

function check(ok)
if ~ok
    error('rap:WarehouseInput','Unsupported outage or disconnected closure.');
end
end
