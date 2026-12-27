function [path,done] = planRoute(map,t,robot,paths,goals)
%PLANROUTE Replace one suffix of absolute [column row] tracks, or return [].
% Row t+1 is the current position. The last row persists indefinitely.
horizon = 600;
service = map.time.dropS;
path = zeros(0,2);
done = [];
n = size(map.cells,1);
home = nodes(map,map.robots);
here = paths{robot};
origin = nodes(map,here(min(end,t+1),:));
% Each step reserves both ends of every other move. Column k+1 describes
% the interval [k,k+1] and the final column describes the terminal vertex.
free = true(n,horizon+1);
free(home(home~=home(robot)),:) = false;
tail = 0;
for j = 1:numel(paths)
    if j == robot || (isfield(map,'withdrawn') && map.withdrawn(j))
        continue
    end
    p = paths{j};
    last = min(horizon,max(0,size(p,1)-1-t));
    idx = nodes(map,p(min(t+1,end):min(t+1+last,end),:));
    free(idx(end),last+1:end) = false;
    offsets = (0:last-1).'*n;
    free(idx(1:last)+offsets) = false;
    free(idx(2:end)+offsets) = false;
    tail = max(tail,last);
end
if isfield(map,'express') && ~isfield(map,'cartGone')
    [free,tail] = rap.cartReserve(map.express,free,t,tail);
end
closed = zeros(0,1);
if isfield(map,'blocked')
    closed = find(map.blocked>0);
    free(closed(closed~=origin),:) = false;
end
if ~free(origin,1)
    return
end
[adj,successors] = neighbors(map);
parking = nodes(map,map.parking);
if ~isempty(closed)
    parking(ismember(parking,closed)) = [];
    if any(closed==origin)
        adj(origin,1:4) = 0;
        successors(successors==origin & (1:n).'~=origin) = 0;
    end
end
targets = {home(robot),parking};
g = nodes(map,goals);
for mode = 1:2
    dest = targets{mode};
    if isempty(dest)
        continue
    end
    times = [];
    if ~isempty(g)
        viable = returnWindow(successors,free,tail,g(end),dest);
        times = serviceTimes(adj,free,origin,g,service,viable);
        if isempty(times)
            continue
        end
    end
    % Fix all service times before resolving direction ties on each leg.
    at = origin;
    k = 0;
    if ~isempty(g)
        at = g(end);
        k = times(end)+service;
    end
    finish = trace(adj,free,at,k,dest,[]);
    if isempty(finish)
        continue
    end
    chosen = origin;
    for j = 1:numel(g)
        leg = trace(adj,free,chosen(end),numel(chosen)-1,g(j),times(j));
        chosen = [chosen leg(2:end) repmat(g(j),1,service)];
    end
    suffix = map.cells([chosen finish(2:end)],:);
    prefix = here(min((1:t),size(here,1)),:);
    path = [prefix;suffix];
    done = t+times+service;
    return
end
end

function idx = nodes(map,p)
if isempty(p)
    idx = zeros(0,1);
else
    idx = map.index(sub2ind(size(map.index),p(:,2),p(:,1)));
    idx = idx(:);
end
end

function [adj,out] = neighbors(map)
% Invalid directions are masked for traceback. Use self loops for propagation.
grid = zeros(size(map.index)+2);
grid(2:end-1,2:end-1) = map.index;
i = sub2ind(size(grid),map.cells(:,2)+1,map.cells(:,1)+1);
adj = grid(i+[size(grid,1) -size(grid,1) 1 -1 0]);
out = adj;
if map.layout=="islands"
    % Each destination pulls from its predecessors. Return feasibility
    % propagates in reverse and must pull from successors instead.
    [node,dir] = find(adj);
    target = adj(sub2ind(size(adj),node,dir));
    out(sub2ind(size(out),node,dir)) = target.*(map.distance( ...
        sub2ind(size(map.distance),node,target))<=1);
    adj(sub2ind(size(adj),node,dir)) = target.*(map.distance( ...
        sub2ind(size(map.distance),target,node))<=1);
end
end

function next = wave(adj,available,current)
active = [false;current & available];
next = available & any(active(adj+1),2);
end

function viable = returnWindow(adj,free,tail,node,dest)
% Propagate backwards from the horizon. A terminal cell can also be reached
% early and occupied by waiting. Skip identical layers in the static tail.
N = size(free,2);
viable = false(1,N);
reach = false(size(free,1),1);
reach(dest) = free(dest,N);
viable(N) = reach(node);
col = N-1;
while col > 0
    prev = wave(adj,free(:,col),reach);
    if col>tail && all(prev==reach)
        viable(tail+1:col) = prev(node);
        col = tail;
    else
        viable(col) = prev(node);
        col = col-1;
    end
    reach = prev;
end
end

function times = serviceTimes(adj,free,origin,g,dwell,viable)
% A carried state labels each cell with its earliest feasible pickup start.
% For a fixed cell and second, all later pickup labels are dominated.
times = [];
last = size(free,2)-1-dwell;
available = conv2(double(free(g,:)),ones(1,dwell),'valid')==dwell;
before = false(size(free,1),1);
before(origin) = true;
picked = false(1,size(free,2));
cost = Inf(size(before));
if numel(g)==1
    cost(origin) = 0;
end
for col = 1:last
    if numel(g)==2
        picked(col+dwell) = before(g(1)) && available(1,col);
        if picked(col)
            cost(g(1)) = min(cost(g(1)),col-1-dwell);
        end
        before = wave(adj,free(:,col),before);
    end
    if isfinite(cost(g(end))) && available(end,col) && viable(col+dwell)
        times = col-1;
        if numel(g)==2
            times = [cost(g(end)) times];
        end
        return
    end
    blocked = ~free(:,col);
    cost(blocked) = Inf;
    padded = [Inf;cost];
    cost = min(padded(adj+1),[],2);
    cost(blocked) = Inf;
end
end

function leg = trace(adj,free,start,k,dest,finish)
% With a fixed finish, retrace the exact leg. For parking, search in time
% order and use the first row/column-ranked cell that remains clear.
N = size(free,2);
layers = false(size(free));
layers(start,k+1) = true;
leg = [];
if isempty(finish)
    safe = 1+max((~free(dest,:)).*(1:N),[],2);
    col = k+1;
    while col<=N
        choice = find(layers(dest,col) & safe<=col,1);
        if ~isempty(choice)
            dest = dest(choice);
            finish = col-1;
            break
        end
        if col==N
            return
        end
        layers(:,col+1) = wave(adj,free(:,col),layers(:,col));
        col = col+1;
    end
else
    for col = k+1:finish
        layers(:,col+1) = wave(adj,free(:,col),layers(:,col));
    end
end
leg = zeros(1,finish-k+1);
leg(end) = dest;
for col = finish:-1:k+1
    candidates = adj(leg(col-k+1),:);
    candidates = candidates(candidates>0);
    j = find(layers(candidates,col) & free(candidates,col),1);
    leg(col-k) = candidates(j);
end
end
