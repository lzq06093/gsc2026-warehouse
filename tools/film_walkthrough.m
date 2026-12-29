function [movie,report] = film_walkthrough(name,folder,preview)
%FILM_WALKTHROUGH Local synthetic shots from checked model histories.
% Call with overview, cart, aisle, rack or cell and a new shot directory.
% A true third input writes only sample PNGs and skips the video encoder.
% All movies are silent 1920 by 1080 at 30 fps. No external service is used.
root = fileparts(fileparts(mfilename('fullpath')));
prior = path;
restore = onCleanup(@() path(prior));
addpath(fullfile(root,'src'),fullfile(root,'tools'));
if nargin<3
    preview = false;
end
name = string(name);
assert(isscalar(name) && ismember(name,["overview","cart","aisle","rack","cell"]), ...
    'film:Shot','Expected a synthetic shot name.');
if nargin<2
    folder = fullfile(root,'out','video',name);
end
folder = string(folder);
rap.claimAnalysisOutput(folder);
movie = fullfile(folder,name+".mp4");
stamp = string(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS'));
watch = tic;
fps = 30;
if name=="rack"
    [draw,fig,t,points,credit] = rack();
elseif name=="cell"
    [draw,fig,t,points,credit] = film_demo_cell(folder);
else
    [w,d] = rap.demoWarehouse();
    n = 24*fps;
    if name=="overview"
        n = 120*fps;
    end
    [t,chapter] = rap.demoClock(name,0:n-1);
    [draw,fig] = film_demo_floor(name,w,t,chapter);
    start = find([true diff(chapter)>0]);
    points = unique([1 round((start(1:end-1)+start(2:end))/2) start(end) numel(t)]);
    credit = struct('inputSha',d.inputSha,'source',"B20 rehearsal",'mainEvents',numel(d.events), ...
        'sideEvents',size(d.side.log,1),'boxCount',numel(d.ids),'requestCount',numel(d.requests), ...
        'matched',true,'script',d.script);
end
done = onCleanup(@() close(fig));
assert(isscalar(preview) && islogical(preview) && all(diff(t)>=0) && all(isfinite(t)));
assert(~isempty(t) && all(points>=1 & points<=numel(t)));
frames = points;
if ~preview
    frames = 1:numel(t);
    writer = VideoWriter(movie,'MPEG-4');
    writer.FrameRate = fps;
    writer.Quality = 97;
    open(writer);
    finish = onCleanup(@() close(writer));
end
for k = frames
    draw(k);
    pixels = print(fig,'-RGBImage','-r100');
    assert(isequal(size(pixels),[1080 1920 3]) && max(pixels(:))-min(pixels(:))>100,'film:Raster','Missing or blank frame.');
    if ~preview
        writeVideo(writer,pixels);
    end
    if ismember(k,points)
        imwrite(pixels,fullfile(folder,compose("sample_%04d.png",k)));
    end
    if mod(k,200)==0
        fprintf('%s %d / %d elapsed %.2f s\n',name,k,numel(t),toc(watch));
    end
end
clear done
if preview
    report = struct('sampled',points,'startedJST',stamp,'elapsedSeconds',toc(watch));
else
    clear finish
    report = check_film(movie,numel(t),fps,stamp,watch);
end
saveTrace(folder,struct('name',name,'preview',preview,'frames',numel(t),'seconds',numel(t)/fps, ...
    'modelS',t,'samples',points,'details',credit));
fprintf('Output: %s\n',folder);
end

function saveTrace(folder,values)
f = fopen(fullfile(folder,'timeline.json'),'w','n','UTF-8');
assert(f>0);
done = onCleanup(@() fclose(f));
fprintf(f,'%s\n',jsonencode(values));
end

function [draw,fig,t,points,info] = rack()
clip = rap.rackClip();
t = linspace(0,clip.seconds,ceil(clip.seconds*30/2));
points = unique([1 numel(t) round(linspace(1,numel(t),9)) ...
    1+round(([clip.gripped clip.placed]/clip.seconds)*(numel(t)-1))]);
h = rap.drawRack(clip,rap.rackFrame(clip,0),1);
fig = h.figure;
info = struct('source',"synthetic rack island one",'pickupS',clip.gripped,'placementS',clip.placed, ...
    'sizeMm',clip.sizeMm,'kg',clip.weightKg);
draw = @update;
    function update(k)
        frame = rap.rackFrame(clip,t(k));
        h = rap.drawRack(clip,frame,1,h);
    end
end
