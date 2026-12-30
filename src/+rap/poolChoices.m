function result = poolChoices(count,cost,free)
%POOLCHOICES Choose between fixed portfolios at four aligned pallet limits.
%   Inputs - One 17-column count row, ERC row and fully permissive capacity.
%   Outputs - Ordered candidate IDs, original B1 and M1R decisions and two choices per cap.
%   Units - Pallets and expected moves per order.
%   Errors - rap:PoolInputs for an incomplete candidate table.
if ~isnumeric(count) || ~isreal(count) || ~isequal(size(count),[1 17]) || ...
        ~isnumeric(cost) || ~isreal(cost) || ~isequal(size(cost),size(count)) || ...
        ~isnumeric(free) || ~isreal(free) || ~isscalar(free) || ~isfinite(free) || ...
        free~=fix(free) || any(~isfinite(count) | count<1 | count>free | count~=fix(count)) || ...
        any(~isfinite(cost) | cost<0)
    error('rap:PoolInputs','Expected 17 complete plans and a nonbinding upper limit.');
end
count = double(count);
cost = double(cost);
caps = [count(1) count(1)+1 count(1)-1 double(free)];
simple = 1:5;
risk = [1 14:17];
columns = [simple 14:17;simple 6:9];
basis = zeros(4,3);
picks = zeros(8,10);
for k = 1:4
    b = simple(rap.pickPlan(count(simple),cost(simple),caps(k)));
    limit = caps(k);
    if k<4
        limit = count(b);
    end
    [slot,over] = rap.pickPlan(count(risk),cost(risk),limit);
    basis(k,:) = [b risk(slot) over];
    for j = 1:2
        pool = columns(j,:);
        [slot,miss] = rap.pickPlan(count(pool),cost(pool),limit);
        col = pool(slot);
        picks(2*(k-1)+j,:) = [k 5+j col count(col) cost(col) col==1 ...
            caps(k) limit count(col)>caps(k) miss];
    end
end
result = struct('columns',columns,'basis',basis,'picks',picks);
end
