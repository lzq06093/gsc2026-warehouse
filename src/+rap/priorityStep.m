function W = priorityStep(W,release)
%PRIORITYSTEP Release all newly eligible work before evaluating waiting time.
if W.timeS==W.lastPriorityS
    return
end
W.lastPriorityS = W.timeS;
for m = W.priority
    if ~W.known(m) || W.orders(m).state~="Expected"
        continue
    end
    g = W.members{m};
    arrived = [W.boxes(g).arrived] & ~startsWith([W.boxes(g).place],"IN-");
    if isfield(W,'edit')
        arrived = arrived | W.edit.kept(g);
    end
    if all(arrived | W.request(g)>0)
        W = release(W,m);
    end
end
W = rap.priorityOrder(W);
if isempty(W.waiting)
    return
end
active = 0;
for p = W.lanes(W.lanes>0)
    active = active+numel(W.sequence{p})-numel(W.pallets(p).boxIds);
end
for m = W.lexical(W.levels(W.lexical)==2)
    last = find([W.pallets(W.waiting).orderId]==W.orders(m).orderId,1,'last');
    if isempty(last)
        continue
    end
    count = active+sum(cellfun(@numel,W.sequence(W.waiting(1:last))));
    [estimate,cutoff] = rap.priorityForecast(W.map,W.timeS,W.orders(m).dueS,count,last);
    if estimate>cutoff
        W.levels(m) = 1;
        W.promotions(end+1) = struct('timeS',W.timeS,'orderId',W.orders(m).orderId, ...
            'estimatedS',estimate,'latestS',cutoff);
        W = rap.priorityOrder(W);
    end
end
end
