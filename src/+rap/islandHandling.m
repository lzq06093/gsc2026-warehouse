function [W,entry] = islandHandling(W,entry,i)
%ISLANDHANDLING Complete service before releasing the source place.
map = W.map;
j = str2double(extractAfter(entry.robotId,1));
b = W.boxes(i);
if entry.kind=="Unload"
    assert(W.unloading(j)==i && b.place==map.names(j),'rap:WarehouseInput','Door ownership.');
    W.unloading(j) = 0;
    W.doorStats(j).unloaded = W.doorStats(j).unloaded+1;
    target = map.belts(j);
else
    slot = find(W.shelf==i,1);
    assert(W.racking(j)==i && W.slotIsland(slot)==j,'rap:WarehouseInput','Rack ownership.');
    W.racking(j) = 0;
    if b.place==map.rackIn(j)
        q = find(map.queueNames==b.place,1);
        assert(W.belt{q}(1)==i,'rap:WarehouseInput','Rack belt order.');
        W.belt{q}(1) = [];
    end
    if entry.kind=="Shelve"
        target = map.slots(slot).slotId;
        state = "Stored";
        W.rackStats(j).shelved = W.rackStats(j).shelved+1;
    else
        target = map.rackOut(j);
        state = "InTransit";
        W.shelf(slot) = 0;
        W.retrieving(i) = false;
        if b.place==map.rackIn(j)
            W.rackStats(j).passed = W.rackStats(j).passed+1;
            entry.outcome = "passed";
        else
            W.rackStats(j).retrieved = W.rackStats(j).retrieved+1;
        end
    end
    assert(any(rap.nextStates(b.state)==state),'rap:WarehouseInput','Invalid rack transfer.');
    b.state = state;
end
q = find(map.queueNames==target,1);
if ~isempty(q)
    assert(numel(W.belt{q})<map.beltCount,'rap:WarehouseInput','Full belt.');
    W.belt{q}(end+1) = i;
end
b.place = target;
b.positionFrame = "Warehouse";
b.positionMm = map.positions(map.names==target,:);
W.boxes(i) = b;
entry.place = target;
end
