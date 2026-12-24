function list = candidates(placed, sizeMm, rotationsDeg, loadKg, weightKg)
%CANDIDATES Enumerate top-down, area-feasible placements. No stability test here.
c = rap.config();
if ~finiteMatrix(placed) || size(placed,2) ~= 6 || any(placed(:,4:6) <= 0,'all') || ...
        ~finiteMatrix(sizeMm) || ~isequal(size(sizeMm),[1 3]) || any(sizeMm <= 0) || ...
        ~finiteMatrix(rotationsDeg) || ~isrow(rotationsDeg) || isempty(rotationsDeg) || ...
        ~all(ismember(rotationsDeg,c.horizontalRotationsDeg)) || ...
        numel(unique(rotationsDeg)) ~= numel(rotationsDeg) || ...
        ~finiteMatrix(loadKg) || ~isscalar(loadKg) || loadKg < 0 || ...
        ~finiteMatrix(weightKg) || ~isscalar(weightKg) || weightKg <= 0
    error('rap:PlacementInput','Invalid placed matrix, size, rotations or weight.');
end
list = zeros(0,7);
h = sizeMm(3);
if loadKg+weightKg > c.maxWeightKg || h > c.maxHeightMm
    return
end
if sizeMm(1) == sizeMm(2) && numel(rotationsDeg) == 2
    rotationsDeg = 0;
end
% Fix the summation order independently of the input row order.
placed = sortrows(placed);
tops = placed(:,3)+placed(:,6);
parts = cell(1,numel(rotationsDeg));
for k = 1:numel(rotationsDeg)
    angle = rotationsDeg(k);
    footprint = sizeMm(1:2);
    if angle ~= 0
        footprint = fliplr(footprint);
    end
    dx = footprint(1);
    dy = footprint(2);
    if any(footprint > c.palletSizeMm)
        parts{k} = zeros(0,7);
        continue
    end
    [x,u] = axisGrid(placed(:,1),placed(:,4),dx,c.palletSizeMm(1),c.toleranceMm);
    [y,v] = axisGrid(placed(:,2),placed(:,5),dy,c.palletSizeMm(2),c.toleranceMm);
    % Each footprint intersects a Cartesian product of two 1-D index sets.
    % Update only those submatrices, avoiding an x-by-y-by-box array.
    z = -inf(numel(x),numel(y));
    for i = 1:numel(tops)
        a = u(:,i) > 0;
        b = v(:,i) > 0;
        if ~any(a) || ~any(b)
            continue
        end
        z(a,b) = max(z(a,b),tops(i));
    end
    area = zeros(size(z));
    for i = 1:numel(tops)
        a = u(:,i) > 0;
        b = v(:,i) > 0;
        if ~any(a) || ~any(b)
            continue
        end
        contact = abs(z(a,b)-tops(i)) <= c.toleranceMm;
        area(a,b) = area(a,b) + contact .* (u(a,i)*v(b,i).');
    end
    floorMask = z == -Inf;
    z(floorMask) = 0;
    valid = z+h <= c.maxHeightMm & (floorMask | area/(dx*dy) >= c.minSupportRatio);
    [ix,iy] = find(valid);
    parts{k} = [reshape(x(ix),[],1) reshape(y(iy),[],1) reshape(z(valid),[],1) ...
        repmat([dx dy h angle],numel(ix),1)];
end
list = vertcat(parts{:});
if ~isempty(list)
    keys = [list(:,3)+h list(:,3) list(:,1)+list(:,2) list(:,1) list(:,7)];
    [~,index] = sortrows(keys);
    list = list(index,:);
end
end

function [values,overlap] = axisGrid(start, span, side, limit, tol)
edges = [start; start+span];
values = unique([0; edges; edges-side; limit-side]);
values = values(values >= 0 & values <= limit-side);
overlap = min(values+side,(start+span).') - max(values,start.');
overlap(overlap <= tol) = 0;
end

function ok = finiteMatrix(x)
ok = isa(x,'double') && ismatrix(x) && isreal(x) && all(isfinite(x),'all');
end
