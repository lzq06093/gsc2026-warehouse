function frame = rackFrame(clip,t)
%RACKFRAME Sample normalized trapezoidal progress over equal-length chords.
%   Inputs - Transfer clip and time within the clip.
%   Outputs - Interpolated joint state, load and transfer phase.
%   Units - degrees for joint angles, seconds for time and mm for geometry.
%   Errors - MATLAB validation or assertion failures can occur.
assert(isscalar(t) && isfinite(t) && t>=0 && t<=clip.seconds);
k = find(t<[clip.plan.finish],1);
if isempty(k)
    k = numel(clip.plan);
end
leg = clip.plan(k);
q = leg.nodes(1,:);
n = size(leg.nodes,1)-1;
if n>0
    half = (leg.finish-leg.start)/2;
    x = min(t-leg.start,leg.finish-t);
    ramp = min(leg.v/leg.a,half);
    u = leg.a*min(x,ramp)*(x-min(x,ramp)/2);
    if t-leg.start>half
        u = 1-u;
    end
    index = min(n,floor(n*u)+1);
    q = leg.nodes(index,:)+(n*u-index+1)*diff(leg.nodes(index:index+1,:));
end
F = rap.armForward(clip.station.arm,q);
frame = struct('timeS',t,'qDeg',q,'index',leg.box,'loaded',leg.loaded, ...
    'action',leg.action,'flange',F(1:3,4,end).'+clip.station.base, ...
    'basis',F(1:3,[3 1 2],end).','boxes',clip.pickup);
done = clip.placed<=t;
frame.boxes(done,:) = clip.delivery(done,:);
if leg.loaded
    normal = frame.basis(1,:);
    assert(abs(normal(3))<1e-7);
    center = frame.flange+(sum(clip.station.tool(:,1))+clip.sizeMm(1)/2)*normal;
    frame.boxes(leg.box,:) = [center atan2d(normal(2),normal(1))];
end
parts = clip.station.arm.capsules;
for j = 1:numel(parts)
    T = F(:,:,parts(j).frame+1);
    frame.radial(j,:) = T(1:3,2).';
    frame.links(:,:,j) = [parts(j).aMm;parts(j).bMm]*T(1:3,1:3).'+T(1:3,4).'+clip.station.base;
end
end
