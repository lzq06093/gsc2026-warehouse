function status = s1Failure(name)
%S1FAILURE Centralize the meaning of optional checks.
c = rap.config();
if ismember(name, c.optionalProbes)
    status = "unavailable";
else
    status = "failed";
end
end
