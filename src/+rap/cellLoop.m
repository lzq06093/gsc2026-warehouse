function log = cellLoop(T,options)
%CELLLOOP Standalone discrete plant, including the first terminal observation.
if nargin < 2
    options = struct();
end
stop = [0 0];
failRow = 0;
if isfield(options,'stopSamples') && ~isempty(options.stopSamples)
    stop = options.stopSamples;
end
if isfield(options,'failRow')
    failRow = options.failRow;
end
p = rap.cellTiming();
h = p.stepS;
state = [1;0;1;0;1;0];
sensor = zeros(2,1);
q = T.data(1,1:6);
v = zeros(1,6);
limit = round(1200/h);
log = zeros(min(limit+1,ceil(sum(T.data(:,15))/h)+1000*size(T.data,1)),23);
for k = 0:limit
    [state,refs,valve,signal,halt] = rap.cellControl(T.data,state,q,v,sensor,double(k >= stop(1) && k < stop(2)));
    log(k+1,:) = signal.';
    if halt
        log = log(1:k+1,:);
        return
    end
    u = (refs(7:12)-refs(1:6)).'/h+p.gain*(refs(1:6).'-q);
    u = max(-p.speedLimit,min(p.speedLimit,u));
    q = q+h*v;
    v = v+h*(u-v)/p.lagS;
    sensor = rap.cellVacuum(valve,sensor,failRow);
end
error('rap:CellTimeout','No terminal state in 1200 seconds.');
end
