function f = orbitFrame(plan,index)
%ORBITFRAME Sample the physical drawing while leaving the ledger at a full tick.
% Inputs - A prepared orbitPlan and a zero-based frame index.
% Outputs - Clock, vehicle and carton centres, arm joints, ledger and active work.
% Units - Millimetres, degrees, seconds and counts.
% Errors - film:OrbitPlan on unmatched identities, reach or duplicate motion.
clock = rap.orbitClock(index);
n = 1+clock.tick-plan.first;
s = plan.scene(n);
f.clock = clock;
f.fleet = rap.orbitFleet(plan.map,s,plan.scene(n+1),clock.fraction);
f.boxes = plan.boxes(:,:,n);
[hasLoad,carried] = ismember(string(s.robots(:,3)),plan.ids);
f.boxes(carried(hasLoad),1:2) = f.fleet(hasLoad,1:2);
[~,pending] = ismember(s.pending,plan.ids);
f.pending = pending;
f.counts = s.counts;
nr = size(plan.home,1);
nd = size(plan.port,1);
nu = size(plan.dispatch,1);
rest = [0 -870 270];
home = downward(plan.robot,rest);
f.q = [plan.homeAt(:,:,n);repmat(home,nd+nu,1)];
f.active = zeros(nr+nd+nu,2);
f.riding = carried.';
a = plan.visits;
active = a([a.start]<=clock.timeS & clock.timeS<[a.finish]);
assert(numel(unique([active.index]))==numel(active),'film:OrbitPlan','Overlapping transfer actors.');
for task = active
    i = task.index;
    j = task.arm;
    u = (5*(clock.tick-task.start)+mod(index,5))/(5*(task.finish-task.start));
    if task.type=="Pick" || task.type=="Drop"
        cart = [f.fleet(j,1:2) 515 0];
        x = smooth(u);
        if task.type=="Pick"
            pos = (1-x)*task.source+x*cart;
        else
            pos = (1-x)*cart+x*task.dest;
        end
        pos(3) = pos(3)+220*sind(180*x);
    elseif ~isempty(task.clip)
        t = task.clip.seconds*u;
        state = rap.rackFrame(task.clip,t);
        f.q(j,:) = state.qDeg;
        f.active(j,:) = [i state.loaded];
        pos = task.source;
        if state.loaded
            sign = plan.map.facing(j);
            p = state.boxes(1,:);
            pos = [plan.map.rackBaseMm(j,1:2)+sign*p(1:2) p(3) p(4)+90*(1-sign)];
        elseif t>=task.clip.placed
            pos = task.dest;
        end
    else
        if task.type=="Unload"
            base = plan.port(j,:);
            key = nr+j;
        else
            base = plan.dispatch(j,:);
            key = nr+nd+j;
        end
        [pos,q,loaded] = vertical(task,base,plan,u,rest);
        f.q(key,:) = q;
        f.active(key,:) = [i loaded];
    end
    f.boxes(i,:) = pos;
end
assert(isequal(isfinite(f.boxes(:,1)),ismember(plan.ids,s.boxes(:,1)).') && ...
    sum(f.counts)==numel(plan.ids) && nnz(f.active(1:nr,1))==nnz(s.racks(:,1)~="idle"), ...
    'film:OrbitPlan','Ledger and visible identities diverged.');
end

function [box,q,loaded] = vertical(task,base,plan,u,home)
source = task.source;
dest = task.dest;
if task.type~="Unload"
    % Selected display spur. No queue is released by this interpolation.
    source(2) = source(2)+(base(2)-950-source(2))*smooth(u/0.09);
    source(1) = source(1)+(base(1)-source(1))*smooth((u-0.09)/0.16);
end
d = plan.size(3)/2+plan.robot.toolMm(3);
a = source(1:3)-base+[0 0 d];
b = dest(1:3)-base+[0 0 d];
loaded = u>=0.35 && u<0.8;
box = source;
if u<0.35
    if task.type=="Unload"
        v = u/0.35;
    else
        v = (u-0.16)/0.19;
        a(1:2) = [0 -950];
    end
    p = sweep(home,a,smooth(v));
elseif u<0.8
    p = sweep(a,b,smooth((u-0.35)/0.45));
    box(1:3) = p+base-[0 0 d];
else
    p = sweep(b,home,smooth((u-0.8)/0.2));
    box = dest;
end
q = downward(plan.robot,p);
end

function p = sweep(a,b,v)
% Keep a radial gap around the mounting column and lift before traversing.
z = 300;
h = a(3)+(z-a(3))*smooth(v/0.2)+(b(3)-z)*smooth((v-0.8)/0.2);
u = smooth((v-0.2)/0.6);
r = (1-u)*norm(a(1:2))+u*norm(b(1:2));
% Draw the load inward during the swing to keep it above the slab.
r = r-4*u*(1-u)*max(0,r-1000);
alpha = atan2d(a(2),a(1));
beta = atan2d(b(2),b(1));
delta = mod(beta-alpha+180,360)-180;
psi = alpha+u*delta;
p = [r*cosd(psi) r*sind(psi) h];
end

function q = downward(s,p)
q = rap.armPosture(s,p,0);
assert(~isempty(q),'film:OrbitPlan','No vertical pose at %.2f %.2f %.2f.',p);
end

function u = smooth(t)
t = max(0,min(1,t));
u = t^2*(3-2*t);
end
