classdef gate4Test < matlab.unittest.TestCase
    % Gate-four schedules, control histories, paired fingerprints and damage.
    properties
        Rows
        Inputs
        Transfers
        Root
    end
    methods (TestClassSetup)
        function controls(tc)
            tc.Root = fileparts(fileparts(mfilename('fullpath')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(tc.Root,'src')));
            a = jsondecode(fileread(fullfile(tc.Root,'tests','fixtures','gate4.json')));
            b = jsondecode(fileread(fullfile(tc.Root,'tests','fixtures','gate4_b.json')));
            tc.Inputs = [a.cases(:);b.cases(:)];
            tc.Rows = evaluate(tc.Inputs);
            x = jsondecode(fileread(fullfile(tc.Root,'tests','fixtures','gate4_transfer.json')));
            tc.Transfers = transferControls(x.cases);
        end
    end
    methods (Test)
        function design(tc)
            jobs = rap.gate4Jobs();
            stage = rap.stageS10();
            tc.verifyEqual(stage.jobs,[jobs "gate"]);
            tc.verifyEqual(numel(unique(stage.jobs)),51);
            tc.verifyEqual(stage.name,"S10");
            tc.verifyEqual(rap.gate4Attempt(),"repeat");
            a = rap.gate4Spec("a10_twoway","gate");
            tc.verifyEqual(a.ranks,193:197);
            tc.verifyEqual(a.seed,2027101000);
            tc.verifyEqual(a.method,"twoway");
            tc.verifyFalse(a.stock);
            b = rap.gate4Scenario(20);
            tc.verifyEqual(b.ranks,[197 198 199 200 121]);
            tc.verifyEqual(b.seed,2027112000);
            x = rap.gate4Spec("b20","repeat");
            tc.verifyEqual(x.seed,2027212000);
            tc.verifyEqual(x.ranks,b.ranks);
            tc.verifyError(@() rap.gate4Spec("b21","gate"),'rap:Gate4Input');
            tc.verifyError(@() rap.gate4Spec("a11_fixed","gate"),'rap:Gate4Input');
        end

        function paired(tc)
            r = tc.Rows;
            tc.verifyEqual(r(1).data.inputSha,"a79c9af16daaae43bc28868588a3fe57c330f0de6def02c72b237cc87c8a9004");
            tc.verifyEqual(r(1).data.arrivals(1:5),[10 20 30 40 80]);
            tc.verifyEqual(r(1).data.plan.knownS,3600);
            tc.verifyEqual(r(1).data.fair.pallets,5);
            tc.verifyEqual(r(1).data.fair,r(3).data.fair);
            tc.verifyEqual(r(1).data.inputSha,r(2).data.inputSha);
            tc.verifyEqual(r(3).repeat(1),r(3).repeat(2));
            tc.verifyEqual(r(4).data.stops,[7 4200 120;6 4800 180]);
            tc.verifyEqual(r(4).data.choices(:,6),[4500;5400]);
        end

        function windows(tc)
            trial.map = rap.warehouseMap("islands");
            trial.jobs = struct('robot',2,'boxId',"O01-001",'pickedS',18,'droppedS',39);
            [clock,item] = rap.gate4Window(trial,2,2027110200);
            tc.verifyEqual(clock,28);
            tc.verifyEqual(item,"witness|28|R2|O01-001|18|39|1|1");
            trial.log = struct('kind',"Place",'robotId',"A2",'palletId',"O02-P01", ...
                'timeS',{59,79},'boxId',{"O02-001","O02-002"});
            [clock,item] = rap.gate4Window(trial,5,2027110500);
            tc.verifyEqual(clock,70);
            tc.verifyEqual(item,"witness|70|A2|O02-002|61|79|1|1");
            r = tc.Rows;
            tc.verifyEqual(r(5).data.script(1),"witness|187|R5|O04-005|178|197|30|39");
            tc.verifyEqual(r(5).data.report.faults.handling,"787|R5|O04-005|HOLD");
            tc.verifyEqual(r(6).data.script(1),"witness|271|A2|O02-001|262|280|1|4");
            tc.verifyEqual(r(6).data.report.faults.calls.outbound,1);
            tc.verifyEqual(r(7).data.choices(:,6),137*ones(10,1));
            tc.verifyEqual(numel(unique(r(7).data.choices(:,3))),10);
        end

        function combined(tc)
            r = tc.Rows;
            tc.verifyEqual(r(8).data.side.items(:,1),[11;8;11;11]);
            tc.verifyEqual(numel(r(9).data.requests),3);
            tc.verifyEqual(numel(r(9).data.labels),2);
            tc.verifyTrue(any(r(10).data.report.faults.restart=="332|A1|O02-P01|300"));
            tc.verifyEqual(numel(r(10).data.report.heavyZone.boxes),3);
            tc.verifyEqual(r(10).data.method,"twoway");
            tc.verifyTrue(isfield(r(10).data.report,'battery'));
            tc.verifyTrue(isfield(r(10).data.report,'expressCart'));
            tc.verifyTrue(isfield(r(10).data.report,'changes'));
            tc.verifyTrue(all([r.matched]));
            [pass,strict] = rap.gate4Audit(r(9).data,true);
            tc.verifyTrue(all(pass));
            tc.verifyFalse(strict);
        end

        function verdict(tc)
            rows = sparseJobs(tc.Rows);
            v = rap.gate4Verdict(rows);
            tc.verifyFalse(v.qualified);
            tc.verifyTrue(all(v.a(1:3,:),'all'));
            tc.verifyTrue(all(v.b([2 5 15 18 19 20],:),'all'));
            tc.verifyFalse(any(v.b(1,:)));
            tc.verifyFalse(v.editOnly(19));
            tc.verifyError(@() rap.gate4Verdict(rows(2:end)),'rap:Gate4Input');
            rows(1).data.plan.seed = 7;
            tc.verifyError(@() rap.gate4Verdict(rows),'rap:Gate4Input');
        end

        function negativeA(tc)
            tc.verifyEqual(damageA(tc.Rows),7);
        end

        function negativeB(tc)
            tc.verifyEqual(damageB(tc.Rows),9);
        end

        function probe(tc)
            a = tc.Inputs(1);
            source = rap.gate4Synthetic(a);
            p = rap.probeS10("a01_fixed","",@() source,a.reference);
            tc.verifyEqual(p.status,"passed");
            tc.verifyTrue(p.details.matched);
            bad = rap.probeS10("b21","",@() source,a.reference);
            tc.verifyEqual(bad.status,"failed");
            tc.verifyNotEmpty(bad.diagnostic);
            bad = rap.probeS10("gate","",@() source,a.reference);
            tc.verifyEqual(bad.status,"failed");
            tc.verifyNotEmpty(bad.diagnostic);
        end

        function routedIntake(tc)
            a = tc.Transfers;
            tc.verifyEqual(a(1).data.side.items,[11 30 0 4860 5400 0]);
            tc.verifyEqual(a(2).data.side.items,[11 10 0 1260 1800 0]);
            tc.verifyEqual(a(3).data.side.items,[8 10 0 -1 243 0]);
            tc.verifyEqual(a(4).data.side.items(:,1),[11;11;11;8;11]);
            tc.verifyEqual(a(5).data.side.sentAsItem,["O01-003" "O01-001" "O01-002"]);
            tc.verifyEqual(a(5).data.rejected(1:3),["size" "weight" "bigArm"]);
            tc.verifyTrue(all([a.matched]));
            tc.verifyTrue(a(1).equal);
            tc.verifyEqual(refuseTooLarge(tc.Root),[true false true false false]);
        end

        function braking(tc)
            r = jsondecode(fileread(fullfile(tc.Root,'tests','fixtures','gate4_brake.json')));
            row = rap.gate4Case(string(r.name),rap.gate4Synthetic(r),"practice",r.reference);
            tc.verifyTrue(row.matched);
            tc.verifyEqual(row.data.side.items(:,1),[8;8]);
            tc.verifyEqual(row.data.side.legs(4,[1 2 7 8 10]),[144 148 2 2 4]);
            tc.verifyEqual(row.data.side.legs(4,5:6),row.data.side.legs(5,3:4));
            tc.verifyEqual(row.data.side.legs(4,5:6),1000+[15500 15000]*18/47,'AbsTol',1e-10);
            tc.verifyTrue(all(rap.gate4Audit(row.data,true)));
            other = row.data.side.legs;
            other(4,5) = other(4,5)+eps(other(4,5));
            tc.verifyFalse(rap.gate4Equal(row.data.side.legs,other,"legs"));
        end

        function damagedTransfers(tc)
            tc.verifyEqual(damageTransfers(tc.Transfers),13);
        end

        function options(tc)
            a = tc.Inputs(1);
            [in,opts] = rap.gate4Scenario("a01_fixed",rap.gate4Synthetic(a),"rehearsal");
            w = rap.openWarehouse(rap.warehouseMap(),in);
            tc.verifyEqual(numel(w.robotJobs),3);
            tc.verifyEqual(w.slotCount,numel(w.map.slots));
            tc.verifyEqual(func2str(w.planner),'rap.warehousePlan');
            tc.verifyFalse(any(isfield(w,{'traffic','requests','twoArms','supply','cart','levels','edit','power','fault','big'})));
            m = rap.warehouseMap("islands");
            tc.verifyError(@() rap.openWarehouse(m,in),'rap:WarehouseInput');
            opts = rmfield(opts,{'heavyZone','expressCart','priority','supply'});
            w = rap.openWarehouse(m,in,opts);
            tc.verifyEqual(func2str(w.arm),'rap.warehouseArm');
            tc.verifyEmpty(w.requests);
            tc.verifyEmpty(w.stops);
            tc.verifyFalse(any(isfield(w,{'supply','cart','levels','edit','power','fault','big'})));
            tc.verifyEqual(checkOptions(tc.Root),18);
        end
    end
