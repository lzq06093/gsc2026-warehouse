function auditTopDown(deck,wanted,reply,moves,map)
%AUDITTOPDOWN Replay the move evidence, solving contact forces after each step.
c = rap.config();
ids = [deck.boxId];
n = numel(deck);
need(numel(unique(ids))==n && all(ismember(wanted,ids)) && ...
    numel(unique(wanted))==numel(wanted) && ~isempty(wanted),'target set');
asked = ismember(ids,wanted);
owner = ones(1,n);
pos = vertcat(deck.positionMm);
rotation = [deck.rotationDeg];
dims = [[deck.lengthMm].' [deck.widthMm].' [deck.heightMm].'];
mass = [deck.weightKg];
dims(rotation==90,1:2) = dims(rotation==90,[2 1]);
groups = {1:n};
top = pos(:,3)+dims(:,3);
check(1);
% Independent upward flood, including overhangs with a vertical gap.
above = asked;
pending = find(asked);
while ~isempty(pending)
    k = pending(1);
    pending(1) = [];
    overlap = min(pos(:,1:2)+dims(:,1:2),pos(k,1:2)+dims(k,1:2))-max(pos(:,1:2),pos(k,1:2));
    more = find(~above & (all(overlap>c.toleranceMm,2) & pos(:,3)>=top(k)-c.toleranceMm).');
    above(more) = true;
    pending = [pending more];
end
t = 0;
returned = 0;
stack = zeros(1,0);
for step = reshape(moves,1,[])
    i = step.item;
    p = step.pallet;
    need(isscalar(i) && ismember(i,1:n),'step identity');
    if any(above)
        highest = find(above & top.'==max(top(above)));
        west = highest(pos(highest,1)==min(pos(highest,1)));
        front = west(pos(west,2)==min(pos(west,2)));
        ordered = sort(ids(front));
        need(ids(i)==ordered(1) && p==1 && isequal(pos(i,:),step.xyzMm) && ...
            rotation(i)==step.rotationDeg,'unload sequence');
        above(i) = false;
        groups{1}(groups{1}==i) = [];
        owner(i) = 0;
        if asked(i)
            returned = returned+1;
            need(step.kind=="Extract" && returned<=numel(reply.back) && ...
                reply.back(returned).boxId==ids(i) && reply.back(returned).afterS==step.elapsedS,'extraction');
        else
            need(step.kind=="Buffer",'unrequested extraction');
            stack(end+1) = i;
        end
    else
        need(step.kind=="PlaceBack" && ~isempty(stack) && i==stack(end),'reverse return order');
        stack(end) = [];
        need(ismember(p,1:numel(groups)+1) && ~owner(i),'duplicate placement');
        if p>numel(groups)
            groups{p} = zeros(1,0);
            t = t+map.time.swapS;
        end
        need(any(deck(i).allowedRotationsDeg==step.rotationDeg),'rotation');
        if rotation(i)~=step.rotationDeg
            dims(i,1:2) = dims(i,[2 1]);
        end
        rotation(i) = step.rotationDeg;
        pos(i,:) = step.xyzMm;
        g = groups{p};
        overlap = min(pos(g,1:2)+dims(g,1:2),pos(i,1:2)+dims(i,1:2))-max(pos(g,1:2),pos(i,1:2));
        need(all(pos(g(all(overlap>c.toleranceMm,2)),3)+dims(g(all(overlap>c.toleranceMm,2)),3) ...
            <=pos(i,3)+c.toleranceMm),'blocked descent');
        owner(i) = p;
        groups{p}(end+1) = i;
    end
    t = t+map.time.placeS;
    need(step.elapsedS==t,'step time');
    check(p);
end
need(~any(above) && isempty(stack) && isequal(owner==0,asked) && returned==numel(reply.back) ...
    && returned==numel(wanted) && reply.ok && reply.takesS==t && numel(groups)==numel(reply.decks),'closing stock');
for p = 1:numel(groups)
    g = groups{p};
    out = reply.decks{p};
    need(numel(g)==numel(out),'closing count');
    for j = 1:numel(g)
        need(out(j).boxId==ids(g(j)) && isequal(pos(g(j),:),out(j).xyzMm) && ...
            rotation(g(j))==out(j).rotationDeg,'closing pose');
    end
end

    function check(p)
        group = groups{p};
        a = pos(group,:);
        b = a+dims(group,:);
        need(all(isfinite(a),'all') && all(a>=0,'all') && all(b<=[c.palletSizeMm c.maxHeightMm],'all') ...
            && sum(mass(group))<=c.maxWeightKg,'bounds or mass');
        collision = true(numel(group));
        for axis = 1:3
            collision = collision & min(b(:,axis),b(:,axis).')-max(a(:,axis),a(:,axis).')>c.toleranceMm;
        end
        need(~any(triu(collision,1),'all'),'overlap');
        need(rap.forceBalance([a dims(group,:)],reshape(mass(group),[],1)),'contact forces');
    end
end

function need(valid,why)
if ~valid
    error('rap:FlowAudit','Top-down replay: %s.',why);
end
end
