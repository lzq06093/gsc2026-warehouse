function grants = executionGrants(G,H)
%EXECUTIONGRANTS Recover actual grants from completion transitions, including line runs.
p = G.timing;
grants = zeros(size(G.rows,1),4);
bounds = [0;G.last];
for k = 1:p.agents
    at = H(:,k);
    ticks = find(diff(at)>0);
    assert(at(1)==bounds(k) && at(end)==bounds(k+1) && all(diff(at)>=0), ...
        'rap:ExecutionOrder','Missing actor work.');
    for j = reshape(ticks,1,[])
        first = at(j)+1;
        last = at(j+1);
        started = H(j+1,2*p.agents+k);
        assert(started>=0 && j-started==H(j+1,3*p.agents+k) && ...
            all(H(started+2:j,p.agents+k)==last),'rap:ExecutionOrder','Grant trace gap.');
        grants(first:last,:) = repmat([first last started j],last-first+1,1);
    end
end
end
