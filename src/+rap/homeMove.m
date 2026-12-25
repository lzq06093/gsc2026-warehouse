function plan = homeMove(station,qDeg,boxes)
%HOMEMOVE Try the five empty-tool connections, then a vertical escape.
if nargin ~= 3 || ~isequal(station,rap.recallStation()) || ~isa(qDeg,'double') || ...
        ~isreal(qDeg) || ~isequal(size(qDeg),[1 6]) || ~all(isfinite(qDeg)) || ...
        qDeg(5) ~= 90 || abs(sum(qDeg(2:4))+270) > 1e-9 || ...
        ~isa(boxes,'double') || ~isreal(boxes) || ~ismatrix(boxes) || size(boxes,2) ~= 6 || ...
        ~all(isfinite(boxes),'all') || any(boxes(:,4:6) <= 0,'all')
    error('rap:MoveInput','Expected a station, fixed posture and box array.');
end
leg = struct('name',"home",'kind',"joint",'qDeg',zeros(0,6),'loaded',false);
plan = struct('accepted',false,'reason',"home",'legs',repmat(leg,1,0), ...
    'endDeg',zeros(0,6),'linkMm',NaN,'heldMm',NaN,'route',NaN,'riseToMm',NaN);
obs = [station.fixedMm;boxes];
empty = zeros(0,3);
route = rap.routeLeg(station,qDeg,station.homeDeg,empty,obs);
link = Inf;
if isempty(route)
    frame = rap.armForward(station.arm,qDeg);
    p = frame(1:3,4,7).'+station.baseMm;
    z = max([0;boxes(:,3)+boxes(:,6)])+station.liftMm+station.toolMm(3);
    if z <= p(3)
        return
    end
    yaw = qDeg(1)-90-qDeg(6);
    rise = rap.lineLeg(station,p(1:2),p(3),z,yaw,empty,obs);
    if ~rise.accepted
        return
    end
    above = rap.armPosture(station,[p(1:2) z],yaw);
    route = rap.routeLeg(station,above,station.homeDeg,empty,obs);
    if isempty(route)
        return
    end
    plan.riseToMm = z;
    plan.legs(1) = struct('name',"rise",'kind',"line",'qDeg',[qDeg;above],'loaded',false);
    link = rise.linkMm;
end
leg.qDeg = route.qDeg;
plan.legs(end+1) = leg;
plan.accepted = true;
plan.reason = "";
plan.endDeg = station.homeDeg;
plan.linkMm = min(link,route.linkMm);
plan.heldMm = route.heldMm;
plan.route = route.index;
end
