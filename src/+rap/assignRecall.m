function [probability, isHighRisk] = assignRecall(n, meanRate, seed)
%ASSIGNRECALL Allocate synthetic recall probabilities in box sequence order.
validateattributes(n,{'numeric'},{'scalar','real','finite','integer','>=',1,'<=',1000000});
if ~isa(meanRate,'double') || ~isscalar(meanRate) || ~isreal(meanRate) || ...
        ~isfinite(meanRate) || meanRate <= 0 || meanRate >= 1
    error('rap:RecallRate','Expected a double mean strictly between zero and one.');
end
n = double(n);
k = max(1,floor((15*n+50)/100));
order = rap.seededOrder(n,seed);
isHighRisk = false(n,1);
isHighRisk(order(1:k)) = true;
low = meanRate*n/(n+19*k);
probability = repmat(low,n,1);
probability(isHighRisk) = 20*low;
if ~all(probability > 0 & probability < 1) || abs(mean(probability)-meanRate) > 1e-12
    error('rap:RecallRate','Cannot allocate valid synthetic recall probabilities at this mean.');
end
end
