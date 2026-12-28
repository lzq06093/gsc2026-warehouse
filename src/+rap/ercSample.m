function observations = ercSample(order,rank,deck,number,n)
%ERCSAMPLE Carton draws are columns. Group coupling uses the first column in each class.
ids = deck(:,1);
m = numel(ids);
D = rap.blockers(deck(:,2:7));
u = reshape(rap.seededUniform(n*m,202746000+100*rank+number),n,m);
products = [order.boxes(ids).productId];
[~,first,group] = unique(products,'stable');
observations = zeros(0,23);
for rate = [1 3 5 10]
    full = rap.assignRecall(numel(order.boxes),rate/100,100000+rank);
    p = full(ids);
    value = rap.erc(D,p);
    count = 0;
    exhaustive = -1;
    if m<=12
        count = 2^m;
        exhaustive = rap.enumerateErc(D,p);
        assert(abs(exhaustive-value)<=1e-12,'rap:PilotErc','Enumeration and ERC differ.');
    end
    pair = sum(p.*sum(D,2));
    trial = estimate(u<p.',D);
    hit = trial(4)<=value && value<=trial(5);
    marginal = accumarray(group(:),p,[],@mean);
    joint = marginal(group(:));
    matched = rap.erc(D,joint);
    batch = estimate(u(:,first(group))<joint.',D);
    observations(end+1,:) = [number rate m numel(first) count value exhaustive ...
        pair pair-value trial hit matched batch batch(3)-value batch(3)-matched];
end
end

function row = estimate(mask,graph)
n = size(mask,1);
assert(n>1);
lifts = zeros(n,1);
for j = 1:size(graph,2)
    parents = graph(:,j);
    if any(parents)
        lifts = lifts+(~mask(:,j) & any(mask(:,parents),2));
    end
end
s = sum(lifts);
sq = sum(lifts.^2);
average = s/n;
half = 1.959963984540054*sqrt(max(0,sq-s*average)/(n*(n-1)));
row = [s sq average average-half average+half];
end
