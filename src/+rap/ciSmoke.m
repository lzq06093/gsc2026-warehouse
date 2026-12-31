function [summary,archive] = ciSmoke(root,probe,elapsed)
%CISMOKE Run every S1 probe in one hosted session and reject incomplete or late evidence.
%   Inputs - Fresh source root. Optional test doubles provide a probe and elapsed seconds.
%   Outputs - The original summary and single ZIP name returned by runStage.
%   Units - Seconds, including a separate check after the export.
%   Errors - rap:CiSmokeBudget for expiry or rap:CiSmokeIncomplete for incomplete evidence.
[stage,within] = rap.ciSmokeStage();
if nargin==1
    probe = stage.probe;
    timer = tic;
    elapsed = @()toc(timer);
end
[summary,archive] = rap.runStage(root,probe,stage,"explicit",true,elapsed);
assert(within(summary.secondsBeforeExport,elapsed(),summary.remaining), ...
    'rap:CiSmokeBudget','Hosted S1 exceeded its computation or export budget.');
assert(summary.status=="COMPLETE" && summary.remaining==0 && summary.reused==0 && ...
    summary.attempted==numel(stage.jobs) && summary.priorSeconds==0 && ...
    all(cellfun(@(row) row.status=="passed" && row.interruptions==0,summary.probes)), ...
    'rap:CiSmokeIncomplete','Every probe must pass in the same fresh session.');
end
