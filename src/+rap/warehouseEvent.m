function W = warehouseEvent(W,timeS,kind,boxId,palletId,robotId)
%WAREHOUSEEVENT Allocate IDs on insertion, independently of completion time.
if nargin < 4
    boxId = "";
end
if nargin < 5
    palletId = "";
end
if nargin < 6
    robotId = "";
end
type = "TaskCompletion";
if kind == "OrderArrival"
    type = kind;
    payload = struct('orderId',boxId);
elseif kind == "RobotFailure" || kind == "RobotRecovery"
    type = kind;
    payload = struct('robotId',robotId);
elseif kind == "BoxArrival" || kind == "RecallRequest"
    type = kind;
    payload = struct('boxId',boxId);
else
    payload = struct('kind',kind,'robotId',robotId,'boxId',boxId,'palletId',palletId);
end
if isfield(W,'fault') && type=="TaskCompletion"
    continuing = isfield(W,'jitter') && any(kind==["Pick" "Drop"]) && ...
        W.jitter.padding(str2double(extractAfter(robotId,1)))>0;
    if ~continuing
        W = rap.faultObserve(W,kind,robotId,boxId,palletId,timeS);
    end
end
W.serial = W.serial+1;
W.events(end+1) = struct('eventId',string(sprintf('ev-%06d',W.serial)), ...
    'timeS',timeS,'type',type,'payload',payload);
end