end

function rows = transferControls(input)
for k = 1:numel(input)
    a = input(k);
    [item,w] = rap.gate4Case(string(a.name),rap.gate4Synthetic(a),"practice",a.reference);
    assert(item.matched && item.equal,'test:Gate4','Practice %s differs at %s.',a.name,item.difference);
    [ok,~,why] = rap.gate4Audit(item.data,item.matched);
    assert(all(ok),'test:Gate4','Practice %s failed %s.',a.name,join(why));
    at = item.data.arrivals(ismember(w.ids,w.oversize.sentAsItem));
    moments = unique([0 at-1 at w.oversize.combinedEndS]);
    frames = rap.warehouseScene(w,moments);
    assert(all(sum(vertcat(frames.counts),2)+sum(moments(:)>=at,2)==numel(w.ids)));
    rows(k) = item;
end
end

function flags = refuseTooLarge(root)
x = jsondecode(fileread(fullfile(root,'tests','fixtures','gate4_transfer.json')));
a = x.cases(2);
s = rap.gate4Synthetic(a);
map = rap.oversizeMap();
s(a.ranks(1)).boxes(1).lengthMm = map.itemLimit(1)+1;
trial = rap.gate4Case(string(a.name),s,"practice",a.reference);
assert(~trial.matched && trial.data.side.items(1,1)==map.human);
proof = rap.gate4Audit(trial.data,trial.matched);
flags = proof(1:5);
end

