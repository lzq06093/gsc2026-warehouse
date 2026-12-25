function v = recallVerdict(rows)
%RECALLVERDICT Keep evidence validity separate from the four gate conditions.
tiers = ["lower" "middle" "upper"];
if numel(rows) ~= 20
    error('rap:RecallRows','Expected twenty episodes.');
end
counts = zeros(1,3);
done = zeros(1,3);
for k = 1:20
    r = rows(k);
    target = mod(k-1,3)+1;
    if r.scenario.index ~= k || r.scenario.tier ~= tiers(target)
        error('rap:RecallRows','Scenario identity or tier changed.');
    end
    values = [r.audit.collisions r.audit.unstable r.audit.mismatches];
    if numel(values) ~= 3 || any(~isfinite(values) | values < 0 | values ~= fix(values))
        error('rap:RecallRows','Invalid audit counts.');
    end
    counts = counts+values;
    if isempty(r.steps) || (r.outcome == "done") ~= (r.steps(end).kind == "Close")
        error('rap:RecallRows','Terminal action disagrees with outcome.');
    end
    done(target) = done(target)+(r.outcome == "done");
end
conditions = [counts == 0 done(1) == 7];
v = struct('collisions',counts(1),'unstable',counts(2),'mismatches',counts(3), ...
    'done',done,'conditions',conditions,'qualified',all(conditions));
end
