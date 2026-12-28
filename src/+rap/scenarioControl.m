function x = scenarioControl(source,i)
%SCENARIOCONTROL Reconstruct one prespecified non-AI proposal without simulation.
assert(isscalar(i) && i==fix(i) && i>=1 && i<=60 && ismember(source,["random" "rule"]));
m = rap.warehouseMap("islands");
x = struct('source',source,'seed',202749600+i,'mode',"through",'boxes',[4 4 4], ...
    'sizeMm',[235 345 175 230 120 190],'gapS',3,'fleet',4,'supply',"fixed", ...
    'recalls',[],'unreadable',[],'stops',[],'failures',[],'closures',[],'chargePct',100, ...
    'urgent',[],'changes',[],'heavy',[],'oversize',[],'why',"");
x.changes = struct('order',{},'timeS',{},'kind',{},'value',{});
x.failures = struct('unit',{},'startS',{},'lengthS',{});
policies = ["fixed" "oneway" "twoway"];
if source=="rule"
    labels = ["recall" "unreadable" "stop" "failure" "closure" "battery" "urgent" "change" "heavy" "oversize" "supply"];
    pairs = nchoosek(1:numel(labels),2);
    ids = pairs(1+mod(i-1,size(pairs,1)),:);
    when = m.time.handleS+mod(i-1,16);
    for j = ids
        switch j
            case 1
                x.recalls = [1 1 when];
            case 2
                x.unreadable = [1 2];
            case 3
                x.stops = [2 when 120];
            case 4
                units = ["R1" "U1" "K1" "A1" "E1"];
                x.failures = struct('unit',units(1+mod(i-1,numel(units))),'startS',when,'lengthS',599+mod(i-1,3));
            case 5
                x.closures = [1+mod(i-1,6) when 300];
            case 6
                x.chargePct = 10;
            case 7
                x.urgent = 1;
            case 8
                x.changes = struct('order',1,'timeS',when,'kind',"drop",'value',3);
            case 9
                x.heavy = [2 1];
            case 10
                x.oversize = [when -1];
            case 11
                x.supply = policies(2+mod(i-1,2));
        end
    end
    x.why = "Pair "+labels(ids(1))+" and "+labels(ids(2))+" during the first minute.";
else
    u = rap.seededUniform(72,2027490000+i);
    pick = @(id,lo,hi) lo+floor((hi-lo+1).*u(id));
    x.seed = pick(1,1,2000000000);
    stock = pick(2,0,1);
    if stock
        x.mode = "stock";
    end
    known = stock*5*m.time.loadS;
    count = pick(3,1,4);
    x.boxes = reshape(pick(4:3+count,1,8),1,[]);
    carton = [repelem(1:count,x.boxes).' (1:sum(x.boxes)).'];
    offsets = [0 cumsum(x.boxes)];
    carton(:,2) = carton(:,2)-reshape(offsets(carton(:,1)),[],1);
    n = size(carton,1);
    x.sizeMm = [band(210,410,u(8)) band(160,290,u(9)) band(120,230,u(10))];
    x.gapS = pick(11,1,9);
    x.fleet = pick(12,1,size(m.robots,1));
    x.supply = policies(pick(13,1,numel(policies)));
    x.chargePct = pick(14,10,100);
    c = pick(15,0,min(n,4));
    x.recalls = [carton(sample(n,c,u(16:19)),:) reshape(pick(20:19+c,known,1140),[],1)];
    x.unreadable = carton(sample(n,pick(24,0,min(n,2)),u(25:26)),:);
    x.heavy = carton(sample(n,pick(27,0,min(n,2)),u(28:29)),:);
    x.urgent = sample(count,pick(30,0,min(2,count)),u(31:32));
    c = pick(33,0,min(2,x.fleet));
    x.stops = [sample(x.fleet,c,u(34:35)).' reshape(pick(36:35+c,0,1140),[],1) ...
        reshape(pick(38:37+c,1,3600),[],1)];
    units = ["R"+string(1:x.fleet) "U"+string(1:numel(m.belts)) "K"+string(1:numel(m.rackIn)) ...
        "A"+string(1:m.armCount) "E1"];
    q = sample(numel(units),pick(40,0,3),u(41:43));
    for k = 1:numel(q)
        span = pick(46+k,0,3600);
        if ~span
            span = -1;
        end
        x.failures(k) = struct('unit',units(q(k)),'startS',pick(43+k,0,1140),'lengthS',span);
    end
    if pick(50,0,1)
        x.closures = [pick(51,1,6) pick(53,0,1140) pick(52,1,3600)];
    end
    labels = ["class" "due" "drop" "cancel"];
    for k = 1:pick(54,0,3)
        j = pick(54+k,1,count);
        action = pick(60+k,1,numel(labels));
        lo = [1 0 1 0];
        hi = [numel(labels) 14400 x.boxes(j) 0];
        x.changes(k) = struct('order',j,'timeS',pick(57+k,known,1140),'kind',labels(action), ...
            'value',pick(63+k,lo(action),hi(action)));
    end
    c = pick(67,0,2);
    x.oversize = [reshape(pick(68:67+c,0,300),[],1) reshape(pick(70:69+c,-1,1140),[],1)];
    x.why = "Uniform field sample with no repair or redraw.";
end
x = rap.validateScenario(x);
end

function v = sample(n,k,u)
pool = 1:n;
v = zeros(1,k);
for j = 1:k
    i = 1+floor(u(j)*numel(pool));
    v(j) = pool(i);
    pool(i) = [];
end
end

function z = band(a,b,u)
n = b-a+1;
bins = cumsum(n:-1:1);
k = 1+floor(u*bins(end));
row = find(k<=bins,1);
z = [a+row-1 b-(bins(row)-k)];
end
