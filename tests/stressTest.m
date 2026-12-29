classdef stressTest < matlab.unittest.TestCase
    % Synthetic witnesses for the expanded search. No pilot data needed.
    properties
        Rows
        Data
    end
    methods (TestClassSetup)
        function examples(tc)
            tests = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(tests),'src')));
            raw = jsondecode(fileread(fullfile(tests,'fixtures','stress.json'),Encoding="UTF-8"));
            tc.Rows = raw.cases;
            tc.Data = observe(tc.Rows);
        end
    end
    methods (Test)
        function seedOffsets(tc)
            tc.verifyEqual([tc.Rows.seed]-[tc.Rows.index], ...
                253000000+200000*[0 1 2 3 4 5 5 0 3 0]);
            tc.verifyEqual([tc.Rows.step],[0 0 0 0 0 0 2 1 3 0]);
            tc.verifyEqual(tc.Rows(10).index,100000);
            tc.verifyEqual(1+5*mod(2000-1,10)+(0:4),46:50);
        end

        function firstDraws(tc)
            tc.verifyEqual(draws(),[41362 17739 19040;12874 28063 7718;1431 2395 21758; ...
                4763 17616 4768;1323 2214 7895;4196 6556 8537;1562 229 570]);
        end

        function activeQuiet(tc)
            d = tc.Data;
            tc.verifyEqual(clockValues(d,'quietS'),[0 60 0 17 0 60 53 0 17 0]);
            tc.verifyEqual(clockValues(d,'startS'),[0 1444 0 63 0 1449 1525 0 63 0]);
            tc.verifyEqual(clockValues(d,'movingS'),[24 22 27 28 29 27 38 24 28 27]);
        end

        function transferCounts(tc)
            tc.verifyEqual(cellfun(@(x)numel(x.events),tc.Data),[80 88 54 18 95 141 162 82 18 72]);
            tc.verifyEqual(cellfun(@(x)numel(x.jobs),tc.Data),[11 16 8 3 16 24 35 11 3 9]);
            tc.verifyEqual(tc.Data{7}.proof.requests,1);
            tc.verifyEqual(tc.Data{6}.proof.requests,0);
        end

        function losingChange(tc)
            p = tc.Data{6}.progress;
            q = tc.Data{7}.progress;
            tc.verifyEqual(p.endS-p.startS,60);
            tc.verifyEqual(q.endS-q.startS,53);
            tc.verifyLessThan(q.quietS,p.quietS);
            tc.verifyGreaterThan(q.movingS,p.movingS);
            tc.verifyEqual(find(diff(cummax([10 10 8 12 11 12 13]))>0),[3 6]);
            gaps = [0 1 3 9];
            tc.verifyEqual(gaps(ceil(numel(gaps)*[0.5 0.95])),[1 9]);
        end

        function controls(tc)
            tc.verifyEqual(tc.Data{4}.proof.requests,3);
            tc.verifyEqual(tc.Data{9}.proof.requests,3);
            tc.verifyEqual(tc.Data{4}.progress,tc.Data{9}.progress);
            tc.verifyNotEqual(tc.Rows(4).orders,tc.Rows(9).orders);
            tc.verifyFalse(isequal(tc.Data{1}.events,tc.Data{8}.events));
        end

        function positiveApproach(tc)
            m = atAnchor();
            a = m.express;
            pause = a.moveS;
            route = rap.cartRoute(m,{},pause,a.dock);
            tc.verifyEqual(route(:,1),[pause;pause+a.moveS]);
            tc.verifyEqual(route(:,2:3),[a.dock+[-1 0];a.dock]);
            tc.verifyEqual(route(1,4:9),route(2,4:9));
            tc.verifyEqual(numel(unique(route(1,4:9))),6);
        end

        function approachWait(tc)
            m = atAnchor();
            a = m.express;
            left = a.dock+[-1 0];
            right = a.dock+[2 0];
            m.withdrawn = false(1,2);
            paths = {[repmat(left,6,1);left+[-1 0]],right};
            route = rap.cartRoute(m,paths,a.moveS,a.dock);
            tc.verifyEqual(route(1,1:3),[6 left]);
            tc.verifyEqual(route(2,1:3),[6+a.moveS a.dock]);
            tc.verifyEmpty(rap.cartRoute(m,{left,right},a.moveS,a.dock));
        end

        function approachClosure(tc)
            m = atAnchor();
            a = m.express;
            left = a.dock+[-1 0];
            right = a.dock+[2 0];
            m.blocked(m.index(left(2),left(1))) = 1;
            route = rap.cartRoute(m,{},a.moveS,a.dock);
            tc.verifyEqual(route(1,2:3),a.dock+[1 0]);
            m.blocked(m.index(right(2),right(1))) = 1;
            tc.verifyEmpty(rap.cartRoute(m,{},a.moveS,a.dock));
        end

        function corruptedSnapshots(tc)
            row = tc.Rows(6);
            row.progress.startS = row.progress.startS-1;
            tc.verifyError(@() observe(row),'test:StressTime');
            row = tc.Rows(4);
            row.progress.flags(1) = true;
            tc.verifyError(@() observe(row),'test:StressFlags');
            row = tc.Rows(7);
            row.progress.belts{1} = 'B1|absent';
            tc.verifyError(@() observe(row),'test:StressPhysical');
        end
    end
end

function d = observe(rows)
d = cell(1,numel(rows));
for i = 1:numel(rows)
    data = rap.stallCase(rows(i));
    u = data.progress;
    v = rows(i).progress;
    assert(isequal([v.startS v.endS v.quietS v.movingS],[u.startS u.endS u.quietS u.movingS]), ...
        'test:StressTime','Wrong progress interval.');
    assert(isequal(v.flags(:),u.flags(:)) && ~any(u.flags) && all(data.faultChecks), ...
        'test:StressFlags','Invalid status.');
    assert(isequal(u.belts(:),string(v.belts(:))) && isequal(u.robots(:),string(v.robots(:))), ...
        'test:StressPhysical','Physical snapshot.');
    d{i} = data;
end
end

function v = clockValues(d,field)
v = cellfun(@(x) x.progress.(field),d);
end

function m = draws()
n = [100000 30000 30000 20000 10000 10000 2000];
m = zeros(numel(n),3);
for j = 1:numel(n)
    p = rap.seededOrder(n(j),253150000+200000*(j-1));
    m(j,:) = p(1:3);
end
end

function m = atAnchor()
m = rap.expressMap(rap.heavyMap(rap.warehouseMap("islands")));
a = m.express;
m.blocked = zeros(1,size(m.cells,1));
m.withdrawn = false(1,0);
dock = find(all(a.positions==a.dock,2),1);
other = find(a.edges(:,dock),1);
m.express.moves = [0 a.dock union(a.cells(dock,:),a.cells(other,:))];
end
