function [cases,skipped] = repairRequests(order,decks,rank)
%REPAIRREQUESTS Exposure classes in deck and placement order, before any motion.
station = rap.recallStation();
pool = repmat({cell(1,0)},1,6);
skipped = 0;
for j = 1:numel(decks)
    d = decks{j};
    b = order.boxes(d(:,1));
    if any(arrayfun(@(v) rap.loadMargin(station,v.weightKg,v.heightMm)<-1e-6,b))
        skipped = skipped+1;
        continue
    end
    cover = any(rap.blockers(d(:,2:7)),2);
    high = d(:,4)>0;
    sets = [cover & ~high cover & high ~cover & high];
    for k = 1:3
        for i = find(sets(:,k)).'
            pool{k}{end+1} = struct('deck',j,'ids',i);
        end
    end
    for k = 2:3
        if numel(b)>=k
            pool{k+2}{end+1} = struct('deck',j,'ids',1:numel(b));
        end
    end
    labels = [b.productId];
    for id = reshape(unique(labels,'stable'),1,[])
        take = find(labels==id);
        if numel(take)>1
            pool{6}{end+1} = struct('deck',j,'ids',take);
        end
    end
end
cases = struct('code',{},'deck',{},'ids',{});
for k = 1:6
    if ~isempty(pool{k})
        seed = 202746500+100*rank+k;
        permutation = rap.seededOrder(numel(pool{k}),seed);
        selection = pool{k}{permutation(1)};
        ids = selection.ids;
        if k==4 || k==5
            orderIds = rap.seededOrder(numel(ids),seed+20);
            ids = orderIds(1:k-2);
        end
        cases(end+1) = struct('code',k,'deck',selection.deck,'ids',ids);
    end
end
end
