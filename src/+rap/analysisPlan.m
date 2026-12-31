function p = analysisPlan(mode)
%ANALYSISPLAN Validate the prespecified comparisons before opening any result file.
%   Inputs - Pilot or formal mode.
%   Outputs - Locked contrasts, resampling settings and interval choice.
%   Units - indices, rates and unit-specific contrasts.
%   Errors - rap:AnalysisMode, rap:AnalysisPlan, rap:UndecidedInterval,
%   rap:PrimaryInterval or rap:FinalLocked.
if nargin==0
    mode = "pilot";
end
mode = string(mode);
assert(isscalar(mode) && ismember(mode,["pilot" "formal"]),'rap:AnalysisMode','Unknown analysis mode.');
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
payload = fileread(fullfile(root,'config','analysis_plan.json'),Encoding="UTF-8");
p = jsondecode(payload);
method = string(p.interval);
if mode=="formal" && method=="undecided"
    error('rap:UndecidedInterval','Decide the interval before opening formal results.');
end
assert(isscalar(method) && ismember(method,["undecided" "percentile" "bca" "studentized"]), ...
    'rap:AnalysisPlan','Unknown interval.');
canonical = strrep(payload,['"interval": "' char(method) '"'],'"interval": "undecided"');
assert(rap.gate4Hash(canonical)=="57591af763df50374a0a2b973f8bdf615fd469a49392ea5346199a1410ae0ab0", ...
    'rap:AnalysisPlan','The predeclared analysis has changed.');
% The normalized digest protects every other field. Pin the decision separately.
assert(method=="bca",'rap:PrimaryInterval','BCa is the only approved primary interval.');
assert(mode=="pilot",'rap:FinalLocked','Formal results remain locked after interval selection.');
end
