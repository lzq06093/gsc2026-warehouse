function plan = orbitPlan(W)
%ORBITPLAN Compile the checked island film history into station visits.
% Inputs - Completed synthetic run with four flat pallets and 64 cartons.
% Outputs - Static layout, box and arm visits, tick scenes and rack paths.
% Units - Millimetres, seconds and degrees.
% Errors - film:OrbitPlan for an incompatible film or a missing transfer.
m = W.map;
assert(m.layout=="islands" && numel(W.ids)==64 && numel(W.paths)==7 && ...
    all([W.boxes.lengthMm]==280 & [W.boxes.widthMm]==190 & [W.boxes.heightMm]==180), ...
    'film:OrbitPlan','Use the checked island film run.');
first = rap.orbitClock(0);
last = rap.orbitClock(first.frames-1);
lo = first.tick;
hi = last.tick+1;
plan.map = m;
plan.scene = rap.warehouseScene(W,lo:hi);
plan.first = lo;
plan.ids = W.ids;
plan.size = [W.boxes(1).lengthMm W.boxes(1).widthMm W.boxes(1).heightMm];
plan.station = rap.rackStation();
plan.robot = rap.recallStation();
plan.robot.baseMm = [0 0 0];
plan.port = m.doorBaseMm+[0 0 1450];
layout = rap.sceneLayout(m);
plan.dispatch = [(layout.arms(:,1)-0.5)*m.cellMm repmat([16000 1520],m.armCount,1)];
plan.sizeS = m.time.rackS;
rack = plan.station;
armCount = numel(m.rackIn);
initial = rap.rackPath("change",[1 1],0,false);
plan.home = repmat(initial.startDeg,armCount,1);
plan.visits = struct('start',{},'finish',{},'index',{},'arm',{},'type',{}, ...
    'source',{},'dest',{},'clip',{},'last',{});
poses = ones(1,armCount);
slot = zeros(numel(W.ids),2);
berth = zeros(size(W.ids));
released = -Inf(numel(m.belts),m.beltCount);
addr = strings(size(W.ids));
place = NaN(numel(W.ids),4);
plan.boxes = NaN(numel(W.ids),4,hi-lo+1);
names = [m.slots.slotId];
mirror = [8 9 10 11 7 6 5 1 2 3 4];
next = lo;
for e = W.log
    while next<e.timeS && next<=hi
        plan.boxes(:,:,next-lo+1) = place;
        next = next+1;
    end
    if e.timeS>hi+m.time.rackS
        break
    end
    kind = e.kind;
    if e.type=="BoxArrival"
        kind = e.type;
    end
    if ~ismember(kind,["BoxArrival" "Unload" "Pick" "Drop" "Shelve" "Retrieve" "Place" "Sort" "Return"])
        continue
    end
    i = find(W.ids==e.boxId,1);
    assert(isscalar(i),'film:OrbitPlan','Unknown carton.');
    old = place(i,:);
    heldAt = berth(i);
    if kind=="Pick" && any(addr(i)==m.belts)
        released(m.belts==addr(i),heldAt) = e.timeS;
    end
    addr(i) = e.place;
    berth(i) = 0;
    route = [];
    finishQ = [];
    dt = 0;
    if kind=="BoxArrival"
        j = find(m.names(1:2)==e.place,1);
        cellId = freeSpot(16);
        place(i,:) = [m.positions(j,1:2)+[(mod(cellId-1,4)-1.5)*290 ...
            (floor((cellId-1)/4)-1.5)*195] 610 0];
    else
        j = str2double(extractAfter(e.robotId,1));
        if kind=="Pick"
            place(i,:) = [0 0 515 0];
            dt = min(2,m.time.pickS);
        elseif kind=="Drop" || kind=="Unload"
            if kind=="Drop"
                dt = min(2,m.time.dropS);
            else
                dt = m.time.handleS;
            end
            door = find(m.belts==e.place,1);
            inlet = find(m.rackIn==e.place,1);
            feed = find(m.feedList==e.place,1);
            if ~isempty(door)
                % The arm needs a clear display berth before lowering its load.
                [since,b] = min(released(door,:));
                assert(kind=="Unload" && since<=e.timeS-m.time.handleS, ...
                    'film:OrbitPlan','No free door berth at service start.');
                berth(i) = b;
                released(door,b) = Inf;
                way = sign(m.inbound(door,1)*m.cellMm-m.doorBaseMm(door,1));
                place(i,:) = [plan.port(door,1:2) 0 0]+[way*(1070-420*(b-1)) -660 790 0];
            elseif ~isempty(inlet)
                b = freeSpot(m.beltCount);
                place(i,:) = lane(inlet,3-b);
            elseif ~isempty(feed)
                place(i,:) = [m.positions(m.names==e.place,1:2) 790 0];
            else
                assert(e.place=="RET",'film:OrbitPlan','Unexpected destination.');
                place(i,:) = [m.positions(m.names=="RET",1:2) 790 0];
            end
        elseif kind=="Shelve" || kind=="Retrieve"
            dt = m.time.rackS;
            if kind=="Shelve"
                rank = find(names==e.place,1);
                col = str2double(extractBetween(e.place,4,5));
                level = m.slots(rank).level;
                if m.facing(j)<0
                    col = mirror(col);
                end
                slot(i,:) = [col level];
                src = [0 laneKey(j,3-heldAt)];
                dest = slot(i,:);
                place(i,:) = shelf(j,col,level);
            else
                if e.outcome=="passed"
                    src = [0 laneKey(j,3-heldAt)];
                else
                    src = slot(i,:);
                    assert(all(src>0),'film:OrbitPlan','Missing shelf address.');
                end
                b = freeSpot(m.beltCount);
                dest = [0 laneKey(j,2+b)];
                place(i,:) = lane(j,2+b);
            end
            if e.timeS>lo && e.timeS-dt<hi
                [route,poses(j),finishQ] = rackVisit(rack,plan.size,poses(j),src,dest);
            elseif e.timeS<=lo
                poses(j) = poseFor(rack,src,dest);
                rest = rap.rackPath("change",[poses(j) poses(j)],0,false);
                plan.home(j,:) = rest.startDeg;
            end
        elseif kind=="Place" || kind=="Sort"
            dt = m.time.placeS;
            if kind=="Place"
                % Retain the recorded physical slot, including holes from later withdrawals.
                revisions = find([W.deckLog.palletId]==e.palletId & [W.deckLog.timeS]<=e.timeS);
                xyz = [];
                for step = fliplr(revisions)
                    a = W.deckLog(step).boxes;
                    hit = find([a.boxId]==e.boxId,1);
                    if ~isempty(hit)
                        xyz = a(hit).xyzMm;
                        break
                    end
                end
                assert(~isempty(xyz),'film:OrbitPlan','Missing initial placement.');
                place(i,:) = [plan.dispatch(j,1:2)+[-950-600 -400]+xyz(1:2)+plan.size(1:2)/2 790+xyz(3) 0];
            else
                place(i,:) = [plan.dispatch(j,1:2)+[950 0] 790 0];
            end
        else
            place(i,:) = [m.positions(m.names=="RET",1:2) 790 0];
        end
    end
    if dt>0 && e.timeS>lo && e.timeS-dt<hi
        assert(all(isfinite([old place(i,:)])),'film:OrbitPlan','Missing transfer origin.');
        plan.visits(end+1) = struct('start',e.timeS-dt,'finish',e.timeS,'index',i,'arm',j, ...
            'type',kind,'source',old,'dest',place(i,:),'clip',route,'last',finishQ);
    end
