function auditPools(count,cost,free,out)
%AUDITPOOLS Reconstruct each budget and winner directly from the candidate table.
%   Inputs - Count and cost rows, nonbinding limit and serialized choice record.
%   Outputs - None. A successful return checks both portfolios and their old basis.
%   Units - Pallets and expected moves per order.
%   Errors - rap:PoolInputs, rap:PoolCandidates, rap:PoolBasis, rap:PoolLimit,
%            rap:PoolTie, rap:PoolChoice or rap:PoolProperty.
assert(isa(count,'double') && isa(cost,'double') && isa(free,'double') && ...
    isreal(count) && isreal(cost) && isreal(free) && isscalar(free) && isfinite(free) && free==fix(free) && ...
    isequal(size(count),[1 17]) && isequal(size(cost),[1 17]) && ...
    all(isfinite(count) & count>=1 & count<=free & count==fix(count)) && ...
    all(isfinite(cost) & cost>=0),'rap:PoolInputs','Invalid input observations.');
expected = [1 2 3 4 5 14 15 16 17;1 2 3 4 5 6 7 8 9];
assert(isstruct(out) && isscalar(out) && ...
    isequal(sort(fieldnames(out)),{'basis';'columns';'picks'}) && isequal(out.columns,expected), ...
    'rap:PoolCandidates','Wrong candidate list or order.');
assert(isequal(size(out.basis),[4 3]) && isequal(size(out.picks),[8 10]) && ...
    isa(out.basis,'double') && isa(out.picks,'double') && isreal(out.basis) && isreal(out.picks) && ...
    all(isfinite(out.basis),'all') && all(isfinite(out.picks),'all'), ...
    'rap:PoolChoice','Missing or invalid selection record.');
caps = [count(1) count(1)+1 count(1)-1 free];
for k = 1:4
    base = first(count,cost,1:5,caps(k));
    if k==4
        bound = free;
    else
        bound = count(base);
    end
    [r,over] = first(count,cost,[1 14:17],bound);
    assert(isequal(out.basis(k,:),[base r double(over)]),'rap:PoolBasis','Legacy basis changed.');
    for h = 1:2
        row = out.picks(2*k-2+h,:);
        assert(row(7)==caps(k) && row(8)==bound,'rap:PoolLimit','Use the actual B1 count at a finite cap.');
        [id,miss,ties] = first(count,cost,expected(h,:),bound);
        if ismember(row(3),ties) && row(3)~=id
            error('rap:PoolTie','Use the fewest pallets then the earliest tied entry.');
        end
        target = [k 5+h id count(id) cost(id) id==1 caps(k) bound count(id)>caps(k) 0];
        assert(~miss && isequal(row,target),'rap:PoolChoice','Winner, cost, count or miss flag differs.');
    end
    % An over-limit legacy fallback has no eligible plan at this limit.
    minimum = cost(base);
    if ~over
        minimum = min(minimum,cost(r));
    end
    assert(abs(out.picks(2*k-1,5)-minimum)<=1e-9,'rap:PoolProperty','Feasible family minimum changed.');
end
end

function [winner,miss,tied] = first(count,cost,roster,bound)
legal = roster(count(roster)<=bound);
miss = isempty(legal);
if miss
    legal = roster(count(roster)==min(count(roster)));
end
tied = legal(cost(legal)-min(cost(legal))<=1e-9);
winner = tied(find(count(tied)==min(count(tied)),1));
end
