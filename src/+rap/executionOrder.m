function G = executionOrder(W)
%EXECUTIONORDER Time-independent cell and handling dependencies from a completed light run.
% Segment columns are actor, kind, original start/end seconds, final x/y cell,
% unwrapped heading in right angles, and one-based source event number.
d = rap.executionSource(W);
m = rap.warehouseMap("islands");
p = rap.vehicleTiming();
e = d.e;
t = d.t;
units = p.robots+p.stations;
names = ["Move" "Turn" "Wait" "Pick" "Drop" "Stop" "Unload" "Shelve" "Retrieve" ...
    "Scan" "Place" "Sort" "NewPallet" "Convey" "Load" "Depart"];
[~,kind] = ismember(e(:,3),names);
assert(all(kind>0 | ismember(e(:,3),["OrderArrival" "BoxArrival" "RecallRequest" ...
    "TruckReady" "RobotFailure" "RobotRecovery"])),'rap:ExecutionInput','Unsupported event.');
stream = cell(p.agents,1);
assert(numel(d.paths)==p.robots,'rap:ExecutionInput','Expected the island fleet.');
for r = 1:p.robots
    track = d.paths{r};
    assert(size(track,1)==d.report.endS+1 && isequal(track(1,:),m.robots(r,:)), ...
        'rap:ExecutionInput','Initial cell or time horizon.');
    who = e(:,4)=="R"+string(r);
    stream{r} = vehicle(m,r,track,kind,t,who,e);
end
amount = [m.time.handleS m.time.rackS m.time.rackS m.time.scanS m.time.placeS ...
    m.time.placeS m.time.swapS m.time.conveyS m.time.loadS 0];
work = find(kind>=7);
[~,staff] = ismember(e(work,4),p.arms);
actor = p.robots+staff;
actor(kind(work)>=15) = p.agents;
starts = t(work)-reshape(amount(kind(work)-6),[],1);
idle = zeros(1,p.transport-1);
for k = reshape(find(kind(work)==14),1,[])
    j = find(idle<=starts(k),1);
    assert(~isempty(j),'rap:ExecutionInput','Parallel transfer limit.');
    actor(k) = units+j;
    idle(j) = t(work(k));
end
assert(all(actor>p.robots),'rap:ExecutionInput','Unrecognized station.');
jobs = [actor kind(work) starts t(work) zeros(numel(work),3) work];
for j = units:-1:p.robots+1
    stream{j} = jobs(actor==j,:);
end
for j = units+1:p.agents
    stream{j} = jobs(actor==j,:);
end
a = vertcat(stream{:});
count = size(a,1);
last = cumsum(cellfun(@(x)size(x,1),stream));
has = find(a(:,8)>0);
index = zeros(size(e,1),1);
index(a(has,8)) = has;
assert(isequal(find(index>0),find(kind>=4 | e(:,3)=="RobotRecovery")), ...
    'rap:ExecutionInput','Missing assigned events.');
j = find(diff(a(:,1))==0);
edges = [j j+1 ones(size(j))];
% Recover cell releases in chronological order. A release is the previous
% occupant's completed exit step, never its arrival or predicted departure.
ix = find(a(:,2)==1);
[~,order] = sortrows(a(ix,[3 1]));
ix = ix(order);
direction = [1 0;0 1;-1 0;0 -1];
xy = a(ix,5:6);
from = xy-direction(1+mod(a(ix,7),4),:);
src = sub2ind(size(m.walkable),from(:,2),from(:,1));
dst = sub2ind(size(m.walkable),xy(:,2),xy(:,1));
assert(all(m.walkable(src) & m.walkable(dst)) && ...
    all(m.distance(sub2ind(size(m.distance),m.index(src),m.index(dst)))==1), ...
    'rap:ExecutionInput','Illegal lane crossing.');
clearance = zeros(numel(m.walkable),1);
previous = zeros(size(ix));
for k = 1:numel(ix)
    old = clearance(dst(k));
    if old>0 && a(old,1)~=a(ix(k),1)
        previous(k) = old;
    end
    clearance(src(k)) = ix(k);
end
pair = previous>0;
edges = [edges;previous(pair) ix(pair) 2*ones(nnz(pair),1)];
edges = [edges;transfers(m,d,a,index)];
edges = unique(edges,'rows');
assert(all(a(edges(:,1),4)<=a(edges(:,2),3)),'rap:ExecutionInput','Source time reversal.');
G = struct('rows',a,'edges',edges,'index',index,'names',names,'last',last,'source',d,'timing',p);
G.check = rap.auditExecutionOrder(G);
assert(count==last(end),'rap:ExecutionInput','Segment extent.');
end

