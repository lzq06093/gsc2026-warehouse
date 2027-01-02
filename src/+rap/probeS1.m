function record = probeS1(name, folder, solve, runTests)
%PROBES1 Return one independent S1 result.
% Optional probes report unavailability without blocking the stage.
if nargin < 3
    solve = @integerProblem;
end
if nargin < 4
    runTests = @runProjectTests;
end
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
start = tic;
try
    switch name
        case "environment"
            record.details.version = version;
            record.details.release = version('-release');
            record.details.platform = computer;
            record.details.products = ver;
            if isMATLABReleaseOlderThan("R2025a")
                error('rap:OldRelease','P1 targets MATLAB R2025a or newer.');
            end
            record.details.validationTiming = boxTiming();
        case "memory"
            record.details = rap.readMemory();
            if ~record.details.hasHostFigures
                record.status = rap.stageFailure(name);
                record.diagnostic = "Total or available memory could not be read. See memory.mat.";
                record.seconds = toc(start);
                return
            end
        case "integerSolver"
            [x,fval,exitflag] = solve();
            record.details = rap.solverResult(x,fval,exitflag);
        case "statistics"
            p = normcdf(0);
            record.details.normalCdfAtZero = p;
            if ~isfinite(p) || abs(p-0.5) > 1e-12
                error('rap:StatisticsProbe','Unexpected normal CDF at zero.');
            end
        case "image"
            record.details = imageCheck(folder);
        case "tests"
            record.details = runTests();
            if ~record.details.allPassed
                record.diagnostic = "Project tests failed or were incomplete." + newline + ...
                    record.details.transcript;
                record.seconds = toc(start);
                return
            end
        case "simulink"
            record.details = libraryCheck();
        otherwise
            error('rap:UnknownProbe','Unknown S1 check.');
    end
    record.status = "passed";
catch ex
    record.status = rap.stageFailure(name);
    record.diagnostic = string(getReport(ex,'extended','hyperlinks','off'));
end
record.seconds = toc(start);
fprintf('  %s: %s\n', name, record.status);
end

function [x,fval,exitflag] = integerProblem()
% The LP relaxation would choose 0.5. The integer optimum is 1.
opts = optimoptions('intlinprog','Display','off','MaxTime',30);
[x,fval,exitflag] = intlinprog(1,1,-2,-1,[],[],0,2,[],opts);
end

function info = boxTiming()
% Informational only. Do not impose a throughput requirement.
info = struct('count',1000,'seconds',NaN,'diagnostic',"");
try
    absent = string(missing);
    b = struct('boxId',"T1",'orderId',"sample",'sellerId',absent, ...
        'productId',absent,'lotId',absent,'destination',absent, ...
        'storageConditions',absent,'robotId',absent,'palletId',absent, ...
        'lengthMm',600,'widthMm',400,'heightMm',200,'weightKg',1, ...
        'allowedRotationsDeg',[0 90],'deadlineS',NaN,'maxLoadKg',NaN, ...
        'recallProbability',0.03,'isSyntheticRecall',true,'isHighRisk',false, ...
        'state',"Received", ...
        'recallState',"None",'positionMm',NaN(1,3),'fragile',false(0,0), ...
        'fragileUnknown',true,'uprightOnly',false(0,0),'uprightOnlyUnknown',true, ...
        'valuable',false(0,0),'valuableUnknown',true);
    boxes = repmat(b,1,info.count);
    for k = 1:info.count
        boxes(k).boxId = "box-" + string(k);
    end
    timer = tic;
    invalid = 0;
    for k = 1:info.count
        invalid = invalid + ~isempty(rap.validateBox(boxes(k)));
    end
    info.seconds = toc(timer);
    info.invalid = invalid;
    if invalid > 0
        info.diagnostic = string(sprintf('Validation timing: %d of %d sample boxes were invalid.', ...
            invalid,info.count));
        fprintf('  Note: %s\n',info.diagnostic);
    end
