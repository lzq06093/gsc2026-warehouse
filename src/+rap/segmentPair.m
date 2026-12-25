function distance = segmentPair(a,b,c,d)
%SEGMENTPAIR Minimize over the four boundary edges and the interior.
if nargin ~= 4 || ~point(a) || ~point(b) || ~point(c) || ~point(d)
    error('rap:ArmInput','Endpoints must be finite three-coordinate rows.');
end
u = b-a;
v = d-c;
distance = min([edge(c-a,u) edge(d-a,u) edge(a-c,v) edge(b-c,v)]);
normal = cross(u,v);
n2 = dot(normal,normal);
if n2 > 0
    s = dot(cross(c-a,v),normal)/n2;
    t = dot(cross(c-a,u),normal)/n2;
    if s >= 0 && s <= 1 && t >= 0 && t <= 1
        distance = min(distance,norm((a-c)+s*u-t*v));
    end
end
end

function value = edge(offset,dir)
square = dot(dir,dir);
if square == 0
    value = norm(offset);
else
    t = max(0,min(1,dot(offset,dir)/square));
    value = norm(offset-t*dir);
end
end

function ok = point(x)
ok = isa(x,'double') && isreal(x) && isequal(size(x),[1 3]) && all(isfinite(x));
end
