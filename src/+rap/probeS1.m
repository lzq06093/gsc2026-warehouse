function record = probeS1(name, folder)
%PROBES1 Return one independent S1 result for MATLAB Online.
% Optional probes report unavailability without blocking the stage.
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
                error('rap:OldRelease','T1 targets MATLAB R2025a or newer.');
            end
            record.details.validationTiming = boxTiming();
        case "memory"
            record.details = rap.readMemory();
            if ~record.details.hasHostFigures
                record.status = rap.s1Failure(name);
                record.diagnostic = "MemTotal or MemAvailable could not be read. See memory.mat.";
                record.seconds = toc(start);
                return
            end
        case "integerSolver"
            % The LP relaxation would choose 0.5. The integer optimum is 1.
            opts = optimoptions('intlinprog','Display','off','MaxTime',30);
            [x,fval,exitflag] = intlinprog(1,1,-2,-1,[],[],0,2,[],opts);
            record.details = struct('x',x,'objective',fval,'exitflag',exitflag);
            if exitflag ~= 1 || ~isscalar(x) || ~isfinite(x) || ...
                    abs(x-1) > 1e-8 || ~isfinite(fval) || abs(fval-1) > 1e-8
                error('rap:SolverProbe','The integer optimum was not confirmed.');
            end
        case "statistics"
            p = normcdf(0);
            record.details.normalCdfAtZero = p;
            if ~isfinite(p) || abs(p-0.5) > 1e-12
                error('rap:StatisticsProbe','Unexpected normal CDF at zero.');
            end
        case "image"
            record.details = imageCheck(folder);
        case "tests"
            record.details = runT1Tests();
            if ~record.details.allPassed
                record.diagnostic = "T1 tests failed or were incomplete." + newline + ...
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
    record.status = rap.s1Failure(name);
    record.diagnostic = string(getReport(ex,'extended','hyperlinks','off'));
end
record.seconds = toc(start);
fprintf('  %s: %s\n', name, record.status);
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
tmp = rap.S1Store.temporary(folder,'.png');
exportgraphics(ax,tmp,'Resolution',100);
pixels = imread(tmp);
if isempty(pixels) || min(pixels(:)) == max(pixels(:))
    error('rap:ImageProbe','PNG is empty or constant.');
end
info = struct('height',size(pixels,1),'width',size(pixels,2));
movefile(tmp,fullfile(folder,'probe.png'),'f');
end

function info = runT1Tests()
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
contracts = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','contractsTest.m'));
recovery = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','recoveryTest.m'));
if isempty(contracts) || isempty(recovery)
    error('rap:MissingTests','Both T1 suites must contain tests.');
end
suite = [reshape(contracts,1,[]) reshape(recovery,1,[])];
[transcript, results] = evalc('run(suite)');
info = rap.s1TestReport(results,numel(suite),transcript);
end

function info = libraryCheck()
% S1 startup check only. Never build or simulate a model.
if ispc || ismac
    error('rap:OnlineOnly','This optional check is intended for MATLAB Online.');
end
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
