function stage = stageS9()
%STAGES9 One checkpoint per flow scenario and one read-only verdict.
stage.name = "S9";
stage.jobs = [compose("f%02d",1:20) "gate"];
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 5400;
stage.reserveSeconds = 300;
stage.stageSeconds = 21600;
stage.probe = @rap.probeS9;
end
