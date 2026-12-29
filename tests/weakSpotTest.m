classdef weakSpotTest < matlab.unittest.TestCase
    % Admission, retained exposure, event grading, deletion and non-panel replay.
    properties
        S
        X
        File
    end
    methods (TestClassSetup)
        function prepare(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.File = fullfile(here,'fixtures','weak_spots.json');
            tc.S = rap.readScenario(tc.File);
            tc.X = rap.weakCase(tc.S,1);
        end
    end
    methods (Test)
        function format(tc)
            tc.verifyEqual(tc.S.source,"rule");
            tc.verifyEqual(tc.S.boxes,[1 2]);
            tc.verifyEqual(tc.S.recalls,[1 1 11]);
            tc.verifySize(tc.S.stops,[0 3]);
            tc.verifyEqual(admissionDamage(tc.S), ...
                ["format" "format" "interval" "target" "target" "notice" "change" "unit" "overlap" "heavy"]);
            tc.verifyEqual(lexicalDamage(tc.File),repmat("format",1,7));
        end
        function robotBoundary(tc)
            tc.verifyEqual(stringStatus(tc.S,[599 600 601 -1]),["ok" "ok" "fleet" "fleet"]);
        end
        function roster(tc)
            stage = rap.stageS18();
            tc.verifyEqual(numel(unique(stage.jobs)),180);
            tc.verifyEqual(stage.jobs([1:3 178:180]),["random01" "rule01" "ai01" "random60" "rule60" "ai60"]);
            first = rap.scenarioControl("rule",1);
            tc.verifyEqual(first.unreadable,[1 2]);
            tc.verifyEqual(first.recalls,[1 1 18]);
            tc.verifyError(@()rap.scenarioControl("random",5),'rap:ScenarioFormat');
        end
        function physical(tc)
            x = rap.weakFreeze(tc.S,1);
            tc.verifyEqual(x.fixed.rows,[311 192 137 3 12;316 202 169 3 6;268 200 160 20 18]);
            [in,o,~,c,wide] = rap.weakInput(tc.S,1,false);
            tc.verifyEqual([in.dueS],[5400 7200]);
            tc.verifyEqual(c,[2 2 1 11 12 11 1 1]);
            tc.verifyEqual(o.battery.start,[23400 23400]);
            tc.verifyEqual(wide.weightKg,1080);
            tc.verifyEqual(wide.arrivalS,20);
            tc.verifyEqual(roads(tc.S),[2 2;6 4;6 6;6 8;11 3;2 13]);
        end
        function matched(tc)
            a = tc.X.challenge;
            b = tc.X.baseline;
            tc.verifyEqual([a.problem b.problem],["" ""]);
            tc.verifyEqual(a.data.inputSha,b.data.inputSha);
            tc.verifyEqual(a.data.arrivals,b.data.arrivals);
            tc.verifyEqual(a.data.requests.boxId,"O01-001");
            tc.verifyEmpty(b.data.requests);
            tc.verifyEqual(a.data.states(1),"Returned");
            tc.verifyEqual(b.data.states,repmat("Shipped",1,3));
            tc.verifyEqual(tc.X.grade.level,0);
            tc.verifyEqual([a.metrics.rank b.metrics.rank],[0 0]);
        end
        function cause(tc)
            s = tc.S;
            tc.verifyEqual(rap.weakFamilies(s,10),"battery+heavy");
            tc.verifyEqual(rap.weakFamilies(s,11),"recall+battery+heavy");
            tc.verifyEqual(rap.weakFamilies(s,20),"recall+battery+heavy+oversize");
            s.source = "ai";
            s.why = "Independent description.";
            tc.verifyEqual(rap.weakFamilies(s,20),rap.weakFamilies(tc.S,20));
        end
        function timeCutoffs(tc)
            [levels,triple] = times(tc.S,tc.X.baseline.metrics);
            tc.verifyEqual(levels,[0 1 1 1 0 1 1]);
            tc.verifyEqual(triple,[false false false true false false false]);
        end
        function severeFirst(tc)
            a = rap.weakMetrics(struct(),"rap:WarehouseStalled");
            b = rap.weakMetrics(struct(),"rap:Check");
            tc.verifyEqual([a.rank b.rank],[3 4]);
            g = rap.weakGrade(a,b,tc.S);
            tc.verifyEqual(g.key,"runtime-rap:Check|warehouse|reference");
            tc.verifyEqual(g.side,"reference");
            g = rap.weakGrade(b,b,tc.S);
            tc.verifyEqual(g.side,"challenge");
            tc.verifyEqual(g.level,4);
        end
        function witnesses(tc)
            before = tc.X.baseline.data;
            [bad,names] = damaged(before);
            tc.verifyEqual(names,["loss" "duplicate" "collision" "recalledShipment" "trafficAudit" ...
                "islandAudit" "inventoryAudit" "armAudit" "requestCount" "eventCount" ...
                "terminalCustody" "withdrawnShipment" "pending" "horizon" "quiet3600" "moving3600" ...
                "excessHandoff"]);
            tc.verifyEqual(bad,[4*ones(1,12) 3*ones(1,4) 2]);
        end
        function necessity(tc)
            x = tc.X.baseline.data;
            tc.verifyEqual(necessary(x),[2 0 2 0 2 0 2]);
        end
        function deletion(tc)
            s = rap.weakFreeze(tc.S,1);
            [x,p,n,total] = rap.weakReduce(s,@(q)~isempty(q.heavy));
            tc.verifyEqual(p,[1 1 1 1]);
            tc.verifyEqual([n total],[0 4]);
            tc.verifyEqual(x.boxes,1);
            tc.verifyEqual(x.heavy,[1 1]);
            tc.verifyEqual(x.fixed.rows,[268 200 160 20 18]);
            tc.verifyEqual(x.fixed.ranks,2);
            [in,~,plan] = rap.weakInput(x,1,false);
            tc.verifyEqual(plan.ranks,2);
            tc.verifyEqual(in.dueS,7200);
            tc.verifyEqual(in.order.boxes.boxId,"O01-001");
            tc.verifyError(@()rap.weakReduce(s,@(q)isempty(q.heavy)),'rap:WeakReduction');
        end
        function retainedDurations(tc)
            file = fullfile(fileparts(tc.File),'e6_minimized.json');
            controls = jsondecode(fileread(file,Encoding="UTF-8"));
            tc.verifyEqual(minimized(controls.cases),[46 126 352 2251 271]);
        end
        function lastPass(tc)
            s = rap.weakFreeze(tc.S,1);
            [x,p,n,tried] = rap.weakReduce(s,@(v)sum(v.boxes)>=2 && ~isempty(v.recalls));
            tc.verifyEqual(p,[2 4]);
            tc.verifyEqual([n tried],[3 9]);
            tc.verifyEqual(x.recalls,[1 1 11]);
            tc.verifyEqual(x.fixed.rows,[311 192 137 3 12;268 200 160 20 18]);
        end
    end
end

function totals = minimized(cases)
totals = zeros(1,5);
seen = strings(1,0);
for k = 1:numel(cases)
    q = cases(k);
    id = string(q.name);
    [s,why,~,n] = rap.scenarioPanel(id);
    assert(why=="" && ~any(seen==string(q.key)),'test:E6Roster','Missing or repeated witness.');
    seen(end+1) = string(q.key);
    x = rap.weakFreeze(s,n);
    for j = reshape(q.path,1,[])
        options = rap.weakChildren(x);
        x = options{j};
    end
    assert(isequal(x.boxes,reshape(q.boxes,1,[])) && isequal(x.fixed.ranks,reshape(q.ranks,1,[])) && ...
        numel(rap.weakChildren(x))==q.last && sum(q.path)+q.last==q.attempts, ...
        'test:E6Minimal','Changed reduction %s.',id);
    v = rap.weakCase(x,n);
    g = v.grade;
    assert(g.level==q.level && g.key==string(q.key) && g.finishS==q.finishS && g.baseS==q.baseS && ...
        g.finishS>=2*g.baseS && g.baseS>0,'test:E6Duration','Changed observation %s.',id);
    totals = totals+[1 sum(x.boxes) numel(q.path) q.attempts q.last];
end
end

function v = diagnose(s)
v = "ok";
try
    rap.validateScenario(s);
catch ex
    assert(strcmp(ex.identifier,'rap:ScenarioFormat'));
    v = string(ex.message);
end
end

function v = admissionDamage(s)
a = s;
a.why = " ";
v = diagnose(a);
a = s;
a.other = 1;
v(end+1) = diagnose(a);
a = s;
a.sizeMm(1) = 350;
v(end+1) = diagnose(a);
a = s;
a.heavy = [1 2];
v(end+1) = diagnose(a);
a = s;
a.recalls = [1 1 11;1 1 12];
v(end+1) = diagnose(a);
a = s;
a.mode = "stock";
v(end+1) = diagnose(a);
a = s;
a.changes = struct('order',1,'timeS',1,'kind',"drop",'value',2);
v(end+1) = diagnose(a);
a = s;
a.stops = [3 0 1];
v(end+1) = diagnose(a);
a = s;
a.stops = [1 0 1;1 1 10];
v(end+1) = diagnose(a);
a = s;
a.failures = struct('unit',"K8",'startS',0,'lengthS',-1);
v(end+1) = diagnose(a);
end

function v = lexicalDamage(file)
v = strings(1,7);
source = fileread(file);
from = {'"fleet":2','"fleet":2','"fleet":2','"fleet":2','[1,2]','[[1,1,11]]','"urgent":[]'};
to = {'"fleet":2.0','"fleet":2,"fleet":2','"fleet":[2]','"fleet":true','[[1,2]]','[1,1,11]','"urgent":null'};
folder = fullfile(fileparts(fileparts(fileparts(file))),'out');
if ~isfolder(folder)
    mkdir(folder);
end
for i = 1:numel(v)
    name = [tempname(folder) '.json'];
    f = fopen(name,'wb');
    assert(f>=0);
    fprintf(f,'%s',strrep(source,from{i},to{i}));
    fclose(f);
    guard = onCleanup(@()delete(name));
    try
        rap.readScenario(name);
    catch ex
        assert(strcmp(ex.identifier,'rap:ScenarioFormat'));
        v(i) = string(ex.message);
    end
    clear guard
end
end

function v = stringStatus(s,t)
v = strings(size(t));
s.fleet = 1;
for i = 1:numel(t)
    s.failures = struct('unit',"R1",'startS',0,'lengthS',t(i));
    v(i) = diagnose(s);
end
end

function cells = roads(s)
cells = zeros(6,2);
for i = 1:6
    s.closures = [i 90 3];
    [~,opts] = rap.weakInput(s,1,false);
    cells(i,:) = opts.closures.cells;
end
end

function [v,w] = times(s,b)
a = b;
b.finishS = 100;
f = [199 200 299 300 199 199 199];
quiet = [0 0 0 0 1799 1800 1801];
v = zeros(size(f));
w = false(size(f));
for i = 1:numel(f)
    a.finishS = f(i);
    a.quietS = quiet(i);
    g = rap.weakGrade(a,b,s);
    v(i) = g.level;
    w(i) = g.triple;
end
end

function [v,w] = damaged(d)
x = repmat({d},1,17);
x{1}.checks.lost = 1;
x{2}.ids(2) = d.ids(1);
x{3}.checks.collisions = 1;
x{4}.requests = struct('boxId',d.ids(1));
x{5}.checks.traffic = "collision";
x{6}.checks.island = "transfer";
x{7}.checks.issues = "lost";
x{8}.checks.unstable = 1;
x{9}.choices = ones(1,8);
x{10}.events(end) = [];
x{11}.states(1) = "Stored";
x{12}.report.changes = struct('kept',strings(0,1),'dropped',d.ids(1));
for k = 1:4
    x{k+12}.progress.flags(k) = true;
end
x{17}.where(1) = "HOLD";
x{17}.states(1) = "OnPallet";
v = zeros(size(x));
w = strings(size(v));
for j = 1:numel(v)
    a = rap.weakMetrics(x{j},"");
    v(j) = a.rank;
    w(j) = a.test;
    fprintf('E6 mutation %d L%d %s\n',j,a.rank,a.test);
end
end

function v = necessary(d)
b = d.ids(1);
d.where(1) = "HOLD";
d.states(1) = "OnPallet";
d.events(end) = "1|90|Rescue|R2|||||";
alarm = d;
alarm.report.faults = struct('held',b,'handling',"90|R2|"+b+"|HOLD");
bad = alarm;
bad.events(end) = "1|90|Rescue|R1|||||";
cart = d;
cart.events(end-1) = "1|89|Collect|E1|"+b+"|D|||";
cart.events(end) = "2|90|Convey|E1||D|||handedToHuman";
label = cart;
label.labels = struct('boxId',b);
arm = d;
arm.events(end) = "2|90|Recall|A1||P|||handedToHuman";
proof = arm;
proof.calls = {struct('palletId',"P",'members',b,'outcome',"handedToHuman",'same',true,'issues',[])};
proof.checks.replayed = 1;
v = cellfun(@rankOf,{d,alarm,bad,label,cart,proof,arm});
end

function rank = rankOf(d)
a = rap.weakMetrics(d,"");
rank = a.rank;
end
