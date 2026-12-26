classdef islandSceneTest < matlab.unittest.TestCase
    properties
        Map
        Film
        Frames
        Orders
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(here));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Map = rap.warehouseMap("islands");
            cases = history("island_film");
            tc.Orders = string({cases{1}.orders.orderId});
            tc.Film = simulate(tc.Map,cases{1});
            tc.Frames = rap.warehouseScene(tc.Film,0:tc.Film.timeS);
        end
    end
    methods (Test)
        function controls(tc)
            scratch = tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture);
            tc.verifyEqual(checkRecords(tc.Map,tc.Film,scratch.Folder),[21 1610]);
        end

        function inventory(tc)
            total = sum(vertcat(tc.Frames.counts),2);
            tc.verifyEqual(total,numel(tc.Film.ids)*ones(numel(tc.Frames),1));
            tc.verifyEqual(tc.Frames(306).counts,[13 20 2 3 6 15 2 3 0 0 0 0 0]);
            tc.verifyEqual(tc.Frames(end).counts,[0 0 0 0 0 0 0 0 0 3 1 0 60]);
            tc.verifyEqual(tc.Frames(306).pending,["AZ-014" "AZ-006"]);
        end

        function sparseAndBoundaries(tc)
            t = [49 50 70 92 100 305 353 384 425 426 440 529 530 910 941 1750];
            tc.verifyEqual(rap.warehouseScene(tc.Film,t),tc.Frames(t+1));
            tc.verifyEqual(tc.Frames(50).racks(1,1),"idle");
            tc.verifyEqual(tc.Frames(51).racks(1,:),["shelve" "AZ-009" "K1-01-1"]);
            tc.verifyEqual(tc.Frames(64).belts{1},["B1" "AZ-008" "AZ-005"]);
            tc.verifyEqual(tc.Frames(385).racks(7,:),["pass" "BR-002" "K7-IN"]);
            tc.verifyEqual(tc.Frames(426).racks(7,1),"pass");
            tc.verifyNotEqual(tc.Frames(427).racks(7,1),"pass");
            tc.verifyEqual(tc.Frames(441).robots{3,4},1);
            tc.verifyEqual(tc.Frames(531).robots{3,4},0);
        end

        function graphics(tc)
            scratch = tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture);
            tc.verifyEqual(inspect(tc.Map,tc.Orders,tc.Frames,scratch.Folder,tc.Film),12);
        end

        function syntheticClip(tc)
            c = rap.rackClip();
            tc.verifyEqual(c.columns,[6 2]);
            tc.verifyEqual(c.levels,[1 5]);
            tc.verifyEqual(c.lanes,[1 3]);
            tc.verifyEqual(checkClip(c),150);
            tc.verifyLessThan(c.seconds,2*tc.Map.time.rackS);
        end

        function handChecks(tc)
            tc.verifyEqual(tiny(tc.Map),3);
        end

        function damage(tc)
            tc.verifyEqual(damaged(tc.Film,tc.Frames),4);
        end
    end
end

function cases = history(name)
here = fileparts(mfilename('fullpath'));
raw = jsondecode(fileread(fullfile(here,'fixtures',name+".json"),Encoding="UTF-8"));
cases = reshape(raw.cases,1,[]);
if ~iscell(cases)
    cases = num2cell(cases);
end
end

function W = simulate(m,c)
[in,opts] = twoArmTest.decodeCase(c);
W = rap.runWarehouse(m,in,opts);
c.report.doorArms = reshape(c.report.doorArms,1,[]);
c.report.rackArms = reshape(c.report.rackArms,1,[]);
twoArmTest.checkCase(m,c,W,in,opts);
m.slotCount = opts.slotCount;
assert(isempty(rap.auditIslands(m,in,opts.recalls,opts.labels,W)));
end

