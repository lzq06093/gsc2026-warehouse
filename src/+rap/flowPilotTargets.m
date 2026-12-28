function targets = flowPilotTargets(rows,owner,seed)
%FLOWPILOTTARGETS Never substitute a different box between the seven locations.
targets = zeros(21,8);
candidates = [];
for i = unique(rows(:,1)).'
    if numel(unique(rows(rows(:,1)==i & rows(:,4)-rows(:,3)>=4,2)))==7
        candidates(end+1) = i;
    end
end
used = zeros(1,0);
for q = 1:3
    part = 7*(q-1)+(1:7);
    targets(part,1:2) = [repmat(q,7,1) (1:7).'];
    if isempty(candidates)
        continue
    end
    free = candidates(~ismember(owner(candidates),used));
    if isempty(free)
        free = candidates;
    end
    draw = rap.seededOrder(numel(free),seed+60+q);
    i = free(draw(1));
    used(end+1) = owner(i);
    candidates(candidates==i) = [];
    for k = 1:7
        span = sortrows(rows(rows(:,1)==i & rows(:,2)==k & rows(:,4)-rows(:,3)>=4,3:4));
        targets(part(k),3:8) = [i span(1,:) floor(sum(span(1,:))/2) numel(free) draw(1)];
    end
end
end
