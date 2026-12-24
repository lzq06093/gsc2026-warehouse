function result = splitOrders(orders, settings)
%SPLITORDERS Filter compact order columns and return only counts, IDs and ranks.
if nargin < 2
    settings = rap.sampling();
end
c = rap.config();
limits = settings.boxCountRange;
sizes = settings.groupSizes;
sameDestination = orders.destination == settings.destination;
inRange = orders.boxCount >= limits(1) & orders.boxCount <= limits(2);

dims = orders.dimensionsMm;
dims(:,1:2) = sort(dims(:,1:2),2,'descend');
fits = dims(:,1) <= max(c.palletSizeMm) & dims(:,2) <= min(c.palletSizeMm) & ...
    dims(:,3) <= c.maxHeightMm & orders.weightKg <= c.maxWeightKg;
% A prefix count tests each half-open box interval in constant time.
bad = [0; cumsum(~fits)];
allFit = bad(orders.firstBox+orders.boxCount) == bad(orders.firstBox);
eligible = find(sameDestination & inRange & allFit);
[ids,permutation] = sort(orders.orderId(eligible));
eligible = eligible(permutation);
counts = orders.boxCount(eligible);

% Compare complete numeric rows within one box count at a time. Repeated
% boxes retain their multiplicity. The first occurrence has the smallest ID.
keep = false(numel(ids),1);
for n = reshape(unique(counts),1,[])
    positions = find(counts == n);
    signatures = zeros(numel(positions),3*n);
    for j = 1:numel(positions)
        first = orders.firstBox(eligible(positions(j)));
        boxes = sortrows(dims(first:first+n-1,:));
        signatures(j,:) = reshape(boxes,1,[]);
    end
    [~,firstOfKind] = unique(signatures,'rows','first');
    keep(positions(firstOfKind)) = true;
end
result.uniqueIds = reshape(ids(keep),[],1);
available = numel(result.uniqueIds);
result.counts = struct('destination',nnz(sameDestination), ...
    'eligible',numel(eligible),'unique',available);
needed = sum(sizes);
if available < needed
    error('rap:TooFewOrders','Need %d distinct eligible orders, found %d.',needed,available);
end
order = rap.seededOrder(available,settings.shuffleSeed);
names = ["tuning" "gate1" "final"];
start = 1;
for k = 1:3
    ranks = (start:start+sizes(k)-1).';
    result.(names(k)).orderId = reshape(result.uniqueIds(order(ranks)),[],1);
    result.(names(k)).shuffledIndex = ranks;
    start = start+sizes(k);
end
end