function rows = vehicle(m,r,path,kind,t,who,e)
endS = size(path,1)-1;
delta = diff(path);
[ok,h] = ismember(delta,[1 0;0 1;-1 0;0 -1;0 0],'rows');
assert(all(ok),'rap:ExecutionInput','Nonadjacent movement.');
moving = find(h<=4);
services = find(who & (kind==4 | kind==5 | e(:,3)=="RobotRecovery"));
op = kind(services);
op(op==0) = 6;
start = t(services);
start(op==4) = start(op==4)-m.time.pickS;
start(op==5) = start(op==5)-m.time.dropS;
start(op==6) = t(who & e(:,3)=="RobotFailure");
% Partition stationary intervals at completed service and stop boundaries.
fixed = [start t(services) op services;moving-1 moving ones(numel(moving),1) zeros(numel(moving),1)];
fixed = sortrows(fixed,1);
prior = [0;fixed(:,2)];
later = [fixed(:,1);endS];
assert(all(later>=prior),'rap:ExecutionInput','Movement overlaps service.');
gaps = later>prior;
parts = sortrows([fixed;prior(gaps) later(gaps) 3*ones(nnz(gaps),1) zeros(nnz(gaps),1)],1);
rows = zeros(size(parts,1)+2*numel(moving),8);
at = 0;
heading = 0;
for i = 1:size(parts,1)
    a = parts(i,1);
    b = parts(i,2);
    if parts(i,3)==1
        turns = mod(h(b)-1-heading,4);
        if turns==3
            turns = -1;
        end
        for k = 1:abs(turns)
            heading = heading+sign(turns);
            at = at+1;
            rows(at,:) = [r 2 a a path(a+1,:) heading 0];
        end
    end
    at = at+1;
    rows(at,:) = [r parts(i,3) a b path(b+1,:) heading parts(i,4)];
end
rows = rows(1:at,:);
end

function links = transfers(m,d,a,index)
e = d.e;
n = size(e,1);
names = [m.queueNames [m.slots.slotId] m.feedList];
cap = ones(1,numel(names));
cap(1:numel(m.queueNames)) = m.beltCount;
[~,port] = ismember(e(:,8),names);
[~,box] = ismember(e(:,5),d.ids);
[~,pid] = ismember(e(:,6),unique(e(:,6)));
[~,door] = ismember(e(:,4),"U"+string(1:numel(m.belts)));
labels = string({d.orders.orderId});
[~,owner] = ismember(extractBefore(d.ids,"-"),labels);
release = [d.orders.releaseS];
[~,group] = ismember(extractBefore(e(:,6),"-"),labels);
delivered = cell(size(labels));
rack = zeros(1,max(pid));
current = zeros(size(d.ids));
last = current;
ready = zeros(numel(labels),numel(m.belts));
put = cell(size(names));
take = put;
links = zeros(n*10,3);
top = 0;
for k = reshape(find(index),1,[])
    node = index(k);
    action = a(node,2);
    i = box(k);
    when = a(node,3);
    if i>0
        if last(i)>0
            top = top+1;
            links(top,:) = [last(i) node 3];
        end
        last(i) = node;
        o = owner(i);
        if action==7
            ready(o,door(k)) = node;
        elseif (action==9 || action==4 || action==10) && when>=release(o)
            for f = ready(o,:)
                if f>0 && a(f,4)<=when
                    top = top+1;
                    links(top,:) = [f node 7];
                end
            end
        end
        if action==4 || action==8 || action==9 || action==11 || action==12
            q = current(i);
            assert(q>0,'rap:ExecutionInput','No custody source.');
            take{q}(end+1,:) = [node i];
            current(i) = 0;
        end
        if action==7 || action==5 || action==8 || action==9
            q = port(k);
            if q>0
                put{q}(end+1,:) = [node i];
                current(i) = q;
            end
        end
    end
    if action==11 || action==14 || action==15
        p = pid(k);
        if rack(p)>0
            top = top+1;
            links(top,:) = [rack(p) node 6];
        end
        rack(p) = node;
        o = group(k);
        if action==14
            delivered{o}(end+1) = node;
        elseif action==15
            for f = delivered{o}
                if a(f,4)<=when
                    top = top+1;
                    links(top,:) = [f node 6];
                end
            end
        end
    end
end
for q = 1:numel(names)
    x = put{q};
    y = take{q};
    if isempty(x) && isempty(y)
        continue
    end
    assert(~isempty(x) && ~isempty(y) && isequal(x(:,2),y(:,2)), ...
        'rap:ExecutionInput','Queue coverage or FIFO order.');
    c = cap(q);
    for j = 2:size(x,1)
        links(top+(1:2),:) = [x(j-1,1) x(j,1) 4;y(j-1,1) y(j,1) 4];
        top = top+2;
        if j>c
            top = top+1;
            links(top,:) = [y(j-c,1) x(j,1) 5];
        end
    end
end
links = links(1:top,:);
end
