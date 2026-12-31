function auditPoolBudget(b,rank,n,includeAll)
%AUDITPOOLBUDGET Check the original and optionally extended choice and timing records.
%   Inputs - A full S12 result, order rank, carton count and optional all-rule flag.
%   Outputs - None. Rebuild all decisions and verify each timed run.
%   Units - Expected moves, pallet counts and seconds per candidate group.
%   Errors - rap:PoolEvidence or rap:PoolTiming for invalid receipts.
if nargin<4
    includeAll = false;
end
assert(islogical(includeAll) && isscalar(includeAll) && isa(rank,'double') && isreal(rank) && ...
    isscalar(rank) && isfinite(rank) && rank>=1 && rank==fix(rank),'rap:PoolEvidence','Invalid audit options.');
fields = {'choices';'rate';'runs';'timing'};
order = [5 6;6 5];
plans = 14;
if includeAll
    fields = [{'additional'};fields];
    order = [5 6 8;6 8 5;8 5 6];
    plans = 27;
end
rap.auditBudget(b);
assert(isequal(sort(fieldnames(b)),{'density';'fill';'front';'pools';'raw';'selection';'stratum'}) && ...
    isstruct(b.pools) && numel(b.pools)==4 && ...
    isequal(sort(fieldnames(b.pools)),fields) && ...
    isequal([b.pools.rate],[1 3 5 10]),'rap:PoolEvidence','Incomplete pooled order.');
for k = 1:4
    a = b.pools(k);
    table = b.raw(b.raw(:,1)==a.rate,:);
    if includeAll
        rap.auditAllRules(table(:,3).',table(:,4).',n,a.choices,a.additional);
    else
        rap.auditPools(table(:,3).',table(:,4).',n,a.choices);
    end
    for g = 1:4
        rows = b.selection(b.selection(:,1)==a.rate & b.selection(:,2)==g,:);
        assert(isequal(a.choices.basis(g,:),[rows(2,4) rows(5,[4 11])]), ...
            'rap:PoolEvidence','Original B1 or M1R decision changed.');
        assert(g~=4 || all(rows(:,8)==n),'rap:PoolEvidence','Unbounded count changed.');
    end
    sequence = order(1+mod(rank+k-2,size(order,1)),:);
    assert(isa(a.timing,'double') && isreal(a.timing) && isequal(size(a.timing),[numel(sequence) 4]) && ...
        all(isfinite(a.timing),'all') && all(a.timing(:,4)>0) && isequal(size(a.runs),[plans 4]), ...
        'rap:PoolTiming','Missing or invalid elapsed time.');
    offset = 0;
    for j = 1:numel(sequence)
        role = sequence(j);
        ids = [1 14:17];
        if role==6
            ids = [1:5 14:17];
        elseif role==8
            ids = [1:9 14:17];
        end
        width = numel(ids);
        wanted = [repmat(role,width,1) table(ids,2:4)];
        assert(isequal(a.timing(j,1:3),[j role width]) && ...
            isequal(a.runs(offset+(1:width),:),wanted),'rap:PoolTiming','Wrong run order or timed plans.');
        offset = offset+width;
    end
end
end
