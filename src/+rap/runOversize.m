function out = runOversize(items,map)
%RUNOVERSIZE One vehicle, integer clock and independent truck loading.
if nargin<2
    map = rap.oversizeMap();
end
if ~isequaln(map,rap.oversizeMap())
    error('rap:OversizeInput','Unexpected aisle map.');
end
items = rap.oversizeInput(items,map);
n = numel(items);
time = map.time;
arrival = [items.arrivalS];
known = [items.knownS];
recall = [items.recallS];
[~,names] = sort(string({items.itemId}));
rank = zeros(n,1);
rank(names) = 1:n;
[~,ix] = sortrows([reshape([items.dueS],[],1) rank]);
priority = ix.';
[~,ix] = sortrows([recall(:) (1:n).']);
urgency = ix.';
location = zeros(1,n);
asked = false(1,n);
waiting = zeros(1,0);
book = inf(1,n);
ship = inf(1,n);
% Terminal code, admitted, seconds outside, loaded, exit, manual intervention.
facts = repmat([0 -1 -1 -1 -1 0],n,1);
events = zeros(0,5);
legs = zeros(0,10);
pos = [map.yMm(map.in) map.centerMm(map.in)];
job = 0;
source = 0;
target = 0;
edge = [];
phase = "idle";
finish = Inf;
work = 0;
since = 0;
clock = 0;
inputs = unique([arrival known recall(isfinite(recall))]);
while true
    complete();
    for k = find(book==clock)
        note(17,k,map.out,map.truck);
        book(k) = Inf;
        ship(k) = ceil(clock/time.truckS)*time.truckS;
        location(k) = map.truck;
        facts(k,4) = clock;
    end
    for k = find(ship==clock)
        note(18,k,map.truck,map.sent);
        ship(k) = Inf;
        done(k,map.sent);
    end
    for k = find(recall==clock)
        if ismember(location(k),[map.sent map.human map.truck])
            note(2,k,location(k),map.human);
            facts(k,6) = 1;
        else
            note(1,k,location(k),map.ret);
            asked(k) = true;
            book(k) = Inf;
            if k==job && target~=map.ret && phase~="placing"
                note(9,k,target,map.ret);
                target = map.ret;
                if phase=="carrying"
                    if clock>edge(1)
                        stop();
                    else
                        depart(target,k);
                    end
                end
            end
        end
    end
    for k = find(arrival==clock)
        b = items(k);
        note(3,k,0,0);
        if any([b.lengthMm b.widthMm b.heightMm b.weightKg]>map.itemLimit)
            note(4,k,0,map.human);
            done(k,map.human);
            facts(k,[3 6]) = [0 1];
        else
            waiting(end+1) = k;
        end
    end
    while ~isempty(waiting) && nnz(location==map.in)<map.capacity(map.in)
        k = waiting(1);
        waiting(1) = [];
        location(k) = map.in;
        facts(k,2:3) = [clock clock-arrival(k)];
        note(5,k,0,map.in);
    end
    if mod(clock+time.openS,time.truckS)==0
        free = priority(location(priority)==map.out & ~asked(priority));
        for j = 1:min(numel(free),floor(time.openS/time.loadS))
            k = free(j);
            book(k) = clock+j*time.loadS;
            note(16,k,map.out,map.truck);
        end
    end
    if phase=="idle"
        [job,target] = next();
        since = clock;
        if job
            source = location(job);
            note(6,job,source,target);
            phase = "approach";
            depart(source,0);
            complete();
        elseif pos(1)~=map.yMm(map.in)
            note(14,0,map.cart,map.in);
            phase = "parking";
            depart(map.in,0);
        end
    end
    if phase=="idle" && all(facts(:,1)>0) && ~any(recall>clock)
        break
    end
    opening = Inf;
    if any(location==map.out & ~asked & ~isfinite(book))
        opening = clock+time.truckS-mod(clock+time.openS,time.truckS);
    end
    future = [inputs(inputs>clock) opening finish book ship];
    if min(future)<=clock || ~isfinite(min(future))
        error('rap:OversizeStalled','Unfinished goods with no future event.');
    end
    clock = min(future);
end
out = struct('log',events,'items',items,'summary',facts,'legs',legs,'endS',clock, ...
    'busyS',work,'sentAsItem',strings(1,0),'map',map);
out.positions = rap.oversizeTravel(legs,clock,map);

    function note(kind,id,a,b)
        events(end+1,:) = [clock kind id a b];
    end

    function done(id,address)
        location(id) = address;
        facts(id,[1 5]) = [address clock];
    end

    function [id,address] = next()
        id = 0;
        address = 0;
        urgent = urgency(asked(urgency) & ismember(location(urgency),[map.in map.bays map.out]));
        if ~isempty(urgent)
            id = urgent(1);
            address = map.ret;
            return
        end
        eligible = priority(known(priority)<=clock & ismember(location(priority),[map.in map.bays]));
        if ~isempty(eligible) && nnz(location==map.out)<map.capacity(map.out)
            id = eligible(1);
            address = map.out;
            return
        end
        incoming = find(location==map.in);
        freeBays = map.bays(~ismember(map.bays,location));
        if ~isempty(incoming) && ~isempty(freeBays)
            [~,first] = min(arrival(incoming));
            id = incoming(first);
            address = freeBays(1);
        end
    end

    function depart(address,load)
        point = [map.yMm(address) map.centerMm(address)];
        delta = max(abs(point-pos));
        duration = rap.oversizeSeconds(delta,map);
        ramp = min(duration/2,map.speedMmS/map.accelMmS2);
        finish = clock+duration;
        edge = [clock finish pos point load 1 ramp duration];
    end

    function stop()
        % Preserve velocity, brake monotonically, then restart from rest.
        dt = clock-edge(1);
        ramp = edge(9);
        total = edge(10);
        u = min([dt ramp total-dt]);
        scale = (edge(5:6)-edge(3:4))/(ramp*(total-ramp));
        distance = min(dt,ramp)^2/2+ramp*max(0,dt-ramp)-max(0,dt-(total-ramp))^2/2;
        here = edge(3:4)+distance*scale;
        landing = here+u^2*scale/2;
        finish = clock+ceil(u-1e-10);
        edge(2) = clock;
        legs = [legs;edge;clock finish here landing job 2 u finish-clock];
        edge = [];
        pos = landing;
        phase = "braking";
        note(10,job,map.cart,map.ret);
    end

    function complete()
        while finish==clock
            if ~isempty(edge)
                if edge(10)>0
                    legs(end+1,:) = edge;
                end
                pos = edge(5:6);
                edge = [];
            end
            switch phase
                case "approach"
                    note(7,job,source,target);
                    phase = "lifting";
                    finish = clock+time.pickS;
                case "lifting"
                    note(8,job,source,target);
                    location(job) = map.cart;
                    phase = "carrying";
                    depart(target,job);
                case "braking"
                    note(11,job,map.cart,target);
                    phase = "carrying";
                    depart(target,job);
                case "carrying"
                    note(12,job,map.cart,target);
                    phase = "placing";
                    finish = clock+time.dropS;
                otherwise
                    if phase=="placing"
                        note(13,job,map.cart,target);
                        location(job) = target;
                        if target==map.ret
                            done(job,map.ret);
                        end
                    else
                        note(15,0,map.cart,map.in);
                    end
                    phase = "idle";
                    work = work+clock-since;
                    job = 0;
                    target = 0;
                    finish = Inf;
            end
        end
    end
end
