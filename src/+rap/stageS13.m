function stage = stageS13(group)
%STAGES13 E4 pilot, one checkpoint per tuning order.
if nargin==0
    group = "tuning";
end
if ~isequal(group,"tuning")
    error('rap:FinalLocked','Only the tuning pilot is available.');
end
stage.name = "S13";
stage.jobs = compose("o%03d",1:50);
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 7200;
stage.reserveSeconds = 600;
stage.stageSeconds = 86400;
stage.probe = @rap.probeS13;
end
