function stage = stageS19(group)
%STAGES19 Register the local 50-order search pilot.
%   Inputs - Optional group. Only "tuning" is accepted.
%   Outputs - Local stage with one checkpoint per original tuning order.
%   Units - Orders and seconds.
%   Errors - rap:FinalLocked for any other input group.
if nargin>0 && ~isequal(group,"tuning")
    error('rap:FinalLocked','Only the original tuning pilot is available.');
end
stage.name = "S19";
stage.jobs = compose("o%03d",1:50);
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 7200;
stage.reserveSeconds = 600;
stage.stageSeconds = 86400;
stage.probe = @rap.probeS19;
end
