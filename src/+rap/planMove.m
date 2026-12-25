function plan = planMove(station,qDeg,move,boxes)
%PLANMOVE Try the prescribed routes between two supplied box poses.
if nargin ~= 4 || ~isequal(station,rap.recallStation()) || ~isa(qDeg,'double') || ...
        ~isreal(qDeg) || ~isequal(size(qDeg),[1 6]) || ~all(isfinite(qDeg)) || ...
        qDeg(5) ~= 90 || abs(sum(qDeg(2:4))+270) > 1e-9 || ...
        ~isstruct(move) || ~isscalar(move) || ~all(isfield(move,{'fromMm','toMm','weightKg'})) || ...
        ~validBoxes(boxes) || ~validBoxes(move.fromMm) || ~isrow(move.fromMm) || ...
        ~validBoxes(move.toMm) || ~isrow(move.toMm)
    error('rap:MoveInput','Expected a station, fixed posture, one move and the other boxes.');
end
src = move.fromMm;
dst = move.toMm;
swap = ~isequal(src(4:5),dst(4:5));
if src(6) ~= dst(6) || (swap && ~isequal(src(4:5),dst([5 4])))
    error('rap:MoveInput','Box dimensions must agree up to a horizontal quarter turn.');
end
empty = zeros(0,3);
blank = struct('name',"",'kind',"",'qDeg',zeros(0,6),'loaded',false);
plan = struct('accepted',false,'reason',"reach",'legs',repmat(blank,1,0), ...
    'endDeg',zeros(0,6),'linkMm',NaN,'heldMm',NaN,'route',NaN,'flangeZMm',NaN,'yawDeg',NaN);
if rap.loadMargin(station,move.weightKg,src(6)) < -1e-6
    plan.reason = "heavy";
    return
end
obstacles = [station.fixedMm;boxes];
if covered(src,obstacles) || covered(dst,obstacles)
    plan.reason = "covered";
    return
end
pickup = tip(src,station.toolMm(3));
drop = tip(dst,station.toolMm(3));
[yaw1,grasp] = choose(station,pickup,-720:90:720,qDeg(6));
if isempty(grasp)
    return
end
sizeHeld = src(4:6);
if mod(yaw1,180) ~= 0
    sizeHeld = sizeHeld([2 1 3]);
end
before = [obstacles;src];
after = [obstacles;dst];
why = ["reach" "pick" "approach" "place" "carry"];
rank = 1;
for z1 = heights(src,boxes,station)
    above = rap.armPosture(station,[pickup(1:2) z1],yaw1);
    if isempty(above)
        continue
    end
    descend = rap.lineLeg(station,pickup(1:2),z1,pickup(3),yaw1,empty,before);
    lift = rap.lineLeg(station,pickup(1:2),pickup(3),z1,yaw1,sizeHeld,obstacles);
    if ~descend.accepted || ~lift.accepted
        rank = max(rank,2);
        continue
    end
    approach = rap.routeLeg(station,qDeg,above,empty,before);
    if isempty(approach)
        rank = max(rank,3);
        continue
    end
    options = yaw1+90*swap+180*(-4:4);
    [yaw2,release] = choose(station,drop,options,above(6));
    if isempty(release)
        continue
    end
    for z2 = heights(dst,boxes,station)
        finish = rap.armPosture(station,[drop(1:2) z2],yaw2);
        if isempty(finish)
            continue
        end
        lower = rap.lineLeg(station,drop(1:2),z2,drop(3),yaw2,sizeHeld,obstacles);
        retreat = rap.lineLeg(station,drop(1:2),drop(3),z2,yaw2,empty,after);
        if ~lower.accepted || ~retreat.accepted
            rank = max(rank,4);
            continue
        end
        carry = rap.routeLeg(station,above,finish,sizeHeld,obstacles);
        if isempty(carry)
            rank = 5;
            continue
        end
        plan.accepted = true;
        plan.reason = "";
        plan.legs = [leg("approach","joint",approach.qDeg,false) ...
            leg("descend","line",[above;grasp],false) leg("lift","line",[grasp;above],true) ...
            leg("carry","joint",carry.qDeg,true) leg("lower","line",[finish;release],true) ...
            leg("retreat","line",[release;finish],false)];
        plan.endDeg = finish;
        plan.linkMm = min([approach.linkMm descend.linkMm lift.linkMm ...
            carry.linkMm lower.linkMm retreat.linkMm]);
        plan.heldMm = min(approach.heldMm,carry.heldMm);
        plan.route = [approach.index carry.index];
        plan.flangeZMm = [z1 z2];
        plan.yawDeg = [yaw1 yaw2];
        return
    end
end
plan.reason = why(rank);
end

function ok = validBoxes(rows)
ok = isa(rows,'double') && isreal(rows) && ismatrix(rows) && size(rows,2) == 6 && ...
    all(isfinite(rows),'all') && all(rows(:,4:6) > 0,'all');
end

function yes = covered(b,obstacles)
extent = min(b(1:2)+b(4:5),obstacles(:,1:2)+obstacles(:,4:5))-max(b(1:2),obstacles(:,1:2));
yes = any(all(extent > 1e-6,2) & obstacles(:,3)+obstacles(:,6)-b(3) > 1e-6);
end

function p = tip(b,h)
p = [b(1:2)+b(4:5)/2 b(3)+b(6)+h];
end

function levels = heights(b,boxes,s)
gap = max(b(1:2)-boxes(:,1:2)-boxes(:,4:5),boxes(:,1:2)-b(1:2)-b(4:5));
tops = boxes(:,3)+boxes(:,6);
near = max([b(3);tops(all(gap < 25,2))]);
far = max([b(3);tops(all(gap < 800,2))]);
levels = near;
if far ~= near
    levels(2) = far;
end
levels = levels+s.liftMm+b(6)+s.toolMm(3);
end

function [yaw,q] = choose(s,target,options,current)
scores = inf(size(options));
angles = cell(size(options));
for k = 1:numel(options)
    angles{k} = rap.armPosture(s,target,options(k));
    if ~isempty(angles{k})
        scores(k) = abs(angles{k}(6)-current);
    end
end
q = zeros(0,6);
yaw = NaN;
best = find(isfinite(scores) & scores <= min(scores)+1e-6,1);
if ~isempty(best)
    q = angles{best};
    yaw = options(best);
end
end

function data = leg(name,kind,path,loaded)
data = struct('name',name,'kind',kind,'qDeg',path,'loaded',loaded);
end
