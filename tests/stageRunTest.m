classdef stageRunTest < matlab.unittest.TestCase
    % Exercise stage orchestration with in-memory synthetic orders only.
    properties
        Examples
        Formula
        Root
    end

    methods (TestClassSetup)
        function loadFixtures(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            folder = fullfile(here,'fixtures');
            data = jsondecode(fileread(fullfile(folder,'methods_expected.json'),Encoding="UTF-8"));
            tc.Examples = data.orders;
            data = jsondecode(fileread(fullfile(folder,'compare_expected.json'),Encoding="UTF-8"));
            tc.Formula = data.formulaTune;
        end
    end

    methods (TestMethodSetup)
        function isolatedRoot(tc)
            tmp = tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture());
            tc.Root = tmp.Folder;
        end
    end

    methods (Test)
        function registryAndBudgets(tc)
            c = rap.stageRegistry();
            tc.verifyEqual([c.stages.name],["S1" "S2" "S4" "S5" "S6" "S7" "S8" "S9" "S10" "S11" "S12" "S13" "S14" "S15" "S16" "S17" "S18" "S19"]);
            tc.verifyEqual([c.stages(3:4).sessionSeconds],[600 600]);
            tc.verifyEqual([c.stages(3:4).reserveSeconds],[120 120]);
            tc.verifyEqual([c.stages(3:4).stageSeconds],[1800 7200]);
            tc.verifyEqual(c.stages(3).jobs,compose("o%02d",(1:10).').');
            tc.verifyEqual(c.stages(4).jobs,[compose("o%02d",(1:50).').' "tune"]);
            tc.verifyEmpty(c.stages(3).optionalProbes);
            tc.verifyEmpty(c.stages(4).optionalProbes);
        end

        function settingsMatchPlans(tc)
            checks = previousAnswers(tc.Examples);
            tc.verifySize(checks,[3 33]);
            tc.verifyTrue(all(checks,'all'));
        end

        function collectInInputOrder(tc)
            rows = formulaRows();
            sample = rows([7 1 22]);
            runs = rap.collectRuns(sample);
            tc.verifyEqual(fieldnames(runs),{'orderId';'configId';'pallets';'erc'});
            tc.verifyEqual(runs.orderId,["SYN-7";"SYN-1";"SYN-22"]);
            tc.verifyEqual(runs.configId,rows(1).configId);
            tc.verifyEqual(runs.pallets,vertcat(sample.pallets));
            tc.verifyEqual(runs.erc,vertcat(sample.erc));
            tc.verifyTrue(isequal(runs,rap.collectRuns(sample.')));
        end

        function rejectUnusableRows(tc)
            rows = formulaRows();
            err = 'rap:RunTable';
            tc.verifyError(@() rap.collectRuns([rows(1) rows(1)]),err);
            tc.verifyError(@() rap.collectRuns([]),err);
            bad = rows;
            bad(2).configId = fliplr(bad(2).configId);
            tc.verifyError(@() rap.collectRuns(bad),err);
            bad = rows;
            bad(3).erc(2) = NaN;
            tc.verifyError(@() rap.collectRuns(bad),err);
            bad = rows;
            bad(1).issueCounts(1) = 1;
            tc.verifyError(@() rap.collectRuns(bad),err);
            bad = rows;
            bad(1).pallets(1) = 0;
            tc.verifyError(@() rap.collectRuns(bad),err);
        end

        function timingProjection(tc)
            orders = tinyOrders();
            probe = @() rap.probeS4("o03",tc.Root,@(count) orders(1:count));
            [output,r] = evalc('probe()');
            tc.verifyEqual(r.status,"passed");
            tc.verifyEqual(fieldnames(r.details),{'orderId';'boxCount';'highRiskCount'; ...
                'highRiskSequenceSum';'configId';'issueCounts';'seconds';'readSeconds'});
            tc.verifyFalse(any(contains(lower(string(output)),["pallets" "erc"])));
            tc.verifyFalse(any(isfield(r.details,{'pallets','erc'})));
            tc.verifyEqual(r.details.orderId,orders(3).orderId);
            tc.verifyEqual(r.details.issueCounts,zeros(1,33));
            tc.verifySize(r.details.seconds,[1 33]);
            tc.verifyGreaterThan(min(r.details.seconds),0);
            tc.verifyGreaterThanOrEqual(r.details.readSeconds,0);
        end

        function tuneFormulaCheckpoints(tc)
            record = formulaProbe(tc.Root,"ok");
            tc.verifyEqual(record.status,"passed");
            tc.verifyEqual(fieldnames(record.details),{'simpleRule';'choices'});
            tc.verifyTrue(matchesFormula(record.details,tc.Formula));
        end

        function rejectMissingAndFailed(tc)
            a = formulaProbe(fullfile(tc.Root,'missing'),"missing");
            b = formulaProbe(fullfile(tc.Root,'failed'),"failed");
            d = formulaProbe(fullfile(tc.Root,'issues'),"issues");
            tc.verifyEqual([a.status b.status d.status],["failed" "failed" "failed"]);
        end

        function rejectIncompatibleMetadata(tc)
            a = formulaProbe(fullfile(tc.Root,'version'),"computeVersion");
            b = formulaProbe(fullfile(tc.Root,'release'),"matlabVersion");
            d = formulaProbe(fullfile(tc.Root,'platform'),"platform");
            tc.verifyEqual([a.status b.status d.status],["failed" "failed" "failed"]);
        end

        function resumeAndCompareFresh(tc)
            [first,second,fresh,counts,identical] = runSynthetic(tc.Root);
            tc.verifyEqual(first.status,"CONTINUE");
            tc.verifyEqual([first.attempted first.reused first.remaining],[3 0 48]);
            tc.verifyEqual(second.status,"COMPLETE");
            tc.verifyEqual([second.attempted second.reused second.remaining],[48 3 0]);
            tc.verifyEqual(fresh.status,"COMPLETE");
            tc.verifyEqual([fresh.attempted fresh.reused fresh.remaining],[51 0 0]);
            tc.verifyEqual(counts,ones(1,51));
            tc.verifyTrue(identical);
        end
    end
end

function order = syntheticOrder(id,boxes)
n = size(boxes,1);
compact = struct('orderId',id,'destination',"Test",'boxCount',n,'firstBox',1, ...
    'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',boxes(:,1:3), ...
    'weightKg',boxes(:,4));
order = rap.makeOrder(compact,id,1,0.03);
end

function checks = previousAnswers(examples)
configs = rap.methodConfigs();
checks = false(3,33);
for k = 1:3
    c = examples(k);
    order = syntheticOrder("SYN",c.boxes);
    for j = 1:numel(order.boxes)
        high = ismember(j,c.high);
        order.boxes(j).isHighRisk = high;
        order.boxes(j).recallProbability = 0.01+0.19*double(high);
    end
    original = order;
    settings = configs;
    row = rap.runSettings(order,configs);
    expected = {'orderId';'boxCount';'highRiskCount';'highRiskSequenceSum';'configId'; ...
        'pallets';'erc';'issueCounts';'seconds'};
    valid = isequal(fieldnames(row),expected) && row.orderId == order.orderId && ...
        row.boxCount == numel(order.boxes) && row.highRiskCount == numel(c.high) && ...
        row.highRiskSequenceSum == sum(c.high) && isequal(row.configId,[configs.configId]) && ...
        isequal(size(row.seconds),[1 33]) && isequaln(order,original) && isequal(settings,configs);
    for i = 1:numel(configs)
        ref = c.plans(c.links(i).planIndex);
        checks(k,i) = valid && row.pallets(i) == numel(ref.pallets) && abs(row.erc(i)-ref.erc) <= 1e-9 && ...
            row.issueCounts(i) == 0 && isfinite(row.seconds(i)) && row.seconds(i) > 0;
    end
end
end

function orders = tinyOrders()
base = syntheticOrder("SYN",[200 200 100 2]);
orders = repmat(base,1,50);
for k = 1:50
    id = "SYN-"+string(k);
    orders(k).orderId = id;
    orders(k).boxes.orderId = id;
    orders(k).boxes.boxId = id+"-001";
end
end

function rows = formulaRows()
configs = rap.methodConfigs();
c = 0:32;
blank = struct('orderId',"",'boxCount',6,'highRiskCount',1,'highRiskSequenceSum',1, ...
    'configId',[configs.configId],'pallets',zeros(1,33),'erc',zeros(1,33), ...
    'issueCounts',zeros(1,33),'seconds',ones(1,33));
rows = repmat(blank,1,50);
for i = 1:50
    rows(i).orderId = "SYN-"+string(i);
    rows(i).pallets = 2+(mod(i.*(c+2),7) == 0)+(mod(i+c.^2,5) == 0)-(mod(i.*c,11) == 5);
    rows(i).erc = mod(13*i.^2+29*i.*c+7*c.^2,97)/40+3*(c >= 17 & c <= 21);
end
end

function result = formulaProbe(root,fault)
c = rap.stageRegistry();
stage = c.stages(4);
store = rap.StageStore(root,c.codeVersion,version,stage);
rows = formulaRows();
for i = 1:50
    if i == 17 && fault == "missing"
        continue
    end
    name = stage.jobs(i);
    m = store.beginProbe(name,rap.StageStore.nowJST(),0);
    r = struct('name',name,'status',"passed",'diagnostic',"",'details',rows(i),'seconds',1);
    if i == 17
        if fault == "failed"
            r.status = "failed";
        elseif fault == "issues"
            r.details.issueCounts(1) = 1;
        elseif fault ~= "ok"
            m.(fault) = "other";
        end
    end
    store.finish(m,r);
end
result = rap.probeS5("tune",store.Folder,@mustNotRead);
end

function data = mustNotRead(~)
error('test:UnexpectedRead','The aggregate must read only its checkpoints.');
end

function ok = matchesFormula(details,expected)
ids = strings(4,4);
for j = 1:4
    ids(j,:) = reshape(string(expected.selected{j}),1,4);
end
choices = details.choices;
ok = details.simpleRule == string(expected.simpleRule) && ...
    isequal([choices.method],["B1" "B2" "M1" "M1R"]) && ...
    isequal(vertcat(choices.configIds),ids) && ...
    isequal([choices.tiedCount],expected.tiedCount(:).') && ...
    all(abs([choices.meanErc]-expected.meanErc(:).') <= 1e-9) && ...
    all(abs([choices.allMeans]-expected.allMeans.'/expected.units) <= 1e-9,'all');
end

function [first,second,fresh,counts,identical] = runSynthetic(root)
c = rap.stageRegistry();
stage = c.stages(4);
orders = tinyOrders();
source = @(count) orders(1:count);
counts = zeros(1,51);
elapsedCalls = 0;
resumed = fullfile(root,'resume');
first = rap.runStage(resumed,@counted,stage,"explicit",true,@clockValue);
second = rap.runStage(resumed,@counted,stage,"explicit",true);
other = @(name,folder) rap.probeS5(name,folder,source);
fresh = rap.runStage(fullfile(root,'fresh'),other,stage,"explicit",true);
identical = isequaln(second.probes{51}.details,fresh.probes{51}.details);
for k = 1:50
    a = rmfield(second.probes{k}.details,'seconds');
    b = rmfield(fresh.probes{k}.details,'seconds');
    identical = identical && isequaln(a,b);
    if k <= first.attempted
        identical = identical && isequal(first.probes{k},second.probes{k});
    end
end

    function seconds = clockValue()
        elapsedCalls = elapsedCalls+1;
        seconds = 480*double(elapsedCalls > 3);
    end

    function result = counted(name,folder)
        id = find(stage.jobs == name,1);
        counts(id) = counts(id)+1;
        result = rap.probeS5(name,folder,source);
    end
end
