function [robot,path] = faultApproach(m,point)
%FAULTAPPROACH Diagnostic empty run from a real home to a chosen failure site.
assert(isequal(size(point),[1 2]) && ismember(point,m.cells,'rows'),'rap:WarehouseInput','Blocked test site.');
robot = find(all(m.robots==point,2),1);
if isempty(robot)
    robot = 1;
end
free = ~ismember(m.cells,m.robots,'rows');
origin = find(all(m.cells==m.robots(robot,:),2));
goal = find(all(m.cells==point,2));
tree = zeros(size(free));
tree(origin) = origin;
queue = origin;
while tree(goal)==0 && ~isempty(queue)
    p = queue(1);
    queue(1) = [];
    neighbors = find(m.distance(p,:)==1 & free.' & tree.'==0);
    tree(neighbors) = p;
    queue = [queue neighbors];
end
assert(tree(goal)>0,'rap:WarehouseInput','Isolated failure point.');
seq = goal;
while seq(1)~=origin
    seq = [tree(seq(1)) seq];
end
path = m.cells(seq,:);
end
