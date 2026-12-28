function names = weakFamilies(s,t)
%WEAKFAMILIES Incident families introduced by the observed checkpoint.
% Completed events remain in the episode because custody can outlive a cause.
labels = ["recall" "unreadable" "stop" "failure" "closure" "battery" ...
    "urgent" "change" "heavy" "oversize" "supply"];
mask = [any(s.recalls(:,3)<=t) ~isempty(s.unreadable) any(s.stops(:,2)<=t) ...
    any([s.failures.startS]<=t) any(s.closures(:,2)<=t) s.chargePct<100 ...
    ~isempty(s.urgent) any([s.changes.timeS]<=t) ~isempty(s.heavy) ...
    any(s.oversize(:,1)<=t) s.supply~="fixed"];
names = "none";
if any(mask)
    names = join(labels(mask),"+");
end
end
