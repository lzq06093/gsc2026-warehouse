function issues = auditOversize(items,map,observed,transfers)
%AUDITOVERSIZE Verify the separate aisle using manifests and recorded history.
issues = strings(0,1);
if nargin<4
    transfers = strings(1,0);
end
try
    replay(items,map,observed,transfers);
catch ex
    issues = string(ex.message);
    if ~strcmp(ex.identifier,'rap:OversizeAudit') && ~isempty(ex.stack)
        issues(2) = string(ex.identifier)+" line "+string(ex.stack(1).line);
    end
end
end

function replay(items,m,o,transfers)
n = numel(items);
ids = string({items.itemId});
need(numel(unique(ids))==n,'duplicate item');
need(isequal(reshape(transfers,1,[]),reshape(o.sentAsItem,1,[])) && ...
    all(ismember(transfers,ids)) && numel(unique(o.sentAsItem))==numel(o.sentAsItem),'duplicate or missing transfer');
need(m.boundsMm(1)>m.wallMm && m.xMm>m.boundsMm(1) && m.xMm<m.boundsMm(2) && ...
    m.bayXmm>m.boundsMm(2),'aisle overlaps the warehouse');
need(isequaln(m,rap.oversizeMap()),'aisle configuration');
need(size(o.log,2)==5 && all(isfinite(o.log),'all') && all(o.log==fix(o.log),'all') && ...
    issorted(o.log(:,1)) && all(o.log(:,1)>=0 & o.log(:,1)<=o.endS),'log clock');
