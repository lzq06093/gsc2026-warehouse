function D = blockers(placed)
%BLOCKERS D(i,j) means that lifting i requires moving j first.
if ~isa(placed,'double') || ~isreal(placed) || ~ismatrix(placed) || size(placed,2) ~= 6 || ...
        ~all(isfinite(placed),'all') || any(placed(:,4:6) <= 0,'all')
    error('rap:PlacementInput','Expected finite placed rows with positive dimensions.');
end
c = rap.config();
m = size(placed,1);
top = placed(:,3)+placed(:,6);
D = placed(:,3).' >= top-c.toleranceMm;
for axis = 1:2
    low = placed(:,axis);
    high = low+placed(:,axis+3);
    D = D & min(high,high.')-max(low,low.') > c.toleranceMm;
end
% Warshall closure visits every possible intermediate regardless of row order.
for k = 1:m
    if any(D(:,k)) && any(D(k,:))
        D(D(:,k),D(k,:)) = true;
    end
end
D(1:m+1:end) = false;
end