function k = damageTransfers(rows)
m = rap.oversizeMap();
for k = 1:13
    d = rows(5).data;
    if ismember(k,[9 10])
        d = rows(3).data;
    end
    switch k
        case 1
            d.side.sentAsItem(end) = [];
        case 2
            d.side.sentAsItem = fliplr(d.side.sentAsItem);
        case 3
            d.side.sentAsItem(2) = d.side.sentAsItem(1);
        case 4
            d.side.items(1,6) = 1;
        case 5
            d.side.items(1,1) = m.human;
        case 6
            d.side.log(m.events(d.side.log(:,2))=="Depart",:) = [];
        case 7
            d.side.log(m.events(d.side.log(:,2))=="Load",:) = [];
        case 8
            d.side.log(1,1) = d.side.log(1,1)+1;
        case 9
            d.side.items(1,1) = m.sent;
        case 10
            d.side.log(m.events(d.side.log(:,2))=="Request",:) = [];
        case 11
            d.states(1) = "Shipped";
        case 12
            d.rejected(1) = "invalid";
        case 13
            d = rmfield(d,'side');
    end
    pass = rap.gate4Audit(d,true);
    assert(~any(pass([2 4 5])),'test:Gate4','Transfer damage %d escaped.',k);
    fprintf('V45_DAMAGE T%d -> checks 2 4 5\n',k);
end
end

