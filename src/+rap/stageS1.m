function stage = stageS1()
%STAGES1 Settings for the implemented environment and contract checks.
stage.name = "S1";
stage.jobs = ["environment" "memory" "integerSolver" "statistics" "image" "tests" "simulink"];
stage.optionalProbes = ["memory" "simulink"];
stage.sessionSeconds = 600;
stage.reserveSeconds = 120;
stage.stageSeconds = 1800;
stage.probe = @rap.probeS1;
end
