function status = stageFailure(name, stage)
%STAGEFAILURE Centralize the meaning of optional checks.
if nargin < 2
    stage = rap.defaultStage();
end
if ismember(name, stage.optionalProbes)
    status = "unavailable";
else
    status = "failed";
end
end
