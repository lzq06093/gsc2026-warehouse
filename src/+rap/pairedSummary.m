function r = pairedSummary(a,b,seed,confidence)
%PAIREDSUMMARY Compare matched costs. Negative differences favor a.
%   Inputs - Two aligned samples, deterministic seed and optional 0.95 or 0.975 coverage.
%   Outputs - Paired comparison for the first sample minus the second.
%   Units - input cost units.
%   Errors - Local identifiers include rap:PairDegenerate, rap:PairInput, rap:PairSeed.
if nargin<4
    confidence = 0.95;
end
if ~isnumeric(confidence) || ~isreal(confidence) || ~isscalar(confidence) || ...
        ~ismember(confidence,[0.95 0.975])
    error('rap:PairInput','Expected an approved interval level.');
end
if ~samples(a) || ~samples(b) || numel(a)~=numel(b) || numel(a)<2
    error('rap:PairInput','Two equally long finite vectors with at least two pairs are required.');
end
if ~isnumeric(seed) || ~isreal(seed) || ~isscalar(seed) || ~isfinite(seed) || ...
        seed~=floor(seed) || seed<1 || seed>4294944442
    error('rap:PairSeed','Invalid paired bootstrap seed.');
end
seed = double(seed);
d = double(a(:))-double(b(:));
if any(~isfinite(d))
    error('rap:PairInput','Difference overflow.');
end
n = numel(d);
draws = 10000;
lower = min(d);
upper = max(d);
center = mean(d);
r = struct('n',n,'seed',seed,'draws',draws,'mean',center,'median',median(d), ...
    'better',nnz(d<0),'worse',nnz(d>0),'tied',nnz(d==0),'worst',max(0,upper), ...
    'constant',lower==upper,'usable',0,'bias',0,'acceleration',0, ...
    'percentile',[lower upper],'bca',[lower upper],'studentized',[lower upper]);
if r.constant
    % Every one of the 10000 resampled means equals this single value.
    r.mean = lower;
    return
end
residual = d-center;
norm2 = sum(residual.^2);
se = sqrt(norm2/(n*(n-1)));
r.acceleration = sum(residual.^3)/(6*norm2^1.5);
if all(d==lower | d==upper)
    k = nnz(d==upper);
    counts = binomial(n,k,rap.seededUniform(draws,seed));
    distribution = lower+(upper-lower)*counts/n;
    same = nnz(counts==k);
    small = nnz(counts<k);
    variable = counts(counts>0 & counts<n);
    pivots = (variable-k).*sqrt((n-1)./(variable.*(n-variable)));
else
    [distribution,pivots] = empirical(d,seed,draws,center);
    epsilon = 32*n*eps(max(1,max(abs(d))));
    same = nnz(abs(distribution-center)<=epsilon);
    small = nnz(distribution<center & abs(distribution-center)>epsilon);
end
r.usable = numel(pivots);
assert(r.usable>0,'rap:PairDegenerate','No usable studentized resamples.');
prob = min(draws-0.5,max(0.5,small+0.5*same))/draws;
r.bias = -sqrt(2)*erfcinv(2*prob);
tails = [0.025 0.975];
if confidence==0.975
    tails = [0.0125 0.9875];
end
z = r.bias-sqrt(2)*erfcinv(2*tails);
denom = 1-r.acceleration*z;
assert(all(denom>0),'rap:PairDegenerate','Singular BCa tails.');
corrected = 0.5*erfc(-(r.bias+z./denom)/sqrt(2));
ordered = sort(distribution);
r.percentile = at(ordered,tails);
r.bca = at(ordered,corrected);
r.studentized = center-se*fliplr(at(sort(pivots),tails));
assert(all(isfinite([r.percentile r.bca r.studentized r.mean r.acceleration])), ...
    'rap:PairDegenerate','Unrepresentable bootstrap.');
end

function yes = samples(x)
yes = isnumeric(x) && isreal(x) && isvector(x) && all(isfinite(x));
end

function result = at(ordered,p)
h = 1+(numel(ordered)-1)*p;
a = floor(h);
b = min(numel(ordered),a+1);
row = ordered(:).';
result = row(a)+(h-a).*(row(b)-row(a));
end

function [means,pivots] = empirical(d,seed,draws,center)
n = numel(d);
means = zeros(draws,1);
se = zeros(draws,1);
cap = floor(10000000/n);
assert(cap>0,'rap:PairInput','Vector exceeds the supported stream length.');
block = 0;
for first = 1:cap:draws
    group = first:min(draws,first+cap-1);
    u = rap.seededUniform(n*numel(group),1+mod(seed-1+block,4294944442));
    ids = 1+floor(n*reshape(u,n,[]));
    batch = reshape(d(ids),n,[]);
    avg = mean(batch,1);
    means(group) = avg;
    errors = sqrt(sum((batch-avg).^2,1)/(n*(n-1)));
    errors(max(batch,[],1)==min(batch,[],1)) = 0;
    se(group) = errors;
    block = block+1;
end
valid = se>0;
pivots = (means(valid)-center)./se(valid);
end

function x = binomial(n,k,u)
% Start at the mode so neither rare tail is used as a normalizing constant.
mass = zeros(n+1,1);
mass(k+1) = 1;
for j = k:-1:1
    mass(j) = mass(j+1)*(j*(n-k))/((n-j+1)*k);
end
for j = k:n-1
    mass(j+2) = mass(j+1)*((n-j)*k)/((j+1)*(n-k));
end
cdf = cumsum(mass);
cdf = cdf/cdf(end);
x = zeros(size(u));
right = n*ones(size(u));
while any(right>x)
    middle = floor((x+right)/2);
    take = u>=cdf(middle+1);
    x(take) = middle(take)+1;
    right(~take) = middle(~take);
end
end
