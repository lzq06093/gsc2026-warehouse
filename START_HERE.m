function START_HERE()
%START_HERE Run only the S1 environment stage from MATLAB Online.
if ispc || ismac
    error('rap:OnlineOnly', 'Use MATLAB Online. / MATLAB Online で実行してください。');
end
root = fileparts(mfilename('fullpath'));
previousPath = path;
restorePath = onCleanup(@() path(previousPath)); %#ok<NASGU>
addpath(fullfile(root,'src'),'-begin');
rap.runS1(root,@rap.probeS1);
end