function total = checkRecords(m,film,scratch)
here = fileparts(mfilename('fullpath'));
all = [history("islands_expected") history("islands_more") history("island_film")];
total = [0 0];
for batch = 1:2
    name = "island_scenes_"+string(batch);
    a = jsondecode(fileread(fullfile(here,'fixtures',name+".json"),Encoding="UTF-8"));
    file = fullfile(scratch,name+".jsonl.gz");
    f = fopen(file,'wb');
    close = onCleanup(@() fclose(f));
    fwrite(f,matlab.net.base64decode(a.data),'uint8');
    clear close
    extracted = gunzip(file,scratch);
    lines = readlines(extracted{1},Encoding="UTF-8",EmptyLineRule="skip");
    first = 1;
    while first<=numel(lines)
        index = total(1)+1;
        c = all{index};
        if index==numel(all)
            W = film;
        else
            W = simulate(m,c);
        end
        header = jsondecode(lines(first));
        n = numel(header{2});
        assert(n<=80);
        matched = rap.checkSceneSamples(W,string(c.name),lines(first:first+n));
        total = total+[1 matched];
        first = first+n+1;
    end
end
fprintf('V34_SCENES warehouses=%d samples=%d\n',total);
end

function n = damaged(W,frames)
for t = [49 50 63 293 305 384 425 426 442 930]
    assert(isempty(rap.auditIslandScene(W,frames(t+1))));
end
early = frames(50);
early.racks(1,:) = frames(51).racks(1,:);
reversed = frames(64);
reversed.belts{1} = reversed.belts{1}([1 3 2]);
wrong = frames(385);
wrong.racks(7,1) = "retrieve";
outline = frames(294);
assert(isempty(rap.auditIslandScene(W,outline,"AZ-014")));
issues = [rap.auditIslandScene(W,early);rap.auditIslandScene(W,reversed); ...
    rap.auditIslandScene(W,wrong);rap.auditIslandScene(W,outline,strings(0,1))];
fprintf('V34_DAMAGE %s\n',join(issues," / "));
assert(isequal(issues,["handler interval or source";"belt order";"pass classification";"belt recall outline"]));
n = numel(issues);
end

