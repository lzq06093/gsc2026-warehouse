function [column, over] = pickPlan(pallets, erc, limit)
%PICKPLAN Select one plan per order. Ties are relative to the actual minimum.
if ~validMatrix(pallets) || any(pallets <= 0 | pallets ~= fix(pallets),'all') || ...
        ~validMatrix(erc) || ~isequal(size(erc),size(pallets)) || any(erc < 0,'all') || ...
        ~validMatrix(limit) || ~isequal(size(limit),[size(pallets,1) 1])
    error('rap:RunTable','Expected paired count and cost matrices and one limit per order.');
end
settings = rap.gateSettings();
pallets = double(pallets);
erc = double(erc);
eligible = pallets <= double(limit);
over = ~any(eligible,2);
% When the budget cannot be met, restrict the choice to the fewest pallets.
eligible = eligible | (over & pallets == min(pallets,[],2));
erc(~eligible) = Inf;
tied = erc-min(erc,[],2) <= settings.tieTolerance;
pallets(~tied) = Inf;
[~,column] = min(pallets,[],2);
end

function ok = validMatrix(x)
ok = isnumeric(x) && isreal(x) && ismatrix(x) && ~isempty(x) && all(isfinite(x),'all');
end
