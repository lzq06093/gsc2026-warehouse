function [stage,within] = ciSmokeStage()
%CISMOKESTAGE Copy the complete S1 roster with a single hosted execution budget.
%   Inputs - None. Hosted verification opts into this policy explicitly.
%   Outputs - S1 descriptor and a predicate on pre-export time, final time and pending probes.
%   Units - Seconds inclusive of the export reserve.
%   Errors - rap:CiSmokeRoster if the registered job list changes.
c = rap.stageRegistry();
stage = c.stages(1);
assert(stage.name=="S1" && isequal(stage.jobs, ...
    ["environment" "memory" "integerSolver" "statistics" "image" "tests" "simulink"]), ...
    'rap:CiSmokeRoster','Expected all seven probes in their original order.');
stage.sessionSeconds = 7200;
stage.stageSeconds = 7200;
within = @(before,after,left) before>=0 && after>=before && after<stage.stageSeconds && ...
    (left==0 || before<stage.sessionSeconds-stage.reserveSeconds);
end
