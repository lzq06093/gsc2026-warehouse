function c = config()
%CONFIG Shared record definitions.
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
