function stage = stageS7()
%STAGES7 Twenty predetermined recall episodes followed by a checkpoint verdict.
stage.name = "S7";
stage.jobs = [reshape(compose("r%02d",(1:20).'),1,[]) "gate"];
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 1200;
stage.reserveSeconds = 120;
stage.stageSeconds = 14400;
stage.probe = @rap.probeS7;
end
