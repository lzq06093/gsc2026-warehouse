function [agenda,fillOnly] = arrangeBack(station,c,blocked)
%ARRANGEBACK Prefer complete rebuilds, then the longest unsplit fill. No motion or ledger mutation here.
if nargin < 2
    error('rap:CellInput','Expected a station and a cell.');
end
v = rap.cellBoxes(station,c);
if nargin < 3
    blocked = strings(1,0);
elseif ~isstring(blocked) || ~isrow(blocked) || ~all(ismember(blocked,v.ids))
    error('rap:CellInput','Invalid first-action exclusions.');
end
agenda = c.agenda(:,[]);
fillOnly = c.fillOnly;
if ~isempty(v.pending) || c.status ~= "ready" || isempty(v.store)
    return
end
prefix = agenda;
best = agenda;
while true
    for strategy = 1:6
        suffix = rebuild(station,v,strategy,blocked,agenda);
        if isempty(prefix) && numel(suffix) > numel(best)
            best = suffix;
        end
        if numel(suffix) == numel(v.store)
            agenda = [prefix suffix];
            return
        end
    end
    if fillOnly
        agenda = best;
        return
    end
    % None of the six complete sequences worked. Remove one more clear box.
    split = false;
    above = rap.blockers(v.rows(v.deck,:));
    for i = v.highest(v,v.deck(~any(above,2)))
        if any(blocked == v.ids(i)) || ~rap.graspCheck(station,v.rows(i,:),v.obstacles(station,v,i))
            continue
        end
        option = v.destinations(station,v,i,0,1,false);
        if isempty(option)
            continue
        end
        prefix(end+1) = action("MakeRoom",v.ids(i),option);
        if isempty(v.home) || ~any([v.home.boxId] == v.ids(i))
            v.home(end+1) = struct('boxId',v.ids(i),'boxMm',v.rows(i,:),'rotationDeg',v.rot(i));
        end
        v.deck(v.deck == i) = [];
        v.store(end+1) = i;
        v.rows(i,:) = option(1:6);
        blocked = strings(1,0);
        split = true;
        break
    end
    if ~split
        agenda = best;
        fillOnly = true;
        return
    end
end
end

function result = rebuild(s,v,strategy,blocked,result)
while ~isempty(v.store)
    at = v.rows(v.store,:);
    above = rap.blockers(at);
    keys = [at(:,4).*at(:,5) at(:,6) (1:numel(v.store)).'];
    ranks = {3,[1 2 3],[2 1 3]};
    [~,order] = sortrows(keys,-ranks{ceil(strategy/2)});
    found = false;
    for k = order.'
        i = v.store(k);
        if any(above(k,:)) || any(blocked == v.ids(i)) || ...
                ~rap.graspCheck(s,v.rows(i,:),v.obstacles(s,v,i))
            continue
        end
        option = v.destinations(s,v,i,-1,1,mod(strategy,2) == 0);
        if isempty(option)
            continue
        end
        result(end+1) = action("PlaceBack",v.ids(i),option);
        v.store(k) = [];
        v.deck(end+1) = i;
        v.rows(i,:) = option(1:6);
        blocked = strings(1,0);
        found = true;
        break
    end
    if ~found
        return
    end
end
end

function a = action(kind,id,row)
a = struct('kind',kind,'boxId',id,'boxMm',row(1:6),'rotationDeg',row(7));
end