function n = inspect(map,orders,frames,folder,W)
samples = [0 50 63 215 293 305 384 485 655 930 1740 1800];
h = rap.drawWarehouse(map,orders,frames(1));
closeFig = onCleanup(@() close(h.figure));
artists = numel(findall(h.figure));
for t = samples
    s = frames(t+1);
    h = rap.drawWarehouse(map,orders,s,h);
    assert(artists==numel(findall(h.figure)));
    assert(isequal(str2double(string({h.count.String})),s.counts));
    assert(isempty(rap.auditIslandScene(W,s,h.beltAlert.UserData)));
    for i = 1:size(s.robots,1)
        assert(isequal(h.robot(i).UserData,s.robots(i,:)));
        xy = h.origin+cell2mat(s.robots(i,1:2))*h.scale;
        assert(abs(mean(h.robot(i).XData(1:end-1))-xy(1))<1e-7);
        assert(abs(mean(h.robot(i).YData(1:end-1))-xy(2))<3.01);
        assert((string(h.cargo(i).Visible)=="on")==(s.robots{i,3}~=""));
        assert((string(h.fleet(i).String)=="stopped")==logical(s.robots{i,4}));
    end
    modes = [s.doors(:,1);s.racks(:,1);s.arms(:,1)];
    assert(isequal(string({h.arm.UserData}).',modes));
    for i = 1:numel(modes)
        length = hypot(diff(h.reach(i).XData),diff(h.reach(i).YData));
        assert((length>0)==(modes(i)~="idle"));
        assert(isequal(h.arm(i).FaceColor,h.active)==(modes(i)~="idle"));
    end
    names = cellstr([map.slots.slotId]);
    stock = strings(numel(names),1);
    for i = 1:size(s.boxes,1)
        at = find(strcmp(names,s.boxes(i,2)));
        if ~isempty(at)
            stock(at) = s.boxes(i,1);
        end
    end
    belts = strings(numel(s.belts)*map.beltCount,1);
    for j = 1:numel(s.belts)
        for k = 2:numel(s.belts{j})
            belts((j-1)*map.beltCount+k-1) = s.belts{j}(k);
        end
    end
    verifyPaint(h,h.stock,h.stockAlert,stock,s.pending);
    verifyPaint(h,h.belt,h.beltAlert,belts,s.pending);
    if t==305
        assert(~isempty(h.beltAlert.XData) && ~isempty(h.feedAlert.XData));
        file = fullfile(folder,'islands.png');
        imwrite(print(h.figure,'-RGBImage','-r100'),file);
        data = imfinfo(file);
        assert(isequal([data.Width data.Height],[1920 1080]));
    end
end
n = numel(samples);
end

function verifyPaint(h,obj,border,ids,pending)
assert(isequal(obj.UserData,ids));
rows = repmat(h.empty,numel(ids),1);
for j = find(ids~="").'
    order = find(h.orders==extractBefore(ids(j),"-"));
    rows(j,:) = h.palette(order,:);
end
assert(isequal(obj.FaceVertexCData,rows));
mask = ismember(ids,pending);
assert(isequal(border.UserData,ids(mask)) && numel(border.XData)==6*nnz(mask));
assert(isequal(border.Color,h.alert));
end

function n = checkClip(c)
here = fileparts(mfilename('fullpath'));
ref = jsondecode(fileread(fullfile(here,'fixtures','rack_clip.json'),Encoding="UTF-8"));
assert(abs(c.seconds-ref.seconds)<1e-7 && ref.frames==2*ceil(c.seconds*ref.fps/ref.speed));
for row = ref.points.'
    f = rap.rackFrame(c,row(1));
    observed = [f.timeS f.index f.loaded f.qDeg f.flange f.basis(1,:)];
    assert(max(abs(observed-row.'))<1e-6);
    if f.loaded
        face = f.flange+sum(c.station.tool(:,1))*f.basis(1,:);
        target = f.boxes(f.index,1:3)-c.sizeMm(1)/2*f.basis(1,:);
        assert(norm(face-target)<1e-6);
    end
end
for t = [c.gripped c.placed]
    a = rap.rackFrame(c,t-1e-7);
    b = rap.rackFrame(c,t+1e-7);
    assert(norm(a.boxes(:,1:3)-b.boxes(:,1:3))<1e-5);
    assert(~isequal(a.loaded,b.loaded));
end
n = size(ref.points,1);
end

function n = tiny(m)
d = struct('orderId',"ONE",'destination',"Test",'boxCount',1,'firstBox',1,'articles',"Test", ...
    'articleIndex',1,'dimensionsMm',[280 190 180],'weightKg',2);
in = struct('order',rap.makeOrder(d,"ONE",1,0.03),'knownS',0,'dueS',5400,'arrivalS',10);
opts = struct('traffic',true,'twoArms',true,'robots',1,'slotCount',m.slotCount);
W = rap.runWarehouse(m,in,opts);
st = rap.warehouseScene(W,[9 10 27 28 37 38]);
assert(st(1).counts(1)==1 && st(1).doors(1,1)=="idle");
assert(st(2).counts(2)==1 && st(3).doors(1,1)=="unload");
assert(isequal(st(4).belts{1},["B1" "ONE-001"]) && st(5).counts(3)==1);
assert(st(6).counts(4)==1 && st(6).robots{1,3}=="ONE-001");
in.order.boxes.heightMm = 431;
W = rap.runWarehouse(m,in,opts);
st = rap.warehouseScene(W,10);
assert(st.counts(12)==1 && st.doors(1,1)=="idle" && st.boxes(1,2)=="HOLD");
opts.robots = 2;
in.order.boxes.heightMm = 180;
opts.stops = [1 1 5];
W = rap.runWarehouse(m,in,opts);
st = rap.warehouseScene(W,[1 5 6]);
assert(st(1).robots{1,4}==1 && st(2).robots{1,4}==1 && st(3).robots{1,4}==0);
n = 3;
end
