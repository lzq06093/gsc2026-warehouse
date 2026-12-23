classdef contractsTest < matlab.unittest.TestCase
    % T1 only. No input dataset, random variables or simulated warehouse.
    methods (TestClassSetup)
        function useProjectSource(tc)
            root = fileparts(fileparts(mfilename('fullpath')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(root,'src')));
        end
    end

    methods (Test)
        function unitsAndLimits(tc)
            c = rap.config();
            tc.verifyEqual([c.palletSizeMm c.maxHeightMm c.maxWeightKg], ...
                [1200 800 1500 1000],'AbsTol',1e-12);
            tc.verifyEqual(c.minSupportRatio,0.8,'AbsTol',1e-12);
            tc.verifyEqual(c.toleranceMm,1e-6,'AbsTol',1e-15);
            tc.verifyEqual(c.horizontalRotationsDeg,[0 90],'AbsTol',1e-12);
        end

        function unknownFieldsAreRepresentable(tc)
            tc.verifyEmpty(rap.validateBox(exampleBox()));
        end

        function knownFalseIsDifferentFromUnknown(tc)
            b = exampleBox();
            b.fragile = false;
            tc.verifyTrue(hasIssue(b,"fragile"));
            b.fragileUnknown = false;
            tc.verifyEmpty(rap.validateBox(b));
        end

        function allFlagsRequireMarkers(tc)
            b = rmfield(exampleBox(),{'fragileUnknown','uprightOnlyUnknown','valuableUnknown'});
            issues = rap.validateBox(b);
            tc.verifyEqual(nnz(contains(issues,"Unknown:")),3);
        end

        function flagsMustBeLogical(tc)
            b = exampleBox();
            b.uprightOnly = 1;
            b.valuableUnknown = 1;
            tc.verifyTrue(hasIssue(b,"uprightOnly"));
            tc.verifyTrue(hasIssue(b,"valuableUnknown"));
        end

        function identifiersAreStrings(tc)
            b = exampleBox();
            b.boxId = "";
            b.orderId = "   ";
            b.sellerId = 'seller';
            b.productId = 23;
            b.lotId = ["lot1" "lot2"];
            tc.verifyNumElements(rap.validateBox(b),5);
        end

        function dimensionsAndMass(tc)
            b = exampleBox();
            b.lengthMm = -1;
            b.widthMm = 0;
            b.heightMm = Inf;
            b.weightKg = NaN;
            tc.verifyNumElements(rap.validateBox(b),4);
        end

        function rejectsCoercion(tc)
            b = exampleBox();
            b.lengthMm = single(88);
            b.heightMm = 3+2i;
            b.weightKg = [3 4];
            tc.verifyNumElements(rap.validateBox(b),3);
        end

        function invalidRecordShapes(tc)
            b = exampleBox();
            tc.verifyNotEmpty(rap.validateBox([]));
            tc.verifyNotEmpty(rap.validateBox([b b]));
            tc.verifyNotEmpty(rap.validateBox(struct()));
        end

        function zeroAndUpperBoundary(tc)
            b = exampleBox();
            b.recallProbability = 0;
            tc.verifyEmpty(rap.validateBox(b));
            b.recallProbability = 1-eps;
            tc.verifyEmpty(rap.validateBox(b));
            b.recallProbability = 1;
            tc.verifyTrue(hasIssue(b,"recallProbability"));
        end

        function invalidProbabilities(tc)
            b = exampleBox();
            b.recallProbability = -0.01;
            tc.verifyTrue(hasIssue(b,"recallProbability"));
            b.recallProbability = NaN;
            tc.verifyTrue(hasIssue(b,"recallProbability"));
            b.recallProbability = 1.01;
            tc.verifyTrue(hasIssue(b,"recallProbability"));
        end

        function provenanceIsMandatory(tc)
            b = exampleBox();
            tc.verifyTrue(hasIssue(rmfield(b,'isSyntheticRecall'),"isSyntheticRecall"));
            b.isSyntheticRecall = false;
            tc.verifyTrue(hasIssue(b,"isSyntheticRecall"));
            b.isSyntheticRecall = 1;
            tc.verifyTrue(hasIssue(b,"isSyntheticRecall"));
        end

        function highRiskAcceptsBothLogicalValues(tc)
            b = exampleBox();
            b.isHighRisk = true;
            tc.verifyEmpty(rap.validateBox(b));
            b.isHighRisk = false;
            tc.verifyEmpty(rap.validateBox(b));
        end

        function highRiskIsRequired(tc)
            b = rmfield(exampleBox(),'isHighRisk');
            tc.verifyTrue(hasIssue(b,"isHighRisk"));
        end

        function highRiskRejectsNumber(tc)
            b = exampleBox();
            b.isHighRisk = 1;
            tc.verifyTrue(hasIssue(b,"isHighRisk"));
        end

        function highRiskRejectsString(tc)
            b = exampleBox();
            b.isHighRisk = "true";
            tc.verifyTrue(hasIssue(b,"isHighRisk"));
        end

        function highRiskRejectsEmptyLogical(tc)
            b = exampleBox();
            b.isHighRisk = false(0,0);
            tc.verifyTrue(hasIssue(b,"isHighRisk"));
        end

        function highRiskRejectsLogicalVector(tc)
            b = exampleBox();
            b.isHighRisk = [true false];
            tc.verifyTrue(hasIssue(b,"isHighRisk"));
        end

        function timeAndPosition(tc)
            b = exampleBox();
            b.deadlineS = -1;
            b.maxLoadKg = Inf;
            b.positionMm = [NaN 5 0];
            tc.verifyNumElements(rap.validateBox(b),3);
            b.positionMm = [100 200 300];
            b.maxLoadKg = 0;
            b.deadlineS = 0;
            tc.verifyEmpty(rap.validateBox(b));
        end

        function rotationsAreHorizontal(tc)
            b = exampleBox();
            b.allowedRotationsDeg = [0 180];
            tc.verifyTrue(hasIssue(b,"allowedRotationsDeg"));
            b.allowedRotationsDeg = [90 90];
            tc.verifyTrue(hasIssue(b,"allowedRotationsDeg"));
            b.allowedRotationsDeg = 90;
            tc.verifyEmpty(rap.validateBox(b));
        end

        function independentStateFields(tc)
            b = exampleBox();
            b.state = "InProgress";
            b.recallState = "OnPallet";
            tc.verifyNumElements(rap.validateBox(b),2);
            b.state = "OnPallet";
            b.recallState = "InProgress";
            tc.verifyEmpty(rap.validateBox(b));
        end

        function allAutomaticBoxPairs(tc)
            ref = readReference();
            c = rap.config();
            tc.verifyEqual(c.boxStates,reshape(string(ref.boxStates),1,[]));
            tc.verifyEqual(stateMatrix(c.boxStates,"box",false),ref.automaticBox);
            tc.verifyEqual(stateMatrix(c.boxStates,"box",true),ref.automaticBox);
        end

        function allPalletPairs(tc)
            ref = readReference();
            c = rap.config();
            tc.verifyEqual(c.palletStates,reshape(string(ref.palletStates),1,[]));
            tc.verifyEqual(stateMatrix(c.palletStates,"pallet",false),ref.normalPallet);
            tc.verifyEqual(stateMatrix(c.palletStates,"pallet",true),ref.recallPallet);
        end

        function heldAndTerminalStates(tc)
            tc.verifyEmpty(rap.nextStates("Held"));
            tc.verifyEmpty(rap.nextStates("Shipped"));
            tc.verifyEmpty(rap.nextStates("Returned"));
        end

        function invalidStateRequests(tc)
            tc.verifyError(@() rap.nextStates("Unknown"),'rap:InvalidState');
            tc.verifyError(@() rap.nextStates("Open"),'rap:InvalidState');
            tc.verifyError(@() rap.nextStates(string(missing)),'rap:InvalidState');
            tc.verifyError(@() rap.nextStates("Stored","pallet"),'rap:InvalidState');
            tc.verifyError(@() rap.nextStates("Closed","pallet",1),'rap:InvalidRecallFlag');
            tc.verifyError(@() rap.nextStates("Held","robot"),'rap:InvalidEntity');
        end

        function validEvents(tc)
            names = ["OrderArrival" "BoxArrival" "RecallRequest" "OrderChange" ...
                "RobotFailure" "RobotRecovery" "AisleClosure" "AisleReopening" ...
                "LowBattery" "TaskCompletion" "SafetyGateRejection"];
            c = rap.config();
            tc.verifyEqual(sort(c.eventTypes),sort(names));
            tc.verifyTrue(all(cellfun(@validEvent,cellstr(names))));
        end

        function rejectsInvalidEvents(tc)
            e = struct('eventId',"  ",'type',"Missing",'timeS',-1);
            tc.verifyNumElements(rap.validateEvent(e),4);
            e.eventId = "event-1";
            e.type = "BoxArrival";
            e.timeS = single(4);
            e.payload = struct();
            tc.verifyNumElements(rap.validateEvent(e),1);
            e.timeS = Inf;
            tc.verifyNumElements(rap.validateEvent(e),1);
        end
    end
