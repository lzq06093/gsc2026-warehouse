function claimAnalysisOutput(folder)
%CLAIMANALYSISOUTPUT Only the process creating the final directory may open its files.
folder = string(folder);
assert(isscalar(folder) && ~ismissing(folder) && strlength(folder)>0, ...
    'rap:AnalysisOutput','An output directory is required.');
target = java.io.File(char(folder));
if ~target.isAbsolute()
    target = java.io.File(char(fullfile(pwd,folder)));
end
% mkdirs returns false for an existing directory, including a concurrent claim.
assert(target.mkdirs(),'rap:AnalysisOutput','Cannot claim a fresh directory for this analysis.');
end
