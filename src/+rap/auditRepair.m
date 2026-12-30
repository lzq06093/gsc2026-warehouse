function summary = auditRepair(s,boxes,requests,A,segments,role,failed)
%AUDITREPAIR Reconcile the motion record without scheduling or planning moves.
n = numel(boxes);
cfg = rap.config();
p = rap.cellTiming();
assert(~isempty(A) && size(A,2)==8 && all(isfinite(A),'all') && size(segments,2)==4 ...
    && all(isfinite(segments),'all') && all(segments(:,1)>=1 & segments(:,1)<=size(A,1)) ...
    && issorted(segments(:,1)) && all(segments(:,1)==fix(segments(:,1))),'rap:RepairTrace','Action list.');
ample = role=="rebuildAmple";
remote = ample || role=="rebuildFree";
whole = role=="rebuild" || remote;
next = n;
assert(ismember(role,["local" "restore" "rebuild" "rebuildAmple" "rebuildFree"]) && ismember(failed,[0 1 2]) && ...
    (role=="restore" || failed==0),'rap:RepairTrace','Policy.');
where = ones(1,n);
order = 1:n;
original = zeros(n,6);
dims = [[boxes.lengthMm].' [boxes.widthMm].' [boxes.heightMm].'];
for j = 1:n
    shape = dims(j,:);
    if boxes(j).rotationDeg==90
        shape = shape([2 1 3]);
    end
    original(j,:) = [boxes(j).positionMm shape];
end
rows = original;
gap = rap.repairMargin(rows);
assert(gap>=cfg.toleranceMm,'rap:RepairTrace','Unstable input.');
pids = 1;
active = 1;
parked = 0;
refilling = false;
for k = 1:size(A,1)
    step = A(k,:);
    code = step(1);
    i = step(2);
    pid = step(3);
    moving = code<=5;
    assert(ismember(code,1:9) && (code==7 || pid==active) && active>0 && ...
        (moving || all(step([2 4:7])==0)),'rap:RepairTrace','Action identity.');
    if ample
        assert(code~=2 && code~=3,'rap:RepairTrace','Access move in ample storage.');
        if next>0 && code~=9
            assert(i==next && code==1+3*ismember(i,requests),'rap:RepairTrace','Ample unload order.');
            next = next-1;
        else
            assert(code>=5,'rap:RepairTrace','Unexpected unload from remote storage.');
        end
    end
    lines = segments(segments(:,1)==k,2:end);
    seconds = 0;
    if code<=6
        assert(~isempty(lines) && all(ismember(lines(:,1),[0 1])) && all(lines(:,2)>1e-9) && ...
            isequal(reshape(lines(lines(:,3)~=0,3),1,[]),(1:2*double(moving))), ...
            'rap:RepairTiming','Missing acquisition or release.');
        speed = [p.jointSpeed p.lineSpeed];
        accel = [p.jointAccel p.lineAccel];
        for leg = lines.'
            j = leg(1)+1;
            rise = min(sqrt(leg(2)/accel(j)),speed(j)/accel(j));
            seconds = seconds+rise+leg(2)/(accel(j)*rise);
        end
        seconds = seconds+moving*(p.gripS+p.releaseS);
    else
        assert(isempty(lines),'rap:RepairTiming','Control action with movement.');
    end
    assert(abs(seconds-step(8))<=1e-8,'rap:RepairTiming','Duration mismatch.');
    if code==7
        pids = pids+1;
        assert(pid==pids && parked==0 && any(where<0),'rap:RepairTrace','Pallet exchange.');
        if ~whole && any(ismember(find(where==active),requests))
            parked = active;
        end
        active = pid;
    elseif code==8
        active = parked;
        parked = 0;
    elseif code==9
        assert(k==size(A,1),'rap:RepairTrace','Motion after handoff.');
    end
    if ~moving
        continue
    end
    assert(ismember(i,1:n) && (where(i)==pid || where(i)<0) && ismember(step(7),[0 90]), ...
        'rap:RepairTrace','Invalid source or angle.');
    assert(code==4 || (where(i)<0)==ismember(code,[3 5]),'rap:RepairTrace','Wrong surface.');
    if role=="restore" && ~failed
        assert(~ismember(code,[2 3]),'rap:RepairTrace','Unrequested access movement.');
    end
    src = order(where(order)==where(i));
    blocked = rap.blockers(rows(src,:));
    assert(~any(blocked(src==i,:)),'rap:RepairTrace','Covered lift.');
    order(order==i) = [];
    where(i) = 0;
    if code==4
        assert(ismember(i,requests) && isequal(step(4:6),s.returnCenterMm-[rows(i,4:5)/2 0]), ...
            'rap:RepairTrace','Unexpected extraction.');
        continue
    end
    shape = dims(i,:);
    if step(7)==90
        shape = shape([2 1 3]);
    end
    rows(i,:) = [step(4:6) shape];
    if code==5
        if whole && ~refilling
            assert(~any(where>0) && all(where(requests)==0),'rap:RepairTrace','Premature refill.');
            refilling = true;
        elseif role=="restore" && ~failed
            assert(pid==1 && isequal(rows(i,:),original(i,:)) && step(7)==boxes(i).rotationDeg, ...
                'rap:RepairTrace','Original placement changed.');
        end
        base = [0 0 0];
        where(i) = pid;
    else
        assert(~refilling || code==3,'rap:RepairTrace','New unloading after refill.');
        low = rows(i,1:3)-s.bufferOriginMm;
        table = find(all(low>=0 & low+shape<=[cfg.palletSizeMm cfg.maxHeightMm],2));
        assert(isscalar(table),'rap:RepairTrace','Outside buffer.');
        base = s.bufferOriginMm(table,:);
        where(i) = -table;
        if remote
            % A private negative location preserves custody and keeps each
            % transferred carton alone on its verified support surface.
            where(i) = -i;
        end
    end
    order(end+1) = i;
    group = order(where(order)==where(i));
    assert(sum([boxes(group).weightKg])<=cfg.maxWeightKg,'rap:RepairTrace','Surface overloaded.');
    margin = rap.repairMargin(rows(group,:)-[base 0 0 0]);
    assert(margin>=cfg.toleranceMm,'rap:RepairTrace','Unstable transfer.');
    gap = min(gap,margin);
end
manual = nnz(A(:,1)==9);
assert(ismember(A(end,1),[8 9]) && (manual || (all(where>=0) && ...
    isequal(find(where==0),reshape(sort(requests),1,[])))),'rap:RepairTrace','Incomplete disposition.');
if ample && ~manual
    assert(next==0 && nnz(A(:,1)==5)==n-numel(requests) && nnz(A(:,1)<=5)==2*n-numel(requests), ...
        'rap:RepairTrace','Ample transport count.');
end
summary = struct('moves',nnz(A(:,1)<=5),'seconds',sum(A(:,8)),'added',pids-1, ...
    'manual',manual,'minMarginMm',gap,'restoreFailed',failed);
end
