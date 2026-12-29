function info = solverResult(x, fval, exitflag)
%SOLVERRESULT Confirm the integer optimum, including the objective and exit flag.
%   Inputs - Decision vector, objective and termination code.
%   Outputs - Checked solver receipt.
%   Units - objective units and integer code.
%   Errors - Local identifiers include rap:SolverProbe.
info = struct('x',x,'objective',fval,'exitflag',exitflag);
if ~isscalar(exitflag) || exitflag ~= 1 || ~isscalar(x) || ~isfinite(x) || ...
        abs(x-1) > 1e-8 || ~isscalar(fval) || ~isfinite(fval) || abs(fval-1) > 1e-8
    error('rap:SolverProbe','The integer optimum was not confirmed.');
end
end
