function report = auditRack(heights)
%AUDITRACK Exhaust the specified station heights, branches and transfer pairs.
%   Inputs - Distinct test heights from 100 to 430.
%   Outputs - Path counts, limiting gaps, slowest transfers and failure names.
%   Units - mm, seconds and acceleration.
%   Errors - Local identifiers include rap:RackInput.
if nargin~=1 || ~isa(heights,'double') || ~isreal(heights) || ~isvector(heights) || ...
        isempty(heights) || any(~isfinite(heights) | heights<100 | heights>430) || ...
        numel(heights)~=numel(unique(heights))
    error('rap:RackInput','Give distinct heights from 100 through 430 mm.');
end
s = rap.rackStation();
closed = rap.rackScene(0,0,0);
report = struct('heights',heights(:).','paths',0,'changes',0,'poses',0, ...
    'slotMm',inf(1,4),'laneMm',inf(1,4),'changeMm',inf(1,4), ...
    'laneBoxMm',Inf,'slotBoxMm',Inf,'maxAccel',0,'maxMoveS',0,'maxPassS',0,'maxChangeS',0, ...
    'slowMove',zeros(1,5),'slowPass',zeros(1,4),'failed',strings(0,1));
cost = zeros(4);
for a = 1:4
    for b = 1:4
        p = rap.rackPath("change",[a b],0,false);
        cost(a,b) = p.seconds;
        if a<b && isscalar(p.legs)
            report = check(report,p,closed,closed,0,s);
            report.changes = report.changes+1;
        end
    end
end
report.maxChangeS = max(cost,[],'all');
for height = report.heights
    lane = zeros(4);
    direct = zeros(4);
    for pose = 1:4
        for k = 1:4
            [world,support] = rap.rackScene(0,0,k);
            for loaded = [false true]
                p = rap.rackPath("lane",[k pose],height,loaded);
                report = check(report,p,world,closed,support,s);
                lane(k,pose) = lane(k,pose)+p.seconds;
                direct(k,pose) = direct(k,pose)+p.seconds-loaded*p.restToLiftS;
            end
        end
        for i = 1:2
            for j = 3:4
                seconds = direct(i,pose)+direct(j,pose)+s.gripS;
                if seconds>report.maxPassS
                    report.maxPassS = seconds;
                    report.slowPass = [i j height pose];
                end
            end
        end
    end
    for c = 1:11
        for level = 1:5
            [world,support] = rap.rackScene(c,level,0);
            seconds = s.gripS;
            for loaded = [false true]
                p = rap.rackPath("slot",[c level],height,loaded);
                report = check(report,p,world,closed,support,s);
                seconds = seconds+p.seconds;
            end
            for k = 1:4
                for prior = 1:4
                    total = seconds+lane(k,p.pose)+cost(prior,p.pose);
                    if total>report.maxMoveS
                        report.maxMoveS = total;
                        report.slowMove = [c level k height prior];
                    end
                end
            end
        end
    end
    fprintf('RACK h=%g routes=%d poses=%d failures=%d\n',height,report.paths,report.poses,numel(report.failed));
end
report.accepted = isempty(report.failed);
end

function r = check(r,p,world,closed,support,s)
changing = p.kind=="change";
r.paths = r.paths+~changing;
field = p.kind+"Mm";
for part = p.legs
    scene = world;
    skip = 0;
    if p.kind=="lane" && (part.name=="lift" || part.name=="above")
        scene = closed;
    elseif part.loaded && (part.name=="lower" || part.name=="seat")
        skip = support;
    end
    leg = rap.rackLeg(part.qDeg,p.heightMm,scene,skip,changing);
    peak = 0;
    if part.loaded && ~part.straight
        peak = acceleration(part);
    end
    r.maxAccel = max(r.maxAccel,peak);
    r.poses = r.poses+leg.poses;
    r.(field) = min(r.(field),leg.minMm);
    if part.loaded
        key = p.kind+"BoxMm";
        r.(key) = min(r.(key),leg.boxMm);
    end
    if ~leg.accepted || peak>s.maxAccel
        r.failed(end+1,1) = sprintf('%s %d/%d h=%g %s limits=%d gaps=%s accel=%.9f', ...
            p.kind,p.key(1),p.key(2),p.heightMm,part.name,leg.limitsOK,mat2str(leg.minMm,9),peak);
    end
end
end

function peak = acceleration(part)
% Parameter u is normalized distance. Include both sides of both switches.
a = part.a;
v2 = min(part.v^2,a);
cut = v2/(2*a);
u = [linspace(0,cut,101) linspace(cut,1-cut,101) linspace(1-cut,1,101)].';
du2 = max(0,min(v2,2*a*min(u,1-u)));
ddu = repelem([a;0;-a],101);
q = deg2rad(part.qDeg(1,:));
d = deg2rad(diff(part.qDeg));
e = -sign(cos(sum(q(2:4))));
% Horizontal position as five rotating phasors, including the wrist offset.
w = [d(1)+d(2) d(1)-d(2) d(1)+sum(d(2:3)) d(1)-sum(d(2:3)) d(1)];
phi = [q(1)+q(2) q(1)-q(2) q(1)+sum(q(2:3)) q(1)-sum(q(2:3)) q(1)];
terms = exp(1i*(phi+u*w)).*[-431 -431 -364.35 -364.35 -201i];
xy = sum(terms.*(1i*ddu*w-du2*(w.^2)),2);
rate = d(1)+e*d(5);
tool = exp(1i*(q(1)-pi/2+e*q(5)+u*rate)).*(1i*ddu*rate-du2*rate^2);
w = [d(2) sum(d(2:3))];
theta = [q(2) sum(q(2:3))]+u*w;
z = (sin(theta).*(du2*(w.^2))-cos(theta).*(ddu*w))*[862;728.7];
peak = max(hypot(abs(xy+tool*(354.3+[100 400 670]/2)),z),[],'all')/1000;
end
