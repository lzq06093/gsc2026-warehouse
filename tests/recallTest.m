classdef recallTest < matlab.unittest.TestCase
    % Synthetic orders and event traces only. No safety or motion simulation.
    properties
        Ref
        Six
    end
    methods (TestClassSetup)
        function loadExamples(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Ref = jsondecode(fileread(fullfile(here,'fixtures','recall_expected.json'),Encoding="UTF-8"));
            tc.Six = fixedScene(1:6);
        end
    end

    methods (Static)
        function stats = accessGraph()
            stats = graph(fixedScene([5 6]),true);
        end
    end

    methods (Test)
        function priorityAndIds(tc)
            events = eventList();
            ordered = rap.sortEvents(events);
            tc.verifyEqual([ordered.eventId],compose("ev-%06d",[9 2 10 3 1]));
            tc.verifyEqual(rap.sortEvents(events.'),ordered.');
            tc.verifyEmpty(rap.sortEvents(events([])));
            tc.verifyEqual(fullPriority(),["TaskCompletion" "SafetyGateRejection" "RobotFailure" ...
                "AisleClosure" "RobotRecovery" "AisleReopening" "LowBattery" "BoxArrival" ...
                "RecallRequest" "OrderChange" "OrderArrival"]);
        end

        function badEnvelopeAndOrder(tc)
            ev = eventList();
            tc.verifyError(@() rap.sortEvents([ev ev]),'rap:EventOrder');
            tc.verifyError(@() rap.sortEvents(change(ev(1),'eventId',"ev-00001")),'rap:EventInput');
            tc.verifyError(@() rap.sortEvents(change(ev(1),'eventId',"ev-00X001")),'rap:EventInput');
            tc.verifyError(@() rap.sortEvents([ev ev change(ev(1),'timeS',NaN)]),'rap:EventInput');
            tc.verifyError(@() rap.sortEvents(rmfield(ev,'payload')),'rap:EventInput');
            tc.verifyError(@() rap.sortEvents(1:5),'rap:EventInput');
        end

        function recallEdges(tc)
            tc.verifyEqual(rap.recallTargets("None","system"),"Requested");
            tc.verifyEqual(rap.recallTargets("Requested","system"),["InProgress" "HandedToHuman"]);
            tc.verifyEqual(rap.recallTargets("InProgress","system"),["Completed" "HandedToHuman"]);
            tc.verifyEmpty(rap.recallTargets("HandedToHuman","system"));
            tc.verifyEmpty(rap.recallTargets("Completed","system"));
            tc.verifyEmpty(rap.recallTargets("None","human"));
            tc.verifyEmpty(rap.recallTargets("Requested","human"));
            tc.verifyEmpty(rap.recallTargets("InProgress","human"));
            tc.verifyEqual(rap.recallTargets("HandedToHuman","human"),"Completed");
            tc.verifyEmpty(rap.recallTargets("Completed","human"));
        end

        function auditedInitialization(tc)
            s = tc.Six;
            L = s.initial;
            tc.verifyEmpty(rap.validateLedger(L));
            tc.verifyEqual(fieldnames(L),{'timeS';'boxes';'pallets';'activePalletId'; ...
                'requestIds';'bufferIds';'events'});
            tc.verifyEqual([L.boxes.boxId],[s.order.boxes.boxId]);
            tc.verifyEqual(vertcat(L.boxes.positionMm),s.xyz);
            tc.verifyEqual([L.boxes.positionFrame],repmat("Pallet",1,6));
            tc.verifyEqual([L.boxes.rotationDeg],zeros(1,6));
            tc.verifyFalse(any([L.pallets.needsHuman]));
            tc.verifySize(rap.recallTasks(L),[1 0]);
            tc.verifyEqual(countVector(L),zeros(1,8));
            plan = s.plan;
            plan.pallets(1).totalWeightKg = 0;
            tc.verifyError(@() rap.makeLedger(s.order,plan),'rap:InvalidPlan');
        end

        function simultaneousRequests(tc)
            runs = checkExamples(tc.Six,tc.Ref.examples);
            tc.verifyEqual([runs.bufferMoves],[2 0 1 1 2]);
            tc.verifyEqual(string({runs.sequence}), ...
                ["B4 B3 E1 R1 P3 P4 C1" "E4 R4 C1" "E4 R4 B3 E1 R1 P3 C1" ...
                "B4 E3 R3 E1 R1 P4 C1" "E6 R6 E5 R5 C2 B4 B3 E1 R1 P3 P4 C1"]);
            L = runs(5).last;
            tc.verifyEqual([L.events(1:3).outcome],["started" "waiting" "started"]);
            tc.verifyEmpty(L.pallets(2).boxIds);
            tc.verifyEqual([L.pallets(2).totalWeightKg L.pallets(2).topMm],[0 0]);
            tc.verifyError(@() rap.applyEvent(L,action(tc.Six,'L2',99)),'rap:IllegalTask');
        end

        function rejectionAndHandoff(tc)
            [L,history] = replay(tc.Six,tc.Ref.handoff);
            tc.verifyEqual([L.events(2:4).outcome],["handedToHuman" "started" "duplicate"]);
            tc.verifyEqual(L.events(6).outcome,"rejected");
            tc.verifyEqual(L.events(7).outcome,"handedToHuman");
            p = history{7}.pallets(1);
            tc.verifyEqual(p.boxIds,tc.Six.ids(1:3));
            tc.verifyTrue(p.needsHuman);
            tc.verifyEqual([p.totalWeightKg p.topMm],[28 400]);
            tc.verifyEqual(history{7}.bufferIds,tc.Six.ids(4));
            tc.verifyEqual(history{11}.activePalletId,p.palletId);
            tc.verifyEqual(taskTokens(history{11}),"P3P4");
            tc.verifyEqual(L.pallets(1).boxIds,tc.Six.ids(2:4));
            tc.verifyEqual([L.pallets(1).totalWeightKg L.pallets(1).topMm],[24 600]);
            tc.verifyEqual(countVector(L),[2 0 1 1 0 2 2 1]);
            tc.verifyEqual(L.boxes(6).recallState,"HandedToHuman");
            tc.verifyEqual(L.boxes(6).state,"Shipped");
        end

        function independentTraces(tc)
            [steps,visited] = randomTraces(tc.Ref.trials);
            tc.verifyGreaterThanOrEqual(numel(steps),40);
            tc.verifyGreaterThanOrEqual(min(steps),20);
            tc.verifyEqual(visited,["BLORST" "CLOS" "CHINQ"]);
        end

        function loadRejectionTraces(tc)
            steps = randomTraces(tc.Ref.loads);
            tc.verifyGreaterThanOrEqual(numel(steps),10);
            tc.verifyGreaterThanOrEqual(min(steps),20);
        end

        function loadRefusalHistory(tc)
            s = tc.Six;
            busy = follow(s,{'Q1','XL2','FL2'});
            tc.verifyEqual(busy.activePalletId,s.pids(1));
            tc.verifyEqual([busy.events(2:3).outcome],["rejected" "handedToHuman"]);
            tc.verifyTrue(busy.pallets(2).needsHuman);
            tc.verifyTrue(all(loadDamage(s)));
            waiting = follow(s,{'Q1','Q5'});
            tc.verifyError(@() rap.applyEvent(waiting,action(s,'FL2',3)),'rap:IllegalTask');
            tc.verifyError(@() rap.applyEvent(busy,action(s,'XL2',4)),'rap:IllegalTask');
            tc.verifyError(@() rap.applyEvent(busy,action(s,'FL1',4)),'rap:IllegalTask');
            empty = follow(s,{'Q5','Q6','E6','R6','E5','R5','C2'});
            tc.verifyError(@() rap.applyEvent(empty,action(s,'FL2',8)),'rap:IllegalTask');
        end

        function exhaustiveTwoBoxes(tc)
            stats = graph(fixedScene([5 6]));
            tc.verifyEqual(stats,[125 438 2856 125]);
            tc.verifyEqual(stats,tc.Ref.graphs(1,:));
        end

        function independentRecallAverage(tc)
            [cost,counts,actual] = allSubsets(fixedScene(1:4));
            tc.verifyEqual(counts,tc.Ref.counts(:).');
            tc.verifyEqual(cost,0.411044,'AbsTol',1e-12);
            tc.verifyEqual(cost,actual,'AbsTol',1e-12);
        end

        function legalAlternativesAndPose(tc)
            s = stackScene([10 11 10 11 20]);
            L = follow(s,{'Q1','Q2'});
            tc.verifyEqual(taskTokens(L),"B4B3");
            L = step(L,action(s,'B3',3));
            tc.verifyEqual(taskTokens(L),"E1");
            L = step(L,action(s,'Q3',4));
            tc.verifyEqual(taskTokens(L),"E3");
            L = follow(tc.Six,{'Q1','B4','B3','E1','R1'});
            tc.verifyEqual(taskTokens(L),"P3P4");
            e = action(tc.Six,'P4',6);
            e.payload.xyzMm = [13 18 23];
            e.payload.rotationDeg = 90;
            L = step(L,e);
            tc.verifyEqual(L.boxes(4).positionMm,[13 18 23]);
            tc.verifyEqual(L.boxes(4).rotationDeg,90);
            tc.verifyEqual(L.pallets(1).boxIds,tc.Six.ids([2 4]));
            tc.verifyEqual(taskTokens(L),"P3");
        end

        function openBeforeQueued(tc)
            s = stackScene([10 10 20 30 30]);
            L = follow(s,{'Q1','Q3','Q4','FB2','b2','e1','r1','u1'});
            tc.verifyEqual(L.activePalletId,s.pids(2));
            tc.verifyEqual(L.pallets(1).state,"Open");
            tc.verifyEqual(L.boxes(4).recallState,"Requested");
            tc.verifyEqual(taskTokens(L),"E3");
            L = step(L,action(s,'E3',9));
            L = step(L,action(s,'R3',10));
            L = step(L,action(s,'C2',11));
            tc.verifyEqual(L.activePalletId,s.pids(1));
            tc.verifyEqual(taskTokens(L),"P2");
            L = step(L,action(s,'P2',12));
            L = step(L,action(s,'C1',13));
            tc.verifyEqual(L.activePalletId,s.pids(3));
            tc.verifyEqual(taskTokens(L),"B5");
            L = step(L,action(s,'Q1',14));
            tc.verifyEqual(L.events(end).outcome,"duplicate");
            tc.verifyEqual(L.boxes(1).recallState,"Completed");
        end

        function indirectAndManualBuffer(tc)
            s = tc.Six;
            L = follow(s,{'Q2'});
            % Box 4 touches box 2 only at its edge, but blocks it through box 3.
            tc.verifyEqual(taskTokens(L),"B4");
            L = step(L,action(s,'B4',2));
            L = step(L,action(s,'FB3',3));
            L = step(L,action(s,'Q4',4));
            tc.verifyEqual(L.events(end).outcome,"handedToHuman");
            tc.verifyError(@() rap.applyEvent(L,action(s,'p4',5)),'rap:IllegalTask');
            tc.verifyError(@() rap.applyEvent(L,action(s,'e2',5)),'rap:IllegalTask');
            L = step(L,action(s,'e4',5));
            tc.verifyEmpty(L.bufferIds);
            L = step(L,action(s,'r4',6));
            tc.verifyEqual(countVector(L),[2 0 1 0 1 1 1 0]);
            tc.verifyError(@() rap.applyEvent(L,action(s,'u1',7)),'rap:IllegalTask');
        end

        function eventErrorPrecedence(tc)
            codes = errorCases(tc.Six);
            tc.verifyTrue(all(codes));
            tc.verifyGreaterThanOrEqual(numel(codes),25);
        end

        function ledgerContradictions(tc)
            detected = corruptions(tc.Six);
            tc.verifyTrue(all(detected));
            tc.verifyGreaterThanOrEqual(numel(detected),40);
        end
    end
end

function value = change(value,name,new)
value.(name) = new;
end

function events = eventList()
order = [3 1 10 2 9];
types = ["RecallRequest" "OrderArrival" "TaskCompletion" "TaskCompletion" "LowBattery"];
events = struct('eventId',{},'timeS',{},'type',{},'payload',{});
for j = 1:5
    events(j) = envelope(order(j),5-double(j == 5),types(j),struct());
end
end

function types = fullPriority()
c = rap.config();
for i = 1:numel(c.eventTypes)
    e(i) = envelope(i,5,c.eventTypes(i),struct());
end
sorted = rap.sortEvents(e);
types = [sorted.type];
end

function s = fixedScene(selected)
xyz = [0 0 0;600 0 0;200 0 200;200 0 400;0 0 0;0 0 300];
dims = [600 400 200 10;600 400 200 10;800 400 200 8; ...
    400 400 200 6;600 400 300 9;600 400 200 7];
owner = [1 1 1 1 2 2];
group = owner(selected);
s = scene(dims(selected,:),xyz(selected,:),group-min(group)+1);
end

function s = stackScene(layout)
layout = layout(:).';
n = numel(layout);
xyz = zeros(n,3);
for j = 1:n
    xyz(j,:) = [500*mod(layout(j),10) 0 100*nnz(layout(1:j-1) == layout(j))];
end
s = scene([repmat([400 300 100],n,1) (1:n).'],xyz,floor(layout/10));
end

function s = scene(dims,xyz,owner)
n = size(dims,1);
data = struct('orderId',"SYN",'destination',"Test",'boxCount',n,'firstBox',1, ...
    'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',dims(:,1:3),'weightKg',dims(:,4));
order = rap.makeOrder(data,"SYN",1,0.03);
ids = [order.boxes.boxId];
pids = compose("SYN-P%02d",1:max(owner));
for i = 1:n
    placements(i) = struct('boxId',ids(i),'palletId',pids(owner(i)), ...
        'sequence',nnz(owner(1:i) == owner(i)),'xyzMm',xyz(i,:),'rotationDeg',0);
end
for p = 1:max(owner)
    idx = owner == p;
    pallets(p) = struct('palletId',pids(p),'orderId',"SYN",'state',"Closed",'boxIds',ids(idx), ...
        'totalWeightKg',sum(dims(idx,4)),'topMm',max(xyz(idx,3)+dims(idx,3)));
end
plan = struct('placements',placements,'pallets',pallets);
initial = rap.makeLedger(order,plan);
check(initial);
s = struct('order',order,'plan',plan,'initial',initial,'xyz',xyz,'ids',ids,'pids',pids,'owner',owner);
end

function e = envelope(k,time,type,payload)
e = struct('eventId',string(sprintf('ev-%06d',k)),'timeS',time,'type',type,'payload',payload);
end

function e = action(s,text,k)
% A single letter and a one-based box or pallet index encode a fixture event.
symbols = '0123456789ABC';
index = find(symbols == text(end),1)-1;
kind = text(end-1);
if kind == 'Q'
    e = envelope(k,k,"RecallRequest",struct('boxId',s.ids(index)));
    return
end
names = ["Buffer" "Extract" "Return" "PlaceBack" "Close" "Load" "Ship" "Release" "MakeRoom"];
name = names('BERPCLSUM' == upper(kind));
if contains("BERPM",upper(kind))
    box = s.ids(index);
    pallet = s.pids(s.owner(index));
else
    box = string(missing);
    pallet = s.pids(index);
end
if numel(text) == 3
    payload = struct('kind',name,'palletId',pallet,'boxId',box,'final',text(1) == 'F','reason',"fixture");
    e = envelope(k,k,"SafetyGateRejection",payload);
else
    actor = "system";
    if isstrprop(kind,'lower')
        actor = "human";
    end
    payload = struct('kind',name,'actor',actor,'palletId',pallet,'boxId',box, ...
        'xyzMm',NaN(1,3),'rotationDeg',NaN);
    if name == "PlaceBack"
        payload.xyzMm = s.xyz(index,:);
        payload.rotationDeg = 0;
    end
    e = envelope(k,k,"TaskCompletion",payload);
end
end

function check(L)
issues = rap.validateLedger(L);
assert(isempty(issues),'test:Ledger','%s',strjoin(issues,newline));
end

function L = step(L,e)
L = rap.applyEvent(L,e);
check(L);
end

function L = follow(s,sequence)
L = s.initial;
for i = 1:numel(sequence)
    L = step(L,action(s,sequence{i},i));
end
end

function vector = countVector(L)
c = rap.recallCounts(L);
vector = [c.requested c.completedBySystem c.completedByHuman c.shippedWithRequest ...
    c.waitingHuman c.bufferMoves c.gateRejections c.duplicates];
end

function text = encode(values,labels,symbols)
[found,k] = ismember(values,labels);
assert(all(found));
text = reshape(symbols(k),1,[]);
end

function [physical,recall,modes] = labels(L)
physical = encode([L.boxes.state],["OnPallet" "InTransit" "Buffered" "Loaded" "Shipped" "Returned"],'OTBLSR');
recall = encode([L.boxes.recallState],["Requested" "None" "HandedToHuman" "Completed" "InProgress"],'QNHCI');
modes = encode([L.pallets.state],["Open" "Closed" "Loaded" "Shipped"],'OCLS');
modes([L.pallets.needsHuman]) = 'H';
end

function text = key(L,full)
[loc,rec,mode] = labels(L);
active = find([L.pallets.palletId] == L.activePalletId,1);
if isempty(active)
    active = 0;
end
ids = [L.boxes.boxId];
digits = '123456789ABC';
decks = cell(1,numel(mode));
for p = 1:numel(mode)
    decks{p} = encode(L.pallets(p).boxIds,ids,digits);
end
wanted = L.requestIds;
if ~full
    wanted = wanted(ismember(wanted,ids(rec == 'Q' | rec == 'I')));
end
text = strjoin({loc,rec,mode,num2str(active),strjoin(decks,','), ...
    encode(L.bufferIds,ids,digits),encode(wanted,ids,digits)},'|');
end

function text = taskTokens(L)
tasks = rap.recallTasks(L);
assert(isrow(tasks) && isequal(fieldnames(tasks),{'kind';'palletId';'boxId'}));
text = "";
for t = tasks
    code = encode(t.kind,["Buffer" "Extract" "Return" "PlaceBack" "Close"],'BERPC');
    assert(t.palletId == L.activePalletId);
    if code == 'C'
        assert(ismissing(t.boxId));
        digit = encode(t.palletId,[L.pallets.palletId],'123');
    else
        digit = encode(t.boxId,[L.boxes.boxId],'123456789ABC');
    end
    text = text+string([code digit]);
end
end

function [L,states,coverage] = replay(s,steps,simultaneous)
if nargin < 3
    simultaneous = false;
end
L = s.initial;
states = cell(1,numel(steps));
coverage = {'O','C','N'};
outcomes = ["done" "started" "waiting" "duplicate" "rejected" "handedToHuman"];
for i = 1:numel(steps)
    row = char(steps{i});
    f = strsplit(row,'|','CollapseDelimiters',false);
    e = action(s,f{1},i);
    if simultaneous && e.type == "RecallRequest"
        e.timeS = 0;
    end
    before = L;
    if simultaneous && e.type == "TaskCompletion"
        assert(startsWith(taskTokens(L),f{1}));
    end
    L = step(L,e);
    states{i} = L;
    log = L.events(end);
    assert(isequaln(log.boxId,e.payload.boxId));
    assert(isequaln(L.events(1:end-1),before.events) && log.eventId == e.eventId && ...
        log.type == e.type && log.timeS == e.timeS && L.timeS == e.timeS);
    if e.type == "RecallRequest"
        assert(ismissing(log.kind) && log.actor == "system" && log.boxId == e.payload.boxId);
    else
        assert(log.kind == e.payload.kind && log.palletId == e.payload.palletId);
        if e.type == "TaskCompletion"
            assert(log.actor == e.payload.actor);
        end
    end
    outcome = encode(log.outcome,outcomes,'cswdrh');
    counts = strjoin(string(countVector(L)),",");
    actual = strjoin({f{1},outcome,key(L,true),char(taskTokens(L)),char(counts)},'|');
    assert(strcmp(row,actual),'test:Reference','Step %d expected %s, got %s',i,row,actual);
    [loc,rec,mode] = labels(L);
    coverage{1} = [coverage{1} loc];
    coverage{2} = [coverage{2} strrep(mode,'H','O')];
    coverage{3} = [coverage{3} rec];
    % These traces always put boxes back at their original coordinates.
    on = find(ismember(loc,'OLS'));
    if ~isempty(on)
        assert(isequal(vertcat(L.boxes(on).positionMm),s.xyz(on,:)) && all([L.boxes(on).rotationDeg] == 0));
    end
end
end

function runs = checkExamples(s,examples)
for i = 1:5
    steps = examples{i};
    [L,~] = replay(s,steps,true);
    selected = extractBefore(string(steps),"|");
    selected = selected(~startsWith(selected,"Q"));
    counts = rap.recallCounts(L);
    runs(i) = struct('bufferMoves',counts.bufferMoves,'sequence',char(strjoin(selected(:).'," ")),'last',L);
end
end

function [sizes,visited] = randomTraces(trials)
sizes = zeros(1,numel(trials));
seen = {'','',''};
for j = 1:numel(trials)
    item = trials(j);
    s = stackScene(item.layout);
    assert(numel(s.ids) >= 5 && numel(s.ids) <= 12 && ismember(numel(s.pids),[2 3]));
    sizes(j) = numel(item.steps);
    [~,~,coverage] = replay(s,item.steps);
    for k = 1:3
        seen{k} = unique([seen{k} coverage{k}]);
    end
end
visited = string(seen);
fprintf('V19_TRACES runs=%d steps=%d boxes=%s pallets=%s recalls=%s\n', ...
    numel(trials),sum(sizes),seen{1},seen{2},seen{3});
end

function stats = graph(s,includeAccess)
if nargin == 1
    includeAccess = false;
end
% Complete exploration, including illegal completions and return reachability.
candidates = {'Q1','Q2'};
for k = 'BERPberp'
    candidates(end+1:end+2) = {[k '1'],[k '2']};
end
if includeAccess
    candidates(end+1:end+4) = {'M1','M2','m1','m2'};
end
for k = 'CLSUclsu'
    candidates{end+1} = [k '1'];
end
queue = {s.initial};
keys = {key(s.initial,false)};
links = false(1,1);
terminal = false(1,1);
accepted = 0;
rejected = 0;
i = 1;
while i <= numel(queue)
    L = queue{i};
    p = L.pallets(1);
    terminal(i) = p.state == "Shipped" || (p.state == "Closed" && isempty(p.boxIds));
    events = candidates;
    if p.state == "Closed" && ~isempty(p.boxIds) && ...
            ~any([L.boxes.palletId] == p.palletId & [L.boxes.recallState] ~= "None")
        events{end+1} = 'FL1';
    end
    tasks = char(taskTokens(L));
    for a = 1:2:numel(tasks)
        if ismember(tasks(a),'BEP')
            events{end+1} = ['F' tasks(a:a+1)];
        end
    end
    for a = 1:numel(events)
        e = action(s,events{a},numel(L.events)+1);
        try
            next = rap.applyEvent(L,e);
        catch ex
            assert(strcmp(ex.identifier,'rap:IllegalTask') && a > 2 && a <= numel(candidates), ...
                'test:Unexpected','%s: %s',events{a},ex.identifier);
            rejected = rejected+1;
            continue
        end
        check(next);
        accepted = accepted+1;
        signature = key(next,false);
        j = find(strcmp(keys,signature),1);
        if isempty(j)
            j = numel(queue)+1;
            queue{j} = next;
            keys{j} = signature;
            links(j,j) = false;
        end
        links(i,j) = true;
    end
    i = i+1;
end
reachable = terminal;
while true
    more = reachable | any(links(:,reachable),2).';
    if isequal(more,reachable)
        break
    end
    reachable = more;
end
stats = [numel(queue) accepted rejected nnz(reachable)];
if includeAccess
    fprintf('V23_GRAPH states=%d accepted=%d rejected=%d finishable=%d\n',stats);
else
    fprintf('V20_GRAPH states=%d accepted=%d rejected=%d finishable=%d\n',stats);
end
end

function [average,counts,exact] = allSubsets(s)
p = [0.01 0.2 0.01 0.05];
exact = rap.erc(rap.blockers([s.xyz [600 400 200;600 400 200;800 400 200;400 400 200]]),p.');
counts = zeros(1,16);
average = 0;
for mask = 0:15
    chosen = logical(bitget(mask,4:-1:1));
    L = s.initial;
    for j = find(chosen)
        e = action(s,['Q' num2str(j)],j);
        e.timeS = 0;
        L = step(L,e);
    end
    while ~ismissing(L.activePalletId)
        tokens = char(taskTokens(L));
        L = step(L,action(s,tokens(1:2),numel(L.events)+10));
    end
    c = rap.recallCounts(L);
    counts(mask+1) = c.bufferMoves;
    mass = prod(p(chosen))*prod(1-p(~chosen));
    average = average+mass*c.bufferMoves;
end
fprintf('V19_ERC weighted=%.12f exact=%.12f\n',average,exact);
end

function correct = errorCases(s)
L = follow(s,{'Q1'});
q = action(s,'Q2',2);
b = action(s,'B4',2);
g = action(s,'FB4',2);
u = envelope(2,2,"BoxArrival",struct());
load = action(s,'L1',2);
back = action(s,'P4',2);
wrong = change(b,'payload',change(b.payload,'palletId',"absent"));
both = change(wrong,'payload',change(wrong.payload,'boxId',"absent"));
bad = change(g,'payload',change(g.payload,'final',1));
pairs = {
    change(q,'timeS',-1),'EventInput'
    change(q,'timeS',NaN),'EventInput'
    change(q,'eventId',"invalid"),'EventInput'
    change(q,'type',"NewType"),'EventInput'
    change(q,'payload',struct()),'EventInput'
    change(q,'payload',[q.payload q.payload]),'EventInput'
    change(q,'payload',change(q.payload,'extra',1)),'EventInput'
    change(q,'payload',change(q.payload,'boxId',string(missing))),'EventInput'
    change(b,'payload',rmfield(b.payload,'kind')),'EventInput'
    change(b,'payload',change(b.payload,'actor',"other")),'EventInput'
    change(b,'payload',change(b.payload,'xyzMm',[0 0 0])),'EventInput'
    change(b,'payload',change(b.payload,'rotationDeg',0)),'EventInput'
    change(load,'payload',change(load.payload,'boxId',s.ids(1))),'EventInput'
    change(g,'payload',change(g.payload,'reason',"  ")),'EventInput'
    change(g,'payload',change(g.payload,'other',1)),'EventInput'
    change(back,'payload',change(back.payload,'xyzMm',[0 Inf 0])),'EventInput'
    bad,'EventInput'
    change(bad,'timeS',0),'EventInput'
    change(q,'eventId',"ev-000001"),'EventOrder'
    change(b,'timeS',0),'EventOrder'
    change(u,'timeS',0),'EventOrder'
    change(both,'timeS',0),'EventOrder'
    u,'UnsupportedEvent'
    wrong,'UnknownPallet'
    both,'UnknownPallet'
    change(q,'payload',change(q.payload,'boxId',"absent")),'UnknownBox'
    change(b,'payload',change(b.payload,'boxId',"absent")),'UnknownBox'
    load,'IllegalTask'
    action(s,'E1',2),'IllegalTask'
    action(s,'b4',2),'IllegalTask'
    action(s,'FC1',2),'IllegalTask'
    action(s,'FE1',2),'IllegalTask'
    action(s,'R1',2),'IllegalTask'
    action(s,'U1',2),'IllegalTask'
    action(s,'S2',2),'IllegalTask'
    change(b,'payload',change(b.payload,'palletId',s.pids(2))),'IllegalTask'
    };
correct = false(1,size(pairs,1)+4);
for i = 1:size(pairs,1)
    correct(i) = rejects(L,pairs{i,1},['rap:' pairs{i,2}]);
end
L = follow(s,{'Q1','B4','B3','E1','R1'});
back = action(s,'P4',9);
correct(end-3) = rejects(L,change(back,'payload',change(back.payload,'rotationDeg',45)),'rap:IllegalTask');
L = follow(s,{'Q1','Q5'});
correct(end-2) = rejects(L,action(s,'L2',3),'rap:IllegalTask');
L = follow(s,{'Q1','FB4','b4','b3','e1'});
correct(end-1) = rejects(L,action(s,'p4',6),'rap:IllegalTask');
correct(end) = rejects(L,action(s,'u1',6),'rap:IllegalTask');
end

function yes = rejects(L,event,identifier)
before = L;
yes = false;
try
    rap.applyEvent(L,event);
catch ex
    yes = strcmp(ex.identifier,identifier) && isequaln(before,L);
end
end

function answer = corruptions(s)
initial = s.initial;
waiting = follow(s,{'Q1','Q5'});
buffer = follow(s,{'Q1','B4','B3'});
held = follow(s,{'Q1','B4','B3','E1'});
returned = follow(s,{'Q4','E4','R4'});
manual = follow(s,{'Q1','FB4','Q3'});
loaded = follow(s,{'L1','Q1'});
shipped = follow(s,{'L1','S1','Q1'});
closed = follow(s,{'Q5','Q6','E6','R6','E5','R5','C2'});
duplicate = follow(s,{'Q1','Q1'});
bad = {rmfield(initial,'timeS'),change(initial,'extra',0),change(initial,'timeS',1), ...
    change(initial,'boxes',initial.boxes.'),change(initial,'pallets',initial.pallets.'), ...
    change(initial,'activePalletId',s.pids(1)),change(waiting,'activePalletId',s.pids(2)), ...
    change(waiting,'activePalletId',string(missing)),change(waiting,'requestIds',fliplr(waiting.requestIds)), ...
    change(waiting,'requestIds',s.ids([1 1])),change(waiting,'requestIds',s.ids(5)), ...
    change(buffer,'bufferIds',fliplr(buffer.bufferIds)),change(buffer,'bufferIds',s.ids([3 3])), ...
    change(initial,'bufferIds',s.ids(4)),change(waiting,'events',fliplr(waiting.events)), ...
    change(waiting,'events',rmfield(waiting.events,'actor')),change(shipped,'events',initial.events)};
boxes = {
    initial,1,'state',"Held"
    initial,1,'boxId',s.ids(2)
    initial,1,'orderId',"other"
    initial,1,'weightKg',-1
    initial,1,'positionFrame',"Unknown"
    initial,1,'positionMm',NaN(1,3)
    initial,1,'rotationDeg',45
    initial,1,'palletId',s.pids(2)
    waiting,1,'recallState',"Requested"
    waiting,5,'recallState',"InProgress"
    waiting,5,'recallState',"HandedToHuman"
    buffer,4,'palletId',string(missing)
    buffer,3,'palletId',s.pids(2)
    buffer,4,'positionMm',[0 0 0]
    buffer,4,'positionFrame',"Pallet"
    held,1,'rotationDeg',0
    held,1,'recallState',"Completed"
    returned,4,'palletId',s.pids(1)
    returned,4,'recallState',"InProgress"
    returned,4,'positionMm',[0 0 0]
    manual,3,'recallState',"InProgress"
    loaded,1,'recallState',"Requested"
    loaded,1,'positionMm',NaN(1,3)
    shipped,1,'recallState',"Completed"
    shipped,1,'state',"Loaded"
    };
pallets = {
    initial,1,'totalWeightKg',1
    initial,1,'topMm',2
    initial,1,'boxIds',s.ids([1 2 3])
    initial,1,'boxIds',s.ids([1 2 3 3])
    initial,2,'palletId',s.pids(1)
    initial,2,'orderId',"wrong"
    initial,1,'needsHuman',1
    initial,1,'needsHuman',true
    manual,1,'needsHuman',false
    waiting,2,'state',"Open"
    closed,2,'topMm',1
    closed,2,'totalWeightKg',1
    closed,2,'state',"Loaded"
    };
events = {
    waiting,1,'eventId',"bad"
    waiting,2,'eventId',waiting.events(1).eventId
    waiting,1,'timeS',3
    waiting,1,'type',"BoxArrival"
    waiting,1,'outcome',"waiting"
    waiting,2,'outcome',"started"
    duplicate,2,'outcome',"started"
    loaded,2,'outcome',"waiting"
    manual,3,'outcome',"started"
    returned,3,'actor',"human"
    returned,3,'kind',"Buffer"
    buffer,3,'palletId',s.pids(2)
    };
bad = [bad damage(boxes,'boxes') damage(pallets,'pallets') damage(events,'events')];
answer = cellfun(@invalid,bad);
fprintf('V19_CORRUPT detected=%d total=%d\n',nnz(answer),numel(answer));
end

function caught = loadDamage(s)
retry = follow(s,{'XL2'});
manual = follow(s,{'FL2'});
busy = follow(s,{'Q1','Q5'});
empty = follow(s,{'Q5','Q6','E6','R6','E5','R5','C2'});
open = follow(s,{'Q5'});
loaded = follow(s,{'L2'});
bad = damage({retry,1,'boxId',s.ids(5)
    retry,1,'outcome',"done"
    retry,1,'actor',"human"
    manual,1,'outcome',"rejected"},'events');
bad = [bad damage({manual,2,'state',"Closed"
    manual,2,'needsHuman',false},'pallets')];
for item = {busy,empty,open,loaded}
    L = item{1};
    r = retry.events(1);
    r.eventId = "ev-000099";
    r.timeS = L.timeS;
    L.events(end+1) = r;
    bad{end+1} = L;
end
caught = cellfun(@invalid,bad);
end

function result = damage(changes,field)
result = cell(1,size(changes,1));
for i = 1:size(changes,1)
    L = changes{i,1};
    L.(field)(changes{i,2}).(changes{i,3}) = changes{i,4};
    result{i} = L;
end
end

function yes = invalid(L)
issues = rap.validateLedger(L);
yes = isstring(issues) && iscolumn(issues) && ~isempty(issues);
end
