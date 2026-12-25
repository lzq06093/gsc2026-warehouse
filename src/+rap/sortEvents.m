function events = sortEvents(events)
%SORTEVENTS Order valid envelopes by time, event priority and six-digit ID.
if ~isstruct(events) || (~isempty(events) && ~isvector(events))
    error('rap:EventInput','Expected an event vector.');
end
priority = ["TaskCompletion" "SafetyGateRejection" "RobotFailure" ...
    "AisleClosure" "RobotRecovery" "AisleReopening" "LowBattery" ...
    "BoxArrival" "RecallRequest" "OrderChange" "OrderArrival"];
keys = zeros(numel(events),3);
for i = 1:numel(events)
    e = events(i);
    if ~isempty(rap.validateEvent(e)) || strlength(e.eventId) ~= 9 || ...
            isempty(regexp(e.eventId,'^ev-[0-9]{6}$','once'))
        error('rap:EventInput','Expected a valid envelope with an ev-NNNNNN ID.');
    end
    keys(i,:) = [e.timeS find(priority == e.type,1) str2double(extractAfter(e.eventId,3))];
end
if numel(unique(keys(:,3))) ~= numel(events)
    error('rap:EventOrder','Repeated event ID.');
end
[~,order] = sortrows(keys,[1 2 3]);
events = reshape(events(order),size(events));
end
