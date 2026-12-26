classdef rackTest < matlab.unittest.TestCase
    % Synthetic local station, independent of the warehouse order files.
    properties
        D
        S
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.D = jsondecode(fileread(fullfile(here,'fixtures','rack_expected.json'),Encoding="UTF-8"));
            tc.S = rap.rackStation();
        end
    end
    methods (Test)
        function anchorsAndSolutions(tc)
            tc.verifyEqual(anchors(tc.S,tc.D),[4 36 8]);
        end

        function timingControls(tc)
            tc.verifyEqual(timing(tc.S,tc.D),[110 32 16 20 4]);
        end

        function collisionControls(tc)
            tc.verifyEqual(geometry(tc.D),[5 57]);
        end

        function loadControls(tc)
            tc.verifyEqual(grips(tc.D.loads),15);
        end

        function forwardCheck(tc)
            tc.verifyLessThan(roundTrip(tc.S),1e-6);
        end

        function motionBounds(tc)
            tc.verifyEqual(displacement(),[100 5000]);
        end

        function allEndpoints(tc)
            r = rap.auditRack([100 430]);
            m = rap.warehouseMap("islands");
            tc.verifyTrue(r.accepted);
            tc.verifyEmpty(r.failed);
            tc.verifyEqual([r.paths r.changes],[284 3]);
            tc.verifyGreaterThanOrEqual(min([r.slotMm;r.laneMm;r.changeMm]),tc.S.margin);
            tc.verifyGreaterThanOrEqual([r.slotBoxMm r.laneBoxMm],[r.slotMm(4) r.laneMm(4)]);
            tc.verifyGreaterThan(r.maxMoveS,41);
            tc.verifyLessThanOrEqual(max(r.maxMoveS,r.maxPassS),m.time.rackS);
            tc.verifyLessThanOrEqual(r.maxAccel,1.8);
            tc.verifyEqual(r.slowMove,[6 1 4 100 2]);
        end

        function damage(tc)
            tc.verifyEqual(rejectChanges(),4);
        end

        function mirror(tc)
            tc.verifyEqual(coordinates(tc.S),[110 8]);
        end

        function badInput(tc)
            id = 'rap:RackInput';
            tc.verifyError(@() rap.rackInverse([0 NaN],600,0,"low",1),id);
            tc.verifyError(@() rap.rackInverse([0 300],600,0,"lower",1),id);
            tc.verifyError(@() rap.rackInverse([0 300],600,0,"high",0),id);
            tc.verifyEmpty(rap.rackInverse([201 0],1000,0,"high",1));
            tc.verifyError(@() rap.rackScene(0,1,0),id);
            tc.verifyError(@() rap.rackScene(5,1,3),id);
            tc.verifyError(@() rap.rackScene(0,0,5),id);
            tc.verifyError(@() rap.rackLoad(struct('weightKg',1)),id);
            tc.verifyError(@() rap.rackLoad(box([1 2 3],0)),id);
            tc.verifyError(@() rap.rackPath("change",[1 2],300,true),id);
            tc.verifyError(@() rap.rackPath("lane",[5 2],100,true),id);
            tc.verifyError(@() rap.rackPath("slot",[6 0],430,false),id);
            tc.verifyError(@() rap.rackPath("slot",[6 1],431,false),id);
            tc.verifyError(@() rap.rackGap(zeros(1,6),99,tc.S.fixed),id);
            tc.verifyError(@() rap.rackGap(zeros(1,6),0,zeros(1,6)),id);
            tc.verifyError(@() rap.rackLeg(zeros(2,5),0,tc.S.fixed),id);
            tc.verifyError(@() rap.rackLeg(zeros(2,6),0,tc.S.fixed,8),id);
            tc.verifyError(@() rap.auditRack([100 NaN]),id);
            tc.verifyError(@() rap.auditRack([]),id);
            tc.verifyError(@() rap.auditRack([100 99]),id);
        end
    end
end

function check(actual,expected)
assert(isequal(size(actual),size(expected)) && all(abs(actual-expected)<1e-5,'all'), ...
    'test:Rack','Expected %s, got %s',mat2str(expected),mat2str(actual));
end

function i = pose(s,p)
i = find(s.mode==string(p{1}) & s.side==p{2});
assert(isscalar(i));
end

