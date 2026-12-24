function stage = stageS5()
%STAGES5 Tuning rows followed by one aggregate checkpoint.
stage.name = "S5";
stage.jobs = [reshape(compose("o%02d",(1:50).'),1,[]) "tune"];
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 600;
stage.reserveSeconds = 120;
stage.stageSeconds = 7200;
stage.probe = @rap.probeS5;
end