end

function b = exampleBox()
unknown = string(missing);
b = struct('boxId',"box-01",'orderId',"order-01",'sellerId',unknown, ...
    'productId',"sku-01",'lotId',unknown,'destination',"EuroPallet", ...
    'storageConditions',unknown,'robotId',unknown,'palletId',unknown, ...
    'lengthMm',600,'widthMm',400,'heightMm',200,'weightKg',7.5, ...
    'allowedRotationsDeg',[0 90],'deadlineS',NaN,'maxLoadKg',NaN, ...
    'recallProbability',0.03,'isSyntheticRecall',true,'isHighRisk',false, ...
    'state',"Received",'recallState',"None",'positionMm',NaN(1,3), ...
    'fragile',false(0,0),'fragileUnknown',true, ...
    'uprightOnly',true,'uprightOnlyUnknown',false, ...
    'valuable',false(0,0),'valuableUnknown',true);
end

function tf = hasIssue(b, name)
tf = any(startsWith(rap.validateBox(b),name + ":"));
end

function ref = readReference()
file = fullfile(fileparts(mfilename('fullpath')),'fixtures','transitions.json');
ref = jsondecode(fileread(file));
end

function m = stateMatrix(states, entity, recall)
m = false(numel(states));
for row = 1:numel(states)
    allowed = rap.nextStates(states(row),entity,recall);
    if ~all(ismember(allowed,states)) || numel(unique(allowed)) ~= numel(allowed)
        error('rap:BadDestination','Duplicate or unknown transition target.');
    end
    m(row,:) = ismember(states,allowed);
end
end

function tf = validEvent(kind)
event = struct('eventId',"event-1",'timeS',0,'type',string(kind),'payload',struct());
tf = isempty(rap.validateEvent(event));
end
