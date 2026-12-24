function [low, high, trace] = bootstrapMean(d)
%BOOTSTRAPMEAN Paired resampling. Each column uses the same sampled orders.
if ~isnumeric(d) || ~isreal(d) || ~ismatrix(d) || isempty(d) || ...
        size(d,1) < 2 || ~all(isfinite(d),'all')
    error('rap:DifferenceTable','Expected at least two orders and finite real differences.');
end
settings = rap.gateSettings();
[n,k] = size(d);
d = double(d);
z = generateWords(n*settings.resamples,settings.bootstrapSeed);
indices = reshape(floor(n*z/4294967088)+1,n,settings.resamples);
if nargout > 2
    trace = struct('z',z,'indices',indices);
end
low = zeros(1,k);
high = zeros(1,k);
for j = 1:k
    x = d(:,j);
    if all(x == x(1))
        low(j) = x(1);
        high(j) = x(1);
    else
        values = sort(mean(x(indices),1));
        low(j) = (values(250)+values(251))/2;
        high(j) = (values(9750)+values(9751))/2;
    end
end
end

function z = generateWords(count,seed)
% Local MRG32k3a state. Discard exactly 1000 words before the first draw.
m1 = 4294967087;
m2 = 4294944443;
a1 = seed;
a2 = seed;
a3 = seed;
b1 = seed;
b2 = seed;
b3 = seed;
z = zeros(count,1);
for i = -999:count
    p = mod(mod(1403580*a2,m1)-mod(810728*a1,m1),m1);
    q = mod(mod(527612*b3,m2)-mod(1370589*b1,m2),m2);
    a1 = a2;
    a2 = a3;
    a3 = p;
    b1 = b2;
    b2 = b3;
    b3 = q;
    if i > 0
        z(i) = mod(p-q,m1);
    end
end
end