catch ex
    info.diagnostic = string(getReport(ex,'extended','hyperlinks','off'));
end
end

function info = imageCheck(folder)
fig = figure('Visible','off','Color','white');
closeFigure = onCleanup(@() close(fig)); %#ok<NASGU>
ax = axes('Parent',fig);
plot(ax,0:3,[0 1 4 9],'-o','LineWidth',1.5);
title(ax,'S1 graphics check | synthetic recall probabilities');
xlabel(ax,'Sample index');
ylabel(ax,'Index squared');
tmp = rap.StageStore.temporary(folder,'.png');
exportgraphics(ax,tmp,'Resolution',100);
pixels = imread(tmp);
if isempty(pixels) || min(pixels(:)) == max(pixels(:))
    error('rap:ImageProbe','PNG is empty or constant.');
end
info = struct('height',size(pixels,1),'width',size(pixels,2));
movefile(tmp,fullfile(folder,'probe.png'),'f');
end

function info = runProjectTests()
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
contracts = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','contractsTest.m'));
recovery = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','recoveryTest.m'));
data = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','dataTest.m'));
packing = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','packingTest.m'));
erc = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','ercTest.m'));
methodsSuite = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','methodsTest.m'));
smallExact = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','smallExactTest.m'));
compare = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','compareTest.m'));
stageRun = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','stageRunTest.m'));
gateRun = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','gateRunTest.m'));
recall = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','recallTest.m'));
safety = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','safetyTest.m'));
arm = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','armTest.m'));
move = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','moveTest.m'));
runSuite = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','runTest.m'));
recallGate = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','recallGateTest.m'));
newPallet = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','newPalletTest.m'));
cellSuite = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','cellTest.m'));
warehouse = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','warehouseTest.m'));
traffic = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','trafficTest.m'));
recallFlow = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','recallFlowTest.m'));
twoArm = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','twoArmTest.m'));
scene = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','sceneTest.m'));
island = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','islandTest.m'));
rack = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','rackTest.m'));
islandScene = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','islandSceneTest.m'));
flowGate = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','flowGateTest.m'));
heavy = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','heavyTest.m'));
oversize = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','oversizeTest.m'));
priority = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','priorityTest.m'));
expressCart = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','expressCartTest.m'));
orderChange = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','orderChangeTest.m'));
fault = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','faultTest.m'));
battery = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','batteryTest.m'));
supply = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','supplyTest.m'));
stall = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','stallTest.m'));
gate4 = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','gate4Test.m'));
finalLock = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','finalLockTest.m'));
ercExperiment = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','ercExperimentTest.m'));
repair = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','repairTest.m'));
jitter = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','jitterTest.m'));
flowExperiment = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','flowExperimentTest.m'));
executionOrder = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','executionOrderTest.m'));
warehouseSmoke = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','warehouseSmokeTest.m'));
weakSpot = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','weakSpotTest.m'));
statistics = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','statisticsTest.m'));
ci = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','ciTest.m'));
release = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','releaseTest.m'));
stress = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','stressTest.m'));
capacity = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','capacityTest.m'));
orbit = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','orbitTest.m'));
speed = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','speedTest.m'));
property = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','propertyTest.m'));
cartScan = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','cartScanTest.m'));
fairBaseline = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','fairBaselineTest.m'));
poolChoice = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','poolChoiceTest.m'));
freeRebuild = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','freeRebuildTest.m'));
allRules = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','allRulesTest.m'));
ciSmoke = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','ciSmokeTest.m'));
packSearch = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','packSearchTest.m'));
if isempty(contracts) || isempty(recovery) || isempty(data) || isempty(packing) || ...
        isempty(erc) || isempty(methodsSuite) || isempty(smallExact) || isempty(compare) || isempty(stageRun) || ...
        isempty(gateRun) || isempty(recall) || isempty(safety) || isempty(arm) || isempty(move) || isempty(runSuite) || isempty(recallGate) || isempty(newPallet) || isempty(cellSuite) || isempty(warehouse) || isempty(traffic) || isempty(recallFlow) || isempty(twoArm) || isempty(scene) || isempty(island) || isempty(rack) || isempty(islandScene) || isempty(flowGate) || isempty(heavy) || isempty(oversize) || isempty(priority) || isempty(expressCart) || isempty(orderChange) || isempty(fault) || isempty(battery) || isempty(supply) || isempty(stall) || isempty(gate4) || isempty(finalLock) || isempty(ercExperiment) || isempty(repair) || isempty(jitter) || isempty(flowExperiment) || isempty(executionOrder) || isempty(warehouseSmoke) || isempty(weakSpot) || isempty(statistics) || isempty(ci) || isempty(release) || isempty(stress) || isempty(capacity) || isempty(orbit) || isempty(speed) || isempty(property) || isempty(cartScan) || isempty(fairBaseline) || isempty(poolChoice) || isempty(freeRebuild) || isempty(allRules) || isempty(ciSmoke) || isempty(packSearch)
    error('rap:MissingTests','All sixty project suites must contain tests.');
