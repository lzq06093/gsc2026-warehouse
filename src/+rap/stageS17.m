function stage = stageS17()
%STAGES17 One matched E7 example per checkpoint, each with both timing variants.
stage.name = "S17";
stage.jobs = ["s01" "s02" "s03" "s04" "g02" "g05" "g17"];
stage.optionalProbes = strings(1,0);
stage.sessionSeconds = 5400;
stage.reserveSeconds = 600;
stage.stageSeconds = 16200;
stage.probe = @rap.probeS17;
end
