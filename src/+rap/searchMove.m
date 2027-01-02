function [candidate,lambda] = searchMove(current,high,lambda,method,draw)
%SEARCHMOVE Perturb one permutation using exactly one five-value block.
%   Inputs - Row permutation, logical high-risk flags by box, weight, method and draws.
%   Outputs - Proposed permutation and placement weight. No acceptance decision.
%   Units - One-based box indices, millimetres and unit-interval draws.
%   Errors - rap:SearchMove for an invalid move request.
n = numel(current);
assert(isrow(current) && isequal(sort(current),1:n) && islogical(high) && ...
    isrow(high) && numel(high)==n && any(high) && ...
    (isequal(method,"M1RS") || isequal(method,"B1B2S")) && ...
    isa(lambda,'double') && isscalar(lambda) && isfinite(lambda) && lambda>=0 && ...
    (method=="M1RS" || lambda==0) && isa(draw,'double') && ...
    isequal(size(draw),[1 5]) && all(draw>=0 & draw<1), ...
    'rap:SearchMove','Expected a valid permutation, method, risk flags and five draws.');
a = draw(1);
b = draw(2);
c = draw(3);
if a<0.5
    if b<0.5
        positions = find(high(current));
        first = positions(1+floor(2*b*numel(positions)));
    else
        first = 1+floor((2*b-1)*n);
    end
    candidate = moveBlock(current,first,first,c);
elseif a<0.8
    pair = 1+floor(n*[b c]);
    candidate = current;
    candidate(pair) = current(fliplr(pair));
else
    first = 1+floor(b*n);
    last = min(n,first+1+floor(4*draw(4)));
    candidate = moveBlock(current,first,last,c);
end
if method=="M1RS" && draw(5)<0.3
    weights = [0 100 200 500 1500 2000];
    lambda = weights(1+floor(20*draw(5)));
end
end

function result = moveBlock(sequence,first,last,c)
rest = sequence;
rest(first:last) = [];
left = floor(c*(numel(rest)+1));
result = [rest(1:left) sequence(first:last) rest(left+1:end)];
end
