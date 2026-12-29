classdef propertyTest < matlab.unittest.TestCase
    % Pair two physical runs, then inspect existing evidence without any new policy.
    properties
        Original
        Variant
        Facts
        Used
    end
    methods (Static)
        function [A,B,used] = evaluate(m,row)
            if row.index>0
                checkDraw(m,row);
            end
            [in,o] = twoArmTest.decodeCase(row.original);
            A = checked(m,in,o,row.original);
            [other,q] = transform(in,o,string(row.kind),row.value);
            verifyInputs(other,q,row.variant);
            B = checked(m,other,q,row.variant);
            used = false;
            if string(row.kind)=="spare"
                used = observed(m,other,q,B);
            end
        end

        function facts = compare(m,row)
            [a,b,used] = propertyTest.evaluate(m,row);
            facts = rap.propertyPair(string(row.kind),row.value,a,b,used);
            assert(isequal(facts,row.facts(:).'),'test:PropertyFacts','Unexpected totals.');
        end
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(here));
            data = jsondecode(fileread(fullfile(here,'fixtures','properties.json')));
            [tc.Original,tc.Variant,tc.Facts,tc.Used] = exampleRuns(data);
        end
    end
    methods (Test)
        function handTimeline(tc)
            tc.verifyEqual([tc.Original{1}.log.timeS],[1 10 28 38 62 64 82 112 142 1200 1260 1800]);
            tc.verifyEqual([tc.Variant{1}.log.timeS],[1200 1800 1801 1810 1828 1838 1862 1864 1882 1912 1942 3000 3060 3600]);
            tc.verifyEqual(tc.Facts(1,1:4),[0 1 12 14]);
            tc.verifyEqual(tc.Facts(2,9:10),[200 0]);
        end

        function handShelf(tc)
            s = tc.Original{3};
            tc.verifyEqual([s.log.timeS],[10 28 38 51 93 400 442 458 478 480 498 528 558 1200 1260 1800]);
            tc.verifyEqual(s.log(5).place,"K1-01-1");
            tc.verifyEqual(tc.Facts(3,13),1);
            tc.verifyFalse(tc.Used(3));
        end

        function rotation(tc)
            tc.verifyEqual(tc.Original{4}.ids,["C1-001" "C1-002"]);
            tc.verifyEqual(tc.Variant{4}.ids,["C1-002" "C1-001"]);
            tc.verifyEqual([tc.Variant{4}.boxes.weightKg],[4 5]);
            tc.verifyEqual(tc.Variant{4}.jobs(1).boxId,"C1-002");
            tc.verifyEqual(tc.Facts(5,11),1);
        end

        function activeAddress(tc)
            a = tc.Original{10};
            b = tc.Variant{10};
            tc.verifyTrue(tc.Used(10));
            tc.verifyEqual(a.log(10).place,"K2-01-1");
            tc.verifyEqual(b.log(10).place,"K3-01-1");
            tc.verifyEqual([a.log(10).timeS b.log(10).timeS],[111 102]);
            tc.verifyError(@() rap.propertyPair("spare",1,a,b,true),'rap:PropertySlot');
            tc.verifyError(@() rap.propertyPair("spare",1,a,b,false),'rap:PropertySlot');
            tc.verifyError(@() rap.propertyPair("spare",1,tc.Original{3},tc.Variant{3},true),'rap:PropertySlot');
        end

        function seeded(tc)
            tc.verifyEqual(tc.Facts(5:9,1:2),[1 1;0 1;1 1;1 1;1 1]);
            tc.verifyEqual(tc.Facts(9,12),2);
            tc.verifyEqual(tc.Facts(7,13),2);
            tc.verifyLessThan(tc.Facts(8,10),tc.Facts(8,9));
        end

        function secondDeparture(tc)
            tc.verifyEqual(tc.Facts(11,1:4),[0 1 18 24]);
            tc.verifyEqual(tc.Facts(11,7:10),[3600 9000 2000 2000]);
            tc.verifyEqual([tc.Variant{11}.log(1:6).timeS],[1200 1800 3000 3600 4800 5400]);
            tc.verifyEqual([tc.Variant{11}.log(end-2:end).timeS],[8400 8460 9000]);
        end

        function corruptEvent(tc)
            b = tc.Variant{4};
            b.log(2).boxId = "C1-999";
            tc.verifyError(@() rap.propertyPair("rename",1,tc.Original{4},b,false),'rap:PropertyEvent');
        end

        function corruptCalendar(tc)
            b = tc.Variant{1};
            a = tc.Original{1};
            b.log(1).eventId = "ev-000001";
            tc.verifyError(@() rap.propertyPair("clock",1800,a,b,false),'rap:PropertyClock');
            tc.verifyError(@() rap.propertyPair("clock",1799,a,tc.Variant{1},false),'rap:PropertyClock');
            b = tc.Variant{1};
            b.log(3).eventId = "ev-1";
            tc.verifyError(@() rap.propertyPair("clock",1800,a,b,false),'rap:PropertyClock');
            b = tc.Variant{1};
            b.log(7).timeS = b.log(7).timeS+1;
            tc.verifyError(@() rap.propertyPair("clock",1800,a,b,false),'rap:PropertyEvent');
        end

        function corruptMotion(tc)
            b = tc.Variant{1};
            b.paths{1}(700,2) = 2;
            tc.verifyError(@() rap.propertyPair("clock",1800,tc.Original{1},b,false),'rap:PropertyTrack');
            b = tc.Variant{3};
            b.jobs(1).assignedS = b.jobs(1).assignedS+1;
            tc.verifyError(@() rap.propertyPair("spare",1,tc.Original{3},b,false),'rap:PropertyJob');
        end

        function corruptPlacement(tc)
            b = tc.Variant{4};
            b.deckLog(1).boxes(1).xyzMm(1) = 1;
            tc.verifyError(@() rap.propertyPair("rename",1,tc.Original{4},b,false),'rap:PropertyDeck');
            b = tc.Variant{4};
            b.boxes(1).weightKg = b.boxes(1).weightKg+1;
            tc.verifyError(@() rap.propertyPair("rename",1,tc.Original{4},b,false),'rap:PropertyLedger');
        end

        function corruptRecallAndLabel(tc)
            b = tc.Variant{5};
            b.requests(1).endedS = b.requests(1).endedS+1;
            tc.verifyError(@() rap.propertyPair("rename",1,tc.Original{5},b,false),'rap:PropertyRequest');
            b = tc.Variant{9};
            b.problems(1).timeS = b.problems(1).timeS+1;
            tc.verifyError(@() rap.propertyPair("labels",1,tc.Original{9},b,false),'rap:PropertyProblem');
        end

        function corruptDeadline(tc)
            b = tc.Variant{2};
            b.orders(1).dueS = 1951;
            tc.verifyError(@() rap.propertyPair("due",350,tc.Original{2},b,false),'rap:PropertyReport');
            tc.verifyError(@() rap.propertyPair("unknown",1,tc.Original{2},b,false),'rap:PropertyInput');
        end
    end
end

function [a,b,facts,seen] = exampleRuns(data)
m = rap.warehouseMap("islands");
rows = [data.examples(:);data.panel(:)];
facts = zeros(numel(rows),13);
seen = false(1,numel(rows)+1);
for k = 1:numel(rows)
    d = rows(k);
    [a{k},b{k},seen(k)] = propertyTest.evaluate(m,d);
    facts(k,:) = rap.propertyPair(string(d.kind),d.value,a{k},b{k},seen(k));
    assert(isequal(d.facts(:).',facts(k,:)),'test:PropertyFacts','Hand example %d.',k);
end
extra = rows(4);
extra.kind = 'spare';
extra.variant = data.active;
[a{10},b{10},seen(10)] = propertyTest.evaluate(m,extra);
[a{11},b{11},seen(11)] = propertyTest.evaluate(m,data.lateShift);
facts(11,:) = rap.propertyPair("clock",data.lateShift.value,a{11},b{11},seen(11));
assert(isequal(facts(11,:),data.lateShift.facts(:).'),'test:PropertyFacts','Two-cycle control.');
end

function w = checked(m,in,o,r)
w = rap.runWarehouse(m,in,o);
r.report.doorArms = reshape(r.report.doorArms,1,[]);
r.report.rackArms = reshape(r.report.rackArms,1,[]);
twoArmTest.checkCase(m,r,w,in,o);
issues = rap.auditIslands(w.map,in,o.recalls,o.labels,w);
assert(isempty(issues),'test:PropertyAudit','Unexpected replay finding: %s',join(issues,", "));
end

function used = observed(m,in,o,expected)
% Observe reservation occupancy at every external step and batch decision.
w = rap.openWarehouse(m,in,o);
slot = w.slotCount;
used = w.shelf(slot)~=0;
while ~isempty(w.events)
    times = [w.events.timeS];
    now = min(times);
    assert(now<=m.time.limitS,'test:PropertyClock','Horizon exceeded.');
    batch = rap.sortEvents(w.events(times==now));
    w.events(times==now) = [];
    for e = batch
        w = rap.applyWarehouse(w,e);
        used = used || w.shelf(slot)~=0;
    end
    w = rap.decideWarehouse(w);
    used = used || w.shelf(slot)~=0;
end
assert(isequaln(w.log,expected.log) && isequaln(w.jobs,expected.jobs) && ...
    isequaln(rap.robotTracks(w),expected.paths),'test:PropertyAudit','Observation changed the run.');
end

function [in,o] = transform(in,o,kind,value)
switch kind
    case "rename"
        source = strings(1,0);
        dest = source;
        for k = 1:numel(in)
            boxes = in(k).order.boxes;
            source = [source [boxes.boxId]];
            for j = 1:numel(boxes)
                label = boxes(mod(j,numel(boxes))+1).boxId;
                in(k).order.boxes(j).boxId = label;
                dest(end+1) = label;
            end
        end
        plan = o.planner;
        o.planner = @(x) rotated(plan,x,source,dest);
        for k = 1:numel(o.recalls)
            o.recalls(k).boxId = dest(source==o.recalls(k).boxId);
        end
        for k = 1:numel(o.labels)
            o.labels(k).boxId = dest(source==o.labels(k).boxId);
        end
    case {"clock","due"}
        for k = 1:numel(in)
            in(k).dueS = in(k).dueS+value;
            if kind=="clock"
                in(k).arrivalS = in(k).arrivalS+value;
                in(k).knownS = in(k).knownS+value;
            end
        end
        if kind=="clock"
            for k = 1:numel(o.recalls)
                o.recalls(k).timeS = o.recalls(k).timeS+value;
            end
            if ~isempty(o.stops)
                o.stops(:,2) = o.stops(:,2)+value;
            end
        end
    case "spare"
        o.slotCount = o.slotCount+1;
    case "labels"
        o.labels = o.labels(end:-1:1);
    otherwise
        error('test:PropertyInput','Unknown property.');
end
end

function out = rotated(planner,x,source,dest)
for j = 1:numel(x.boxes)
    x.boxes(j).boxId = source(dest==x.boxes(j).boxId);
end
out = planner(x);
for j = 1:numel(out.placements)
    out.placements(j).boxId = dest(source==out.placements(j).boxId);
end
for j = 1:numel(out.pallets)
    [ok,idx] = ismember(out.pallets(j).boxIds,source);
    assert(all(ok));
    out.pallets(j).boxIds = dest(idx);
end
end

function verifyInputs(in,o,r)
% Compare physical rows by label even when the reference numbers them differently.
[ref,opts] = twoArmTest.decodeCase(r);
assert(numel(in)==numel(ref) && o.robots==opts.robots && o.slotCount==opts.slotCount && ...
    isequaln(o.stops,opts.stops) && isequaln(o.labels,opts.labels) && isequaln(o.recalls,opts.recalls), ...
    'test:PropertyInput','Different changed conditions.');
for k = 1:numel(in)
    a = in(k);
    b = ref(k);
    assert(a.order.orderId==b.order.orderId && a.knownS==b.knownS && a.dueS==b.dueS);
    left = a.order.boxes;
    [ok,ids] = ismember([left.boxId],[b.order.boxes.boxId]);
    assert(all(ok) && numel(unique(ids))==numel(b.order.boxes));
    right = b.order.boxes(ids);
    assert(isequal(a.arrivalS,b.arrivalS(ids)) && ...
        isequal([left.lengthMm left.widthMm left.heightMm left.weightKg], ...
        [right.lengthMm right.widthMm right.heightMm right.weightKg]),'test:PropertyInput','Changed physical lot.');
end
end

function checkDraw(m,row)
% Check the generator from the shared permutation and case number.
kinds = ["rename" "clock" "spare" "due" "labels"];
index = row.index;
assert(isscalar(index) && ismember(index,1:1000));
k = 1+mod(index-1,numel(kinds));
j = ceil(index/numel(kinds));
kind = kinds(k);
p = rap.seededOrder(512,2027600000+index);
r = row.original;
assert(string(row.kind)==kind && string(r.name)==compose("properties-%04d",index));
orders = 1+mod(p(2),2);
if kind=="due"
    orders = 2;
end
n = 2+mod(p(3:orders+2),3);
if kind=="labels"
    n(1) = 4;
end
stock = kind=="spare" || mod(j,4)==0;
early = ~stock && mod(j,3)==0 && kind~="labels";
first = 10+mod(p(5),60);
step = 3+mod(p(6),16);
[~,sequence] = sort(p(31:30+sum(n)));
arrival = first+step*(sequence-1);
robots = 1+mod(p(1),size(m.robots,1));
blocks = numel(m.rackIn);
cap = blocks+mod(p(7),m.slotCount-blocks);
if kind=="spare" && j<=2
    edge = [blocks m.slotCount-1];
    cap = edge(j);
end
assert(r.slotCount==cap && r.robots==robots && numel(r.orders)==orders && numel(r.pallets)==orders);
if mod(j,2)==0
    assert(isequal(r.stops,[1+mod(p(8),robots) first+mod(p(9),100) 1+mod(p(10),105)]));
else
    assert(isempty(r.stops));
end
if early
    assert(numel(r.recalls)==1 && string(r.recalls{1}{1})=="C1-001" && r.recalls{1}{2}==3);
else
    assert(isempty(r.recalls));
end
idx = 0;
for h = 1:orders
    entry = r.orders(h);
    due = m.time.truckS+p(10+h)-250;
    known = h;
    if kind=="due"
        due = m.time.truckS-p(10+h);
    end
    if stock
        known = 400+mod(p(12+h),300);
    end
    id = "C"+string(h);
    assert(string(entry.orderId)==id && entry.knownS==known && entry.dueS==due);
    assert(size(entry.boxes,1)==n(h));
    for b = 1:n(h)
        idx = idx+1;
        fields = p(61+16*(h-1)+4*(b-1)+(0:3));
        expected = [260 180 150 1]+mod(fields,[21 21 31 4]);
        assert(isequal(entry.boxes(b,:),[expected arrival(idx)]));
    end
    members = (1+double(early && h==1):n(h)).';
    layout = [members (0:numel(members)-1).'*290 zeros(numel(members),3)];
    assert(string(r.pallets(h).palletId)==id+"-P01" && isequal(layout,r.pallets(h).boxes));
end
if kind=="labels"
    assert(numel(r.labels)==2 && isequal(string(r.labels{1}(:)).',["C1-001" "mismatch"]) && ...
        isequal(string(r.labels{2}(:)).',["C1-003" "unreadable"]));
elseif mod(j,5)==0 && (~early || n(1)>2)
    issue = "mismatch";
    if mod(j,10)==0
        issue = "unreadable";
    end
    assert(numel(r.labels)==1 && isequal(string(r.labels{1}(:)).',["C1-002" issue]));
else
    assert(isempty(r.labels));
end
amounts = [1 m.time.truckS*(1+mod(j-1,3)) 1 1+p(15) 1];
assert(row.value==amounts(k),'test:PropertyInput','Unexpected increment.');
end
