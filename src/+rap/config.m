function c = config()
%CONFIG Register implemented stages in execution order. Times are in seconds.
[c.codeVersion,versions] = rap.codeVersion();
c.stages(1).name = "S1";
c.stages(1).computeVersion = versions.S1;
c.stages(1).jobs = ["environment" "memory" "integerSolver" "statistics" "image" "tests" "simulink"];
c.stages(1).optionalProbes = ["memory" "simulink"];
c.stages(1).sessionSeconds = 600;
c.stages(1).reserveSeconds = 120;
c.stages(1).stageSeconds = 1800;
c.stages(1).probe = @rap.probeS1;
% Retain the original test interface. Execution uses the stage registry.
c.s1Jobs = c.stages(1).jobs;

% Record definitions. Dimensions in mm, mass in kg, time in s.
c.schemaVersion = "v1";
c.palletSizeMm = [1200 800];
c.maxHeightMm = 1500;
c.maxWeightKg = 1000;
c.minSupportRatio = 0.80;
c.toleranceMm = 1e-6;
c.horizontalRotationsDeg = [0 90];
c.boxStates = ["Received" "Stored" "InTransit" "Staged" "OnPallet" ...
    "Buffered" "Loaded" "Held" "Shipped" "Returned"];
c.palletStates = ["Open" "Closed" "Loaded" "Shipped"];
c.recallStates = ["None" "Requested" "InProgress" "Completed" "HandedToHuman"];
c.eventTypes = ["OrderArrival" "BoxArrival" "RecallRequest" "OrderChange" ...
    "RobotFailure" "RobotRecovery" "AisleClosure" "AisleReopening" ...
    "LowBattery" "TaskCompletion" "SafetyGateRejection"];
end
