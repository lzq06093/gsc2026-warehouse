function [folder,report] = film_warehouse()
%FILM_WAREHOUSE Render the first 1801 seconds of a synthetic two-arm run.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'),fullfile(root,'tests'));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"overview-"+string(stamp)+"-JST");
assert(~isfolder(folder) && ~isfile(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
timer = tic;
map = rap.warehouseMap();
a = jsondecode(fileread(fullfile(root,'tests','fixtures','scene_film.json'),Encoding="UTF-8"));
c = a.cases;
if iscell(c)
    c = c{1};
end
[in,opts] = twoArmTest.decodeCase(c);
W = rap.runWarehouse(map,in,opts);
twoArmTest.checkCase(map,c,W,in,opts);
assert(isempty(rap.auditTwoArms(map,in,opts.recalls,opts.labels,W)));
scenes = rap.warehouseScene(W,0:1800);
orders = string({c.orders.orderId});
h = rap.drawWarehouse(map,orders,scenes(1));
cleanup = onCleanup(@() close(h.figure));
movie = fullfile(folder,'warehouse_overview.mp4');
writer = VideoWriter(movie,'MPEG-4');
writer.Quality = 96;
writer.FrameRate = 30;
open(writer);
closer = onCleanup(@() close(writer));
for k = 1:numel(scenes)
    scene = scenes(k);
    h = rap.drawWarehouse(map,orders,scene,h);
    % Paper dimensions avoid dependence on screen resolution and OS scaling.
    frame = print(h.figure,'-RGBImage','-r100');
    assert(isequal(size(frame),[1080 1920 3]));
    writeVideo(writer,frame);
    if scene.timeS==1338
        imwrite(frame,fullfile(folder,'warehouse_overview.png'));
    end
    if mod(k,100)==0
        fprintf('Rendered %d of %d in %.3f s\n',k,numel(scenes),toc(timer));
    end
end
clear closer cleanup
report = struct('renderSeconds',toc(timer),'frames',0,'width',0,'height',0,'fps',0);
reader = VideoReader(movie);
report.width = reader.Width;
report.height = reader.Height;
report.fps = reader.FrameRate;
assert(report.width==1920 && report.height==1080 && abs(report.fps-30)<1e-6);
while hasFrame(reader)
    image = readFrame(reader);
    assert(isequal(size(image),[1080 1920 3]) && max(image(:))-min(image(:))>100);
    if any(report.frames==[0 600 1200 1338 1800])
        imwrite(image,fullfile(folder,sprintf('decoded_%04d.png',report.frames)));
    end
    report.frames = report.frames+1;
end
assert(report.frames==numel(scenes));
report.elapsedSeconds = toc(timer);
report.bytes = dir(movie).bytes;
report.startedJST = string(stamp);
report.endedJST = string(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS'));
fid = fopen(fullfile(folder,'video.json'),'wt','n','UTF-8');
assert(fid>=0);
closeReport = onCleanup(@() fclose(fid));
fprintf(fid,'%s\n',jsonencode(report));
fprintf('%s\n',jsonencode(report));
end
