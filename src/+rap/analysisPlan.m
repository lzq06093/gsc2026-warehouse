function p = analysisPlan(mode)
%ANALYSISPLAN Validate the prespecified comparisons before opening any result file.
%   Inputs - Pilot or formal mode.
%   Outputs - Locked contrasts, resampling settings and interval choice.
%   Units - indices, rates and unit-specific contrasts.
%   Errors - Local identifiers include rap:AnalysisMode, rap:AnalysisPlan, rap:UndecidedInterval.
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
assert(rap.gate4Hash(canonical)=="f92cf13078f7e92fc7a799e5d75a36bbb05477812a023109ae054cef7b36db1b", ...
    'rap:AnalysisPlan','The predeclared analysis has changed.');
end
