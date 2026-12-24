function [allowed, exhausted] = stageBudget(spent, elapsed, stage)
%STAGEBUDGET Both limits include the reserve for writing the result bundle.
if nargin < 3
    stage = rap.defaultStage();
end
validateattributes(spent,{'double'},{'scalar','real','finite','nonnegative'});
validateattributes(elapsed,{'double'},{'scalar','real','finite','nonnegative'});
exhausted = spent + elapsed >= stage.stageSeconds - stage.reserveSeconds;
allowed = ~exhausted && elapsed < stage.sessionSeconds - stage.reserveSeconds;
end