function counts = anchors(s,d)
n = 0;
for x = d.rest.'
    p = rap.rackPath("lane",[1 pose(s,{x.mode,x.side})],300,false);
    check(p.startDeg,x.qDeg.');
    check(p.legs(1).qDeg(2,:),x.liftDeg.');
end
for x = d.inverse.'
    q = rap.rackInverse(x.wristMm.',x.flangeZMm,x.headingDeg,string(x.mode),x.side);
    if isempty(x.qDeg)
        assert(isequal(size(q),[0 6]));
        n = n+1;
    else
        check(q,x.qDeg.');
    end
end
counts = [numel(d.rest) numel(d.inverse) n];
end

function counts = timing(s,d)
for x = d.slots.'
    p = rap.rackPath("slot",[x.column x.level],x.heightMm,x.loaded);
    check(p.wayDeg,x.wayDeg);
    check(p.seconds,x.seconds);
end
for x = d.lanes.'
    p = rap.rackPath("lane",[x.lane pose(s,{x.mode,x.side})],x.heightMm,x.loaded);
    check(p.wayDeg,x.wayDeg);
    check([p.restToLiftS p.toLiftS],[x.restToLiftS x.toLiftS]);
end
for x = d.changes.'
    p = rap.rackPath("change",[pose(s,x.fromPose) pose(s,x.toPose)],0,false);
    check(p.seconds,x.seconds);
end
for x = d.moves.'
    total = s.gripS;
    for loaded = [false true]
        a = rap.rackPath("slot",[x.column x.level],x.heightMm,loaded);
        b = rap.rackPath("lane",[x.lane a.pose],x.heightMm,loaded);
        total = total+a.seconds+b.seconds;
    end
    change = rap.rackPath("change",[pose(s,x.fromPose) a.pose],0,false);
    check(total+change.seconds,x.seconds);
end
for x = d.passes.'
    total = s.gripS;
    for k = [x.fromLane x.toLane]
        id = pose(s,{x.mode,x.side});
        a = rap.rackPath("lane",[k id],x.heightMm,false);
        b = rap.rackPath("lane",[k id],x.heightMm,true);
        total = total+a.seconds+b.toLiftS;
    end
    check(total,x.seconds);
end
counts = [numel(d.slots) numel(d.lanes) numel(d.changes) numel(d.moves) numel(d.passes)];
end

function counts = geometry(d)
for x = d.scenes.'
    check(rap.rackScene(x.column,x.level,x.lane),x.boxes);
end
for x = d.gaps.'
    [world,support] = rap.rackScene(x.column,x.level,x.lane);
    q = x.qDeg.';
    tilted = abs(sind(sum(q(2:4))))>1e-7;
    check(rap.rackGap(q,x.heightMm,world,support*x.supportSkipped,tilted),x.gapMm.');
end
counts = [numel(d.scenes) numel(d.gaps)];
end

function b = box(d,w)
b = struct('lengthMm',d(1),'widthMm',d(2),'heightMm',d(3),'weightKg',w);
end

function n = grips(loads)
m = rap.warehouseMap("islands");
for x = loads.'
    data = struct('orderId',"T",'destination',"Test",'boxCount',1,'firstBox',1,'articles',"Test", ...
        'articleIndex',1,'dimensionsMm',x.sizeMm.','weightKg',x.weightKg);
    b = rap.makeOrder(data,"T",1,0.03);
    r = rap.rackLoad(b.boxes);
    check(r.marginNNmKg,x.marginNNmKg.');
    assert(r.islandEightOnly==x.island8Only);
    state = rap.openIslands(struct('map',m,'slotCount',8,'ids',"T-001",'boxes',b.boxes));
    assert(state.heavy==x.island8Only && state.lightLimit==1-x.island8Only);
end
n = numel(loads);
end

function worst = roundTrip(s)
worst = 0;
for p = 1:4
    for k = 1:200
        theta = 137*k;
        r = 450+mod(31*k,650);
        xy = r*[cosd(theta) sind(theta)];
        z = 850+mod(71*k,1150);
        yaw = mod(43*k,360)-180;
        q = rap.rackInverse(xy,z,yaw,s.mode(p),s.side(p));
        assert(isequal(size(q),[1 6]));
        f = rap.armForward(s.arm,q);
        axis = [cosd(yaw) sind(yaw) 0];
        assert(norm(f(1:3,3,7).'-axis)<1e-10);
        worst = max(worst,norm(f(1:3,4,7).'+s.base-([xy z]+154.3*axis)));
    end
end
end

function counts = displacement()
world = zeros(0,6);
n = 0;
for k = 1:100
    change = k<=3;
    if change
        pairs = [1 3;3 4;4 2];
        p = rap.rackPath("change",pairs(k,:),0,false);
        q = p.legs(1).qDeg;
    elseif mod(k,2)==0
        p = rap.rackPath("slot",[1+mod(k,11) 1+mod(k,5)],430,true);
        q = p.legs(2).qDeg;
    else
        p = rap.rackPath("lane",[1+mod(floor(k/8),4) 1+mod(floor(k/2),4)],100+mod(13*k,331),true);
        q = p.legs(2).qDeg;
        if mod(k,3)==0
            q = p.legs(3).qDeg(1:2,:);
        end
    end
    r = rap.rackLeg(q,p.heightMm,world,0,change);
    [~,first] = rap.rackGap(q(1,:),p.heightMm,world,0,change);
    last = first;
    for j = 1:50
        row = q(1,:)+(q(2,:)-q(1,:))*j/51;
        [~,points] = rap.rackGap(row,p.heightMm,world,0,change);
        assert(all(vecnorm(points-first,2,2)<=r.boundMm*j/51+1e-8));
        assert(all(vecnorm(points-last,2,2)<=r.boundMm/51+1e-8));
        last = points;
        n = n+1;
    end
end
counts = [k n];
end

function count = rejectChanges()
p = rap.rackPath("slot",[1 1],430,true);
w = rap.rackScene(1,1,0);
% Move both jambs in by 35 mm while keeping the same outer edges.
left = find(w(:,2)==-1950 & w(:,5)==700 & w(:,1)+w(:,4)==-1180 & w(:,6)==2630);
right = find(w(:,2)==-1950 & w(:,5)==700 & w(:,1)==-620 & w(:,6)==2630);
assert(isscalar(left) && isscalar(right));
w([left right],4) = w([left right],4)+35;
w(right,1) = w(right,1)-35;
a = rap.rackLeg(p.legs(end-1).qDeg,430,w);
p = rap.rackPath("lane",[1 1],430,true);
w = rap.rackScene(0,0,0);
rows = w(:,1)==1200 & w(:,3)==700;
assert(nnz(rows)==4);
w(rows,6) = w(rows,6)+300;
b = rap.rackLeg(p.legs(2).qDeg,430,w);
p = rap.rackPath("slot",[6 3],430,true);
w = rap.rackScene(6,3,0);
c = rap.rackLeg(p.wayDeg([1 3],:),430,w);
d = rap.rackLeg([p.startDeg;p.wayDeg(1:3,:)],430,w,0,false,60);
checks = [a b c d];
for k = 1:4
    fprintf('V33_RACK_DAMAGE %d limits=%d gaps=%s\n',k,checks(k).limitsOK,mat2str(checks(k).minMm,10));
    if k<=3
        assert(checks(k).minMm(4)<8);
    else
        assert(checks(k).minMm(2)<60 && checks(k).minMm(2)>=40);
    end
    assert(~checks(k).accepted && checks(k).limitsOK,'test:Rack','Mutation %d passed.',k);
end
count = numel(checks);
end

function counts = coordinates(s)
map = rap.warehouseMap("islands");
counts = [0 0];
for k = 1:2
    f = map.facing(k);
    for c = 1:11
        psi = s.heading(c);
        r = [cosd(psi) sind(psi)];
        xy = 1600*r+s.offset(c)*[-r(2) r(1)];
        local = c;
        if f<0
            mirror = [8:11 7 6 5 1:4];
            local = mirror(c);
        end
        for level = 1:5
            key = string(sprintf('K%d-%02d-%d',k,local,level));
            check(map.positions(map.names==key,:),[map.rackBaseMm(k,1:2)+f*xy s.level(level)]);
            counts(1) = counts(1)+1;
        end
    end
    for j = 1:4
        name = map.rackOut(k);
        if (j<=2)==(f>0)
            name = map.rackIn(k);
        end
        assert(sign(f*s.lane(j))==sign(map.positions(map.names==name,2)-map.rackBaseMm(k,2)));
        counts(2) = counts(2)+1;
    end
end
end
