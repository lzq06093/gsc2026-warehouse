function [status, remaining, errors, notes] = stageSummary(records, stage)
%STAGESUMMARY Keep errors from completed probes, even after an unrelated error.
if nargin < 2
    stage = rap.defaultStage();
end
errors = "";
notes = "";
remaining = 0;
failed = false;
for k = 1:numel(records)
    r = records{k};
    if isempty(r)
        remaining = remaining + 1;
        continue
    end
    line = r.name + " [" + r.status + "] " + r.diagnostic + newline;
    if r.status == "failed" || ...
            (r.status == "unavailable" && rap.stageFailure(r.name,stage) == "failed")
        failed = true;
        errors = errors + line;
        remaining = remaining + 1;
    elseif r.status == "unavailable" || strlength(r.diagnostic) > 0
        notes = notes + line;
    end
end
if failed
    status = "ERROR";
elseif remaining > 0
    status = "CONTINUE";
else
    status = "COMPLETE";
end
end
