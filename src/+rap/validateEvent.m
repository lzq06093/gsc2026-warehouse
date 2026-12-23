function issues = validateEvent(event)
%VALIDATEEVENT Check the v1 event envelope. Payload semantics are not specified.
issues = strings(0, 1);
if ~isstruct(event) || ~isscalar(event)
    issues = "event: expected one scalar struct";
    return
end
c = rap.config();
if ~isfield(event, 'eventId') || ~isstring(event.eventId) || ...
        ~isscalar(event.eventId) || ismissing(event.eventId) || ...
        strlength(strip(event.eventId)) == 0
    issues(end+1, 1) = "eventId: expected nonblank string";
end
if ~isfield(event, 'timeS') || ~isa(event.timeS, 'double') || ...
        ~isscalar(event.timeS) || ~isreal(event.timeS) || ...
        ~isfinite(event.timeS) || event.timeS < 0
    issues(end+1, 1) = "timeS: expected finite nonnegative seconds";
end
if ~isfield(event, 'type') || ~isstring(event.type) || ...
        ~isscalar(event.type) || ismissing(event.type) || ...
        ~ismember(event.type, c.eventTypes)
    issues(end+1, 1) = "type: unknown event";
end
if ~isfield(event, 'payload')
    issues(end+1, 1) = "payload: missing field";
end
end
