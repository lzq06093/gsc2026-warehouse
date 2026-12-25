function targets = nextStates(state, entity, duringRecall)
%NEXTSTATES Enumerate allowed automatic destinations in the v1 state table.
% No warehouse actions are performed. Held is reserved and has no incoming or outgoing edges.
if nargin < 2
    entity = "box";
end
if nargin < 3
    duringRecall = false;
end
if ~isstring(entity) || ~isscalar(entity) || ismissing(entity) || ...
        ~ismember(entity, ["box" "pallet"])
    error('rap:InvalidEntity', 'Entity must be "box" or "pallet".');
end
if ~islogical(duringRecall) || ~isscalar(duringRecall)
    error('rap:InvalidRecallFlag', 'The recall flag must be scalar logical.');
end
if ~isstring(state) || ~isscalar(state) || ismissing(state)
    error('rap:InvalidState', 'Expected one known state string.');
end
targets = strings(1, 0);
if entity == "pallet"
    switch state
        case "Open"
            targets = "Closed";
        case "Closed"
            targets = "Loaded";
            if duringRecall
                targets = ["Loaded" "Open"];
            end
        case "Loaded"
            targets = "Shipped";
        case "Shipped"
            targets = strings(1, 0);
        otherwise
            error('rap:InvalidState', 'Unknown pallet state.');
    end
    return
end
switch state
    case "Received"
        targets = ["Stored" "InTransit"];
    case "Stored"
        targets = "InTransit";
    case "InTransit"
        targets = ["Staged" "Returned"];
    case "Staged"
        targets = ["OnPallet" "InTransit"];
    case "OnPallet"
        targets = ["Buffered" "InTransit" "Loaded"];
    case "Buffered"
        targets = ["OnPallet" "InTransit"];
    case "Loaded"
        targets = "Shipped";
    case {"Held", "Shipped", "Returned"}
        targets = strings(1, 0);
    otherwise
        error('rap:InvalidState', 'Unknown box state.');
end
end
