function islandCheck(W,physical,feeds)
%ISLANDCHECK Reconcile queues, stored boxes and outstanding reservations.
map = W.map;
places = [W.boxes.place];
stock = W.shelf(1:W.slotCount);
reserved = stock(stock>0);
must(numel(unique(reserved))==numel(reserved) && all(~physical | physical==W.shelf),'slot contents');
for s = find(stock>0)
    i = stock(s);
    k = W.slotIsland(s);
    must(~W.heavy(i) || k==map.strongIsland,'side load');
    job = W.assigned(i);
    inbound = job && W.jobs(job).kind=="Store" && W.jobs(job).toPlace==map.rackIn(k);
    must(physical(s)==i || places(i)==map.rackIn(k) || inbound || ...
        (isfield(W,'fault') && W.fault.reserve(i)),'slot claim');
end
for k = map.blockOrder
    content = stock(W.slotIsland==k & stock>0);
    must(nnz(~ismember(content,physical))<=map.beltCount,'open deliveries');
    if k==map.strongIsland
        must(nnz(~W.heavy(content))<=W.lightLimit,'reserved heavy capacity');
    end
    i = W.racking(k);
    if i
        must(any(content==i) && (any(physical==i) || places(i)==map.rackIn(k)),'active rack arm');
    end
end
for d = find(W.unloading>0)
    must(places(W.unloading(d))==map.names(d),'active door arm');
end
for q = 1:numel(W.belt)
    line = W.belt{q};
    must(numel(line)<=map.beltCount && isequal(reshape(sort(line),1,[]), ...
        reshape(find(places==map.queueNames(q)),1,[])),'belt stock');
    for i = reshape(line,1,[])
        must(~W.assigned(i) || line(1)==i,'belt pickup');
        k = find(map.rackIn==map.queueNames(q),1);
        if ~isempty(k)
            must(any(stock==i & W.slotIsland==k) && (~any(W.racking==i) || line(1)==i),'rack intake');
        end
    end
end
must(all(~feeds | feeds==W.feed),'physical feeds');
for pos = find(W.feed & ~feeds)
    i = W.feed(pos);
    lane = find(any(map.feeds==pos,2),1);
    p = W.lanes(lane);
    live = false;
    if p
        n = numel(W.pallets(p).boxIds);
        seq = W.sequence{p};
        live = any(seq(n+1:min(n+map.feedCount,end))==i);
    end
    must(live || W.retrieving(i) || any(places(i)==map.rackOut),'speculative feed');
end
end

function must(valid,name)
if ~valid
    error('rap:WarehouseState','Invalid island %s.',name);
end
end
