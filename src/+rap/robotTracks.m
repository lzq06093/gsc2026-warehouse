function tracks = robotTracks(W)
%ROBOTTRACKS Return one (timeS+1)-by-2 array per robot, starting at zero.
tracks = cell(size(W.paths));
for r = 1:numel(tracks)
    path = W.paths{r};
    tracks{r} = path(min(1:W.timeS+1,size(path,1)),:);
end
end
