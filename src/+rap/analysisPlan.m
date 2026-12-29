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
assert(rap.gate4Hash(canonical)=="03ff8b0567d76c586887a0e7e602e3989bcf1fb4abbb98096993f767939c91f3", ...
    'rap:AnalysisPlan','The predeclared analysis has changed.');
end
