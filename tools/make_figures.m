function folder = make_figures(mode,source,folder,indices)
%MAKE_FIGURES Regenerate all archived charts and numeric sidecars without a GUI.
if nargin<1
    mode = "pilot";
end
root = fileparts(fileparts(mfilename('fullpath')));
original = path;
restore = onCleanup(@()path(original));
addpath(fullfile(root,'src'));
rap.analysisPlan(mode);
if nargin<2 || strlength(source)==0
    source = fullfile(root,'results');
end
if nargin<3 || strlength(folder)==0
    folder = string(fullfile(root,'out','figures-v67'));
    if isfolder(folder)
        stamp = string(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS'));
        folder = fullfile(folder,"run-"+stamp+"-JST");
    end
end
folder = string(folder);
if nargin<4
    indices = 1:12;
end
assert(all(ismember(indices,1:12)) && numel(unique(indices))==numel(indices) && ~isempty(indices));
assert(~isfolder(folder) && ~isfile(folder),'rap:FigureOutput','Choose a new directory.');
D = rap.figureSources(source,mode);
rap.claimAnalysisOutput(folder);
fprintf('Output: %s\n',folder);
rap.writeFigureData(D,folder);
for k = reshape(indices,1,[])
    fprintf('Figure %02d %s\n',k,D.names(k));
    stem = fullfile(folder,D.names(k));
    p = rap.FigurePage(mode,D.plan.interval);
    release = onCleanup(@()delete(p));
    description = rap.drawFigure(p,k,D);
    p.saveFiles(stem);
    clear release
    f = fopen(stem+".md",'wb');
    assert(f>=0);
    guard = onCleanup(@()fclose(f));
    fprintf(f,'%s\n',description);
    clear guard
end
fprintf('Saved %d figures. Raster size 3000 by 1900 at 300 dpi.\n',numel(indices));
end
