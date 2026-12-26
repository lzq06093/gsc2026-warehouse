classdef sceneTest < matlab.unittest.TestCase
    % Scene reconstruction from evidence only. No final box or deck data.
    properties
        Map
        Film
        Frames
        Orders
        Expected
        Records
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(here));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Map = rap.warehouseMap();
            tc.Records = [examples("two_arm_expected") examples("two_arm_more") examples("scene_film")];
            tc.Expected = [examples("scene_expected") examples("scene_more")];
            [in,opts] = twoArmTest.decodeCase(tc.Records{end});
            tc.Orders = string({tc.Records{end}.orders.orderId});
            tc.Film = rap.runWarehouse(tc.Map,in,opts);
            tc.Frames = rap.warehouseScene(evidence(tc.Film),0:tc.Film.timeS);
        end
    end
    methods (Test)
        function projection(tc)
            tc.verifyEqual(compareScenes(tc.Map,tc.Expected,tc.Records,tc.Film),[8 574]);
        end

        function conservation(tc)
            times = unique([tc.Film.log.timeS]);
            sums = sum(vertcat(tc.Frames(times+1).counts),2);
            tc.verifyEqual(sums,numel(tc.Film.ids)*ones(numel(times),1));
            tc.verifyEqual(tc.Frames(1339).counts,[0 11 9 5 4 76 2 1 0 0]);
        end

        function sparse(tc)
            at = [45 599 600 793 796 811 1200 1338 1799 1800 1801 3599];
            tc.verifyEqual(rap.warehouseScene(evidence(tc.Film),at),tc.Frames(at+1));
            tc.verifyEqual(rap.warehouseScene(tc.Film,1338),tc.Frames(1339));
        end

        function layout(tc)
            m = tc.Map;
            a = rap.sceneLayout(m);
            m.robots = m.robots-[1 0];
            m.lanes = m.lanes+[1 0];
            b = rap.sceneLayout(m);
            tc.verifyEqual(b.robots,a.robots-[1 0]);
            tc.verifyEqual(b.lanes,a.lanes+[1 0]);
            tc.verifyEqual(b.arms,a.arms+[1 0]);
            tc.verifyEqual(b.order,a.order+[1 0]);
            tc.verifyEqual(b.problem,a.problem+[1 0]);
            tc.verifyEqual(b.arms(1,:),mean(m.lanes(m.feeds(1,:),:),1)+[0 2.45]);
            tc.verifyEqual(b.slots,a.slots);
        end

        function drawing(tc)
            tc.verifyEqual(inspect(tc.Map,tc.Orders,tc.Frames([1 1339 1801])),3);
        end

        function stopped(tc)
            a = tc.Records{1};
            [in,opts] = twoArmTest.decodeCase(a);
            W = rap.runWarehouse(tc.Map,in,opts);
            s = rap.warehouseScene(W,opts.stops(1,2));
            h = rap.drawWarehouse(tc.Map,string({a.orders.orderId}),s);
            cleanup = onCleanup(@() close(h.figure));
            r = opts.stops(1,1);
            tc.verifyTrue(contains(h.fleet(r).String,"Stopped"));
            tc.verifyEqual(h.robot(r).FaceColor,h.alert);
        end

        function pngSize(tc)
            h = rap.drawWarehouse(tc.Map,tc.Orders,tc.Frames(1339));
            cleanup = onCleanup(@() close(h.figure));
            tc.verifyEqual(string(h.figure.Visible),"off");
            dir = tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture);
            file = fullfile(dir.Folder,'sample.png');
            imwrite(print(h.figure,'-RGBImage','-r100'),file);
            info = imfinfo(file);
            tc.verifyEqual([info.Width info.Height],[1920 1080]);
        end

        function invalidInputs(tc)
            W = evidence(tc.Film);
            tc.verifyError(@() rap.warehouseScene(W,-1),'rap:SceneInput');
            tc.verifyError(@() rap.warehouseScene(W,W.timeS+1),'rap:SceneInput');
            tc.verifyError(@() rap.warehouseScene(W,NaN),'rap:SceneInput');
            tc.verifyError(@() rap.warehouseScene(W,Inf),'rap:SceneInput');
            tc.verifyError(@() rap.warehouseScene(W,[1 1]),'rap:SceneInput');
            tc.verifyError(@() rap.warehouseScene(W,[3 2]),'rap:SceneInput');
            tc.verifyError(@() rap.warehouseScene(W,1.2),'rap:SceneInput');
            tc.verifyError(@() rap.warehouseScene(W,[1;2]),'rap:SceneInput');
            tc.verifyError(@() rap.warehouseScene(W,[]),'rap:SceneInput');
            tc.verifyError(@() rap.warehouseScene(W,"12"),'rap:SceneInput');
            W.twoArms = false;
            tc.verifyError(@() rap.warehouseScene(W,0),'rap:SceneInput');
            tc.verifyError(@() rap.warehouseScene(rmfield(W,'twoArms'),0),'rap:SceneInput');
        end
    end
