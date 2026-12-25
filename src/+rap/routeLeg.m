function result = routeLeg(s,a,b,loadMm,solids)
%ROUTELEG First feasible direct or radial connection.
result = [];
options = [0 0;700 0;700 300;850 0;850 300];
for k = 1:size(options,1)
    path = [a;b];
    if k > 1
        start = rap.armForward(s.arm,a);
        stop = rap.armForward(s.arm,b);
        p = start(1:3,4,7).'+s.baseMm;
        r = stop(1:3,4,7).'+s.baseMm;
        height = max(p(3),r(3))+options(k,2);
        first = waypoint(s,a,p,height,options(k,1));
        last = waypoint(s,b,r,height,options(k,1));
        if isempty(first) || isempty(last)
            continue
        end
        path = [a;first;last;b];
    end
    link = Inf;
    held = Inf;
    for j = 2:size(path,1)
        sample = rap.jointLeg(s,path(j-1,:),path(j,:),loadMm,solids);
        if ~sample.accepted
            break
        end
        link = min(link,sample.linkMm);
        held = min(held,sample.heldMm);
    end
    if sample.accepted
        result = struct('index',k-1,'qDeg',path,'linkMm',link,'heldMm',held);
        return
    end
end
end

function q = waypoint(s,endpoint,p,z,radius)
offset = p(1:2)-s.baseMm(1:2);
xy = s.baseMm(1:2)+offset*min(1,radius/norm(offset));
q = rap.armPosture(s,[xy z],endpoint(1)-90-endpoint(6));
end
