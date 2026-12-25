classdef armTest < matlab.unittest.TestCase
    properties
        Arm
        Ref
        Geometry
    end
    methods (TestClassSetup)
        function prepare(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Arm = rap.armModel("UR20");
            tc.Ref = jsondecode(fileread(fullfile(here,'fixtures','arm_expected.json'),Encoding="UTF-8"));
            tc.Geometry = jsondecode(fileread(fullfile(here,'fixtures','arm_cell_expected.json'),Encoding="UTF-8"));
        end
    end

    methods (Test)
        function frameContract(tc)
            a = tc.Arm;
            tc.verifyEqual(fieldnames(a),{'name';'dMm';'aMm';'alphaDeg';'limitsDeg';'payloadKg';'capsules'});
            tc.verifySize(a.capsules,[1 8]);
            tc.verifyEqual(fieldnames(a.capsules),{'name';'frame';'aMm';'bMm';'radiusMm'});
            tc.verifyEqual([a.capsules.frame],[0 1 2 2 3 3 4 5]);
            tc.verifyEqual([a.capsules.name],["base" "shoulder" "upperArm" "elbow" ...
                "forearm" "wrist1" "wrist2" "wrist3"]);
            tc.verifySize(a.limitsDeg,[6 2]);
            T = rap.armForward(a,zeros(1,6));
            tc.verifySize(T,[4 4 7]);
            tc.verifyEqual(T(:,:,1),eye(4));
            tc.verifyEqual(T(1:3,3,7),[0;-1;0]);
            tc.verifyEqual(T(1:3,1:3,:),round(T(1:3,1:3,:)));
        end

        function referenceFlanges(tc)
            q = [zeros(1,6);0 -90 -90 -90 90 0;30 -60 80 70 90 -45;10 -80 -100 -90 90 20];
            small = [-1184.25 -290.7 60.85;691.4 -174.15 676.85; ...
                -539.564803 -512.608983 399.282152;606.359040 -69.919086 667.541710];
            big = [-1590.7 -355.3 77;888 -201 944; ...
                -727.813473 -652.298113 579.283820;762.001887 -69.739257 930.904283];
            tc.verifyTrue(checkFlanges(rap.armModel("UR10e"),q,small));
            tc.verifyTrue(checkFlanges(tc.Arm,q,big));
        end

        function knownBranches(tc)
            big = [0 0 500 0;201 0 500 0;1700 0 -200 0;1100 300 -200 35];
            small = [1100 300 -200 35;174.15 0 500 0;700 -300 -300 -120];
            tc.verifyEqual(branches(tc.Arm,big),[0 4 4 8]);
            tc.verifyEqual(branches(rap.armModel("UR10e"),small),[4 4 8]);
            tc.verifySize(rap.armInverse(tc.Arm,[0 0 500],0),[0 6]);
        end

        function tangentAndPrincipalAngles(tc)
            a = tc.Arm;
            x = a.dMm(4);
            tc.verifySize(rap.armInverse(a,[x/(1+2e-12) 0 500],0),[0 6]);
            tc.verifySize(rap.armInverse(a,[x/(1+5e-13) 0 500],0),[4 6]);
            q = rap.armInverse(a,[x 0 500],180);
            tc.verifyTrue(all(q > -180 & q <= 180,'all'));
            tc.verifyTrue(any(q(:,6) == 180));
            tc.verifyEqual(q,rap.armInverse(a,[x 0 500],-180),'AbsTol',1e-12);
        end

        function inverseUR20(tc)
            stats = validateQueries(tc.Arm,tc.Ref.UR20);
            tc.verifyGreaterThanOrEqual(stats(1),300);
            tc.verifyGreaterThanOrEqual(stats(2),100);
            tc.verifyGreaterThanOrEqual(stats(3),300);
        end

        function inverseUR10e(tc)
            stats = validateQueries(rap.armModel("UR10e"),tc.Ref.UR10e);
            tc.verifyGreaterThanOrEqual(stats(1),100);
            tc.verifyGreaterThanOrEqual(stats(2),30);
            tc.verifyGreaterThanOrEqual(stats(3),100);
        end

        function downwardInterpolation(tc)
            tc.verifyGreaterThanOrEqual(size(tc.Ref.blends,1),100);
            tc.verifyLessThan(maxDeviation(tc.Arm,tc.Ref.blends),1e-9);
        end

        function fixedCell(tc)
            [q,minimum,overlap] = fixedValues(tc.Arm);
            angles = [-80.8705 -9.6808 103.6488 -3.9680 90 -170.8705; ...
                -80.8705 -2.6287 124.0963 148.5324 -90 9.1295; ...
                -80.8705 81.8004 -103.6488 111.8485 90 -170.8705; ...
                -80.8705 103.5191 -124.0963 -69.4228 -90 9.1295; ...
                134.0006 -177.3713 -124.0963 31.4676 90 44.0006; ...
                134.0006 -170.3192 -103.6488 -176.0320 -90 -135.9994; ...
                134.0006 76.4809 124.0963 -110.5772 90 44.0006; ...
                134.0006 98.1996 103.6488 68.1515 -90 -135.9994];
            expected = [295.555 116.056 518.884;293.663 115.898 387.030; ...
                127.724 29.021 366.727;239.794 115.898 289.468;295.555 134.739 387.030; ...
                295.555 134.717 518.884;273.259 134.739 289.468;55.100 18.125 366.727];
            tc.verifyEqual(q,angles,'AbsTol',1e-4);
            tc.verifyEqual(q(:,5),angles(:,5));
            tc.verifyEqual(minimum,expected,'AbsTol',1e-3);
            tc.verifyEqual(overlap,repmat([-200 -225;0 0],1,1,8),'AbsTol',1e-6);
        end

        function emptyCellAndOffsets(tc)
            c = sampleCell();
            c.obstacles = zeros(0,6);
            c.loadMm = zeros(0,3);
            q = [0 -90 -90 -90 90 0];
            d = rap.armClearance(tc.Arm,q,c);
            tc.verifySize(d.linkObstacle,[7 0]);
            tc.verifySize(d.linkHeld,[5 1]);
            tc.verifySize(d.linkLink,[11 1]);
            tc.verifySize(d.heldObstacle,[1 0]);
            c = sampleCell();
            c.loadOffsetMm = [25 75];
            c.loadYawDeg = 35;
            s = rap.armShapes(tc.Arm,q,c);
            tc.verifyEqual(s.held(2,1:3)-s.flangeMm,[75 -25 -300],'AbsTol',1e-9);
            tc.verifyEqual(s.held(:,7),[-90;-55],'AbsTol',1e-9);
            tc.verifyEqual(s.capsules(1).aMm,c.baseMm);
            tc.verifyEqual(s.capsules(8).bMm,s.flangeMm);
        end

        function fixedSegmentsToBox(tc)
            x = [-50 100 150 -50 100 400;150 250 150 300 250 150; ...
                -30 -40 350 130 240 350;-100 -100 -100 200 300 400; ...
                130 -40 360 130 -40 360;-100 50 320 50 -100 320;160 -20 100 60 -120 100];
            values = distances([x repmat([0 0 0 100 200 300],7,1)],1);
            tc.verifyEqual(values,[50;70.710678;50;0;78.102497;40.620192;56.568542],'AbsTol',1e-6);
        end

        function fixedSegmentPairs(tc)
            x = [0 0 0 100 0 0 50 -50 30 50 50 30;0 0 0 100 0 0 150 20 0 250 20 0; ...
                0 0 0 100 0 0 0 40 0 100 40 0;0 0 0 100 0 0 130 40 0 130 140 0; ...
                0 0 0 100 100 0 0 100 10 100 0 10;0 0 0 0 0 0 3 4 0 3 4 0];
            tc.verifyEqual(distances(x,2),[30;53.851648;40;50;10;5],'AbsTol',1e-6);
        end

        function fixedRectangles(tc)
            x = [150 0 100 100 0;140 0 100 100 0;150 0 100 100 45; ...
                170.7 0 100 100 45;120 70 100 60 30;0 0 50 50 20;150 100 100 100 45];
            values = distances([repmat([0 0 200 100 0],7,1) x],3);
            tc.verifyEqual(values,[0;10;20.710678;0.010678;22.679492;50;-20.710678],'AbsTol',1e-6);
        end

        function randomGeometry(tc)
            g = tc.Geometry;
            tc.verifyGreaterThanOrEqual(min([size(g.boxes,1) size(g.pairs,1) size(g.rectangles,1)]),200);
            tc.verifyEqual(distances(g.boxes,1),g.boxes(:,end),'AbsTol',1e-6);
            tc.verifyEqual(distances(g.pairs,2),g.pairs(:,end),'AbsTol',1e-6);
            tc.verifyEqual(distances(g.rectangles,3),g.rectangles(:,end),'AbsTol',1e-6);
        end

        function randomCells(tc)
            [errors,hits] = cellErrors(tc.Arm,tc.Geometry.cells);
            tc.verifyGreaterThanOrEqual(size(errors,1),100);
            tc.verifyLessThan(max(errors,[],'all'),1e-5);
            tc.verifyTrue(any(hits) && ~all(hits));
        end

        function inputFailures(tc)
            results = invalidCalls(tc.Arm);
            tc.verifyTrue(all(results));
            tc.verifyGreaterThanOrEqual(numel(results),24);
        end

        function fixedDrawingLimits(tc)
            c = sampleCell();
            q = [0 -90 -90 -90 90 0];
            folder = fullfile(fileparts(fileparts(mfilename('fullpath'))),'out');
            file = limitFile(folder);
            bounds = [-600 -1200 -300;2200 1200 2500];
            tc.verifyError(@() rap.drawCell(file,tc.Arm,q,c,bounds.'),'rap:ArmInput');
            tc.verifyError(@() rap.drawCell(file,tc.Arm,q,c,flipud(bounds)),'rap:ArmInput');
            tc.verifyError(@() rap.drawCell(file,tc.Arm,q,c,NaN(2,3)),'rap:ArmInput');
            rap.drawCell(file,tc.Arm,q,c,bounds);
            tc.verifySize(imread(file),[1200 1600 3]);
            tc.verifyError(@() rap.drawCell(file,tc.Arm,q,c,bounds),'rap:FileExists');
        end

        function drawings(tc)
            [files,q,c] = drawSamples(tc.Arm);
            before = imread(files(1));
            tc.verifySize(before,[1200 1600 3]);
            tc.verifySize(imread(files(2)),[1200 1600 3]);
            tc.verifyTrue(nonblank(files));
            tc.verifyError(@() rap.drawCell(files(1),tc.Arm,q,c),'rap:FileExists');
            tc.verifyEqual(imread(files(1)),before);
        end
    end
end

function file = limitFile(folder)
if ~isfolder(folder)
    mkdir(folder);
end
file = string(tempname(folder))+".png";
end

function result = checkFlanges(arm,q,expected)
yaw = [NaN -90 -15 -100];
for j = 1:4
    frames = rap.armForward(arm,q(j,:));
    T = frames(:,:,7);
    assert(all(abs(T(1:3,4).'-expected(j,:)) <= 1e-6));
    if j > 1
        assert(max(abs(T(1:3,1:3)-orientation(yaw(j))),[],'all') <= 1e-9);
    end
end
result = true;
end

function R = orientation(yaw)
R = [cosd(yaw) sind(yaw) 0;sind(yaw) -cosd(yaw) 0;0 0 -1];
end

function counts = branches(arm,rows)
counts = zeros(1,size(rows,1));
for k = 1:numel(counts)
    q = rap.armInverse(arm,rows(k,1:3),rows(k,4));
    counts(k) = size(q,1);
    roundTrip(arm,rows(k,:),q);
end
end

function peak = roundTrip(arm,row,q)
assert(size(q,2) == 6 && size(q,1) <= 8 && all(q > -180 & q <= 180,'all'));
assert(isequal(round(q,6),sortrows(round(q,6))));
peak = [0 0];
for i = 1:size(q,1)
    delta = abs(q(1:i-1,:)-q(i,:));
    assert(~any(all(min(delta,360-delta) < 1e-6,2)));
    F = rap.armForward(arm,q(i,:));
    err = [norm(F(1:3,4,7).'-row(1:3)) max(abs(F(1:3,1:3,7)-orientation(row(4))),[],'all')];
    assert(err(1) <= 1e-6 && err(2) <= 1e-9);
    peak = max(peak,err);
end
end

function counts = validateQueries(arm,data)
checks = data.queries;
peak = [0 0];
angleError = 0;
assert(all(ismember([0 4 8],checks(:,5))));
for k = 1:size(checks,1)
    row = checks(k,:);
    solutions = rap.armInverse(arm,row(1:3),row(4));
    assert(size(solutions,1) == row(5),'test:Count','Query %d expected %d got %d',k,row(5),size(solutions,1));
    peak = max(peak,roundTrip(arm,row,solutions));
end
for k = 1:numel(data.full)
    entry = data.full(k);
    row = checks(entry.index,:);
    q = rap.armInverse(arm,row(1:3),row(4));
    assert(isequal(size(q),size(entry.angles)));
    angleError = max(angleError,max(abs(q-entry.angles),[],'all'));
    assert(angleError <= 1e-6);
end
for k = 1:size(data.downward,1)
    original = data.downward(k,:);
    F = rap.armForward(arm,original);
    yaw = atan2d(F(2,1,7),F(1,1,7));
    q = rap.armInverse(arm,F(1:3,4,7).',yaw);
    delta = abs(q-original);
    assert(any(all(min(delta,360-delta) <= 1e-6,2)),'test:Missing','Lost original pose %d',k);
end
counts = [size(checks,1) numel(data.full) size(data.downward,1)];
fprintf('V21_IK %s queries=%d detailed=%d poses=%d position=%.12g rotation=%.12g angle=%.12g\n', ...
    arm.name,counts,peak,angleError);
end

function peak = maxDeviation(arm,blends)
peak = 0;
for k = 1:size(blends,1)
    a = blends(k,1:6);
    b = blends(k,7:12);
    assert(a(5) == b(5) && sum(a(2:4)) == sum(b(2:4)) && sum(a(2:4)) == a(5));
    for t = [linspace(0,1,103) blends(k,13)/100]
        F = rap.armForward(arm,a+t*(b-a));
        peak = max(peak,max(abs(F(1:3,3,7)-[0;0;-1])));
    end
end
fprintf('V21_BLEND pairs=%d max=%.12g\n',size(blends,1),peak);
end

function c = sampleCell()
c = struct('baseMm',[600 -400 900],'toolMm',[150 150 200],'loadMm',[600 400 200], ...
    'loadOffsetMm',[0 0],'loadYawDeg',0,'obstacles',[0 0 -150 1200 800 150;600 0 0 600 400 200]);
end

function [q,minimum,overlap] = fixedValues(arm)
c = sampleCell();
q = rap.armInverse(arm,[300 200 400]-c.baseMm,0);
minimum = zeros(8,3);
overlap = zeros(2,2,8);
for i = 1:8
    d = rap.armClearance(arm,q(i,:),c);
    minimum(i,:) = [min(d.linkObstacle,[],'all') min(d.linkHeld,[],'all') min(d.linkLink)];
    overlap(:,:,i) = d.heldObstacle;
end
end

function values = distances(rows,kind)
values = zeros(size(rows,1),1);
for i = 1:numel(values)
    x = rows(i,:);
    switch kind
        case 1
            values(i) = rap.segmentBox(x(1:3),x(4:6),x(7:12));
        case 2
            values(i) = rap.segmentPair(x(1:3),x(4:6),x(7:9),x(10:12));
        case 3
            values(i) = rap.rectangleOverlap(x(1:5),x(6:10));
    end
end
end

function [errors,hits] = cellErrors(arm,cases)
errors = zeros(numel(cases),4);
hits = false(numel(cases),1);
for k = 1:numel(cases)
    row = cases(k);
    c = struct('baseMm',row.base(:).','toolMm',row.tool(:).','loadMm',reshape(row.load,[],3), ...
        'loadOffsetMm',row.offset(:).','loadYawDeg',row.yaw,'obstacles',row.obstacles);
    if isvector(c.obstacles)
        c.obstacles = reshape(c.obstacles,1,6);
    end
    d = rap.armClearance(arm,row.q(:).',c);
    n = size(c.obstacles,1);
    m = 1+size(c.loadMm,1);
    shapes = [7 n;5 m;11 1;m n];
    matrices = {d.linkObstacle,d.linkHeld,d.linkLink,d.heldObstacle};
    for j = 1:4
        actual = matrices{j};
        assert(isequal(size(actual),shapes(j,:)));
        v = reshape(actual.',[],1);
        expected = row.values{j}(:);
        assert(isequal(size(v),size(expected)));
        errors(k,j) = max(abs(v-expected));
        assert(errors(k,j) <= 1e-5,'test:Matrix','Case %d matrix %d error %.12g',k,j,errors(k,j));
        hits(k) = hits(k) || (j < 4 && any(v < 0)) || (j == 4 && any(v > 0));
    end
end
fprintf('V21_CELLS cases=%d intersecting=%d errors=%.12g,%.12g,%.12g,%.12g\n', ...
    numel(cases),nnz(hits),max(errors,[],1));
end

function x = changed(x,name,value)
x.(name) = value;
end

function results = invalidCalls(arm)
c = sampleCell();
q = [0 -90 -90 -90 90 0];
origin = zeros(1,3);
flat = zeros(1,6);
bad = changed(arm,'aMm',flat);
calls = {
    @() rap.armModel("Unknown")
    @() rap.armModel(string(missing))
    @() rap.armModel(["UR10e" "UR20"])
    @() rap.armForward(arm,q.')
    @() rap.armForward(arm,NaN(1,6))
    @() rap.armForward(bad,q)
    @() rap.armForward(arm,q+1i)
    @() rap.armInverse(bad,origin,0)
    @() rap.armInverse(arm,origin.',0)
    @() rap.armInverse(arm,origin,NaN)
    @() rap.armInverse(arm,origin,[0 1])
    @() rap.armInverse(arm,[0 Inf 5],0)
    @() rap.armShapes(arm,flat,c)
    @() rap.armClearance(arm,flat,c)
    @() rap.armShapes(arm,q,rmfield(c,'toolMm'))
    @() rap.armShapes(arm,q,changed(c,'baseMm',origin.'))
    @() rap.armShapes(arm,q,changed(c,'toolMm',[1 2 0]))
    @() rap.armShapes(arm,q,changed(c,'loadMm',ones(2,3)))
    @() rap.armShapes(arm,q,changed(c,'loadOffsetMm',[1 Inf]))
    @() rap.armShapes(arm,q,changed(c,'loadYawDeg',NaN))
    @() rap.armClearance(arm,q,changed(c,'obstacles',zeros(0,5)))
    @() rap.armClearance(arm,q,changed(c,'obstacles',flat))
    @() rap.segmentBox(origin,origin,flat)
    @() rap.segmentBox(origin,origin.',ones(1,6))
    @() rap.segmentPair(origin,origin,origin,[0 0 NaN])
    @() rap.rectangleOverlap([0 0 -1 1 0],ones(1,5))
    @() rap.rectangleOverlap(ones(1,5),ones(5,1))
    @() rap.drawCell("",arm,q,c)
    @() rap.drawCell("bad.jpeg",arm,q,c)
    };
results = false(size(calls));
for k = 1:numel(calls)
    try
        calls{k}();
    catch ex
        results(k) = strcmp(ex.identifier,'rap:ArmInput');
    end
end
end

function [files,q,c] = drawSamples(arm)
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(fileparts(fileparts(mfilename('fullpath'))),'out',"cell-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
files = fullfile(folder,["pick.png" "raised.png"]);
c = sampleCell();
angles = rap.armInverse(arm,[300 200 400]-c.baseMm,0);
rap.drawCell(files(1),arm,angles(1,:),c);
c.loadOffsetMm = [35 -20];
c.loadYawDeg = 20;
angles = rap.armInverse(arm,[300 200 850]-c.baseMm,25);
q = angles(1,:);
rap.drawCell(files(2),arm,q,c);
end

function yes = nonblank(files)
first = imread(files(1));
second = imread(files(2));
yes = nnz(any(first < 190,3)) > 30000 && nnz(any(second < 190,3)) > 30000 && ...
    nnz(first ~= second) > 30000;
end
