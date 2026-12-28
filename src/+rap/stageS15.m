function stage = stageS15(group)
%STAGES15 One matched tuning warehouse treatment per checkpoint.
if nargin<1
    group = "tuning";
end
if ~isequal(group,"tuning")
    error('rap:FinalLocked','Flow pilots accept only the tuning set.');
end
stage.name = "S15";
stage.jobs = compose("w%03d",1:280);
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 14400;
stage.reserveSeconds = 600;
stage.stageSeconds = 86400;
stage.probe = @rap.probeS15;
end
