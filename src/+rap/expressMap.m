function map = expressMap(map)
%EXPRESSMAP Build the directed configuration space of the right-hand corridor.
if ~isfield(map,'bigDoor') || map.layout~="islands"
    error('rap:WarehouseInput','The carrier needs the large inbound arm.');
end
a.id = "E1";
a.dock = [18 2];
a.out = [21 12];
a.centerMm = [18000 1450];
a.offset = [0 0;0 1;1 0;1 1];
a.moveS = 2;
a.escalateS = 120;
a.horizonS = 600;
a.moves = zeros(0,9);
a.positions = zeros(0,2);
a.cells = zeros(0,4);
for x = a.dock(1)-2:a.out(1)
    for y = a.dock(2):a.out(2)
        p = [x y]+a.offset;
        nodes = map.index(sub2ind(size(map.index),p(:,2),p(:,1)));
        if all(nodes)
            a.positions(end+1,:) = [x y];
            a.cells(end+1,:) = nodes.';
        end
    end
end
n = size(a.cells,1);
a.edges = false(n);
for k = 1:n
    for j = find(sum(abs(a.positions-a.positions(k,:)),2)==1).'
        steps = sub2ind(size(map.distance),a.cells(k,:),a.cells(j,:));
        a.edges(k,j) = all(map.distance(steps)==1);
    end
end
map.parking(map.parking(:,1)>a.dock(1) & ismember(map.parking(:,2),[a.dock(2) a.out(2)]),:) = [];
map.express = a;
end
