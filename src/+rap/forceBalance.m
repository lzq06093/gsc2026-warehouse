function [ok,residual] = forceBalance(placed,weightsKg)
%FORCEBALANCE Independent static equilibrium test for non-overlapping boxes.
n = size(placed,1);
if ~isa(placed,'double') || ~isreal(placed) || ~isequal(size(placed),[n 6]) || ...
        ~all(isfinite(placed),'all') || any(placed(:,4:6) <= 0,'all') || ...
        ~isa(weightsKg,'double') || ~isreal(weightsKg) || ~isequal(size(weightsKg),[n 1]) || ...
        any(~isfinite(weightsKg) | weightsKg <= 0)
    error('rap:PlacementInput','Expected finite placed rows and a positive weight column.');
end
if n == 0
    ok = true;
    residual = 0;
    return
end
c = rap.config();
tol = c.toleranceMm;
lo = placed(:,1:3);
hi = lo+placed(:,4:6);
center = (lo(:,1:2)+hi(:,1:2))/2;
% Each column represents a fraction of the total weight. Internal contact
% columns carry equal and opposite vertical forces on the two incident boxes.
upper = find(abs(lo(:,3)) <= tol);
lower = zeros(size(upper));
[u,v] = find(abs(lo(:,3)-hi(:,3).') <= tol & lo(:,3) > lo(:,3).');
contact = all(min(hi(u,1:2),hi(v,1:2))-max(lo(u,1:2),lo(v,1:2)) > tol,2);
upper = [upper;u(contact)];
lower = [lower;v(contact)];
A = zeros(3*n,4*numel(upper));
for k = 1:numel(upper)
    i = upper(k);
    j = lower(k);
    a = lo(i,1:2);
    b = hi(i,1:2);
    if j > 0
        a = max(a,lo(j,1:2));
        b = min(b,hi(j,1:2));
    end
    corners = [a;b;a(1) b(2);b(1) a(2)];
    cols = 4*k-3:4*k;
    A(3*i-2:3*i,cols) = wrench(corners,center(i,:));
    if j > 0
        A(3*j-2:3*j,cols) = -wrench(corners,center(j,:));
    end
end
rhs = zeros(3*n,1);
rhs(1:3:end) = weightsKg/sum(weightsKg);
if isempty(A)
    residual = norm(rhs);
else
    options = optimset('TolX',1e-13,'Display','off');
    [forces,~,~,exitflag] = lsqnonneg(A,rhs,options);
    if exitflag <= 0
        error('rap:ForceBalance','The nonnegative contact solver did not converge.');
    end
    residual = norm(A*forces-rhs);
end
ok = residual <= 1e-7;
end

function block = wrench(points,center)
r = (points-center)/1000;
block = [ones(1,4);r(:,2).';-r(:,1).'];
end
