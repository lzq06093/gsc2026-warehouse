function result = rackLeg(q,heightMm,obstacles,support,change,linkMm)
%RACKLEG Sweep one or more consecutive unwrapped joint chords.
%   Inputs - Joint path, item height, obstacles, support, transition and link limits.
%   Outputs - Chord sweep results and limiting gap.
%   Units - mm and degrees.
%   Errors - Local identifiers include rap:RackInput.
if nargin<4
    support = 0;
end
if nargin<5
    change = false;
end
if nargin<6
    linkMm = 40;
end
if nargin<3 || ~isa(q,'double') || ~isreal(q) || ~ismatrix(q) || ...
        size(q,2)~=6 || size(q,1)<2 || any(~isfinite(q),'all') || ...
        ~isa(linkMm,'double') || ~isreal(linkMm) || ~isscalar(linkMm) || ~isfinite(linkMm) || linkMm<40
    error('rap:RackInput','Expected a joint polyline and a valid clearance.');
end
s = rap.rackStation();
margin = [linkMm linkMm linkMm s.margin(4)];
[gap,~,held,boxMm] = rap.rackGap(q(1,:),heightMm,obstacles,support,change);
if ~change && (any(abs(sum(q(:,2:4),2)-sum(q(1,2:4)))>1e-7) || abs(sind(sum(q(1,2:4))))>1e-7)
    error('rap:RackInput','Keep the wrist branch fixed on horizontal legs.');
end
dq = deg2rad(diff(q));
L = -s.arm.aMm(2:3);
W = hypot(sum(L),201);
A = abs(dq(:,1));
B = abs(dq(:,2));
C = abs(dq(:,2)+dq(:,3));
U = A*W+B*L(1)+C*L(2);
if change
    f = 154.3+200+hypot(150,100);
    M = U+(A+abs(sum(dq(:,2:4),2)))*(159.3+f)+abs(dq(:,5))*f;
    sat = M;
else
    f = norm([354.3 150 100]);
    if heightMm>0
        f = norm([1024.3 240 heightMm/2]);
    end
    M = U+(A+abs(dq(:,5)))*f;
    % A rotating separation axis also sweeps the world vertices.
    yaw = abs(dq(:,1)-sign(cosd(sum(q(1,2:4))))*dq(:,5));
    xy = max(abs(obstacles(:,1:2)),abs(obstacles(:,1:2)+obstacles(:,4:5)));
    sat = M+yaw*(W+max([0;hypot(xy(:,1),xy(:,2))]));
end
result = struct('accepted',false,'minMm',gap,'poses',1,'boundMm',M,'boxMm',boxMm, ...
    'limitsOK',all(q>=s.arm.limitsDeg(:,1).' & q<=s.arm.limitsDeg(:,2).','all'));
if ~result.limitsOK || any(gap<margin)
    return
end
for k = 1:numel(M)
    t = 0;
    from = q(k,:);
    delta = q(k+1,:)-from;
    while t<1
        slack = min((gap-margin)./[1 2 2 1]);
        next = 1;
        if M(k)>0
            next = min(1,t+max(s.step,slack)/M(k));
        end
        if next<=t
            return
        end
        target = q(k+1,:);
        if next<1
            target = q(k,:)+next*delta;
        end
        [g,~,h,boxMm] = rap.rackGap(target,heightMm,obstacles,support,change);
        result.poses = result.poses+1;
        result.minMm = min(result.minMm,g);
        result.boxMm = min(result.boxMm,boxMm);
        if any(g<margin)
            return
        end
        dt = next-t;
        travel = [M(k) 2*M(k) 2*M(k) sat(k)]*dt;
        % Endpoint neighbourhoods must cover even a minimum-size step.
        need = gap+g-2*margin<travel;
        if any(need)
            covered = false;
            if ~any(need(1:3)) && ~change
                curvature = L(1)*(A(k)+B(k))^2+L(2)*(A(k)+C(k))^2+201*A(k)^2+f*yaw(k)^2;
                covered = separated(held,h,obstacles,support,margin(4)+curvature*dt^2/8);
            end
            if ~covered
                [ok,extra,n,boxMm] = refine(from,target,gap,g,travel,margin,heightMm,obstacles,support,change,0);
                result.poses = result.poses+n;
                result.minMm = min(result.minMm,extra);
                result.boxMm = min(result.boxMm,boxMm);
                if ~ok
                    return
                end
            end
        end
        from = target;
        gap = g;
        held = h;
        t = next;
    end
end
result.accepted = true;
end

function ok = separated(a,b,world,skip,required)
% Enclose each swept solid by the endpoint hull expanded by a chord error.
lo = min(a(:,1:3)-a(:,4:6),b(:,1:3)-b(:,4:6));
hi = max(a(:,1:3)+a(:,4:6),b(:,1:3)+b(:,4:6));
ok = true;
for j = 1:size(lo,1)
    d = max(world(:,1:3)-hi(j,:),lo(j,:)-(world(:,1:3)+world(:,4:6)));
    pass = max(d,[],2)>=required;
    if j==3 && skip>0
        pass(skip) = true;
    end
    if ~all(pass)
        ok = false;
        return
    end
end
end

function [ok,gap,n,boxMm] = refine(a,b,ga,gb,travel,limit,height,boxes,skip,change,depth)
mid = (a+b)/2;
[gap,~,~,boxMm] = rap.rackGap(mid,height,boxes,skip,change);
n = 1;
ok = all(gap>=limit) && depth<30;
if ~ok
    return
end
gm = gap;
if any(ga+gm-2*limit<travel/2)
    [ok,left,count,childBox] = refine(a,mid,ga,gm,travel/2,limit,height,boxes,skip,change,depth+1);
    gap = min(gap,left);
    n = n+count;
    boxMm = min(boxMm,childBox);
end
if ok && any(gm+gb-2*limit<travel/2)
    [ok,right,count,childBox] = refine(mid,b,gm,gb,travel/2,limit,height,boxes,skip,change,depth+1);
    gap = min(gap,right);
    n = n+count;
    boxMm = min(boxMm,childBox);
end
end
