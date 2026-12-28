function packet = warehousePermit(book,S,P)
%WAREHOUSEPERMIT Issue disjoint grants from dated completion counters only.
% The compiled block reads a constant precedence table. It cannot read future
% vehicle states or precomputed arrival times from the high-fidelity replay.
packet = [S P zeros(size(S,1),6)];
clock = S(1,18);
turning = S(:,2)>0 & S(:,5)==2;
for i = 1:size(S,1)
    if S(i,2)>0 || S(i,1)>=P(i,1)
        continue
    end
    n = S(i,1)+1;
    if clock<book(n,3) || ~released(book,S,n)
        continue
    end
    action = book(n,2);
    until = n;
    duration = book(n,4);
    if action==1
        % No partial reservations. Hold this prefix through braking and settling.
        while until<P(i,1) && book(until+1,2)==1 && book(until+1,7)==book(n,7) && released(book,S,until+1)
            until = until+1;
        end
    elseif action==2
        occupied = false;
        for j = 1:size(S,1)
            if turning(j) && sum(abs(S(i,9:10)-S(j,9:10)))<=P(i,13)
                occupied = true;
            end
        end
        if occupied
            continue
        end
        turning(i) = true;
        duration = P(i,11);
    elseif action==3 || action==16
        duration = max(1,duration-clock);
    else
        duration = ceil(duration*P(i,5));
    end
    packet(i,32:37) = [until action duration book(until,5:7)];
end
end

function yes = released(book,S,n)
yes = true;
for j = 8:size(book,2)
    previous = book(n,j);
    if previous==0
        return
    end
    if S(book(previous,1),1)<previous
        yes = false;
        return
    end
end
end
