function path = cartRoute(map,paths,now,goal)
%CARTROUTE Minimize arrival time, then moves, then trace from the destination.
a = map.express;
d = a.moveS;
if isfield(map,'blocked')
    paths = paths(~map.withdrawn);
    [from,to] = find(a.edges);
    for k = 1:numel(from)
        entered = setdiff(a.cells(to(k),:),a.cells(from(k),:));
        if any(map.blocked(entered))
            a.edges(from(k),to(k)) = false;
        end
    end
end
point = a.dock;
if ~isempty(a.moves)
    point = a.moves(end,2:3);
    assert(now>=a.moves(end,1)+d);
end
start = find(all(a.positions==point,2));
dest = find(all(a.positions==goal,2));
limit = min(a.horizonS,max([0 cellfun(@(p) size(p,1)-1-now,paths)])+d*size(a.positions,1));
path = zeros(0,9);
available = true(size(map.cells,1),limit+1);
for r = 1:numel(paths)
    p = paths{r};
    xy = p(min(now+(1:limit+2),size(p,1)),:);
    ix = map.index(sub2ind(size(map.index),xy(:,2),xy(:,1)));
    offset = (0:limit).'*size(available,1);
    available(ix(1:end-1)+offset) = false;
    available(ix(2:end)+offset) = false;
end
clearance = true(size(a.positions,1),limit+1);
for j = 1:size(a.cells,2)
    clearance = clearance & available(a.cells(:,j),:);
end
last = max([0 find(~clearance(dest,:))]);
if last>limit
    return
end
if start==dest && last==0 && ~isempty(a.moves)
    % A reset cut off the suffix after an intermediate visit to the goal.
    % Arrival still requires a physical last step. The anchor is free for
    % this horizon. Both directions and the entire excursion must be safe.
    back = find(a.edges(start,:) & a.edges(:,start).');
    for col = 1:limit-2*d+1
        next = back(all(clearance(back,col:col+2*d-1),2));
        if ~isempty(next)
            q = next(1);
            cells = union(a.cells(start,:),a.cells(q,:));
            at = now+col-1;
            path = [at a.positions(q,:) cells;at+d goal cells];
            return
        end
    end
    return
end
% Each state stores the fewest moves reaching its anchor at that second.
% A wait occupies four cells for one second. A move occupies the union.
safe = clearance(:,1:end-1) & clearance(:,2:end);
cost = Inf(size(clearance));
cost(start,1) = 0;
for k = 1:limit+1
    if k>last && isfinite(cost(dest,k))
        q = dest;
        col = k;
        path = zeros(cost(dest,k),9);
        while col>1
            if clearance(q,col-1) && cost(q,col)==cost(q,col-1)
                col = col-1;
                continue
            end
            u = find(a.edges(:,q) & safe(:,col-d) & cost(:,col-d)==cost(q,col)-1,1);
            joint = unique([a.cells(u,:) a.cells(q,:)]);
            path(cost(q,col),:) = [now+col-1-d a.positions(q,:) joint];
            q = u;
            col = col-d;
        end
        return
    end
    if k<=limit
        rows = clearance(:,k);
        cost(rows,k+1) = min(cost(rows,k+1),cost(rows,k));
    end
    if k+d<=limit+1
        for v = find(isfinite(cost(:,k)) & safe(:,k)).'
            rows = a.edges(v,:).' & safe(:,k);
            cost(rows,k+d) = min(cost(rows,k+d),cost(v,k)+1);
        end
    end
end
end
