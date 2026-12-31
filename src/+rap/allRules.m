function result = allRules(count,cost,free)
%ALLRULES Compare two thirteen-plan sets on the same frozen candidate table.
%   Inputs - The 17 pallet counts, 17 ERCs and a nonbinding pallet limit.
%   Outputs - Frozen column rosters and two winner records per requested cap.
%   Units - Pallets and expected moves per order.
%   Errors - rap:AllInputs for incomplete or invalid candidate observations.
assert(isnumeric(count) && isreal(count) && isequal(size(count),[1 17]) && ...
    isnumeric(cost) && isreal(cost) && isequal(size(cost),[1 17]) && ...
    isnumeric(free) && isreal(free) && isscalar(free) && isfinite(free) && free==fix(free) && ...
    all(isfinite(count) & count==fix(count) & count>=1 & count<=free) && all(isfinite(cost) & cost>=0), ...
    'rap:AllInputs','Expected a complete frozen candidate table.');
count = double(count);
cost = double(cost);
limits = [count(1) count(1)+1 count(1)-1 double(free)];
columns = [1:9 14:17;1:13];
picks = zeros(8,10);
for k = 1:4
    requested = limits(k);
    bound = requested;
    if k<4
        base = rap.pickPlan(count(1:5),cost(1:5),requested);
        bound = count(base);
    end
    for h = 1:2
        ids = columns(h,:);
        [slot,missed] = rap.pickPlan(count(ids),cost(ids),bound);
        col = ids(slot);
        picks(2*k-2+h,:) = [k 7+h col count(col) cost(col) col==1 requested bound count(col)>requested missed];
    end
end
result = struct('columns',columns,'picks',picks);
end
