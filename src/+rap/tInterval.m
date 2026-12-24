function [low, high] = tInterval(d)
%TINTERVAL Two-sided 95 percent interval for each paired mean difference.
if ~isnumeric(d) || ~isreal(d) || ~ismatrix(d) || isempty(d) || ...
        size(d,1) < 2 || ~all(isfinite(d),'all')
    error('rap:DifferenceTable','Expected at least two orders and finite real differences.');
end
d = double(d);
n = size(d,1);
x = betaincinv(0.05,(n-1)/2,0.5);
t = sqrt((n-1)*(1-x)/x);
center = mean(d,1);
margin = t*std(d,0,1)/sqrt(n);
constant = all(d == d(1,:),1);
center(constant) = d(1,constant);
margin(constant) = 0;
low = center-margin;
high = center+margin;
end
