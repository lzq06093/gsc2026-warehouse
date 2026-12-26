function W = openChanges(W,in,opts)
%OPENCHANGES Bind the input script and allocate IDs in the supplied order.
if ~isfield(opts,'changes') || isempty(opts.changes)
    return
end
rows = opts.changes;
check(isfield(W,'islands') && isstruct(rows) && isrow(rows) && ...
    all(isfield(rows,{'orderId','timeS','kind','value'})));
enabled = isfield(opts,'priority') && isequal(opts.priority,true) && islogical(opts.priority);
if ~enabled || ~isfield(in,'class')
    [in.class] = deal("normal");
end
for k = 1:numel(in)
    check(label(in(k).class));
end
c.classes = [in.class];
c.removed = false(size(W.ids));
c.kept = false(size(W.ids));
c.prune = zeros(1,0);
c.cancelled = false(size(W.orders));
c.work = W.requests;
c.byBox = W.request;
c.public = zeros(1,0);
c.aborted = 0;
W.edit = c;
W.changeLog = struct('timeS',{},'orderId',{},'kind',{},'value',{},'outcome',{});
for j = 1:numel(rows)
    x = rows(j);
    check(label(x.orderId) && label(x.kind) && second(x.timeS));
    m = find([W.orders.orderId]==x.orderId,1);
    check(~isempty(m) && x.timeS>=in(m).knownS);
    switch x.kind
        case "due"
            check(second(x.value));
        case "class"
            check(enabled && label(x.value) && ismember(x.value,["normal" "official" "urgent" "timed"]));
        case "drop"
            check(isstring(x.value) && isrow(x.value) && ~isempty(x.value) && ...
                all(ismember(x.value,W.ids(W.members{m}))));
        case "cancel"
            check(isnumeric(x.value) && isequal(size(x.value),[0 0]));
        otherwise
            check(false);
    end
    W.serial = W.serial+1;
    W.events(end+1) = struct('eventId',compose("ev-%06d",W.serial),'timeS',double(x.timeS), ...
        'type',"OrderChange",'payload',struct('index',j,'orderId',x.orderId));
end
W.map.changes = rows;
W.map.serviceChanges = enabled;
end

function ok = second(x)
ok = isnumeric(x) && isreal(x) && isscalar(x) && isfinite(x) && x>=0 && x==fix(x);
end

function ok = label(x)
ok = isstring(x) && isscalar(x) && ~ismissing(x) && strlength(x)>0;
end

function check(ok)
if ~ok
    error('rap:WarehouseInput','Invalid order change.');
end
end
