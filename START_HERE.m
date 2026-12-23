function START_HERE()
%START_HERE Run only the S1 environment stage.
root = fileparts(mfilename('fullpath'));
previousPath = path;
restorePath = onCleanup(@() path(previousPath)); %#ok<NASGU>
addpath(fullfile(root,'src'),'-begin');
[summary,archive] = rap.runS1(root,@rap.probeS1);
if summary.status ~= "COMPLETE"
    error('rap:IncompleteS1','S1 status %s. Inspect %s.',summary.status,archive);
end
end
