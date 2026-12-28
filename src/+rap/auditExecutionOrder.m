function checks = auditExecutionOrder(G)
%AUDITEXECUTIONORDER Verify required boundaries directly from the original tracks.
a = G.rows;
d = G.source;
n = size(a,1);
checks = rap.executionCycles(n,G.edges);
assert(all(checks),'rap:ExecutionCycle','Precedence cycle.');
src = G.edges(:,1);
dst = G.edges(:,2);
assert(all(a(src,4)<=a(dst,3)) && all(a(:,3)<=a(:,4)), ...
    'rap:ExecutionOrder','Schedule reversed.');
k = find(diff(a(:,1))==0);
need([k k+1],1,'Actor sequence');
p = G.timing;
m = rap.warehouseMap("islands");
total = d.report.endS;
% Each original tick has a unique cell owner. Record entrances by looking
% backward through complete visits, independently of the release construction.
groups = cell(numel(m.walkable),1);
for r = 1:p.robots
    z = d.paths{r};
    id = find(a(:,1)==r);
    row = id(a(id,2)==1);
    shift = find(any(diff(z),2));
    assert(isequal(shift,a(row,4)) && isequal(z(shift+1,:),a(row,5:6)) && ...
        a(id(1),3)==0 && a(id(end),4)==total && ...
        all(a(id(1:end-1),4)==a(id(2:end),3)),'rap:ExecutionOrder','Missing travel or idle span.');
    h = a(row,7)*p.angleUnit;
    delta = z(shift+1,:)-z(shift,:);
    assert(isequal(delta,round([cos(h) sin(h)])),'rap:ExecutionOrder','Wrong orientation.');
    starts = [0;shift];
    until = [shift;total+1];
    sites = z(starts+1,:);
    keys = sub2ind(size(m.walkable),sites(:,2),sites(:,1));
    visits = [starts until [0;row] [row;0] r*ones(size(starts))];
    for u = reshape(unique(keys),1,[])
        groups{u} = [groups{u};visits(keys==u,:)];
    end
end
pairs = zeros(n,2);
used = 0;
for j = 1:numel(groups)
    if isempty(groups{j})
        continue
    end
    q = sortrows(groups{j},1);
    assert(all(q(1:end-1,2)<q(2:end,1)),'rap:ExecutionOrder','Shared cell or step endpoint.');
    changed = find(diff(q(:,5))~=0);
    cnt = numel(changed);
    pairs(used+(1:cnt),:) = [q(changed,4) q(changed+1,3)];
    used = used+cnt;
end
need(pairs(1:used,:),2,'Cell release');
% Read the carton and pallet chains without using the planner.
taken = find(G.index>0 & d.e(:,5)~="");
[~,owner] = ismember(d.e(taken,5),d.ids);
history = sortrows([owner taken],[1 2]);
same = find(diff(history(:,1))==0);
need([G.index(history(same,2)) G.index(history(same+1,2))],3,'Carton handoff');
tags = ismember(d.e(:,3),["Place" "Convey" "Load"]);
pids = unique(d.e(tags,6));
for j = 1:numel(pids)
    events = G.index(tags & d.e(:,6)==pids(j));
    need([events(1:end-1) events(2:end)],6,'Pallet handoff');
end
% Recover FIFO order directly from the physical producers and completion events.
% The first release of a deck may depend on both door controllers.
put = find(ismember(d.e(:,3),["Unload" "Drop" "Retrieve" "Shelve"]) & d.e(:,8)~="RET");
locations = d.e(put,8);
consume = find(ismember(d.e(:,3),["Pick" "Shelve" "Retrieve" "Place" "Sort"]));
[~,key] = ismember(d.e(:,5),d.ids);
out = zeros(size(put));
for j = 1:numel(d.ids)
    a1 = find(key(put)==j);
    a2 = consume(key(consume)==j);
    assert(numel(a1)==numel(a2) && all(put(a1)<a2),'rap:ExecutionOrder','Missing producer.');
    out(a1) = a2;
end
ports = unique(locations);
fifo = zeros(2*numel(put),2);
capacity = zeros(numel(put),2);
nf = 0;
nc = 0;
for j = 1:numel(ports)
    pick = find(locations==ports(j));
    y = G.index(out(pick));
    x = G.index(put(pick));
    assert(issorted(out(pick)),'rap:ExecutionOrder','Consumer ordering.');
    count = numel(pick)-1;
    if count>0
        fifo(nf+(1:2*count),:) = [x(1:end-1) x(2:end);y(1:end-1) y(2:end)];
        nf = nf+2*count;
    end
    width = 1+(m.beltCount-1)*any(m.queueNames==ports(j));
    total = max(0,numel(x)-width);
    if total>0
        capacity(nc+(1:total),:) = [y(1:total) x(1+width:end)];
        nc = nc+total;
    end
end
need(fifo(1:nf,:),4,'FIFO precedence');
need(capacity(1:nc,:),5,'Queue capacity');
for j = 1:numel(d.orders)
    key = startsWith(d.e(:,5),string(d.orders(j).orderId)+"-");
    trg = G.index(key & ismember(d.e(:,3),["Pick" "Retrieve" "Scan"]));
    trg = trg(a(trg,3)>=d.orders(j).releaseS);
    for u = 1:numel(m.belts)
        z = find(key & d.e(:,3)=="Unload" & d.e(:,4)=="U"+string(u),1,'last');
        if ~isempty(z)
            n = G.index(z);
            valid = trg(a(trg,3)>=a(n,4));
            need([repmat(n,numel(valid),1) valid],7,'Release after intake');
        end
    end
end
for kind = 4:5
    part = a(a(:,2)==kind,:);
    unit = str2double(extractAfter(d.e(part(:,8),4),1));
    span = [p.pickS p.dropS];
    assert(all(part(:,1)==unit & part(:,4)-part(:,3)==span(kind-3)) && ...
        size(part,1)==numel(d.jobs),'rap:ExecutionOrder','Missing vehicle service.');
end

    function need(links,rule,why)
        have = G.edges(G.edges(:,3)==rule,1:2);
        assert(all(ismember(links,have,'rows')),'rap:ExecutionOrder','Missing relation. %s.',why);
    end
end