incoming = [items.arrivalS];
release = [items.knownS];
recall = [items.recallS];
[~,alpha] = sort(ids);
order = zeros(n,1);
order(alpha) = 1:n;
[~,due] = sortrows([reshape([items.dueS],[],1) order]);
due = due.';
p = zeros(1,n);
present = false(1,n);
asked = false(1,n);
reservations = inf(1,n);
endAt = inf(1,n);
facts = repmat([0 -1 -1 -1 -1 0],n,1);
origin = m.in;
vehicle = 0;
state = 0;
target = 0;
next = 0;
first = 0;
last = 0;
busy = 0;
position = point(m.in);
leg = 1;
seen = zeros(1,0);
frame = zeros(1,0);
slot = 0;
at = 0;
for k = 1:size(o.log,1)
    row = o.log(k,:);
    at = row(1);
    code = row(2);
    i = row(3);
    a = row(4);
    b = row(5);
    need(code>=1 && code<=numel(m.events) && ((ismember(code,[14 15]) && i==0) || ...
        (~ismember(code,[14 15]) && i>=1 && i<=n)),'record identity');
    switch code
        case {1,2}
            need(~asked(i) && recall(i)==at && p(i)==a,'recall time or identity');
            asked(i) = true;
            late = any(p(i)==[m.truck m.sent m.human]);
            need((code==2)==late && ((late && b==m.human) || (~late && b==m.ret)),'late recall');
            reservations(i) = Inf;
            if late
                facts(i,6) = 1;
            end
        case 3
            need(~present(i) && incoming(i)==at && a==0 && b==0,'arrival');
            present(i) = true;
            seen(end+1) = i;
        case 4
            need(a==0 && b==m.human && present(i) && p(i)==0 && ~fits(i) && at==incoming(i),'unexpected handoff');
            p(i) = m.human;
            facts(i,:) = [p(i) -1 0 -1 at 1];
        case 5
            available = find(present & p==0);
            [~,j] = min(incoming(available));
            need(a==0 && b==m.in && ~isempty(j) && available(j)==i && fits(i),'entrance queue');
            p(i) = m.in;
            facts(i,2:3) = [at at-incoming(i)];
        case 6
            need(state==0 && vehicle==0 && p(i)==a && any(a==[m.in m.bays m.out]),'vehicle overlap or source');
            targets = find(asked & ismember(p,[m.in m.out m.bays]));
            goods = due(ismember(p(due),[m.in m.bays]) & release(due)<=at);
            if ~isempty(targets)
                [~,j] = min(recall(targets));
                need(b==m.ret && i==targets(j),'recall priority');
            elseif ~isempty(goods) && nnz(p==m.out)<m.capacity(m.out)
                need(i==goods(1) && b==m.out,'outbound priority');
            else
                queue = find(p==m.in);
                [~,j] = min(incoming(queue));
                vacant = setdiff(m.bays,p);
                need(~isempty(vacant) && b==min(vacant) && ~isempty(j) && i==queue(j),'bay selection');
            end
            vehicle = i;
            origin = a;
            target = b;
            first = at;
            state = 1;
            leave(a,0);
        case 7
            need(state==1 && i==vehicle && p(i)==a && a==origin && target==b,'pickup source');
            arrive();
            state = 2;
            next = at+m.time.pickS;
        case 8
            need(state==2 && i==vehicle && at==next && a==p(i) && b==target,'pickup duration');
            p(i) = m.cart;
            state = 3;
            if recall(i)==at && b~=m.ret
                last = at;
                next = at;
            else
                leave(target,i);
            end
        case 9
            need(ismember(state,1:3) && i==vehicle && asked(i) && recall(i)==at && ...
                target==a && target~=m.ret && b==m.ret,'invalid diversion');
            target = m.ret;
            if state==3 && last==at
                leave(target,i);
            end
        case 10
            need(state==3 && vehicle==i && a==m.cart && b==m.ret && ...
                recall(i)==at && at>last && at<next,'brake time');
            segment = o.legs(leg,:);
            need(segment(2)==at,'truncated leg');
            dt = at-last;
            T = segment(10);
            ramp = segment(9);
            peak = (segment(5:6)-segment(3:4))/(T-ramp);
            seconds = min([dt T-dt ramp]);
            vel = peak*seconds/ramp;
            if dt<ramp
                here = position+vel*dt/2;
            elseif T-dt<ramp
                here = segment(5:6)-vel*(T-dt)/2;
            else
                here = position+peak*(dt-ramp/2);
            end
            finish = here+vel*seconds/2;
            leg = leg+1;
            next = at+ceil(seconds-1e-10);
            need(near(o.legs(leg,:),[at next here finish i 2 seconds next-at]),'braking profile');
            position = finish;
            leg = leg+1;
            state = 4;
        case 11
            need(state==4 && i==vehicle && at==next && a==m.cart && b==m.ret,'restart');
            state = 3;
            leave(target,i);
        case 12
            need(state==3 && vehicle==i && a==m.cart && target==b && ...
                (b==m.ret || ~asked(i)),'drop after diversion');
            arrive();
            state = 5;
            next = at+m.time.dropS;
        case 13
            capacity(b,1);
            need(state==5 && vehicle==i && at==next && target==b && p(i)==m.cart && a==m.cart,'drop time or identity');
            p(i) = b;
            if b==m.ret
                need(asked(i),'unrequested return');
                facts(i,[1 5]) = [m.ret at];
            end
            busy = busy+at-first;
            vehicle = 0;
            state = 0;
        case 14
            need(state==0 && vehicle==0 && a==m.cart && b==m.in,'invalid parking');
            first = at;
            state = 6;
            leave(m.in,0);
        case 15
            need(state==6 && a==m.cart && b==m.in,'parking conflict');
            arrive();
            busy = busy+at-first;
            state = 0;
        case 16
            need(a==m.out && b==m.truck && mod(at+m.time.openS,m.time.truckS)==0 && ...
                p(i)==m.out && ~asked(i) && ~isfinite(reservations(i)),'truck window');
            if isempty(frame) || frame(1)~=at
                frame = [at due(p(due)==m.out & ~asked(due))];
                slot = 0;
            end
            slot = slot+1;
            need(i==frame(slot+1) && slot*m.time.loadS<=m.time.openS,'truck loading order');
            reservations(i) = at+slot*m.time.loadS;
        case 17
            need(~asked(i) && ~(recall(i)<at),'recalled item loaded');
            need(at==reservations(i) && p(i)==m.out && a==m.out && b==m.truck,'invalid loading');
            p(i) = m.truck;
            facts(i,4) = at;
            reservations(i) = Inf;
            endAt(i) = ceil(at/m.time.truckS)*m.time.truckS;
        case 18
            need(~(recall(i)<facts(i,4)),'recalled item shipped');
            need(p(i)==m.truck && b==m.sent && a==m.truck && at==endAt(i),'departure');
            p(i) = m.sent;
            facts(i,[1 5]) = [m.sent at];
    end
    capacity(m.in,0);
    need(nnz(p==m.cart)<=1,'double load');
