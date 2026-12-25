function distance = segmentBox(a,b,box)
%SEGMENTBOX Exact minimum distance to a closed axis-aligned box.
if nargin ~= 3 || ~row(a,3) || ~row(b,3) || ~row(box,6) || any(box(4:6) <= 0)
    error('rap:ArmInput','Expected two finite points and a box with positive dimensions.');
end
lo = box(1:3);
hi = lo+box(4:6);
v = b-a;
moving = v ~= 0;
cuts = ([lo(moving) hi(moving)]-repmat(a(moving),1,2))./repmat(v(moving),1,2);
cuts = unique([0 cuts(cuts > 0 & cuts < 1) 1]);
% Each open interval has a fixed set of face constraints. Include both
% endpoints and every interior stationary point of the squared distance.
samples = cuts;
for i = 1:numel(cuts)-1
    probe = a+v*((cuts(i)+cuts(i+1))/2);
    active = probe < lo | probe > hi;
    slope = v(active);
    if any(slope)
        face = min(hi,max(lo,probe));
        t = sum(slope.*(face(active)-a(active)))/sum(slope.^2);
        if t > cuts(i) && t < cuts(i+1)
            samples(end+1) = t;
        end
    end
end
points = a+samples(:).*v;
gap = max(0,max(lo-points,points-hi));
distance = sqrt(min(sum(gap.^2,2)));
end

function ok = row(x,n)
ok = isa(x,'double') && isreal(x) && isequal(size(x),[1 n]) && all(isfinite(x));
end
