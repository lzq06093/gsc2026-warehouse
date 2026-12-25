function targets = recallTargets(state, actor)
%RECALLTARGETS Allowed next recall states for the specified actor.
if ~isstring(state) || ~isscalar(state) || ismissing(state) || ...
        ~isstring(actor) || ~isscalar(actor) || ismissing(actor) || ...
        ~(actor == "system" || actor == "human")
    error('rap:EventInput','Expected one recall state and a known actor.');
end
targets = strings(1,0);
switch state
    case "None"
        if actor == "system"
            targets = "Requested";
        end
    case "Requested"
        if actor == "system"
            targets = ["InProgress" "HandedToHuman"];
        end
    case "InProgress"
        if actor == "system"
            targets = ["Completed" "HandedToHuman"];
        end
    case "HandedToHuman"
        if actor == "human"
            targets = "Completed";
        end
    case "Completed"
        return
    otherwise
        error('rap:EventInput','Unknown recall state.');
end
end
