function exact = smallExact(order, maxSeconds)
%SMALLEXACT One-pallet ERC lower bound on a 3-by-2-by-5 grid.
if nargin < 2
    maxSeconds = 30;
end
if ~isnumeric(maxSeconds) || ~isscalar(maxSeconds) || ~isreal(maxSeconds) || ...
        ~isfinite(maxSeconds) || maxSeconds <= 0 || ~isempty(rap.validateOrder(order))
    error('rap:SmallExactInput','Expected a valid order and a finite positive time limit.');
end
boxes = order.boxes;
n = numel(boxes);
unit = [400 400 300];
dimensions = [[boxes.lengthMm].' [boxes.widthMm].' [boxes.heightMm].'];
if n > 6 || any(mod(dimensions,unit) ~= 0,'all')
    error('rap:SmallExactInput','Expected one to six boxes aligned to the 400 by 400 by 300 mm grid.');
end
c = rap.config();
grid = [c.palletSizeMm c.maxHeightMm]./unit;
exact = struct('status',"infeasible",'erc',NaN,'placed',zeros(0,6), ...
    'rotationsDeg',zeros(0,1),'seconds',0,'variableCount',0,'constraintCount',0);
if sum([boxes.weightKg]) > c.maxWeightKg
    return
end
poses = enumeratePoses(boxes,dimensions./unit,grid);
if numel(unique(poses(:,1))) ~= n
    return
end
p = [boxes.recallProbability].';
[f,A,b,E,d] = model(poses,grid,c.minSupportRatio,p);
v = numel(f);
exact.variableCount = v;
exact.constraintCount = size(A,1)+size(E,1);
options = optimoptions('intlinprog','Display','off','MaxTime',double(maxSeconds), ...
    'RelativeGapTolerance',0,'AbsoluteGapTolerance',1e-9,'ConstraintTolerance',1e-9);
timer = tic;
[answer,fval,flag] = intlinprog(f,1:v,A,b,E,d,zeros(v,1),ones(v,1),[],options);
exact.seconds = toc(timer);
if flag == -2
    return
elseif flag == 0 || flag == 2
    exact.status = "timeout";
    return
elseif flag ~= 1
    error('rap:ExactSolver','Unexpected intlinprog exit flag %d.',flag);
end
if numel(answer) ~= v || any(~isfinite(answer)) || ~isscalar(fval) || ~isfinite(fval)
    error('rap:ExactSolver','Incomplete solver output.');
end
chosen = round(answer(:));
if any(chosen < 0 | chosen > 1) || any(A*chosen > b) || any(E*chosen ~= d)
    error('rap:ExactSolver','Rounded solution violates the binary model.');
end
selected = sortrows(poses(chosen(1:size(poses,1)) == 1,:),1);
if ~isequal(selected(:,1),(1:n).')
    error('rap:ExactSolver','Each box must have exactly one selected pose.');
end
placed = selected(:,2:7).*[unit unit];
angles = selected(:,8);
checkGeometry(placed,angles,boxes,dimensions,c);
cost = rap.erc(rap.blockers(placed),p);
if abs(cost-fval) > 1e-6
    error('rap:ExactSolver','Recovered ERC disagrees with the objective.');
end
exact.status = "optimal";
exact.erc = cost;
exact.placed = placed;
exact.rotationsDeg = angles;
end

function poses = enumeratePoses(boxes,dims,grid)
% Columns are box index, lower corner, oriented spans and angle.
poses = zeros(0,8);
for j = 1:numel(boxes)
    turns = boxes(j).allowedRotationsDeg;
    if dims(j,1) == dims(j,2) && numel(turns) == 2
        turns = 0;
    end
    for angle = turns
        span = dims(j,:);
        if angle == 90
            span = span([2 1 3]);
        end
        room = grid-span;
        if any(room < 0)
            continue
        end
        [x,y,z] = ndgrid(0:room(1),0:room(2),0:room(3));
        poses = [poses;repmat(j,numel(x),1) x(:) y(:) z(:) repmat([span angle],numel(x),1)];
    end
end
end

function [f,A,b,E,d] = model(q,grid,minimum,p)
% Binary x selects poses, y encodes ordered lower pairs, w chooses a lower set.
n = numel(p);
nx = size(q,1);
x = 1:nx;
y = zeros(n);
y(~eye(n)) = nx+(1:n*(n-1));
count = 2^(n-1);
w = nx+nnz(y)+reshape(1:n*count,count,n);
v = nx+nnz(y)+numel(w);
f = zeros(v,1);
owner = q(:,1);
low = q(:,4);
top = low+q(:,7);
area = q(:,5).*q(:,6);
[xx,yy] = ndgrid(0:grid(1)-1,0:grid(2)-1);
foot = xx(:) >= q(:,2).' & xx(:) < (q(:,2)+q(:,5)).' & ...
    yy(:) >= q(:,3).' & yy(:) < (q(:,3)+q(:,6)).';
deck = size(foot,1);
levels = grid(3);
E = sparse(n,v);
E(:,x) = sparse(owner,x,1,n,nx);
d = ones(n,1);
A = sparse(deck*levels,v);
b = ones(deck*levels,1);
for z = 0:levels-1
    A(z*deck+(1:deck),x) = foot & low.' <= z & top.' > z;
end

% On this grid only the full deck can leave one cell unsupported.
% For smaller footprints enforce support at each cell. At most one box
% can start at a given cell and level, by the occupancy constraints above.
need = ceil(area*minimum);
for z = 1:levels-1
    bearing = foot & top.' == z;
    starts = foot & low.' == z & (need == area).';
    block = sparse(deck+1,v);
    block(1:deck,x) = double(starts)-double(bearing);
    block(end,x) = (need.*(low == z & need < area)).'-sum(bearing,1);
    A = [A;block];
    b = [b;zeros(deck+1,1)];
end

% At each horizontal cell and level cut, a box ending at or below the
% cut and another starting above it force an edge even across empty air.
below = false(deck*(levels-1),nx);
above = below;
for z = 1:levels-1
    cells = (z-1)*deck+(1:deck);
    below(cells,:) = foot & top.' <= z;
    above(cells,:) = foot & low.' >= z;
end
for i = 1:n
    a = find(owner == i);
    for j = [1:i-1 i+1:n]
        other = find(owner == j);
        active = any(below(:,a),2) & any(above(:,other),2);
        block = sparse(nnz(active),v);
        block(:,a) = below(active,a);
        block(:,other) = above(active,other);
        block(:,y(i,j)) = -1;
        A = [A;block];
        b = [b;ones(nnz(active),1)];
        % A true lower relation implies vertical precedence even indirectly.
        edge = sparse(1,v);
        edge(a) = top(a);
        edge(other) = -low(other);
        edge(y(i,j)) = levels;
        A = [A;edge];
        b = [b;levels];
        for k = setdiff(1:n,[i j])
            edge = sparse(1,v);
            edge([y(i,j) y(j,k) y(i,k)]) = [1 1 -1];
            A = [A;edge];
            b = [b;1];
        end
        if j > i
            % A shared column forces one of the two directions.
            block = sparse(deck+1,v);
            block(1:deck,[a;other]) = foot(:,[a;other]);
            block(1:deck,[y(i,j) y(j,i)]) = -1;
            block(end,[y(i,j) y(j,i)]) = 1;
            A = [A;block];
            b = [b;ones(deck+1,1)];
        end
    end
end

for j = 1:n
    others = [1:j-1 j+1:n];
    member = false(count,n);
    sets = sparse(n+1,v);
    sets(1,w(:,j)) = 1;
    for k = 1:numel(others)
        i = others(k);
        member(:,i) = bitget((0:count-1).',k) == 1;
        sets(1+k,y(i,j)) = 1;
        sets(1+k,w(member(:,i),j)) = -1;
    end
    % With positive support, an empty lower set is equivalent to deck level.
    sets(end,w(1,j)) = 1;
    sets(end,find(owner == j & low == 0)) = -1;
    E = [E;sets];
    d = [d;1;zeros(n,1)];
    for s = 1:count
        none = 1;
        for value = sort(p(member(s,:))).'
            none = none*(1-value);
        end
        f(w(s,j)) = (1-p(j))*(1-none);
    end
end
% Reflect the entire deck about either axis to put the first box center
% in the lower-left quadrant. Reflections preserve support, edges and ERC.
reflected = owner == 1 & (2*q(:,2)+q(:,5) > grid(1) | 2*q(:,3)+q(:,6) > grid(2));
if any(reflected)
    row = sparse(1,v);
    row(find(reflected)) = 1;
    E = [E;row];
    d = [d;0];
end
end

function checkGeometry(placed,angles,boxes,dimensions,c)
% Recompute physical contact from the returned millimetre coordinates.
lo = placed(:,1:3);
hi = lo+placed(:,4:6);
if any(lo < 0,'all') || any(hi > [c.palletSizeMm c.maxHeightMm],'all')
    error('rap:ExactSolver','A returned box exceeds the grid.');
end
for j = 1:numel(boxes)
    expected = dimensions(j,:);
    if angles(j) == 90
        expected = expected([2 1 3]);
    end
    if ~ismember(angles(j),boxes(j).allowedRotationsDeg) || ~isequal(expected,placed(j,4:6))
        error('rap:ExactSolver','Unexpected dimensions or orientation.');
    end
    overlap = min(hi,hi(j,:))-max(lo,lo(j,:));
    hit = all(overlap > c.toleranceMm,2);
    hit(j) = false;
    if any(hit)
        error('rap:ExactSolver','Overlapping boxes in returned solution.');
    end
    if lo(j,3) > 0
        touch = abs(hi(:,3)-lo(j,3)) <= c.toleranceMm & all(overlap(:,1:2) > c.toleranceMm,2);
        ratio = sum(overlap(touch,1).*overlap(touch,2))/prod(placed(j,4:5));
        if ratio < c.minSupportRatio
            error('rap:ExactSolver','Insufficient contact area in returned solution.');
        end
    end
end
end
