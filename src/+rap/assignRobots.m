function rows = assignRobots(distance)
%ASSIGNROBOTS Minimize total travel, then the row tuple in task order.
[n,m] = size(distance);
if n>7 || m>n || ~isreal(distance) || ~all(isfinite(distance),'all')
    error('rap:WarehouseInput','Invalid assignment distances.');
end
if m==0
    rows = zeros(1,0);
    return
end
persistent lists
if isempty(lists)
    lists = cell(7,7);
end
if isempty(lists{n,m})
    choices = perms(1:n);
    lists{n,m} = unique(choices(:,1:m),'rows');
end
choices = lists{n,m};
cost = sum(reshape(distance(choices+(0:m-1)*n),size(choices)),2);
[~,best] = min(cost);
rows = choices(best,:);
end
