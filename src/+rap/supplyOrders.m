function [valid,before] = supplyOrders(shapes,first,n)
%SUPPLYORDERS Reuse the exact inherited stability certificate across orders.
% For every placement all overlapping lower boxes must precede it. Hence
% every legal prefix contains the very same contacts and inherited polygons.
c = rap.config();
tol = c.toleranceMm;
before = shapes(:,3)<shapes(:,3).'-tol;
for dim = 1:2
    lo = shapes(:,dim);
    hi = lo+shapes(:,dim+3);
    before = before & min(hi,hi.')-max(lo,lo.')>tol;
end
if any(tril(before),'all')
    error('rap:Supply','Current plan violates vertical precedence.');
end
poly = cell(0,1);
for k = 1:size(shapes,1)
    row = shapes(k,:);
    [p,~,ok] = rap.supportPolygon(shapes(1:k-1,:),poly,row);
    prior = before(1:k-1,k);
    if ~ok || any(shapes(prior,3)+shapes(prior,6)>row(3)+tol)
        error('rap:Supply','Unstable or obstructed placement prefix.');
    end
    poly{k,1} = p;
end
persistent sets
if isempty(sets)
    sets = cell(1,0);
end
if numel(sets)<n || isempty(sets{n})
    sets{n} = flipud(perms(1:n));
end
valid = sets{n};
span = first:first+n-1;
[u,v] = find(before(span,span));
if ~isempty(u)
    [~,rank] = sort(valid,2);
    valid = valid(all(rank(:,u)<rank(:,v),2),:);
end
end
