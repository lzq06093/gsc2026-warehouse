function stage = stageS6()
%STAGES6 One gate order per checkpoint, followed by four paired comparisons.
stage.name = "S6";
stage.jobs = [reshape(compose("o%03d",(1:200).'),1,[]) "compare"];
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 1200;
stage.reserveSeconds = 120;
stage.stageSeconds = 14400;
stage.probe = @rap.probeS6;
end
