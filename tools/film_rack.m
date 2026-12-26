function [movie,report] = film_rack(folder,stillsOnly)
%FILM_RACK Two complete views, using the actual side-pick pose time law.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
if nargin<1
    folder = fullfile(root,'out','film_v34');
end
if nargin<2
    stillsOnly = false;
end
if ~isfolder(folder)
    mkdir(folder);
end
movie = string(fullfile(folder,'rack_store_retrieve.mp4'));
assert(~isfile(movie),'film:Exists','Use a fresh destination.');
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
timer = tic;
clip = rap.rackClip();
fps = 30;
speed = 2;
times = (0:ceil(clip.seconds*fps/speed)-1)*speed/fps;
stills = [clip.gripped(1)+2 clip.placed(2)-0.7;clip.placed(1)-0.4 clip.gripped(2)+0.6];
tags = ["infeed" "outfeed";"store" "retrieve"];
h = rap.drawRack(clip,rap.rackFrame(clip,0),1);
cleanup = onCleanup(@() close(h.figure));
report = struct('seconds',clip.seconds,'times',stills);
if ~stillsOnly
    writer = VideoWriter(movie,'MPEG-4');
    writer.FrameRate = fps;
    writer.Quality = 97;
    open(writer);
    finish = onCleanup(@() close(writer));
end
for camera = 1:2
    shots = round(stills(camera,:)*fps/speed)+1;
    frames = 1:numel(times);
    if stillsOnly
        frames = shots;
    end
    for index = frames
        f = rap.rackFrame(clip,times(index));
        h = rap.drawRack(clip,f,camera,h);
        image = print(h.figure,'-RGBImage','-r100');
        assert(isequal(size(image),[1080 1920 3]));
        if ~stillsOnly
            writeVideo(writer,image);
        end
        k = find(index==shots,1);
        if ~isempty(k)
            imwrite(image,fullfile(folder,"rack_"+tags(camera,k)+".png"));
        end
        if mod(index,100)==0
            fprintf('Rack camera %d, %d / %d elapsed %.2f s\n',camera,index,numel(times),toc(timer));
        end
    end
end
clear cleanup
if ~stillsOnly
    clear finish
    report = check_film(movie,2*numel(times),fps,stamp,timer);
end
end
