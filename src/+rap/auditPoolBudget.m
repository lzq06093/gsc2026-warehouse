function auditPoolBudget(b,rank,n)
%AUDITPOOLBUDGET Check the original five portfolios and the two new choices.
%   Inputs - A full S12 result and the order rank and carton count.
%   Outputs - None. Rebuild all decisions and verify the two timed runs.
%   Units - Expected moves, pallet counts and seconds per candidate group.
%   Errors - rap:PoolEvidence or rap:PoolTiming for invalid receipts.
rap.auditBudget(b);
assert(isequal(sort(fieldnames(b)),{'density';'fill';'front';'pools';'raw';'selection';'stratum'}) && ...
    isstruct(b.pools) && numel(b.pools)==4 && ...
    isequal(sort(fieldnames(b.pools)),{'choices';'rate';'runs';'timing'}) && ...
    isequal([b.pools.rate],[1 3 5 10]),'rap:PoolEvidence','Incomplete pooled order.');
for k = 1:4
    a = b.pools(k);
    table = b.raw(b.raw(:,1)==a.rate,:);
    rap.auditPools(table(:,3).',table(:,4).',n,a.choices);
    for g = 1:4
        rows = b.selection(b.selection(:,1)==a.rate & b.selection(:,2)==g,:);
        assert(isequal(a.choices.basis(g,:),[rows(2,4) rows(5,[4 11])]), ...
            'rap:PoolEvidence','Original B1 or M1R decision changed.');
        assert(g~=4 || all(rows(:,8)==n),'rap:PoolEvidence','Unbounded count changed.');
    end
    assert(isa(a.timing,'double') && isreal(a.timing) && isequal(size(a.timing),[2 4]) && ...
        all(isfinite(a.timing),'all') && all(a.timing(:,4)>0) && isequal(size(a.runs),[14 4]), ...
        'rap:PoolTiming','Missing or invalid elapsed time.');
    sequence = [5 6];
    if mod(rank+k,2)~=0
        sequence = fliplr(sequence);
    end
    offset = 0;
    for j = 1:2
        role = sequence(j);
        ids = [1 14:17];
        if role==6
            ids = [1:5 14:17];
        end
        width = numel(ids);
        wanted = [repmat(role,width,1) table(ids,2:4)];
        assert(isequal(a.timing(j,1:3),[j role width]) && ...
            isequal(a.runs(offset+(1:width),:),wanted),'rap:PoolTiming','Wrong run order or timed plans.');
        offset = offset+width;
    end
end
end
