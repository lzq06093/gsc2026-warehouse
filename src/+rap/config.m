function c = config()
%CONFIG Shared T1 definitions. Dimensions in mm, mass in kg, time in s.
c.codeVersion = "v03";
c.s1Jobs = ["environment" "memory" "integerSolver" "statistics" "image" "tests" "simulink"];
c.optionalProbes = ["memory" "simulink"];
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
c.sessionSeconds = 600;
c.reserveSeconds = 120;
c.stageSeconds = 1800;
end
