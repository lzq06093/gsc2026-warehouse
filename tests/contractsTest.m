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

        function noEntryToHeld(tc)
            c = rap.config();
            normal = stateMatrix(c.boxStates,"box",false);
            recall = stateMatrix(c.boxStates,"box",true);
            tc.verifyNumElements(find(c.boxStates == "Held"),1);
            tc.verifyFalse(any(normal(:,c.boxStates == "Held")));
            tc.verifyFalse(any(recall(:,c.boxStates == "Held")));
            tc.verifyEqual(rap.nextStates("Loaded"),"Shipped");
            tc.verifyEqual(rap.nextStates("Loaded","box",true),"Shipped");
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

        function orderAcceptsRowOfBoxes(tc)
            order = exampleOrder();
            before = order;
            issues = rap.validateOrder(order);
            tc.verifyEmpty(issues);
            tc.verifyClass(issues,'string');
            tc.verifySize(issues,[0 1]);
            tc.verifyEqual(order,before);
        end

        function orderAcceptsColumnOfBoxes(tc)
            order = exampleOrder();
            order.boxes = order.boxes(:);
            tc.verifyEmpty(rap.validateOrder(order));
        end

        function orderRejectsNonScalarInput(tc)
            expected = "order: expected one scalar struct";
            tc.verifyEqual(rap.validateOrder([]),expected);
            tc.verifyEqual(rap.validateOrder("order"),expected);
            tc.verifyEqual(rap.validateOrder([exampleOrder() exampleOrder()]),expected);
        end

        function orderRequiresEveryField(tc)
            order = exampleOrder();
            tc.verifyEqual(rap.validateOrder(rmfield(order,'orderId')), ...
                "orderId: missing field");
            tc.verifyEqual(rap.validateOrder(rmfield(order,'destination')), ...
                "destination: missing field");
            tc.verifyEqual(rap.validateOrder(rmfield(order,'schemaVersion')), ...
                "schemaVersion: missing field");
            tc.verifyEqual(rap.validateOrder(rmfield(order,'boxes')), ...
                "boxes: missing field");
        end

        function orderRejectsWrongFieldTypes(tc)
            order = exampleOrder();
            order.orderId = 'order-01';
            tc.verifyEqual(rap.validateOrder(order), ...
                "orderId: expected nonblank string, not string(missing)");
            order = exampleOrder();
            order.destination = 1;
            tc.verifyEqual(rap.validateOrder(order), ...
                "destination: expected nonblank string or string(missing)");
            order = exampleOrder();
            order.schemaVersion = ["v1" "v1"];
            tc.verifyEqual(rap.validateOrder(order),"schemaVersion: expected v1");
            order = exampleOrder();
            order.boxes = {exampleBox()};
            tc.verifyEqual(rap.validateOrder(order), ...
                "boxes: expected a nonempty struct row or column");
        end

        function orderIdRejectsBlankAndMissing(tc)
            order = exampleOrder();
            order.orderId = "  ";
            expected = "orderId: expected nonblank string, not string(missing)";
            tc.verifyEqual(rap.validateOrder(order),expected);
            order.orderId = string(missing);
            tc.verifyEqual(rap.validateOrder(order),expected);
            order.orderId = ["order-01" "order-02"];
            tc.verifyEqual(rap.validateOrder(order),expected);
        end

        function orderDestinationMayBeMissing(tc)
            order = exampleOrder();
            order.destination = string(missing);
            tc.verifyEmpty(rap.validateOrder(order));
            order.destination = " ";
            tc.verifyEqual(rap.validateOrder(order), ...
                "destination: expected nonblank string or string(missing)");
            order.destination = ["a" "b"];
            tc.verifyEqual(rap.validateOrder(order), ...
                "destination: expected nonblank string or string(missing)");
        end

        function orderRejectsOtherSchemaVersion(tc)
            order = exampleOrder();
            order.schemaVersion = "v2";
            tc.verifyEqual(rap.validateOrder(order),"schemaVersion: expected v1");
            order.schemaVersion = string(missing);
            tc.verifyEqual(rap.validateOrder(order),"schemaVersion: expected v1");
        end

        function orderRejectsEmptyBoxes(tc)
            order = exampleOrder();
            order.boxes = repmat(exampleBox(),0,1);
            tc.verifyEqual(rap.validateOrder(order), ...
                "boxes: expected a nonempty struct row or column");
        end

        function orderRejectsBoxMatrix(tc)
            order = exampleOrder();
            order.boxes = repmat(exampleBox(),2,2);
            tc.verifyEqual(rap.validateOrder(order), ...
                "boxes: expected a nonempty struct row or column");
        end

        function orderRejectsDuplicateBoxIds(tc)
            order = exampleOrder();
            order.boxes(2).boxId = order.boxes(1).boxId;
            tc.verifyEqual(rap.validateOrder(order), ...
                "boxes(2).boxId: duplicate of boxes(1)");
        end

        function orderRejectsMissingBoxId(tc)
            order = exampleOrder();
            order.boxes(2).boxId = string(missing);
            tc.verifyEqual(rap.validateOrder(order), ...
                "boxes(2).boxId: missing ID cannot be checked for duplicates");
        end

        function orderRejectsForeignOrderId(tc)
            order = exampleOrder();
            order.boxes(2).orderId = "other-order";
            expected = "boxes(2).orderId: expected the orderId of the order";
            tc.verifyEqual(rap.validateOrder(order),expected);
            order.boxes(2).orderId = string(missing);
            tc.verifyEqual(rap.validateOrder(order),expected);
        end

        function orderReportsBoxPosition(tc)
            order = exampleOrder();
            order.boxes(2).lengthMm = -1;
            tc.verifyEqual(rap.validateOrder(order), ...
                "boxes(2).lengthMm: expected positive finite double");
        end

        function orderAcceptsUnknownLogicals(tc)
            order = exampleOrder();
            order.boxes(1).uprightOnly = false(0,0);
            order.boxes(1).uprightOnlyUnknown = true;
            order.boxes(2).uprightOnly = false(0,0);
            order.boxes(2).uprightOnlyUnknown = true;
            tc.verifyEmpty(rap.validateOrder(order));
        end

        function orderReportsAllProblems(tc)
            order = exampleOrder();
            order.destination = " ";
            order.boxes(2).lengthMm = -1;
            tc.verifyTrue(hasOrderIssue(order,"destination"));
            tc.verifyTrue(hasOrderIssue(order,"boxes(2).lengthMm"));
            tc.verifyNumElements(rap.validateOrder(order),2);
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

function order = exampleOrder()
b = exampleBox();
second = b;
second.boxId = "box-02";
order.orderId = "order-01";
order.destination = "EuroPallet";
order.schemaVersion = "v1";
order.boxes = [b second];
end

function tf = hasOrderIssue(order, name)
tf = any(startsWith(rap.validateOrder(order),name + ":"));
end
