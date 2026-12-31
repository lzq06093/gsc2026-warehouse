function auditAllRules(count,cost,free,prior,extra)
%AUDITALLRULES Check thirteen-plan receipts from the observations and old nine-plan records.
%   Inputs - Frozen observations, nonbinding limit, earlier and new selection records.
%   Outputs - None. Reconstruct feasibility, ties and the common-limit minimum.
%   Units - Pallets and expected moves per order.
%   Errors - rap:AllCandidates, rap:AllOrder, rap:AllChoice, rap:AllLimit, rap:AllTie,
%            rap:AllMinimum or an earlier portfolio replay error.
rap.auditPools(count,cost,free,prior);
sets = [1 2 3 4 5 6 7 8 9 14 15 16 17;1 2 3 4 5 6 7 8 9 10 11 12 13];
assert(isstruct(extra) && isscalar(extra) && isequal(sort(fieldnames(extra)),{'columns';'picks'}) && ...
    isa(extra.columns,'double') && isreal(extra.columns) && isequal(sort(extra.columns,2),sets), ...
    'rap:AllCandidates','Wrong candidate membership.');
assert(isequal(extra.columns,sets),'rap:AllOrder','B0 then B1, B2 and the chosen model family.');
assert(isa(extra.picks,'double') && isreal(extra.picks) && isequal(size(extra.picks),[8 10]) && ...
    all(isfinite(extra.picks),'all'),'rap:AllChoice','Invalid selection record.');
caps = [count(1) count(1)+1 count(1)-1 free];
for k = 1:4
    previous = prior.picks(2*k-1:2*k,:);
    limit = free;
    if k~=4
        limit = count(prior.basis(k,1));
    end
    group = extra.picks(2*k-1:2*k,:);
    assert(all(previous(:,8)==limit) && all(group(:,7)==caps(k) & group(:,8)==limit & group(:,4)<=limit), ...
        'rap:AllLimit','Expected the same effective B1 limit.');
    assert(abs(group(1,5)-min(previous(:,5)))<=1e-9,'rap:AllMinimum','Different union cost.');
    for h = 1:2
        roster = sets(h,:);
        legal = roster(count(roster)<=limit);
        low = min(cost(legal));
        tied = legal(cost(legal)-low<=1e-9);
        best = tied(find(count(tied)==min(count(tied)),1));
        actual = group(h,:);
        if ismember(actual(3),tied) && actual(3)~=best
            error('rap:AllTie','A tied candidate violated count or column order.');
        end
        expected = [k 7+h best count(best) cost(best) best==1 caps(k) limit count(best)>caps(k) 0];
        assert(isequal(actual,expected),'rap:AllChoice','Wrong selected plan or flags.');
    end
end
end
