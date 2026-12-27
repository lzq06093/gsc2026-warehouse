function a = supplyChoice(m,s)
%SUPPLYCHOICE Rank feasible permutations and submit distinct short lists.
n = numel(s.window);
orders = rap.supplyOrders(s.poses,s.first,n);
count = size(orders,1);
eta = zeros(count,n);
for k = 1:n
    idx = orders(:,k);
    earlier = s.local(idx,3);
    eta(:,k) = s.now+s.local(idx,1);
    for j = 1:k
        eta(:,k) = eta(:,k)+m.time.rackS*(earlier>0 & earlier==s.local(orders(:,j),3));
    end
end
scores = cost(eta,sum(s.local(:,2)));
[best,winner] = min(scores);
a = struct('initial',scores(1),'order',orders(winner,:),'value',best, ...
    'rounds',0,'offers',zeros(0,4+n));
if m.supply=="oneway"
    return
end
asked = false(count,1);
reply = Inf(count,1);
arrivals = zeros(count,n);
travel = zeros(count,1);
previous = Inf;
for turn = 1:3
    [~,index] = sort(scores);
    top = reshape(index(1:min(8,count)),1,[]);
    if ~any(top==1)
        top(end+1) = 1;
    end
    fresh = top(~asked(top));
    if isempty(fresh)
        break
    end
    a.rounds = turn;
    for k = fresh
        [e,hops] = rap.predictArrivals(m,s,orders(k,:));
        travel(k) = hops;
        arrivals(k,:) = e;
        reply(k) = cost(e(orders(k,:)),hops);
        asked(k) = true;
        key = sum(orders(k,:).*10.^(n-1:-1:0));
        a.offers(end+1,:) = [turn key reply(k) hops e];
    end
    [best,winner] = min(reply);
    if best>=previous
        break
    end
    previous = best;
    e = arrivals(winner,:);
    scores = cost(reshape(e(orders),size(orders)),travel(winner));
end
a.initial = reply(1);
a.order = orders(winner,:);
a.value = best;
assert(a.value<=a.initial,'rap:Supply','Original order missing.');

    function values = cost(ready,drive)
        hand = s.start*ones(size(ready,1),1);
        for col = 1:size(ready,2)
            hand = max(hand,ready(:,col))+m.time.scanS+m.time.placeS;
        end
        values = 10*hand+drive;
    end
end
