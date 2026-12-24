function [total, each] = erc(D, p)
%ERC Expected unit moves on one pallet under synthetic recall probabilities.
m = size(D,1);
if ~islogical(D) || ~isequal(size(D),[m m]) || ~isnumeric(p) || ~isreal(p) || ...
        ~isequal(size(p),[m 1]) || any(~isfinite(p) | p < 0 | p >= 1)
    error('rap:RiskInput','Expected a logical square matrix and matching probabilities in [0,1).');
end
p = double(p);
[sorted,order] = sort(p);
none = ones(m,1);
for k = 1:m
    affected = D(order(k),:).';
    none(affected) = none(affected).*(1-sorted(k));
end
each = (1-p).*(1-none);
total = sum(each);
end
