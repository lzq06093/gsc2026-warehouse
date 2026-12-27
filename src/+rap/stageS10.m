function stage = stageS10()
%STAGES10 Independent checkpoint per method and exception, plus one verdict.
stage.name = "S10";
stage.jobs = [rap.gate4Jobs() "gate"];
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 7200;
stage.reserveSeconds = 600;
stage.stageSeconds = 64800;
stage.probe = @rap.probeS10;
end
