function [summary,close,grants,pose] = auditWarehouseRun(G,z,H)
%AUDITWAREHOUSERUN Check permissions, actual sampled service, custody and final dispatch.
p = G.timing;
grants = rap.executionGrants(G,H);
pose = rap.executionPoses(H,p);
a = G.rows;
edges = G.edges;
assert(all(grants(:,4)>grants(:,3)) && all(grants(:,3)>=0), ...
    'rap:ExecutionOrder','Unstarted work.');
i = edges(:,1);
j = edges(:,2);
within = grants(i,1)==grants(j,1);
assert(all(edges(within,3)==1 & i(within)+1==j(within) & a(i(within),2)==1 & ...
    a(j(within),2)==1 & a(i(within),7)==a(j(within),7)) && ...
    all(grants(i(~within),4)<=grants(j(~within),3)), ...
    'rap:ExecutionOrder','Early grant.');
first = find(grants(:,1)==(1:size(a,1)).');
assert(all(grants(first,3)>=a(first,3)*p.period-(a(first,2)==16)) && ...
    all(grants(:,4)>=(a(:,2)==3 | a(:,2)==16).*a(:,4)*p.period),'rap:ExecutionOrder','Clock floor.');
actual = grants(:,4)-grants(:,3);
factor = ones(size(actual));
if z.slow
    factor(a(:,1)==p.robots+p.slowArm) = p.armDurationFactor;
end
svc = a(:,2)>=4 & a(:,2)~=16;
assert(all(actual(svc)==ceil((a(svc,4)-a(svc,3))*p.period.*factor(svc))) && ...
    all(actual(a(:,2)==2)==p.quarterS*p.period),'rap:ExecutionDuration','Changed service duration.');
% Compare physical centre distances over complete service intervals, including the first tick.
maxResidual = 0;
for r = 1:p.robots
    q = pose(:,3*r-2:3*r);
    lagged = q(:,1:2)-z.parameters(r,2:3);
    v = vecnorm(diff(q(:,1:2)),2,2)/p.stepS;
    assert(max(v)<=p.speed+1e-8 && max(abs(diff(q(:,3))))<=p.angleUnit/p.quarterS*p.stepS+1e-9, ...
        'rap:ExecutionMotion','Speed or yaw limit.');
    assert(max(vecnorm(diff(q(:,1:2),2),2,2))/p.stepS^2<=p.accel+1e-7, ...
        'rap:ExecutionMotion','Acceleration limit.');
    if z.slow && r==p.slowRobot
        k = find(a(:,1)==r & a(:,2)==1,1);
        at = grants(k,3);
        assert(~isempty(k) && at+p.period*p.slowS<=numel(v) && ...
            all(v(at+(1:p.period*p.slowS))<=p.speed*p.slowFactor+1e-8),'rap:ExecutionMotion','Slow interval.');
    end
    for k = reshape(find(a(:,1)==r & a(:,2)~=1),1,[])
        use = grants(k,3)+1:grants(k,4)+1;
        target = (a(k,5:6)-.5)*p.cellM;
        errorM = vecnorm(lagged(use,:)-target,2,2);
        maxResidual = max(maxResidual,max(errorM));
        if a(k,2)==2
            assert(abs(q(use(end),3)-a(k,7)*p.angleUnit)<1e-12,'rap:ExecutionMotion','Turn heading.');
        end
    end
    % Check every intermediate centre line and preserve nonzero speed during a granted run.
    for k = reshape(first(a(first,1)==r & a(first,2)==1),1,[])
        n = grants(k,2);
        use = grants(k,3)+1:grants(k,4)+1;
        heading = a(k,7)*p.angleUnit;
        vec = round([cos(heading) sin(heading)]);
        target = (a(n,5:6)-.5)*p.cellM;
        origin = target-(n-k+1)*p.cellM*vec;
        dist = lagged(use,:)-origin;
        along = dist*vec.';
        side = abs(dist*[-vec(2);vec(1)]);
        assert(all(abs(q(use,3)-heading)<1e-10) && max(side)<=1e-5 && ...
            abs(along(1))<=1e-5 && abs(along(end)-(n-k+1)*p.cellM)<=1e-5 && ...
            all(diff(along(1:end-p.settleSamples))>0),'rap:ExecutionMotion','Broken straight run.');
    end
end
assert(maxResidual<=1e-5,'rap:ExecutionMotion','Vehicle did not settle.');
[best,close] = rap.vehicleClearance(p,pose);
assert(best(4)>0,'rap:ExecutionCollision','Vehicle rectangles intersect.');
summary = ledger(G,grants);
summary.closest = best;
summary.under100 = size(close,1);
summary.maxSettlingM = maxResidual;
summary.samples = size(H,1);
summary.activeEndS = (size(H,1)-1)*p.stepS;
summary.longer = summary.activeEndS/G.source.report.endS-1;
summary.grantSha = rap.executionHash(grants);
summary.straights = nnz(a(first,2)==1);
summary.coasting = nnz(a(:,2)==1)-summary.straights;
end

function r = ledger(G,grant)
% Sort by measured completion, using source serial order only to break tied clocks.
d = G.source;
ids = d.ids;
e = d.e;
t = G.timing;
index = G.index;
billed = find(index>0);
[~,s] = sortrows([grant(index(billed),4) billed]);
billed = billed(s);
nodes = index(billed);
assert(isequal(G.rows(nodes,8),billed),'rap:ExecutionOrder','Action mapping.');
pos = strings(size(ids));
state = strings(size(ids));
[got,b] = ismember(e(:,5),ids);
arrival = find(e(:,3)=="BoxArrival");
assert(numel(arrival)==numel(ids) && all(got(arrival)) && numel(unique(b(arrival)))==numel(ids), ...
    'rap:ExecutionCustody','Carton roster.');
pos(b(arrival)) = e(arrival,8);
initial = zeros(size(ids));
initial(b(arrival)) = d.t(arrival);
state(b(arrival)) = "Received";
jobs = split(d.jobs,"|",2);
pickup = find(e(:,3)=="Pick");
drop = find(e(:,3)=="Drop");
jobRef = zeros(size(index));
for phase = 1:2
    selected = pickup;
    if phase==2
        selected = drop;
    end
    [ok,number] = ismember(join(e(selected,[4 5 2]),"|",2), ...
        join(["R"+jobs(:,2) jobs(:,3) jobs(:,8+phase)],"|",2));
    assert(all(ok) && numel(unique(number))==size(jobs,1),'rap:ExecutionCustody','Service roster.');
    jobRef(selected) = number;
end
decks = unique(e(e(:,3)=="Convey",6));
[~,deck] = ismember(e(:,6),decks);
loaded = false(size(decks));
sent = loaded;
out = loaded;
packed = repmat({strings(1,0)},size(decks));
sealed = zeros(size(decks));
scan = strings(size(ids));
units = string({d.orders.orderId});
order = cell(1,t.stations);
for n = 1:numel(billed)
    k = billed(n);
    j = nodes(n);
    action = e(k,3);
    actor = e(k,4);
    i = b(k);
    p = deck(k);
    dest = e(k,8);
    start = grant(j,3)*t.stepS;
    stop = grant(j,4)*t.stepS;
    if i
        assert(start>=initial(i),'rap:ExecutionCustody','Handled before arrival.');
    end
    u = G.rows(j,1)-t.robots;
    if u>0 && u<=t.stations
        assert(t.arms(u)==actor,'rap:ExecutionOrder','Different handling arm.');
        order{u}(end+1) = k;
    end
    switch action
        case "Unload"
            assert(pos(i)=="IN-"+extractAfter(actor,1) && dest=="B"+extractAfter(actor,1), ...
                'rap:ExecutionCustody','Wrong intake.');
            pos(i) = dest;
        case {"Pick","Drop"}
            q = jobs(jobRef(k),:);
            take = action=="Pick";
            expected = actor;
            if take
                expected = q(11);
            end
            spot = 6-2*take;
            assert(isequal(G.rows(j,5:6),str2double(q(spot:spot+1))) && pos(i)==expected && ...
                ((take && dest==actor) || (~take && dest==q(12))),'rap:ExecutionCustody','Robot handoff.');
            pos(i) = dest;
            if dest=="RET"
                state(i) = "Returned";
            end
        case {"Shelve","Retrieve"}
            assert(startsWith(pos(i),actor+"-") && startsWith(dest,actor+"-") && ...
                (action~="Shelve" || pos(i)==actor+"-IN") && ...
                (action~="Retrieve" || dest==actor+"-OUT"),'rap:ExecutionCustody','Rack handoff.');
            pos(i) = dest;
        case "Scan"
            assert(pos(i)==dest && startsWith(dest,"F"+extractAfter(actor,1)+"-"), ...
                'rap:ExecutionCustody','Missing scan input.');
            scan(i) = actor;
        case {"Place","Sort"}
            assert(scan(i)==actor && startsWith(pos(i),"F"),'rap:ExecutionCustody','Transfer before scan.');
            pos(i) = dest;
            if action=="Sort"
                state(i) = "Returned";
            else
                assert(p>0 && dest==decks(p) && ~sealed(p),'rap:ExecutionCustody','Sealed placement.');
                packed{p}(end+1) = ids(i);
                if e(k,9)=="closed"
                    sealed(p) = stop;
                end
            end
        case "Convey"
            assert(sealed(p)>0 && sealed(p)<=start && ~out(p),'rap:ExecutionCustody','Unsealed conveyor.');
            out(p) = true;
        case "Load"
            assert(out(p) && ~sent(p) && ~loaded(p),'rap:ExecutionCustody','Transfer to truck.');
            loaded(p) = true;
        case "Depart"
            for pp = find(loaded).'
                state(ismember(ids,packed{pp})) = "Shipped";
            end
            sent = sent | loaded;
            loaded(:) = false;
    end
end
for j = 1:t.stations
    require = reshape(find(e(:,4)==t.arms(j)),1,[]);
    assert(isequal(reshape(order{j},1,[]),require),'rap:ExecutionOrder','Arm sequence.');
end
for j = 1:numel(decks)
    ix = find(contains(d.decks,"|"+decks(j)+"|"),1,'last');
    fields = split(d.decks(ix),"|");
    target = reshape(extractBefore(fields(5:end),","),1,[]);
    assert(isequal(target,packed{j}),'rap:ExecutionCustody','Pallet content or stacking order.');
end
assert(all(sent) && isequal(pos,d.where) && isequal(d.states,state), ...
    'rap:ExecutionCustody','Final box, pallet or truck mismatch.');
times = zeros(numel(units),3);
for j = 1:numel(units)
    selection = startsWith(decks,units(j)+"-");
    light = d.orders(j).closedS;
    original = max(d.t(e(:,9)=="closed" & startsWith(e(:,6),units(j)+"-")));
    assert(light==original,'rap:ExecutionCustody','Original closing clock.');
    later = max(sealed(selection));
    times(j,:) = [light later later/light-1];
end
r = struct('cartons',numel(ids),'decks',numel(decks),'armActions',cellfun(@numel,order), ...
    'orders',times,'lightEndS',d.report.endS,'whereSha',rap.gate4Hash(join(ids+"|"+state+"|"+pos,newline)));
end
