function [arrival,drive] = predictArrivals(m,s,order)
%PREDICTARRIVALS Project committed routes then assign earliest available cars.
% Each rack has a FIFO of pickup times for the two output positions.
arm = s.racks;
vehicles = s.fleet;
drive = s.booked;
gate = repmat(s.now,numel(arm),m.beltCount);
eta = -ones(1,size(s.jobs,1));
for i = [s.ahead order]
    if eta(i)>=0
        continue
    end
    job = s.jobs(i,:);
    src = job(1);
    dst = job(2);
    ready = job(3);
    k = job(4);
    out = job(5);
    pickup = job(7);
    if k
        ready = max([ready arm(k) gate(k,1)])+m.time.rackS;
        arm(k) = ready;
    end
    if out
        ready = max(ready,gate(out,end));
    end
    if job(6)>=0
        eta(i) = job(6);
    else
        empty = m.distance(vehicles(:,2),src)*m.time.cellS;
        [at,r] = min(max(vehicles(:,1),ready)+empty);
        loaded = m.distance(src,dst)*m.time.cellS;
        drive = drive+empty(r)+loaded;
        pickup = at+m.time.pickS;
        eta(i) = pickup+loaded+m.time.dropS;
        vehicles(r,:) = [eta(i) dst];
    end
    if out
        gate(out,:) = [gate(out,2:end) max(ready,pickup)];
    end
end
arrival = eta(1:numel(order));
end
