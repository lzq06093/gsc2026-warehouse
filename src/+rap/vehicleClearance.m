function [best,close] = vehicleClearance(p,pose)
%VEHICLECLEARANCE Exact planar oriented rectangle distance at every sample.
% Output columns: sample, pair, distance in mm, both centres in m and yaw in radians.
count = size(pose,1);
assert(size(pose,2)==p.robots*3 && count>0 && all(isfinite(pose),'all'), ...
    'rap:ExecutionGeometry','Invalid pose stream.');
L = p.lengthM/2;
B = p.widthM/2;
outer = 2*hypot(L,B);
best = [Inf 0 0 Inf zeros(1,6)];
close = zeros(0,10);
for i = 1:p.robots-1
    u = pose(:,3*i-2:3*i);
    for j = i+1:p.robots
        v = pose(:,3*j-2:3*j);
        d = hypot(u(:,1)-v(:,1),u(:,2)-v(:,2));
        % The two circumscribed circles give a rigorous rejection bound.
        limit = max(p.limitM,min(min(d),best(4)/1000));
        use = find(d<=outer+limit+1e-12);
        if isempty(use)
            continue
        end
        a = u(use,:);
        b = v(use,:);
        [left,gap1] = pointGap(a,b,L,B);
        [right,gap2] = pointGap(b,a,L,B);
        gap = min(left,right);
        gap(max(gap1,gap2)<=0) = 0;
        rows = [use-1 repmat([i j],numel(use),1) 1000*gap a b];
        [value,k] = min(rows(:,4));
        if value<best(4)
            best = rows(k,:);
        end
        close = [close;rows(gap<p.limitM,:)];
    end
end
close = sortrows(close,[1 2 3]);
end

function [distance,gap] = pointGap(a,b,L,B)
% Transform B's centre and all its corners to A's local coordinates.
d = b-a;
c = cos(a(:,3));
s = sin(a(:,3));
x = d(:,1).*c+d(:,2).*s;
y = d(:,2).*c-d(:,1).*s;
ca = cos(d(:,3));
sa = sin(d(:,3));
gap = max(abs(x)-L-L*abs(ca)-B*abs(sa),abs(y)-B-B*abs(ca)-L*abs(sa));
distance = Inf(size(x));
for h = [-L L]
    for w = [-B B]
        a1 = max(0,abs(x+h*ca-w*sa)-L);
        a2 = max(0,abs(y+h*sa+w*ca)-B);
        distance = min(distance,hypot(a1,a2));
    end
end
end
