function stage = stageS8()
%STAGES8 Compare the discrete model with a synchronous MATLAB loop.
stage.name = "S8";
stage.jobs = [compose("c%02d",1:5) compose("r%02d",1:20)];
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 1200;
stage.reserveSeconds = 120;
stage.stageSeconds = 3600;
stage.probe = @rap.probeS8;
end
