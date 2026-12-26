function [movie,report] = film_islands(folder,stillsOnly)
%FILM_ISLANDS Replay the seeded synthetic run without advancing its rules.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'),fullfile(root,'tests'));
if nargin<1
    folder = fullfile(root,'out','film_v34');
end
if nargin<2
    stillsOnly = false;
end
if ~isfolder(folder)
    mkdir(folder);
end
movie = string(fullfile(folder,'islands_overview.mp4'));
assert(~isfile(movie),'film:Exists','Use a fresh destination.');
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
timer = tic;
data = jsondecode(fileread(fullfile(root,'tests','fixtures','island_film.json'),Encoding="UTF-8"));
a = data.cases;
a.report.doorArms = reshape(a.report.doorArms,1,[]);
a.report.rackArms = reshape(a.report.rackArms,1,[]);
map = rap.warehouseMap("islands");
[in,opts] = twoArmTest.decodeCase(a);
W = rap.runWarehouse(map,in,opts);
twoArmTest.checkCase(map,a,W,in,opts);
assert(isempty(rap.auditIslands(map,in,opts.recalls,opts.labels,W)));
assert(isempty(rap.auditTraffic(map,W)));
orders = string({a.orders.orderId});
step = 1+(W.timeS+1>3600);
times = 0:step:W.timeS;
S = rap.warehouseScene(W,times);
[~,busy] = max(arrayfun(@(s) s.counts(2)+s.counts(3)+s.counts(5),S));
both = find(arrayfun(@(s) any(s.doors(:,1)=="unload") && any(s.arms(:,1)=="place") && ...
    any(s.racks(:,1)=="pass"),S),1);
recall = find(arrayfun(@(s) numel(s.pending)>=2 && s.counts(7)>0,S),1);
stop = find(times>=opts.stops(1,2)+opts.stops(1,3)/2,1);
picks = [1 busy both recall stop find(times<=W.timeS-map.time.loadS,1,'last')];
assert(numel(unique(picks))==6);
tags = ["start" "inbound" "simultaneous" "recall" "stopped" "departure"];
fprintf('Overview stills at %s s\n',mat2str(times(picks)));
report = struct('times',times(picks));
h = rap.drawWarehouse(map,orders,S(1));
cleanup = onCleanup(@() close(h.figure));
indices = picks;
if ~stillsOnly
    writer = VideoWriter(movie,'MPEG-4');
    writer.FrameRate = 30;
    writer.Quality = 97;
    open(writer);
    finish = onCleanup(@() close(writer));
    indices = 1:numel(times);
end
for i = indices
    h = rap.drawWarehouse(map,orders,S(i),h);
    frame = print(h.figure,'-RGBImage','-r100');
    assert(isequal(size(frame),[1080 1920 3]));
    if ~stillsOnly
        writeVideo(writer,frame);
    end
    k = find(picks==i,1);
    if ~isempty(k)
        imwrite(frame,fullfile(folder,"islands_"+tags(k)+".png"));
    end
    if mod(i,100)==0
        fprintf('Overview %d / %d elapsed %.2f s\n',i,numel(times),toc(timer));
    end
end
clear cleanup
if ~stillsOnly
    clear finish
    report = check_film(movie,numel(times),writer.FrameRate,stamp,timer);
end
end
