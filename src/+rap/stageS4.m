function stage = stageS4()
%STAGES4 Timing only, one checkpoint per tuning order.
stage.name = "S4";
stage.jobs = reshape(compose("o%02d",(1:10).'),1,[]);
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 600;
stage.reserveSeconds = 120;
stage.stageSeconds = 1800;
stage.probe = @rap.probeS4;
end
