function folder = film_orbit(mode)
%FILM_ORBIT Produce the local synthetic 3D warehouse source with MATLAB alone.
% Use 'trace' for numeric checks, 'preview' for stills or 'movie' for the MP4.
if nargin==0
    mode = "movie";
end
mode = string(mode);
assert(isscalar(mode) && any(mode==["trace" "preview" "movie"]),'film:Mode','Unknown output mode.');
root = fileparts(fileparts(mfilename('fullpath')));
before = path;
restore = onCleanup(@() path(before));
addpath(fullfile(root,'src'),fullfile(root,'tests'));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
timer = tic;
folder = fullfile(root,'out',"orbit-"+mode+"-"+string(stamp)+"-JST");
if mode=="movie"
    folder = fullfile(root,'out','video_v58');
end
assert(~isfolder(folder) && ~isfile(folder),'film:Exists','Use an empty destination.');
mkdir(folder);
fprintf('Output: %s\n',folder);
a = jsondecode(fileread(fullfile(root,'tests','fixtures','island_film.json'),Encoding="UTF-8"));
row = a.cases;
row.report.doorArms = reshape(row.report.doorArms,1,[]);
row.report.rackArms = reshape(row.report.rackArms,1,[]);
m = rap.warehouseMap("islands");
[in,opts] = twoArmTest.decodeCase(row);
W = rap.runWarehouse(m,in,opts);
twoArmTest.checkCase(m,row,W,in,opts);
assert(isempty(rap.auditIslands(m,in,opts.recalls,opts.labels,W)) && isempty(rap.auditTraffic(m,W)), ...
    'film:Replay','Warehouse replay failed.');
p = rap.orbitPlan(W);
first = rap.orbitClock(0);
names = ["Unload" "Shelve" "Retrieve" "Place" "Pick" "Drop"];
counts = arrayfun(@(v) nnz([p.visits.type]==v),names);
fprintf('Synthetic %s service count %s\n',row.name,mat2str(counts));
points = [0 150 215 249 250 330 420 497 540 611 699 700 784 856 929 950 990 1079];
movie = string(fullfile(folder,"warehouse_orbit.mp4"));
if mode=="movie"
    bounds = zeros(first.frames,6);
    writer = VideoWriter(movie,'MPEG-4');
    writer.FrameRate = first.fps;
    writer.Quality = 98;
    open(writer);
    finish = onCleanup(@() close(writer));
end
trace = fopen(fullfile(folder,'frames.jsonl'),'wt','n','UTF-8');
assert(trace>=0);
guard = onCleanup(@() fclose(trace));
for k = 0:first.frames-1
    f = rap.orbitFrame(p,k);
    fprintf(trace,'%s\n',jsonencode(f));
    sample = ismember(k,points);
    if mode=="trace" || (mode=="preview" && ~sample)
        continue
    end
    if k==0
        h = rap.drawOrbit(p,f);
        cleanup = onCleanup(@() close(h.figure));
    else
        h = rap.drawOrbit(p,f,h);
    end
    img = print(h.figure,'-RGBImage','-r100');
    assert(isequal(size(img),[1080 1920 3]) && max(img(:))-min(img(:))>120,'film:Raster','Missing frame.');
    if sample
        imwrite(img,fullfile(folder,compose("frame%04d.png",k)));
    end
    if mode=="movie"
        bounds(k+1,:) = h.bounds;
        writeVideo(writer,img);
    end
    if mod(k,60)==0 || k==first.frames-1
        fprintf('Orbit %d / %d elapsed %.3f s\n',k+1,first.frames,toc(timer));
    end
end
clear guard
if mode=="movie"
    clear finish cleanup
    writematrix(bounds,fullfile(folder,'bounds.csv'));
    check_film(movie,first.frames,first.fps,stamp,timer);
    verifyPixels(movie,points,folder,first.frames);
end
end

function verifyPixels(movie,points,folder,n)
reader = VideoReader(movie);
sheet = zeros(360*6,640*3,3,'uint8');
k = 0;
left = Inf;
peak = 0;
identical = 0;
last = [];
while hasFrame(reader)
    img = readFrame(reader);
    field = img(140:8:945,280:8:1640,:);
    dark = mean(double(field(:,:,1))<155,'all');
    light = mean(double(field(:,:,1))>180,'all');
    left = min([left dark light]);
    assert(dark>0.035 && light>0.12,'film:Raster','Blank geometry.');
    identical = identical+isequal(field,last);
    last = field;
    j = find(points==k,1);
    if ~isempty(j)
        src = imread(fullfile(folder,compose("frame%04d.png",k)));
        err = mean(abs(double(src)-double(img)),'all');
        assert(err<15,'film:Raster','Incorrect decoded sample.');
        peak = max(err,peak);
        r = floor((j-1)/3);
        c = mod(j-1,3);
        sheet(r*360+(1:360),c*640+(1:640),:) = img(2:3:end,2:3:end,:);
    end
    k = k+1;
end
assert(k==n && identical==0,'film:Raster','Frame count or repeated image.');
imwrite(sheet,fullfile(folder,'decoded.png'));
fprintf('Decoded %d frames, minimum field fraction %.5f, largest mean sample error %.5f, repeats %d\n', ...
    k,left,peak,identical);
end
