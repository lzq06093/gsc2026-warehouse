function [reply,moves] = topDownArm(deck,wanted,map)
%TOPDOWNARM Unload the necessary columns, then return buffered boxes in reverse.
if nargin<3
    map = rap.warehouseMap("islands");
end
t = map.time;
ids = [deck.boxId];
targets = ismember(ids,wanted);
if isempty(wanted) || nnz(targets)~=numel(wanted) || numel(unique(ids))~=numel(ids)
    error('rap:HeavyInput','Targets must be distinct members of one deck.');
end
c = rap.config();
n = numel(deck);
start = zeros(n,7);
for k = 1:n
    b = deck(k);
    dims = [b.lengthMm b.widthMm b.heightMm];
    if b.rotationDeg==90
        dims = dims([2 1 3]);
    end
    start(k,:) = [b.positionMm dims b.rotationDeg];
end
dep = rap.blockers(start(:,1:6));
% blockers already includes overhead obstructions separated by air gaps.
lift = find(targets | any(dep(targets,:),1));
[~,order] = sort(ids);
rank(order) = 1:n;
[~,order] = sortrows([-(start(lift,3)+start(lift,6)) start(lift,1:2) rank(lift).']);
lift = reshape(lift(order),1,[]);
remaining = true(1,n);
weight = [deck.weightKg];
reply = struct('takesS',0,'back',struct('boxId',{},'afterS',{}),'ok',true,'decks',{{}});
moves = struct('kind',{},'item',{},'pallet',{},'xyzMm',{},'rotationDeg',{},'elapsedS',{});
for i = lift
    remaining(i) = false;
    reply.takesS = reply.takesS+t.placeS;
    if targets(i)
        kind = "Extract";
        reply.back(end+1) = struct('boxId',ids(i),'afterS',reply.takesS);
    else
        kind = "Buffer";
    end
    record(kind,i,1,start(i,:));
    stable(start(remaining,1:6),weight(remaining));
end
groups = {find(remaining)};
poses = {start(remaining,:)};
for i = fliplr(lift(~targets(lift)))
    b = deck(i);
    for p = 1:numel(groups)+1
        if p>numel(groups)
            groups{p} = zeros(1,0);
            poses{p} = zeros(0,7);
            reply.takesS = reply.takesS+t.swapS;
        end
        here = poses{p}(:,1:6);
        mass = sum(weight(groups{p}));
        if p==1 && original(here,start(i,1:6),mass+b.weightKg,c)
            row = start(i,:);
        else
            choices = rap.openSpots(here,[b.lengthMm b.widthMm b.heightMm], ...
                b.allowedRotationsDeg,mass,b.weightKg);
            if isempty(choices)
                if isempty(here)
                    error('rap:HeavyInput','No placement on an empty pallet.');
                end
                continue
            end
            row = choices(1,:);
        end
        groups{p}(end+1) = i;
        poses{p}(end+1,:) = row;
        reply.takesS = reply.takesS+t.placeS;
        record("PlaceBack",i,p,row);
        stable(poses{p}(:,1:6),weight(groups{p}));
        break
    end
end
for p = 1:numel(groups)
    members = groups{p};
    output = repmat(struct('boxId',"",'xyzMm',[],'rotationDeg',0),1,numel(members));
    for j = 1:numel(members)
        output(j).boxId = ids(members(j));
        output(j).xyzMm = poses{p}(j,1:3);
        output(j).rotationDeg = poses{p}(j,7);
    end
    reply.decks{p} = output;
end

    function record(action,i,p,row)
        moves(end+1) = struct('kind',action,'item',i,'pallet',p,'xyzMm',row(1:3), ...
            'rotationDeg',row(7),'elapsedS',reply.takesS);
    end
end

function yes = original(a,b,mass,c)
yes = false;
if mass>c.maxWeightKg || any(b(1:3)<0) || any(b(1:3)+b(4:6)>[c.palletSizeMm c.maxHeightMm])
    return
end
cross = all(min(a(:,1:2)+a(:,4:5),b(1:2)+b(4:5))-max(a(:,1:2),b(1:2))>c.toleranceMm,2);
if abs(b(3)-max([0;a(cross,3)+a(cross,6)]))>c.toleranceMm
    return
end
polys = cell(0,1);
for k = 1:size(a,1)
    polys{k,1} = rap.supportPolygon(a(1:k-1,:),polys,a(k,:));
end
[~,~,yes] = rap.supportPolygon(a,polys,b);
end

function stable(a,w)
if ~rap.forceBalance(a,reshape(w,[],1))
    error('rap:HeavyBalance','Unstable pallet after transfer.');
end
end
