function START_HERE(stageName)
%START_HERE Run at most one registered stage. Named runs are for development.
if nargin == 0
    stageName = "";
end
root = fileparts(mfilename('fullpath'));
previousPath = path;
restorePath = onCleanup(@() path(previousPath)); %#ok<NASGU>
addpath(fullfile(root,'src'),'-begin');
[summary,archive] = rap.dispatchStage(root,stageName,rap.stageRegistry());
if isempty(summary)
    fprintf('All stages complete. Nothing to run. / 全段階が完了しました。\n');
    return
end
if summary.status ~= "COMPLETE"
    error('rap:IncompleteStage','%s status %s. Inspect %s.',summary.stage,summary.status,archive);
end
end
