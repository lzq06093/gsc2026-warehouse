function stage = stageS16(group)
%STAGES16 One matched tuning warehouse treatment per checkpoint.
if nargin<1
    group = "tuning";
end
if ~isequal(group,"tuning")
    error('rap:FinalLocked','Flow pilots accept only the tuning set.');
end
stage.name = "S16";
stage.jobs = compose("w%03d",1:10);
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 14400;
stage.reserveSeconds = 2400;
stage.stageSeconds = 86400;
stage.probe = @rap.probeS16;
end