end

function result = examples(name)
file = fullfile(fileparts(mfilename('fullpath')),'fixtures',name+".json");
data = jsondecode(fileread(file,Encoding="UTF-8"));
result = cells(data.cases);
end

function r = cells(x)
r = reshape(x,1,[]);
if ~iscell(r)
    r = num2cell(r);
end
end

function slim = evidence(W)
keys = {'map','ids','log','deckLog','armCalls','requests','paths','timeS','twoArms'};
slim = rmfield(W,setdiff(fieldnames(W),keys));
end

function counts = compareScenes(map,expected,records,film)
names = cellfun(@(a) string(a.name),records);
counts = [0 0];
for k = 1:numel(expected)
    a = expected{k};
    idx = find(names==string(a.name));
    assert(isscalar(idx));
    if idx==numel(records)
        W = film;
    else
        [in,opts] = twoArmTest.decodeCase(records{idx});
        W = rap.runWarehouse(map,in,opts);
    end
    frames = cells(a.scenes);
    times = cellfun(@(s) s.timeS,frames);
    actual = rap.warehouseScene(evidence(W),times);
    assert(isequal(size(actual),size(times)));
    for j = 1:numel(times)
        s = frames{j};
        s.counts = s.counts(:).';
        s.pending = reshape(string(s.pending),1,[]);
        s.robots = rows(s.robots,4);
        s.arms = string(rows(s.arms,3));
        s.pallets = rows(s.pallets,3);
        s.problem = rows(s.problem,2);
        s.boxes = string(rows(s.boxes,2));
        for f = string(fieldnames(s)).'
            assert(isequal(s.(f),actual(j).(f)),'test:Scene','%s at %d: %s',a.name,times(j),f);
        end
        assert(isequal(s,actual(j)),'test:Scene','%s at %d',a.name,times(j));
    end
    counts = counts+[1 numel(actual)];
end
fprintf('V31_SCENES warehouses=%d samples=%d\n',counts);
end

function out = rows(x,n)
out = cell(numel(x),n);
for k = 1:numel(x)
    row = x{k};
    for j = 1:n
        v = row{j};
        if ischar(v)
            v = string(v);
        end
        out{k,j} = v;
    end
end
end

function checked = inspect(map,orders,scenes)
h = rap.drawWarehouse(map,orders,scenes(1));
cleanup = onCleanup(@() close(h.figure));
artists = findall(h.figure);
for k = 1:numel(scenes)
    s = scenes(k);
    if k>1
        h = rap.drawWarehouse(map,orders,s,h);
    end
    assert(isequal(artists,findall(h.figure)));
    assert(numel(h.value)==numel(s.counts));
    for i = 1:numel(s.counts)
        assert(str2double(h.value(i).String)==s.counts(i));
    end
    for i = 1:size(s.robots,1)
        xy = (h.robotId(i).Position(1:2)-h.origin)/h.scale;
        xy(2) = xy(2)+0.08*(s.robots{i,3}~="");
        assert(norm(xy-cell2mat(s.robots(i,1:2)))<1e-9);
        assert(abs(h.robot(i).XData(1)-h.circle(1,1)-h.origin(1)-xy(1)*h.scale)<1e-9);
        assert(abs(h.robot(i).YData(1)-h.circle(1,2)-h.origin(2)-xy(2)*h.scale)<1e-9);
    end
    loc = string(s.pallets(:,2));
    for j = 1:map.armCount
        assert(string(h.mode(j).String)==s.arms(j,1) && string(h.action(j).String)==upper(s.arms(j,1)));
        q = sum(cell2mat(s.pallets(loc=="A"+string(j),3)));
        assert(str2double(h.orderCount(j).String)==q);
        assert(str2double(h.problemCount(j).String)==s.problem{j,2});
    end
    for row = 1:numel(h.docks)
        idx = find(loc==h.docks(row));
        for j = 1:size(h.shipCount,2)
            assert(strcmp(h.shipCount(row,j).Visible,'on')==(j<=numel(idx)));
            if j<=numel(idx)
                assert(str2double(h.shipCount(row,j).String)==s.pallets{idx(j),3});
            end
        end
    end
end
checked = numel(scenes);
end
