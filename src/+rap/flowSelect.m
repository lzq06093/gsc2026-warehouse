function choice = flowSelect(windows,owner,desired,prior,seed)
%FLOWSELECT Try cyclic fallback, preferring unused orders for repeated places.
names = ["expected" "inbound" "rack" "robot" "feed" "deck" "sealed"];
at = find(names==desired,1);
if isempty(at)
    error('rap:FlowGateInput','Unknown target category.');
end
last = -1;
if ~isempty(prior)
    last = prior(end,6);
end
for attempt = 1:numel(names)
    eligible = windows(:,2)==at & windows(:,4)-windows(:,3)>=4 & ...
        floor((windows(:,3)+windows(:,4))/2)>last & ~ismember(windows(:,1),prior(:,3));
    rows = sortrows(windows(eligible,:),[1 3 4]);
    if ~isempty(rows)
        blocked = prior(prior(:,2)==at,3);
        fresh = ~ismember(owner(rows(:,1)),owner(blocked));
        if any(fresh)
            rows = rows(fresh,:);
        end
        perm = rap.seededOrder(size(rows,1),seed);
        row = rows(perm(1),:);
        choice = [find(names==desired,1) at row(1) row(3:4) floor(sum(row(3:4))/2) size(rows,1) perm(1)];
        return
    end
    at = at+1;
    if at>numel(names)
        at = 3;
    end
end
error('rap:FlowGateInput','No later qualifying interval for the request.');
end
