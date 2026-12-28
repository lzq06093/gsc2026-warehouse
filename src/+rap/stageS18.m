function stage = stageS18()
%STAGES18 Offline problem discovery, one paired case or rejection per attempt.
stage.name = "S18";
stage.jobs = rap.weakRoster();
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 7200;
stage.reserveSeconds = 600;
stage.stageSeconds = 28800;
stage.probe = @rap.probeS18;
end
