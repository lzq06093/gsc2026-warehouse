classdef gateRunTest < matlab.unittest.TestCase
    % Only synthetic orders reach a gate probe in this suite.
    properties
        Root
        Frozen
        Reference
    end
    methods (TestClassSetup)
        function inputs(tc)
            here = fileparts(mfilename('fullpath'));
            root = fileparts(here);
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(root,'src')));
            tc.Frozen = jsondecode(fileread(fullfile(root,'config','frozen_p1.json'),Encoding="UTF-8"));
            data = jsondecode(fileread(fullfile(here,'fixtures','compare_expected.json'),Encoding="UTF-8"));
            tc.Reference = data.comparisons(end);
        end
    end
    methods (TestMethodSetup)
        function scratch(tc)
            tmp = tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture());
            tc.Root = tmp.Folder;
        end
    end

    methods (Test)
        function approvedSettings(tc)
            [tuned,configs] = rap.frozenSettings();
            ids = ["B0" "B1-3" "B1-4" "B1-7" "B1-8" "B2-2" "B2-6" "B2-7" "B2-8" ...
                "M1-1" "M1-2" "M1-7" "M1-8" "M1R-3" "M1R-5" "M1R-6" "M1R-8"];
            tc.verifySize(configs,[1 17]);
            tc.verifyEqual([configs.configId],ids);
            tc.verifySize(tuned.choices,[1 4]);
            tc.verifyEqual(tuned.simpleRule,"B1");
            tc.verifyEqual([tuned.choices.method],["B1" "B2" "M1" "M1R"]);
            tc.verifyEqual([tuned.choices.configIds],ids(2:end));
            tc.verifyEqual(fieldnames(tuned.choices),{'method';'configIds'});
        end

        function rejectMetadata(tc)
            cases = invalidFiles(tc.Frozen,tc.Root);
            tc.verifySize(cases,[1 17]);
            tc.verifyTrue(all(cases));
            tc.verifyError(@() rap.frozenSettings(fullfile(tc.Root,'absent.json')),'rap:FrozenSettings');
        end

        function stageContract(tc)
            c = rap.stageRegistry();
            s = c.stages(5);
            tc.verifyEqual(s.name,"S6");
            tc.verifyEqual(s.jobs,[compose("o%03d",(1:200).').' "compare"]);
            tc.verifyEqual([s.sessionSeconds s.reserveSeconds s.stageSeconds],[1200 120 14400]);
            tc.verifyEmpty(s.optionalProbes);
            tc.verifyEqual(s.probe,@rap.probeS6);
        end

        function seededComparison(tc)
            [r,full,t] = seededProbe(tc.Root,tc.Reference);
            tc.verifyEqual(numel(full.orderId),200);
            tc.verifyEqual(r.status,"passed");
            tc.verifyEqual(fieldnames(r.details),{'comparisons'});
            tc.verifyTrue(matchesComparison(r.details.comparisons,full,t,tc.Reference.answer));
        end

        function unfavorableAndCorrupt(tc)
            [bad,r] = auditCheckpoints(tc.Root);
            tc.verifyEqual(bad,repmat("failed",1,6));
            tc.verifyEqual(r.status,"passed");
            tc.verifyEqual(r.details.comparisons(1).proposal,"M1R");
            tc.verifyGreaterThan(r.details.comparisons(1).bootstrapHigh,0);
        end

        function resumeTwoHundred(tc)
            [a,b,calls,same,direct] = resumed(tc.Root);
            tc.verifyEqual(a.status,"CONTINUE");
            tc.verifyEqual([a.attempted a.reused a.remaining],[3 0 198]);
            tc.verifyEqual(b.status,"COMPLETE");
            tc.verifyEqual([b.attempted b.reused b.remaining],[198 3 0]);
            tc.verifyEqual(calls,ones(1,201));
            tc.verifyTrue(same);
            tc.verifyEqual(b.probes{201}.details.comparisons,direct);
        end
    end
end

function rejected = invalidFiles(d,root)
cases = repmat({d},1,17);
cases{1}.extra = 0;
cases{2} = rmfield(d,'platform');
cases{3}.schema = 'bad';
cases{4}.orderCount = 49;
cases{5}.meanRecallRate = 0.04;
cases{6}.recallLabel = 'real';
cases{7}.palletLimit = 'other';
cases{8}.simpleRule = 'M1';
cases{9}.methods = d.methods(1:3);
cases{10}.methods = d.methods([2 1 3 4]);
cases{11}.methods(1).method = 'B2';
cases{12}.methods(1).configIds{1} = 'B2-1';
cases{13}.methods(1).configIds{2} = 'B1-3';
cases{14}.methods(1).configIds = d.methods(1).configIds(1:3);
cases{15}.methods(1).configIds = flip(d.methods(1).configIds);
cases{16}.methods = rmfield(d.methods,'meanErc');
cases{17}.methods(1).additional = 1;
file = fullfile(root,'invalid.json');
rejected = false(size(cases));
for k = 1:numel(cases)
    fid = fopen(file,'w','n','UTF-8');
    fprintf(fid,'%s',jsonencode(cases{k}));
    fclose(fid);
    try
        rap.frozenSettings(file);
    catch ex
        rejected(k) = strcmp(ex.identifier,'rap:FrozenSettings');
    end
end
end

function store = gateStore(root)
c = rap.stageRegistry();
store = rap.StageStore(root,c.codeVersion,version,c.stages(5));
end

function saveRow(folder,k,row,fault)
[~,versions] = rap.codeVersion();
name = string(sprintf('o%03d',k));
record = struct('name',name,'status',"passed",'details',row,'stage',"S6", ...
    'computeVersion',versions.S6,'matlabVersion',string(version),'platform',string(computer));
if fault == "failed"
    record.status = "failed";
elseif fault == "issues"
    record.details.issueCounts(1) = 1;
elseif fault ~= ""
    record.(fault) = "different";
end
save(fullfile(folder,name+".mat"),'record');
end

function result = compareOnly(folder,tuned,configs)
source = @(n) error('test:UnexpectedRead','Comparison must use saved checkpoints.');
result = rap.probeS6("compare",folder,source,@() deal(tuned,configs));
end

function row = sampleRow(configs)
row = struct('orderId',"",'boxCount',4,'highRiskCount',1,'highRiskSequenceSum',1, ...
    'configId',[configs.configId],'pallets',ones(1,17),'erc',ones(1,17), ...
    'issueCounts',zeros(1,17),'seconds',ones(1,17));
end

function [result,full,tuned] = seededProbe(root,ref)
store = gateStore(root);
full = seededTable(ref.seed);
tuned = rap.tuneSettings(seededTable(ref.tuningSeed));
[found,cols] = ismember(["B0" tuned.choices.configIds],full.configId);
assert(all(found) && numel(cols) == 17);
catalog = rap.methodConfigs();
configs = catalog(cols);
row = sampleRow(configs);
for i = 1:200
    row.orderId = full.orderId(i);
    row.pallets = full.pallets(i,cols);
    row.erc = full.erc(i,cols);
    saveRow(store.Folder,i,row,"");
end
result = compareOnly(store.Folder,tuned,configs);
end

function [bad,result] = auditCheckpoints(root)
store = gateStore(root);
[tuned,configs] = rap.frozenSettings();
row = sampleRow(configs);
row.erc(2:5) = 0.25;
for i = 2:200
    row.orderId = "TEST-"+string(i);
    saveRow(store.Folder,i,row,"");
end
row.orderId = "TEST-1";
r = compareOnly(store.Folder,tuned,configs);
bad = r.status;
for fault = ["failed" "computeVersion" "matlabVersion" "platform" "issues"]
    saveRow(store.Folder,1,row,fault);
    r = compareOnly(store.Folder,tuned,configs);
    bad(end+1) = r.status;
end
saveRow(store.Folder,1,row,"");
result = compareOnly(store.Folder,tuned,configs);
end

function [first,second,calls,same,direct] = resumed(root)
c = rap.stageRegistry();
stage = c.stages(5);
compact = struct('orderId',"SYN",'destination',"Test",'boxCount',1,'firstBox',1, ...
    'articles',"Synthetic",'articleIndex',1,'dimensionsMm',[200 200 100],'weightKg',2);
orders = repmat(rap.makeOrder(compact,"SYN",51,0.03),1,200);
for i = 1:200
    id = "SYN-"+string(i);
    orders(i).orderId = id;
    orders(i).boxes.orderId = id;
    orders(i).boxes.boxId = id+"-001";
end
source = @(n) orders(1:n);
[tuned,configs] = rap.frozenSettings();
settings = @() deal(tuned,configs);
calls = zeros(1,201);
ticks = 0;
first = rap.runStage(root,@counted,stage,"explicit",true,@clockValue);
second = rap.runStage(root,@counted,stage,"explicit",true);
same = isequaln(first.probes(1:3),second.probes(1:3));
rows = cellfun(@(p) p.details,second.probes(1:200));
direct = rap.comparePlans(rap.collectRuns(rows),tuned);

    function seconds = clockValue()
        ticks = ticks+1;
        seconds = 1080*double(ticks > 3);
    end

    function record = counted(name,folder)
        k = find(stage.jobs == name,1);
        calls(k) = calls(k)+1;
        record = rap.probeS6(name,folder,source,settings);
    end
end

function r = tableOf(pallets,erc)
configs = rap.methodConfigs();
ids = "SYN-"+string((1:size(pallets,1)).');
r = struct('orderId',ids,'configId',[configs.configId],'pallets',pallets,'erc',erc);
end

function runs = seededTable(seed)
n = mod(seed,1000);
pairs = reshape(rap.seededOrder(66*n,seed)-1,2,[]);
p = reshape(1+mod(pairs(1,:),3),33,n).';
e = reshape(mod(pairs(2,:),6)/8,33,n).';
runs = tableOf(p,e);
end

function values = summaryMatrix(r)
values = [[r.simpleMeanErc].' [r.proposalMeanErc].' [r.meanDifference].' ...
    [r.bootstrapLow].' [r.bootstrapHigh].' [r.tLow].' [r.tHigh].' [r.overLimitCount].'];
end

function correct = matchesComparison(result,runs,tuned,expected)
n = numel(runs.orderId);
values = summaryMatrix(result);
correct = isequal([result.budget],["loose" "loose" "tight" "tight"]) && ...
    isequal([result.proposal],["M1R" "M1" "M1R" "M1"]) && ...
    all([result.simpleRule] == tuned.simpleRule) && all([result.orderCount] == n) && ...
    all(abs(values(:,1:7)-expected.summary(:,1:7)) <= 1e-9,'all') && ...
    isequal(values(:,8),expected.summary(:,8));
for k = 1:4
    targets = expected.selections(:,3*(k-1)+(1:3));
    simple = sub2ind(size(runs.erc),(1:n).',targets(:,1));
    proposal = sub2ind(size(runs.erc),(1:n).',targets(:,2));
    orders = result(k).orders;
    correct = correct && isequal(orders.orderId,runs.orderId) && ...
        isequal(orders.simpleConfigId,reshape(runs.configId(targets(:,1)),[],1)) && ...
        isequal(orders.proposalConfigId,reshape(runs.configId(targets(:,2)),[],1)) && ...
        isequal(orders.simplePallets,runs.pallets(simple)) && ...
        isequal(orders.proposalPallets,runs.pallets(proposal)) && ...
        islogical(orders.overLimit) && isequal(orders.overLimit,logical(targets(:,3))) && ...
        all(abs(orders.simpleErc-runs.erc(simple)) <= 1e-9) && ...
        all(abs(orders.proposalErc-runs.erc(proposal)) <= 1e-9) && ...
        all(abs(orders.difference-(runs.erc(proposal)-runs.erc(simple))) <= 1e-9);
end
end
