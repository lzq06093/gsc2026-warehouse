function W = openBattery(W,o)
%OPENBATTERY Optional integer energy accounting for the ordinary fleet.
if ~isfield(o,'battery')
    return
end
b = o.battery;
n = numel(W.robotJobs);
need(isfield(W,'islands') && isstruct(b) && isscalar(b) && ...
    all(ismember(string(fieldnames(b)),["start" "floor" "low" "high" "together"])));
q.capacity = 13*3600;
q.rate = 16;
q.start = repmat(q.capacity,1,n);
q.floor = q.capacity/10;
q.low = q.capacity/5;
q.high = 4*q.low;
q.together = max(1,floor(n/3));
for field = reshape(string(fieldnames(b)),1,[])
    v = b.(field);
    need(isnumeric(v) && isreal(v) && all(isfinite(v) & v==fix(v),'all') && ...
        isequal(size(v),size(q.(field))));
    q.(field) = double(v);
end
need(0<q.floor && q.floor<q.low && q.low<q.high && q.high<=q.capacity && ...
    q.together>=1 && q.together<=n && all(q.start>=0 & q.start<=q.capacity));
if any(q.start==0)
    error('rap:BatteryEmpty','A vehicle started empty.');
end
q.stops = W.stops;
W.map.battery = q;
z = false(1,n);
W.power = struct('level',q.start,'minimum',q.start,'seconds',zeros(1,n),'sessions',zeros(1,n), ...
    'plug',z,'forced',z,'warned',z);
W.batteryLog = struct('snapshots',zeros(0,1+n),'holds',strings(1,0),'ready',strings(1,0), ...
    'denials',zeros(0,6),'starts',struct('boxId',{},'robot',{},'assignedS',{},'fromCell',{},'toCell',{}), ...
    'cancelled',struct('boxId',{},'robot',{},'assignedS',{},'endedS',{}));
end

function need(tf)
if ~tf
    error('rap:WarehouseInput','Invalid battery inputs.');
end
end