function rows = evaluate(inputs)
for j = 1:numel(inputs)
    a = inputs(j);
    [item,w] = rap.gate4Case(string(a.name),rap.gate4Synthetic(a),"rehearsal",a.reference);
    assert(item.matched && item.equal,'test:Gate4','%s differs at %s.',a.name,item.difference);
    rows(j) = item;
    if j>4
        [checks,~,why] = rap.gate4Audit(item.data,true);
        assert(all(checks),'test:Gate4','%s %s.',a.name,join(why));
    end
    if j==9 || j==10
        directory = fullfile(fileparts(fileparts(mfilename('fullpath'))),'out','synthetic-media',char(item.name));
        f = rap.gate4Media(w,item,directory);
        media = load(f,'times','facts','inputSha','focus','scenes');
        assert(media.inputSha==item.data.inputSha && all(ismember(media.focus,media.times)) && ...
            ~isempty(media.facts) && numel(media.scenes)==numel(media.times));
    end
end
end

function rows = sparseJobs(items)
names = rap.gate4Jobs();
rows = repmat(struct('name',"",'series',"rehearsal",'stalled',true,'diagnostic',"missing test control", ...
    'matched',false,'difference',"stalled",'equal',false,'repeat',strings(1,0),'data',struct()),size(names));
for i = 1:numel(names)
    rows(i).name = names(i);
    k = find([items.name]==names(i),1);
    if ~isempty(k) && ~startsWith(names(i),"a07")
        rows(i) = items(k);
    end
end
end

function k = damageA(items)
base = sparseJobs(items);
wanted = [1 2 2 2 3 4 4];
for k = 1:numel(wanted)
    r = base;
    switch k
        case 1
            r(3).data.inputSha = repmat("0",1,1);
        case 2
            r(3).data.fair.pallets = 1;
        case 3
            r(3).data.fair.poses(1) = "moved";
        case 4
            r(3).data.fair.erc = eps;
        case 5
            r(3).data.checks.lost = 1;
        case 6
            r(3).data.rounds(1) = 4;
        case 7
            r(3).repeat(2) = "changed";
    end
    v = rap.gate4Verdict(r);
    assert(~v.a(3,wanted(k)),'test:Gate4','A damage %d escaped.',k);
    fprintf('V45_DAMAGE A%d -> check %d\n',k,wanted(k));
end
end

function k = damageB(items)
base = sparseJobs(items);
wanted = [1 2 3 4 4 5 6 5 2];
cases = [19 19 19 2 2 19 19 18 5];
for k = 1:numel(wanted)
    r = base;
    n = 30+cases(k);
    switch k
        case 1
            r(n).data.progress.flags(3) = true;
        case 2
            r(n).data.checks.collisions = 1;
        case 3
            i = r(n).data.choices(1,3);
            r(n).data.states(i) = "Shipped";
        case 4
            r(n).data.report.faults.calls.robot = 2;
        case 5
            r(n).data.report.faults.manualMoves = 2;
        case 6
            r(n).data.states(find(r(n).data.states=="Shipped",1)) = "Returned";
        case 7
            r(n).matched = false;
        case 8
            r(n).data.side.items(2,1) = 11;
        case 9
            r(n).data.script(1) = replace(r(n).data.script(1),"|271|","|272|");
    end
    v = rap.gate4Verdict(r);
    assert(~v.b(cases(k),wanted(k)),'test:Gate4','B damage %d escaped.',k);
    fprintf('V45_DAMAGE B%d -> check %d\n',k,wanted(k));
end
end

function count = checkOptions(root)
doc = string(fileread(fullfile(root,'docs','options.md')));
keys = ["robots" "slotCount" "planner" "traffic" "stops" "arm" "twoArms" "recalls" "labels" ...
    "heavyZone" "priority" "expressCart" "changes" "outages" "closures" "battery" "supply" "oversize"];
defaults = ["3" "all slots" "rap.warehousePlan" "false" "empty" "rap.warehouseArm" "false" ...
    "empty" "empty" "false" "false" "false" "empty" "empty" "empty" "off" "fixed" "off"];
for count = 1:numel(keys)
    assert(contains(doc,"| "+keys(count)+" | "+defaults(count)+" |"),'test:Gate4','Option %s.',keys(count));
end
end
