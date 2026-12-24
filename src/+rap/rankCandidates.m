function [ranked, deltaErc, mixed, score] = rankCandidates(rows, placed, D, risk, own, weights)
%RANKCANDIDATES Score each top-down drop, leaving center checks to the caller.
if ~isnumeric(weights) || ~isreal(weights) || ~isequal(size(weights),[1 2]) || ...
        any(~isfinite(weights) | weights < 0)
    error('rap:ScoreWeights','Expected two finite nonnegative weights.');
end
weights = double(weights);
if ~geometry(placed,6) || ~geometry(rows,7)
    error('rap:PlacementInput','Expected placed rows and seven-column candidate rows.');
end
m = size(placed,1);
if ~islogical(D) || ~isequal(size(D),[m m]) || ~riskPairs(risk,m) || ~riskPairs(own,1)
    error('rap:RiskInput','Expected matching blocker and risk arrays with binary flags.');
end
risk = double(risk);
own = double(own);
c = rap.config();
n = size(rows,1);
deltaErc = zeros(n,1);
mixed = zeros(n,1);
[prob,order] = sort(risk(:,1));
% Each direct predecessor contributes its entire column of ancestors.
% Union the sets so a shared lower box contributes just once.
top = placed(:,3)+placed(:,6);
for first = 1:4096:n
    take = first:min(n,first+4095);
    below = false(numel(take),m);
    for j = 1:m
        direct = rows(take,3) >= top(j)-c.toleranceMm;
        for axis = 1:2
            low = rows(take,axis);
            high = low+rows(take,axis+3);
            direct = direct & min(high,placed(j,axis)+placed(j,axis+3)) ...
                - max(low,placed(j,axis)) > c.toleranceMm;
        end
        if any(direct)
            below(direct,j) = true;
            below(direct,D(:,j)) = true;
        end
    end
    none = ones(numel(take),1);
    for k = 1:m
        mask = below(:,order(k));
        none(mask) = none(mask).*(1-prob(k));
    end
    deltaErc(take) = (1-own(1)).*(1-none);
    mixed(take) = sum(below(:,risk(:,2) ~= own(2)),2);
end
score = (rows(:,3)+rows(:,6))+weights(1).*deltaErc;
score = score+weights(2).*mixed;
keys = [score rows(:,3) rows(:,1)+rows(:,2) rows(:,1) rows(:,7)];
[~,position] = sortrows(keys);
ranked = rows(position,:);
deltaErc = deltaErc(position,:);
mixed = mixed(position,:);
score = score(position,:);
end

function ok = riskPairs(x,n)
ok = isnumeric(x) && isreal(x) && isequal(size(x),[n 2]) && ...
    all(isfinite(x),'all') && all(x(:,1) >= 0 & x(:,1) < 1) && ...
    all(x(:,2) == 0 | x(:,2) == 1);
end

function ok = geometry(x,width)
ok = isa(x,'double') && isreal(x) && ismatrix(x) && size(x,2) == width && ...
    all(isfinite(x),'all') && all(x(:,4:6) > 0,'all');
end
