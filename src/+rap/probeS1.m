function record = probeS1(name, folder)
%PROBES1 Return one independent S1 result for MATLAB Online.
% An unavailable memory figure or Simulink library is reported explicitly.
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
        case "memory"
            record.details = memoryCheck();
            record.status = "unavailable";
            record.diagnostic = "MATLAB Online does not expose the account RAM limit via memory(). " + ...
                "Only the allocated test array was measured. See memory.mat.";
            record.seconds = toc(start);
            fprintf('  memory: quota unknown / 容量不明, test array %d bytes\n', ...
                record.details.arrayBytes);
            return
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
    if ismember(name,["simulink" "memory"])
        record.status = "unavailable";
    end
    record.diagnostic = string(getReport(ex,'extended','hyperlinks','off'));
end
record.seconds = toc(start);
fprintf('  %s: %s\n', name, record.status);
end

function info = memoryCheck()
% memory() is unsupported in MATLAB Online. Measure only our own variable.
probeArray = ones(1024,1024,'double');
entry = whos('probeArray');
info = struct('arrayBytes',entry.bytes,'arrayClass',entry.class, ...
    'arraySize',size(probeArray),'quotaKnown',false,'availableRAMKnown',false);
end

function info = imageCheck(folder)
fig = figure('Visible','off','Color','white');
closeFigure = onCleanup(@() close(fig)); %#ok<NASGU>
ax = axes('Parent',fig);
plot(ax,0:3,[0 1 4 9],'-o','LineWidth',1.5);
title(ax,'S1 graphics check | synthetic recall probabilities');
xlabel(ax,'Sample index');
ylabel(ax,'Index squared');
tmp = [tempname(folder) '.png'];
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
file = fullfile(root,'tests','contractsTest.m');
suite = matlab.unittest.TestSuite.fromFile(file);
if isempty(suite)
    error('rap:MissingTests','No T1 tests found.');
end
transcript = evalc('results = run(suite);');
info = struct();
info.transcript = string(transcript);
info.names = string({results.Name});
info.total = numel(results);
info.passed = nnz([results.Passed]);
info.failed = nnz([results.Failed]);
info.incomplete = nnz([results.Incomplete]);
info.allPassed = info.total == numel(suite) && info.total > 0 && ...
    info.passed == info.total && info.failed == 0 && info.incomplete == 0;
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
