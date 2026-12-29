function clip = rackClip()
%RACKCLIP Replay two complete, reversible synthetic transfers at island one.
%   Inputs - No arguments.
%   Outputs - Two synthetic transfers with paths, durations and scene geometry.
%   Units - degrees for joint angles, seconds for time and mm for geometry.
%   Errors - Local identifiers include film:Continuity.
s = rap.rackStation();
clip = struct('station',s,'sizeMm',[560 400 240],'weightKg',6,'id',["IN-034" "OUT-052"], ...
    'columns',[6 2],'levels',[1 5],'lanes',[1 3],'seconds',0);
dim = clip.sizeMm;
grip = rap.rackLoad(struct('lengthMm',dim(1),'widthMm',dim(2),'heightMm',dim(3),'weightKg',clip.weightKg));
assert(~grip.islandEightOnly);
plan = struct('start',{},'finish',{},'box',{},'loaded',{},'action',{},'nodes',{},'v',{},'a',{});
prior = 1;
for i = 1:numel(clip.id)
    key = [clip.columns(i) clip.levels(i)];
    empty = rap.rackPath("slot",key,dim(3),false);
    loaded = rap.rackPath("slot",key,dim(3),true);
    belt = [clip.lanes(i) empty.pose];
    reach = rap.rackPath("lane",belt,dim(3),false);
    carry = rap.rackPath("lane",belt,dim(3),true);
    switchPose = rap.rackPath("change",[prior empty.pose],0,false);
    prior = empty.pose;
    clip.pickup(i,:) = [1200+dim(1)/2 s.lane(belt(1)) 700+dim(3)/2 0];
    psi = s.heading(key(1));
    u = [cosd(psi) sind(psi)];
    shelf = [(1240+dim(1)/2)*u+s.offset(key(1))*[-u(2) u(1)] s.level(key(2))+dim(3)/2 psi];
    clip.delivery(i,:) = shelf;
    if i==1
        first = reach;
        back = carry;
        forward = loaded;
        last = empty;
        source = "INFEED";
        target = "SLOT 06 / 1";
    else
        clip.delivery(i,:) = clip.pickup(i,:);
        clip.pickup(i,:) = shelf;
        first = empty;
        back = loaded;
        forward = carry;
        last = reach;
        source = "SLOT 02 / 5";
        target = "OUTFEED";
    end
    travel(switchPose,false,"CHANGE POSTURE");
    travel(first,false,"APPROACH  "+source);
    pauseAt(0.25,"GRIP");
    clip.gripped(i) = clip.seconds;
    travel(back,true,"LIFT FROM  "+source);
    travel(forward,false,"CARRY TO  "+target);
    clip.placed(i) = clip.seconds;
    pauseAt(s.gripS-0.25,"RELEASE");
    travel(last,true,"RETURN TO REST");
    clip.ends(i) = clip.seconds;
end
clip.plan = plan;

    function travel(route,reverse,action)
        order = 1:numel(route.legs);
        if reverse
            order = fliplr(order);
        end
        for k = order
            leg = route.legs(k);
            q = leg.qDeg;
            if reverse
                q = flipud(q);
            end
            D = 1;
            if leg.straight
                F = rap.armForward(s.arm,q(1,:));
                G = rap.armForward(s.arm,q(end,:));
                D = norm(F(1:3,4,7)-G(1:3,4,7));
            end
            if ~isempty(plan)
                assert(max(abs(plan(end).nodes(end,:)-q(1,:)))<1e-6,'film:Continuity','Discontinuous pose.');
            end
            append(q,leg.loaded,action,leg.seconds,leg.v/D,leg.a/D);
        end
    end

    function pauseAt(duration,action)
        append(plan(end).nodes(end,:),false,action,duration,0,0);
    end

    function append(q,hasBox,action,duration,v,a)
        plan(end+1) = struct('start',clip.seconds,'finish',clip.seconds+duration, ...
            'box',i,'loaded',hasBox,'action',action,'nodes',q,'v',v,'a',a);
        clip.seconds = clip.seconds+duration;
    end
end
