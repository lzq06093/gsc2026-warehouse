function value = repairBound(n,r,moves,manual)
%REPAIRBOUND Charge unfinished local work plus one complete ideal rebuild.
%   Inputs - Pallet size, requested count, observed local transports and handoff flag.
%   Outputs - Counts, full rebuild lower bound, charged local moves and signed excess.
%   Units - Cartons and transfers, with no duration estimate.
%   Errors - rap:RepairBound for invalid input or omitted requests.
assert(isa(n,'double') && isa(r,'double') && isa(moves,'double') && ...
    (islogical(manual) || isa(manual,'double')) && isscalar(n) && isscalar(r) && ...
    isscalar(moves) && isscalar(manual),'rap:RepairBound','Expected one request.');
v = [n r moves double(manual)];
assert(isreal(v) && all(isfinite(v) & v==fix(v)) && n>=r && r>=1 && moves>=0 && ...
    ismember(manual,[0 1]),'rap:RepairBound','Invalid transport comparison.');
bound = 2*n-r;
charged = moves+double(manual)*bound;
value = struct('n',n,'r',r,'bound',bound,'charged',charged,'difference',charged-bound);
end
