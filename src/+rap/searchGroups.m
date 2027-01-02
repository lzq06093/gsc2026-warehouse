function result = searchGroups(uniqueIds,request)
%SEARCHGROUPS Reserve two disjoint shuffled ranges by identifier digest only.
%   Inputs - The sorted S2 uniqueIds column and optional "hashes" request.
%   Outputs - Counts, inclusive ranks and SHA-256 values. No identifiers.
%   Units - One-based shuffled ranks.
%   Errors - rap:FinalLocked, rap:SearchIds or rap:SearchOverlap.
if nargin<2
    request = "hashes";
end
if ~isequal(request,"hashes")
    error('rap:FinalLocked','Only identifier digests are available.');
end
assert(isstring(uniqueIds) && isequal(size(uniqueIds),[2467 1]) && ...
    all(~ismissing(uniqueIds)) && isequal(unique(uniqueIds),uniqueIds) && ...
    all(strlength(uniqueIds)==8) && all(isstrprop(char(uniqueIds),'digit'),'all'), ...
    'rap:SearchIds','Expected the ordered S2 identifiers.');
order = rap.seededOrder(numel(uniqueIds),20261230);
prior = uniqueIds(order(1:750));
for key = ["tuning2" "check2"]
    if key=="tuning2"
        ranks = 751:850;
    else
        ranks = 851:1050;
    end
    subset = uniqueIds(order(ranks));
    assert(numel(unique(subset))==numel(ranks) && ~any(ismember(subset,prior)), ...
        'rap:SearchOverlap','The reserved ranks are not disjoint.');
    result.(key) = struct('first',ranks(1),'last',ranks(end),'count',numel(ranks), ...
        'orderIdsSha256',rap.gate4Hash(join(subset,newline)));
    prior = [prior; subset];
end
end