end
need(state==0 && vehicle==0 && leg==size(o.legs,1)+1 && near(position,point(m.in)),'unfinished vehicle');
need(isequal(asked,reshape(isfinite(recall),1,[])) && all(present) && numel(seen)==n && ...
    all(ismember(p,[m.sent m.ret m.human])) && all(facts(:,1)>0),'missing inventory');
need(isequal(facts,o.summary) && o.busyS==busy && o.endS==max([0;o.log(:,1)]),'terminal records');
trace = o.positions;
need(isequal(size(trace),[o.endS+1 4]) && isequal(trace(:,1),(0:o.endS).') && ...
    all(trace(:,2)==m.xMm) && all(abs(diff(trace(:,4)))<=m.speedMmS+1e-6) && ...
    all(abs(diff([trace(1,4);trace(:,4);trace(end,4)],2))<=m.accelMmS2+1e-6),'speed or acceleration');
need(all(trace(:,2)-m.itemLimit(2)/2>=m.boundsMm(1) & trace(:,2)+m.itemLimit(2)/2<=m.boundsMm(2)) && ...
    all(trace(:,4)>=m.boundsMm(3)+m.itemLimit(1)/2-1e-6 & ...
    trace(:,4)<=m.boundsMm(4)-m.itemLimit(1)/2+1e-6),'outside aisle');
prev = 0;
stopped = point(m.in);
for row = o.legs.'
    need(row(1)>=prev && near(stopped,row(3:4).') && ...
        all(abs(trace(prev+1:row(1)+1,3:4)-stopped)<1e-6,'all'),'vehicle overlap or teleport');
    u = (0:row(2)-row(1)).';
    a = row(9);
    T = row(10);
    if row(8)==2
        q = min(u,a);
        ratio = q.*(2*a-q)/(a^2);
    else
        ratio = (u-a/2)/(T-a);
        mask = u<=a;
        ratio(mask) = u(mask).^2/(2*a*(T-a));
        mask = u>T-a;
        ratio(mask) = 1-(T-u(mask)).^2/(2*a*(T-a));
    end
    pos = (1-ratio).*row(3:4).'+ratio.*row(5:6).';
    need(near(trace(row(1)+1:row(2)+1,3:4),pos),'motion profile');
    stopped = pos(end,:);
    prev = row(2);
end
need(all(abs(trace(prev+1:end,3:4)-stopped)<1e-6,'all'),'unrecorded movement');

    function v = point(code)
        v = [m.yMm(code) m.centerMm(code)];
    end

    function yes = fits(id)
        x = items(id);
        yes = all([x.lengthMm x.widthMm x.heightMm x.weightKg]<=m.itemLimit);
    end

    function capacity(id,increment)
        if id==m.out
            need(nnz(p==id)+increment<=m.capacity(id),'exit capacity');
        elseif id==m.in
            need(nnz(p==id)+increment<=m.capacity(id),'entry capacity');
        elseif any(id==m.bays)
            need(nnz(p==id)+increment<=m.capacity(id),'bay capacity');
        end
    end

    function leave(address,cargo)
        last = at;
        goal = point(address);
        distance = max(abs(position-goal));
        rise = m.speedMmS/m.accelMmS2;
        if distance<m.speedMmS*rise
            T = ceil(2*sqrt(distance/m.accelMmS2)-1e-10);
        else
            T = ceil(rise+distance/m.speedMmS-1e-10);
        end
        next = last+T;
        if T>0
            need(leg<=size(o.legs,1),'missing drive');
            e = o.legs(leg,:);
            need(near(e([1 3:10]),[at position goal cargo 1 min(T/2,rise) T]) && ...
                e(2)>last && e(2)<=next,'drive origin, duration or load');
        end
    end

    function arrive()
        need(at==next,'travel time');
        if next>last
            need(o.legs(leg,2)==at,'early arrival');
            position = o.legs(leg,5:6);
            leg = leg+1;
        end
    end
end

function z = near(a,b)
z = isequal(size(a),size(b)) && all(abs(a-b)<=1e-6,'all');
end

function need(ok,reason)
if ~ok
    error('rap:OversizeAudit','Aisle audit: %s.',reason);
end
end
