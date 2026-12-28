function total = enumerateErc(D,p)
%ENUMERATEERC Enumerate the actual set of displaced non-recalled cartons.
n = numel(p);
assert(n>=1 && n<=12 && islogical(D) && isequal(size(D),[n n]));
assert(all(isfinite(p(:)) & p(:)>=0 & p(:)<1));
masks = (0:2^n-1).';
requested = false(numel(masks),n);
mass = ones(numel(masks),1);
moved = false(size(requested));
for i = 1:n
    take = bitget(masks,i)==1;
    requested(:,i) = take;
    moved(take,D(i,:)) = true;
    mass(take) = mass(take)*p(i);
    mass(~take) = mass(~take)*(1-p(i));
end
total = sum(sum(moved & ~requested,2).*mass);
end