end
assert(next>hi,'film:OrbitPlan','Incomplete history.');
plan.homeAt = zeros(armCount,6,hi-lo+1);
for tick = lo:hi
    home = plan.home;
    for r = plan.visits
        if ~isempty(r.last) && r.finish<=tick
            home(r.arm,:) = r.last;
        end
    end
    plan.homeAt(:,:,tick-lo+1) = home;
end

    function b = freeSpot(count)
        b = find(~ismember(1:count,berth(addr==e.place)),1);
        assert(~isempty(b),'film:OrbitPlan','Display berth exhausted.');
        berth(i) = b;
    end
    function k = laneKey(arm,b)
        assert(b>=1 && b<=4,'film:OrbitPlan','Missing rack berth.');
        k = b;
        if m.facing(arm)<0
            k = 5-b;
        end
    end
    function p = lane(arm,b)
        p = [m.rackBaseMm(arm,1:2)+[m.facing(arm)*(1200+plan.size(1)/2) rack.lane(b)] ...
            700+plan.size(3)/2 90*(1-m.facing(arm))];
    end
    function p = shelf(arm,col,level)
        psi = rack.heading(col);
        v = [cosd(psi) sind(psi)];
        xy = (1240+plan.size(1)/2)*v+rack.offset(col)*[-v(2) v(1)];
        p = [m.rackBaseMm(arm,1:2)+m.facing(arm)*xy rack.level(level)+plan.size(3)/2 psi+90*(1-m.facing(arm))];
    end
end

function pose = poseFor(s,src,dest)
key = src;
if dest(1)>0
    key = dest;
end
pose = 1;
if key(1)>0
    pose = 1+(s.offset(key(1))>0)+2*(key(2)>3);
end
end

function [clip,pose,finishQ] = rackVisit(s,dim,prior,src,dest)
pose = poseFor(s,src,dest);
rest = rap.rackPath("change",[prior pose],0,false);
clip = struct('station',s,'sizeMm',dim,'plan',struct('start',{},'finish',{},'box',{}, ...
    'loaded',{},'action',{},'nodes',{},'v',{},'a',{}),'pickup',zeros(1,4), ...
    'delivery',zeros(1,4),'seconds',0,'placed',Inf);
finishQ = rest.startDeg;
travel(rest,false);
travel(path(src,false),false);
pauseFor(0.25);
travel(path(src,true),true);
travel(path(dest,true),false);
clip.placed = clip.seconds;
pauseFor(s.gripS-0.25);
travel(path(dest,false),true);

    function route = path(key,loaded)
        if key(1)==0
            route = rap.rackPath("lane",[key(2) pose],dim(3),loaded);
        else
            route = rap.rackPath("slot",key,dim(3),loaded);
        end
    end
    function travel(route,reverse)
        order = 1:numel(route.legs);
        if reverse
            order = fliplr(order);
        end
        for k = order
            leg = route.legs(k);
            q = leg.qDeg;
            if reverse
                q = flipud(q);
            end
            assert(max(abs(finishQ-q(1,:)))<1e-6,'film:OrbitPlan','Discontinuous wrist.');
            scale = 1;
            if leg.straight
                A = rap.armForward(s.arm,q(1,:));
                B = rap.armForward(s.arm,q(end,:));
                scale = norm(A(1:3,4,end)-B(1:3,4,end));
            end
            step(q,leg.loaded,leg.seconds,leg.v/scale,leg.a/scale);
        end
    end
    function pauseFor(duration)
        step(finishQ,false,duration,0,0);
    end
    function step(nodes,held,d,v,a)
        clip.plan(end+1) = struct('start',clip.seconds,'finish',clip.seconds+d, ...
            'box',1,'loaded',held,'action',"rack",'nodes',nodes,'v',v,'a',a);
        clip.seconds = clip.seconds+d;
        finishQ = nodes(end,:);
    end
end
