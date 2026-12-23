function [allowed, exhausted] = s1Budget(spent, elapsed)
%S1BUDGET Both limits include the reserve for writing the result bundle.
c = rap.config();
validateattributes(spent,{'double'},{'scalar','real','finite','nonnegative'});
validateattributes(elapsed,{'double'},{'scalar','real','finite','nonnegative'});
exhausted = spent + elapsed >= c.stageSeconds - c.reserveSeconds;
allowed = ~exhausted && elapsed < c.sessionSeconds - c.reserveSeconds;
end
