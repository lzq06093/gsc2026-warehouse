function [s,diagnostic,source,number] = scenarioPanel(job)
%SCENARIOPANEL Authentication is distinct from individual proposal rejection.
names = ["random" "rule" "ai"];
hashes = ["c24da06cef3fc72bab79613fdd38dc14448168dae3555e4ce89cf2c7c940ea17" ...
    "41c282bd24f5d116f8536438e10b0becc2d859e468c41fd01d9d3fdc55254bae" ...
    "d4bb366b9456cbf9a872aff3273b203411bf47ac8f24cd96e622ee61d4f10af6"];
j = find(names==extractBefore(job,strlength(job)-1),1);
assert(~isempty(j),'rap:WeakRoster','Unknown panel.');
source = names(j);
number = str2double(extractAfter(job,strlength(source)));
assert(number>=1 && number<=60 && source+compose("%02d",number)==job,'rap:WeakRoster','Unknown proposal.');
here = fileparts(fileparts(fileparts(mfilename('fullpath'))));
file = fullfile(here,'docs','genai',source+"_scenarios.json");
assert(rap.gate4Hash(fileread(file,Encoding="UTF-8"))==hashes(j),'rap:WeakRoster','Changed proposals.');
s = [];
diagnostic = "";
try
    s = rap.readScenario(file,number);
catch ex
    if ~strcmp(ex.identifier,'rap:ScenarioFormat')
        rethrow(ex);
    end
    diagnostic = string(ex.message);
end
if source~="ai"
    reason = "";
    expected = [];
    try
        expected = rap.scenarioControl(source,number);
    catch ex
        if ~strcmp(ex.identifier,'rap:ScenarioFormat')
            rethrow(ex);
        end
        reason = string(ex.message);
    end
    assert(reason==diagnostic && isequaln(s,expected),'rap:WeakRoster','Generated proposal differs at %s.',job);
end
assert(diagnostic~="" || source==s.source,'rap:WeakRoster','Source identity.');
end
