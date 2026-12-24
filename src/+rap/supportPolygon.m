function [polygon, ratio, ok] = supportPolygon(placed, polygons, box)
%SUPPORTPOLYGON Combine inherited support separately from physical contact area.
c = rap.config();
tol = c.toleranceMm;
m = size(placed,1);
if ~finiteMatrix(placed,6) || any(placed(:,4:6) <= 0,'all') || ...
        ~iscell(polygons) || ~isequal(size(polygons),[m 1]) || ...
        ~all(cellfun(@(p) finiteMatrix(p,2),polygons)) || ...
        ~finiteMatrix(box,6) || size(box,1) ~= 1 || any(box(4:6) <= 0)
    error('rap:PlacementInput','Expected finite placed rows, matching polygons and one positive-size box.');
end
lo = box(1:2);
hi = lo+box(4:5);
if abs(box(3)) <= tol
    polygon = [lo; hi(1) lo(2); hi; lo(1) hi(2)];
    ratio = 1;
    ok = true;
    return
end
overlap = min(placed(:,1:2)+placed(:,4:5),hi)-max(placed(:,1:2),lo);
contact = abs(placed(:,3)+placed(:,6)-box(3)) <= tol & all(overlap > tol,2);
areas = overlap(contact,1).*overlap(contact,2);
ratio = sum(sort(areas))/(box(4)*box(5));
indices = find(contact);
pieces = cell(numel(indices),1);
for j = 1:numel(indices)
    p = polygons{indices(j)};
    for axis = 1:2
        p = clip(p,axis,lo(axis),1);
        p = clip(p,axis,hi(axis),-1);
    end
    pieces{j} = p;
end
polygon = zeros(0,2);
ok = false;
if isempty(indices)
    return
end
polygon = canonicalHull(vertcat(pieces{:}),tol);
if isempty(polygon)
    return
end
edge = polygon([2:end 1],:)-polygon;
offset = lo+box(4:5)/2-polygon;
signedDistance = (edge(:,1).*offset(:,2)-edge(:,2).*offset(:,1)) ./ hypot(edge(:,1),edge(:,2));
ok = ratio >= c.minSupportRatio && all(signedDistance >= tol);
end

function result = clip(p,axis,bound,direction)
% Sutherland-Hodgman clipping against one axis-aligned half-plane.
if isempty(p)
    result = zeros(0,2);
    return
end
result = zeros(2*size(p,1),2);
used = 0;
a = p(end,:);
insideA = direction*(a(axis)-bound) >= 0;
for i = 1:size(p,1)
    b = p(i,:);
    insideB = direction*(b(axis)-bound) >= 0;
    if insideA ~= insideB
        t = (bound-a(axis))/(b(axis)-a(axis));
        used = used+1;
        result(used,:) = a+t*(b-a);
        result(used,axis) = bound;
    end
    if insideB
        used = used+1;
        result(used,:) = b;
    end
    a = b;
    insideA = insideB;
end
result = result(1:used,:);
end

function hull = canonicalHull(points,tol)
% Lexicographic order fixes both the merge representative and the first vertex.
hull = zeros(0,2);
p = sortrows(points);
n = 0;
for i = 1:size(p,1)
    if all(hypot(p(1:n,1)-p(i,1),p(1:n,2)-p(i,2)) > tol)
        n = n+1;
        p(n,:) = p(i,:);
    end
end
if n < 3
    return
end
lower = chain(p(1:n,:));
upper = chain(p(n:-1:1,:));
if size(lower,1)+size(upper,1) > 4
    hull = [lower(1:end-1,:); upper(1:end-1,:)];
end
end

function out = chain(p)
% Andrew's monotone chain discards collinear middle vertices.
out = zeros(size(p));
n = 0;
for i = 1:size(p,1)
    while n >= 2
        ab = out(n,:)-out(n-1,:);
        ac = p(i,:)-out(n-1,:);
        if ab(1)*ac(2) > ab(2)*ac(1)
            break
        end
        n = n-1;
    end
    n = n+1;
    out(n,:) = p(i,:);
end
out = out(1:n,:);
end

function ok = finiteMatrix(x,width)
ok = isa(x,'double') && ismatrix(x) && size(x,2) == width && ...
    isreal(x) && all(isfinite(x),'all');
end
