function W = exchangeFullFeeds(W)
%EXCHANGEFULLFEEDS Resolve only an exact cycle between saturated foreign lanes.
m = W.map;
fresh = find(W.lanes>0 & [W.arms.mode]=="Idle" & ~rap.offline(W,"A"+string(1:m.armCount)));
if numel(fresh)<2
    return
end
for left = fresh
    p = W.lanes(left);
    for right = fresh(fresh>left)
        q = W.lanes(right);
        if ~isempty(W.pallets(p).boxIds) || ~isempty(W.pallets(q).boxIds) || ...
                ~ready(left,q) || ~ready(right,p)
            continue
        end
        W.lanes([left right]) = [q p];
        rows = [W.timeS left q numel(W.deckLog);W.timeS right p numel(W.deckLog)];
        W.admitLog = [W.admitLog;rows];
        if isfield(W,'priorityTrace')
            W.priorityTrace.admissions = [W.priorityTrace.admissions;rows];
        end
        return
    end
end

    function ok = ready(j,deck)
        ok = false;
        positions = m.feeds(j,:);
        occupants = W.feed(positions);
        seq = W.sequence{deck};
        if ~all(occupants) || numel(seq)<m.feedCount || ...
                ~isequal(sort(occupants),sort(seq(1:m.feedCount))) || ...
                any(W.returning(occupants) | W.assigned(occupants)>0) || ...
                ~isequal([W.boxes(occupants).place],m.feedNames(j,:))
            return
        end
        if isfield(W,'big') && W.heavyOrders(W.owner(seq(1))) && j~=m.bigLane
            return
        end
        ok = true;
    end
end
