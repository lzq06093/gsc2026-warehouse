function src = scene_baseline(folder)
%SCENE_BASELINE Resolve only the byte-pinned v58 package copy for paired timings.
% Call after adding the project source and the local benchmark folder to the path.
src = fullfile(folder,'+before59','warehouseScene.m');
assert(isfile(src) && strcmp(which('before59.warehouseScene'),src) && ...
    rap.gate4Hash(fileread(src))=="9c94d7fe760669154f769ca77f1d9489f1c10599f1473b04c346ca9381b55262", ...
    'scene:BenchmarkSource','The requested archived scene reader is absent, shadowed or changed.');
end
