function stage = stageS2()
%STAGES2 Required dataset and synthetic recall checks.
stage.name = "S2";
stage.jobs = ["data" "recall"];
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 600;
stage.reserveSeconds = 120;
stage.stageSeconds = 1800;
stage.probe = @rap.probeS2;
end