end
suite = [reshape(contracts,1,[]) reshape(recovery,1,[]) reshape(data,1,[]) ...
    reshape(packing,1,[]) reshape(erc,1,[]) reshape(methodsSuite,1,[]) reshape(smallExact,1,[]) ...
    reshape(compare,1,[]) reshape(stageRun,1,[]) reshape(gateRun,1,[]) reshape(recall,1,[]) ...
    reshape(safety,1,[]) reshape(arm,1,[]) reshape(move,1,[]) reshape(runSuite,1,[]) reshape(recallGate,1,[]) reshape(newPallet,1,[]) reshape(cellSuite,1,[]) reshape(warehouse,1,[]) reshape(traffic,1,[]) reshape(recallFlow,1,[]) reshape(twoArm,1,[]) reshape(scene,1,[]) reshape(island,1,[]) reshape(rack,1,[]) reshape(islandScene,1,[]) reshape(flowGate,1,[]) reshape(heavy,1,[]) reshape(oversize,1,[]) reshape(priority,1,[]) reshape(expressCart,1,[]) reshape(orderChange,1,[]) reshape(fault,1,[]) reshape(battery,1,[]) reshape(supply,1,[]) reshape(stall,1,[]) reshape(gate4,1,[]) reshape(finalLock,1,[]) reshape(ercExperiment,1,[]) reshape(repair,1,[]) reshape(jitter,1,[]) reshape(flowExperiment,1,[]) reshape(executionOrder,1,[]) reshape(warehouseSmoke,1,[]) reshape(weakSpot,1,[]) reshape(statistics,1,[]) reshape(ci,1,[]) reshape(release,1,[]) reshape(stress,1,[]) reshape(capacity,1,[]) reshape(orbit,1,[]) reshape(speed,1,[]) reshape(property,1,[]) reshape(cartScan,1,[]) reshape(fairBaseline,1,[]) reshape(poolChoice,1,[]) reshape(freeRebuild,1,[]) reshape(allRules,1,[]) reshape(ciSmoke,1,[]) reshape(packSearch,1,[])];
[transcript, results] = evalc('run(suite)');
info = rap.stageTestReport(results,numel(suite),transcript);
end

function info = libraryCheck()
% S1 startup check only. Never build or simulate a model.
alreadyOpen = bdIsLoaded('simulink');
if ~alreadyOpen
    load_system('simulink');
    closeLibrary = onCleanup(@() close_system('simulink',0)); %#ok<NASGU>
end
if ~bdIsLoaded('simulink')
    error('rap:LibraryProbe','The Simulink library was not loaded.');
end
info = struct('libraryLoaded',true,'alreadyLoaded',alreadyOpen);
info.product = ver('simulink');
end
