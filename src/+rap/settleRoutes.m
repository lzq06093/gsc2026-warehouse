function [paths,done,scheduled] = settleRoutes(map,t,paths,goals,pending)
%SETTLEROUTES Plan jobs first, then idle returns. Keep the order of adoption.
% Each goals{r} is [] or one/two [column row] stops. Pending lists robot IDs.
if nargin < 5
    pending = 1:numel(paths);
end
pending = sort(reshape(pending,1,[]));
idle = cellfun(@isempty,goals(pending));
pending = [pending(~idle) pending(idle)];
done = cell(size(paths));
scheduled = [];
while ~isempty(pending)
    failed = false(size(pending));
    for k = 1:numel(pending)
        r = pending(k);
        [route,times] = rap.planRoute(map,t,r,paths,goals{r});
        if isempty(route)
            failed(k) = true;
        else
            paths{r} = route;
            done{r} = times;
            scheduled(end+1) = r;
        end
    end
    pending = pending(failed);
    if ~all(failed)
        continue
    end
    moved = false;
    for r = pending
        p = paths{r};
        if size(p,1)>t+1 || isequal(p(end,:),map.robots(r,:))
            continue
        end
        route = rap.planRoute(map,t,r,paths,[]);
        if size(route,1)>t+1
            paths{r} = route;
            moved = true;
            break
        end
    end
    if ~moved
        return
    end
end
end
