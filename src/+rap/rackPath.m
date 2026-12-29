function path = rackPath(kind,key,heightMm,loaded)
%RACKPATH Build a rest-to-target route, or a chain of empty posture changes.
%   Inputs - Transfer kind, target index, height and loaded flag.
%   Outputs - Ordered joint chords or empty posture transition.
%   Units - mm and degrees.
%   Errors - Local identifiers include rap:RackInput.
if nargin~=4 || ~isstring(kind) || ~isscalar(kind) || ismissing(kind) || ...
        ~isa(key,'double') || ~isreal(key) || ~isequal(size(key),[1 2]) || ...
        any(~isfinite(key) | key<1 | key~=fix(key)) || ~islogical(loaded) || ~isscalar(loaded) || ...
        ~isa(heightMm,'double') || ~isscalar(heightMm) || ~isreal(heightMm) || ~isfinite(heightMm)
    error('rap:RackInput','Invalid route arguments.');
end
s = rap.rackStation();
if kind=="change"
    if loaded || heightMm~=0 || any(key>4)
        error('rap:RackInput','Empty changes require two posture indices and zero height.');
    end
    p = key(1);
elseif heightMm<s.height(1) || heightMm>s.height(2)
    error('rap:RackInput','Box height is outside the geometry envelope.');
elseif kind=="slot" && key(1)<=11 && key(2)<=5
    c = key(1);
    t = s.offset(c);
    p = 1+(t>0)+2*(key(2)>3);
elseif kind=="lane" && all(key<=4)
    p = key(2);
else
    error('rap:RackInput','Expected slot [column level], lane [lane pose] or change [from to].');
end
[rest,lift] = stops(s);
mode = s.mode(p);
side = s.side(p);
q = rest(p,:);
legs = struct('name',{},'qDeg',{},'loaded',{},'straight',{},'seconds',{},'v',{},'a',{});
way = zeros(0,6);
switch kind
    case "change"
        order = [1 3 4 2];
        a = find(order==p);
        b = find(order==key(2));
        if a~=b
            for i = a+sign(b-a):sign(b-a):b
                joint("change",rest(order(i),:));
            end
        end
    case "lane"
        y = s.lane(key(1));
        x = 980+20*loaded;
        z = 700+heightMm/2;
        joint("lift",lift(p,:));
        joint("above",solve([x-154.3 y],1400,0,mode,side,q));
        lineTo("lower",[x y 1400],[x y z],0);
        if ~loaded
            lineTo("touch",[x y z],[1000 y z],0);
        end
    case "slot"
        psi = s.heading(c);
        turn = psi;
        if psi==180
            turn = psi*side;
        end
        joint("turn",q+[turn 0 0 0 0 0]);
        z = s.level(key(2))+heightMm/2+20*loaded;
        reach = 350;
        if c==6
            reach = 584.3;
            joint("diagonal",solve([-230 450*side],z,210*side,mode,side,q));
        end
        forward = [cosd(psi) sind(psi)];
        offset = t*[-forward(2) forward(1)];
        draw = [reach*forward+offset z];
        touch = [1040*forward+offset z];
        joint("draw",solve(draw(1:2)-154.3*forward,z,psi,mode,side,q));
        lineTo("touch",draw,touch,psi);
        if loaded
            lineTo("seat",touch,touch-[0 0 20],psi);
        end
end
path = struct('kind',kind,'key',key,'pose',p,'startDeg',rest(p,:),'legs',legs, ...
    'wayDeg',way,'heightMm',heightMm*loaded,'seconds',sum([legs.seconds]));
if kind=="lane"
    path.wayDeg = way(2:end,:);
    path.restToLiftS = legs(1).seconds;
    path.toLiftS = sum([legs(2:end).seconds]);
end

    function joint(label,target)
        delta = abs(target-q);
        v = 1/max(delta./s.speed);
        accel = 1/max(delta./s.accel);
        record(label,[q;target],false,1,v,accel);
    end

    function lineTo(label,first,last,heading)
        D = norm(last-first);
        n = ceil(D/s.step-1e-9);
        qs = zeros(n+1,6);
        qs(1,:) = q;
        wrist = first-[154.3*cosd(heading) 154.3*sind(heading) 0];
        for j = 1:n
            xyz = wrist+(last-first)*(j/n);
            qs(j+1,:) = solve(xyz(1:2),xyz(3),heading,mode,side,qs(j,:));
        end
        limit = (D/n)/max(abs(diff(qs))./s.speed,[],'all');
        record(label,qs,true,D,min(s.linear(1+(label=="seat")),limit),s.linear(3));
    end

    function record(label,angles,straight,D,vMax,accel)
        vMax = vMax/(1+loaded);
        % Only joint acceleration is halved. Linear A remains 1200.
        accel = accel/(1+(loaded && ~straight));
        if D*accel>vMax^2
            seconds = D/vMax+vMax/accel;
        else
            seconds = 2*sqrt(D/accel);
        end
        legs(end+1) = struct('name',label,'qDeg',angles,'loaded',loaded, ...
            'straight',straight,'seconds',seconds,'v',vMax,'a',accel);
        q = angles(end,:);
        way(end+1,:) = q;
    end
end

function [rest,lift] = stops(s)
persistent home raised
if isempty(home)
    anchors = zeros(4,6);
    top = zeros(4,6);
    for p = [3 4 1 2]
        row = 1+(p>2);
        side = s.side(p);
        % Anchor high positive at zero, high negative at high positive,
        % then each low posture at its high counterpart.
        ref = anchors(3+(p==2),:);
        xy = s.rest(row,1:2).*[1 side];
        anchors(p,:) = solve(xy,s.rest(row,3),0,s.mode(p),side,ref);
        xy = s.lift(row,1:2).*[1 side];
        top(p,:) = solve(xy,s.lift(row,3),0,s.mode(p),side,anchors(p,:));
    end
    home = anchors;
    raised = top;
end
rest = home;
lift = raised;
end

function q = solve(xy,z,psi,mode,side,ref)
q = rap.rackInverse(xy,z,psi,mode,side);
if isempty(q)
    error('rap:RackInput','Unreachable route target.');
end
turns = floor((ref-q+180)/360);
turns(3) = 0;
q = q+360*turns;
end
