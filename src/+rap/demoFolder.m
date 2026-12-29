function [folder,cases] = demoFolder(key)
%DEMOFOLDER Reserve an exclusive output folder for a synthetic demonstration.
%   Inputs - One of the four demonstration names.
%   Outputs - An exclusive path and the walkthrough fixture.
%   Units - JST timestamps.
%   Errors - Local identifiers include demo:Fixture, demo:Name.
assert(isstring(key) && isscalar(key) && ismember(key,["pallet","warehouse","bargain","cell"]), ...
    'demo:Name','Unknown demonstration.');
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
cases = jsondecode(fileread(fullfile(root,'tests','fixtures','walkthrough.json'),Encoding="UTF-8"));
assert(string(cases.schema)=="synthetic-review/1",'demo:Fixture','Unexpected example schema.');
stamp = string(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS'));
folder = fullfile(root,'out','examples',key+"-"+stamp+"-JST");
rap.claimAnalysisOutput(folder);
end
